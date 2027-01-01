"""Rules about the meaning: an agent reads the text once, a mark under the text remembers it.

    python -m validation.ai todo <folder or documents>
    python -m validation.ai record <document> <fingerprint> [<fingerprint> ...]

`todo` prints the rule and every description without a mark. An agent reads them and calls `record` for the good ones:
the line `<!-- проверено ИИ: 3f9a1c07be52 -->` appears under each. A bad one gets no mark: it has to be rewritten.
`python -m validation` calls no agent: it compares fingerprints. A fingerprint changes together with the rule, the
heading or the description, then the mark is not valid and the check asks for an agent again.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
from collections.abc import Collection, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from validation.console import use_utf8
from validation import javascript
from validation.documents import Documents, open_documents
from validation.markdown import CODE
from validation.report import Report
from validation.rules import Rule, all_rules
from validation.settings import BY_AI, CHECK, FILE, SettingsError

MARK = re.compile(r"<!-- проверено ИИ: ([0-9a-f]{12}) -->")
KINDS = {
    "document": "заголовок документа",
    "type": "заголовок типа",
    "method": "заголовок метода",
    "part": "заголовок раздела с подразделами",
}


@dataclass(frozen=True)
class Place:
    rule: Rule
    kind: str
    heading: str
    description: str
    nested: tuple[str, ...]  # only for a part: its description names their common topic
    end: int  # the number of the last line of the description

    @property
    def fingerprint(self) -> str:
        rule = self.rule
        about = [
            rule.title,
            rule.note,
            rule.table,
            self.kind,
            self.heading,
            self.description,
            *self.nested,
        ]
        text = json.dumps([" ".join(one.split()) for one in about], ensure_ascii=False)
        return hashlib.sha256(text.encode()).hexdigest()[:12]


def check(text: str, off: Collection[str], plain: bool = False) -> Report:
    """off: rules that say nothing about this document."""
    report = Report()
    if BY_AI.keys() <= set(off):
        return report
    marks = _marks(text)
    report.looks(0, *BY_AI)
    for place in places(text, plain):
        report.looks(1, place.rule.id)
        if place.fingerprint not in marks:
            report.error(place.rule.id, f"нужна проверка ИИ: «{place.heading}»")
    return report


def _marks(text: str) -> set[str]:
    """Lines of their own, without blocks of code: a mark inside a text or a code is an example."""
    found = (MARK.fullmatch(line.strip()) for line in CODE.sub("", text).split("\n"))
    return {mark[1] for mark in found if mark}


def places(text: str, plain: bool = False) -> Iterator[Place]:
    """Descriptions to read. An empty one is a matter of fmt_document-description and fmt_section-description."""
    rules = [rule for rule in all_rules() if rule.id in BY_AI]
    for one in javascript.descriptions(text, plain):
        if one["description"] and one["kind"] in KINDS:
            nested = tuple(one["nested"]) if one["kind"] == "part" else ()
            for rule in rules:
                if one["kind"] in BY_AI[rule.id]:
                    yield Place(rule, one["kind"], one["title"], one["description"], nested, one["end"])


def todo(documents: Documents) -> str:
    """The text for an agent: the rules, then the descriptions that have no valid mark."""
    on = {path: off for path, off in documents.at(CHECK).items() if not BY_AI.keys() <= off}
    if not on:
        return f"Проверка ИИ выключена: правила {', '.join(BY_AI)} не названы в {FILE}"
    marks = {path: _marks(documents.texts[path]) for path in on}
    found = [
        (path, place)
        for path, off in on.items()
        for place in places(documents.texts[path], documents.plain)
        if place.rule.id not in off and place.fingerprint not in marks[path]
    ]
    parts = []
    for rule in dict.fromkeys(place.rule for _, place in found):
        parts.append(
            "\n\n".join(text for text in (f"# {rule.title} [{rule.id}]", rule.note, rule.table) if text)
        )
        for path, place in found:
            if place.rule == rule:
                lines = [
                    f"{place.fingerprint}  {_from_here(documents.root / path)}",
                    f"Вид: {KINDS[place.kind]}",
                    f"Заголовок: {place.heading}",
                    f"Описание: {place.description}",
                ]
                if place.nested:
                    lines.append(f"Вложенные заголовки: {'; '.join(place.nested)}")
                parts.append("\n".join(lines))
    return "\n\n".join([*parts, f"Нужна проверка ИИ: {len(found)}"])


def _from_here(path: Path) -> str:
    """The path that `record` takes in the same folder. With «/»: Git Bash on Windows drops «\\»."""
    try:
        return Path(os.path.relpath(path)).as_posix()
    except ValueError:  # another drive of Windows
        return path.as_posix()


def record(document: Path, fingerprints: Sequence[str]) -> None:
    if not document.is_file():
        raise SettingsError(f"{document}: нужен один документ .md")
    open_documents([document])  # the document belongs to a specification and can be read
    mark(document, fingerprints)


def mark(document: Path, fingerprints: Sequence[str], plain: bool = False) -> None:
    """Put a mark under every description that an agent has found good. Marks of old texts are removed."""
    with _one_writer(document):
        text = document.read_bytes().decode("utf-8")
        now = {place.fingerprint: place.end for place in places(text, plain)}
        for one in fingerprints:
            if one not in now:
                raise SettingsError(
                    f"{document}: отпечатка {one} нет: текст изменился, получите новый командой todo"
                )
        marks = _marks(text) | {*fingerprints}
        lines = re.split(
            r"(\r\n|[\r\n\u2028\u2029])", text
        )  # a line, its end, the next line: as in js/lines.mjs
        end = lines[1] if len(lines) > 1 else "\n"
        examples, at = [found.span() for found in CODE.finditer(text)], 0
        for number, line in enumerate(lines):
            if MARK.fullmatch(line.strip()) and not any(start <= at < stop for start, stop in examples):
                lines[number - 1] = lines[number] = ""
            at += len(line)
        for fingerprint, last in now.items():
            if fingerprint in marks:
                lines[last * 2 - 2] += f"{end}<!-- проверено ИИ: {fingerprint} -->"
        document.write_bytes("".join(lines).encode("utf-8"))


@contextmanager
def _one_writer(document: Path) -> Iterator[None]:
    """Agents can record at the same time: each one reads the document after the previous one has written it."""
    name = hashlib.sha256(str(document.resolve()).encode()).hexdigest()[:16]
    with open(
        Path(tempfile.gettempdir(), f"spec-validation-{name}.lock"), "a+b"
    ) as file:  # closed: free again
        file.seek(0)
        if sys.platform == "win32":
            import msvcrt

            while True:  # it gives up after ten seconds, flock waits
                try:
                    msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    continue
        else:
            import fcntl

            fcntl.flock(file, fcntl.LOCK_EX)
        yield


def main(arguments: list[str]) -> int:
    try:
        match arguments:
            case ["todo", *paths] if paths:
                print(todo(open_documents([Path(path) for path in paths])))
            case ["record", document, *fingerprints] if fingerprints:
                record(Path(document), fingerprints)
            case _:
                print(__doc__.split("\n\n")[1], file=sys.stderr)
                return 2
    except SettingsError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    use_utf8()
    sys.exit(main(sys.argv[1:]))
