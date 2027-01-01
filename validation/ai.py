"""Rules about the meaning: an agent reads the text once, the scripts remember what it said.

    python -m validation.ai todo <folder or documents>
    python -m validation.ai record <document> <fingerprint> ok|broken "<reason>"

`todo` prints the rule and every description without a record. An agent reads them and calls `record` for each one.
`python -m validation` calls no agent: it compares fingerprints. A fingerprint changes together with the rule, the
heading or the description, then the record is not valid and the check asks for an agent again.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections.abc import Collection, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from validation.console import use_utf8
from validation import javascript
from validation.ai_records import BROKEN, RESULTS, Record, one_writer, write_records
from validation.documents import Documents, open_documents
from validation.report import Report
from validation.rules import Rule, all_rules
from validation.settings import BY_AI, CHECK, FILE, SettingsError

SHORT = 12  # signs of a fingerprint that `todo` prints
KINDS = {
    "object": "заголовок документа сущности или внешнего объекта",
    "document": "заголовок другого документа",
    "type": "заголовок типа",
    "method": "заголовок метода",
    "part": "заголовок с вложенными заголовками",
}


@dataclass(frozen=True)
class Place:
    rule: Rule
    kind: str
    heading: str
    description: str
    nested: tuple[str, ...]  # only for a part: its description names their common topic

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
        return hashlib.sha256(text.encode()).hexdigest()


def check(text: str, document: str, records: Sequence[Record], off: Collection[str]) -> Report:
    """off: rules that say nothing about this document."""
    report = Report()
    if BY_AI <= set(off):
        return report
    own = [record for record in records if record.document == document]
    own.sort(
        key=lambda record: record.result == BROKEN
    )  # two branches with different answers: a violation wins
    known = {record.fingerprint: record for record in own}
    for place in places(text):
        record = known.get(place.fingerprint)
        if record is None:
            report.error(place.rule.id, f"нужна проверка ИИ: «{place.heading}»")
        elif record.result == BROKEN:
            report.error(place.rule.id, f"«{place.heading}»: {record.reason}")
    return report


def places(text: str) -> Iterator[Place]:
    """Descriptions to read. An empty one is a matter of fmt_document-description and fmt_section-description."""
    rules = [rule for rule in all_rules() if rule.id in BY_AI]
    for one in javascript.descriptions(text):
        if one["description"] and one["kind"] in KINDS:
            nested = tuple(one["nested"]) if one["kind"] == "part" else ()
            for rule in rules:
                yield Place(rule, one["kind"], one["title"], one["description"], nested)


def todo(paths: Sequence[Path]) -> str:
    """The text for an agent: the rules, then the descriptions that have no valid record."""
    documents = open_documents(paths)
    on = {path: off for path, off in documents.at(CHECK).items() if not BY_AI <= off}
    if not on:
        return f"Проверка ИИ выключена: правила {', '.join(sorted(BY_AI))} нет в {FILE}"
    known = {(record.document, record.fingerprint) for record in documents.records}
    found = [
        (path, place)
        for path, off in on.items()
        for place in places(documents.texts[path])
        if place.rule.id not in off and (path, place.fingerprint) not in known
    ]
    parts = []
    for rule in dict.fromkeys(place.rule for _, place in found):
        parts.append(
            "\n\n".join(text for text in (f"# {rule.title} [{rule.id}]", rule.note, rule.table) if text)
        )
        for path, place in found:
            if place.rule == rule:
                lines = [
                    f"{place.fingerprint[:SHORT]}  {_from_here(documents.root / path)}",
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


def record(document: Path, fingerprint: str, result: str, reason: str) -> None:
    """Keep the answer of an agent. Records about texts that are no longer there are dropped."""
    reason = " ".join(reason.split())
    if result not in RESULTS or not reason:
        raise SettingsError(f"нужны итог ({' или '.join(RESULTS)}) и причина")
    if not document.is_file():
        raise SettingsError(f"{document}: нужен один документ .md")
    with one_writer(open_documents([document]).root):
        _record(open_documents([document]), document, fingerprint, result, reason)


def _record(documents: Documents, document: Path, fingerprint: str, result: str, reason: str) -> None:
    path = document.resolve().relative_to(documents.root).as_posix()
    now = {place.fingerprint: place for place in places(documents.texts[path])}
    found = [full for full in now if full.startswith(fingerprint)] if len(fingerprint) >= SHORT else []
    if len(found) != 1:
        raise SettingsError(
            f"{path}: отпечатка {fingerprint} нет: текст изменился, получите новый командой todo"
        )
    place = now[found[0]]
    new = Record(path, place.heading, place.rule.id, result, reason, found[0])
    rest = [
        one
        for one in documents.records
        if one.document in documents.texts
        and (one.document != path or one.fingerprint in now)
        and (one.document, one.fingerprint) != (path, new.fingerprint)
    ]
    order = [*now]
    write_records(
        documents.root,
        sorted(
            [*rest, new],
            key=lambda one: (
                one.document,
                order.index(one.fingerprint) if one.document == path else 0,
            ),
        ),
    )


def main(arguments: list[str]) -> int:
    try:
        match arguments:
            case ["todo", *paths] if paths:
                print(todo([Path(path) for path in paths]))
            case ["record", document, fingerprint, result, reason]:
                record(Path(document), fingerprint, result, reason)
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
