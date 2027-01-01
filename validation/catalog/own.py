"""python -m validation.catalog.own: check the texts of the standard itself.

The texts are the overview, the guides and the catalog. `site/overview/ru/rules.ini` says which rules work for them.
The English overview has its own `rules.ini`: only the rules that do not depend on the language work there.
The site shows the answer next to every rule: on, off, not set or broken. Exit code 1 means that some rule is broken.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator, Mapping, Sequence
from functools import cache
from pathlib import Path

from validation.console import use_utf8
from validation import javascript, wording
from validation.__main__ import check
from validation.catalog.model import Check
from validation.catalog.sections import SECTIONS
from validation.catalog.tables import TABLES
from validation.documents import open_documents
from validation.report import Note
from validation.settings import CHECK, Rules

ROOT = Path(__file__).parents[2]
OVERVIEW = ROOT / "site" / "overview" / "ru"
ENGLISH = ROOT / "site" / "overview" / "en"
GUIDES = [ROOT / "README.ru.md", ROOT / "Подключение к проекту.md"]
NOTATION = re.compile(r"Число\(|Ссылка\.|:=|\.Отправить\(")  # a cell of an example, not a sentence
# the texts name the word that the rule is about
ABOUT_WORDS = {
    ("text_each-not-all", "text_name-after-each"),
    ("text_name-after-each", "text_name-after-each"),
}


# GitHub shows a file of a folder by this name, its title is the name of the project
NAMED_BY_GITHUB = {("README.ru.md", "fmt_document-title-matches-file")}


def broken(checks: Sequence[Check]) -> dict[str, list[str]]:
    """Rule → places in the texts of the standard that break it."""
    found: dict[str, list[str]] = {rule: [*places] for rule, places in _in_files().items()}
    off = _off()
    for place, text in _catalog(checks):
        for note in _notes(text):
            if note.id not in off and (place, note.id) not in ABOUT_WORDS:
                found.setdefault(note.id, []).append(f"{place}: {note.text}")
    return found


def is_on(rule: str) -> bool:
    return rule not in _off()


def choice(rule: str) -> str:
    """What `rules.ini` says about the rule: `on`, `off` or `unset`."""
    return _settings().choice(rule)


def _off() -> frozenset[str]:
    return _settings().silent(CHECK)


@cache
def _settings() -> Rules:
    return open_documents([OVERVIEW]).settings.of("")


@cache
def _in_files() -> Mapping[str, Sequence[str]]:
    found: dict[str, list[str]] = {}
    for folder in (OVERVIEW, ENGLISH):
        for page, report in check(open_documents([folder])).items():
            for note in (*report.errors, *report.questions):
                found.setdefault(note.id, []).append(f"{page}: {note.text}")
    for path in GUIDES:
        text = path.read_text(encoding="utf-8")
        notes = [note for one in sentences(text) for note in _notes(one)]
        for note in (*notes, *javascript.check(text, path.name)):
            if is_on(note.id) and (path.name, note.id) not in NAMED_BY_GITHUB:
                found.setdefault(note.id, []).append(f"{path.name}: {note.text}")
    return found


def _notes(text: str) -> list[Note]:
    report = wording.check_notes([text], wording.Documents(texts={}))
    report.add(wording.check_questions(text))
    return [*report.errors, *report.questions]


def _catalog(checks: Sequence[Check]) -> Iterator[tuple[str, str]]:
    for section in SECTIONS:
        yield from ((section.id, text) for text in section.ru)
        yield from ((group.id, text) for group in section.groups for text in group.ru)
    yield from ((one.id, text) for one in checks for text in one.ru)
    for rule, table in TABLES.items():
        yield from ((rule, text) for text in sentences(table["ru"]))


def sentences(markdown: str) -> Iterator[str]:
    """Paragraphs, items of lists and cells without examples in blocks of code. A link becomes its text."""
    text = re.sub(r"```.*?```", "", markdown, flags=re.DOTALL)
    for line in re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text).split("\n"):
        cells = re.split(r"(?<!\\)\|", line.strip("|")) if line.startswith("|") else [line]
        yield from (re.sub(r"^\s*(#+|-|\d+\.)\s+", "", cell) for cell in cells if not NOTATION.search(cell))


def main() -> int:
    from validation.catalog.__main__ import SCRIPTS

    found = broken([check for checks in SCRIPTS.values() for check in checks])
    for rule, places in found.items():
        for place in places:
            print(f"{place} [{rule}]")
    print(f"Нарушено правил: {len(found)}")
    return 1 if found else 0


if __name__ == "__main__":
    use_utf8()
    sys.exit(main())
