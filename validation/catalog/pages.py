"""Every text of the standard as a document: pages of the overview, pages of the catalog, guides in the root.

Nobody keeps a list of them: a new file or a new group is here by itself. `own.py` checks all of them in one way.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from validation.catalog import object, wording
from validation.catalog.model import Check
from validation.catalog.sections import SECTIONS, Said
from validation.catalog.tables import TABLES

ROOT = Path(__file__).parents[2]
OVERVIEW = ROOT / "site" / "overview"
LANGUAGES = ("en", "ru")
CATALOG = {"en": "Catalog", "ru": "Каталог"}
CHECKS: Mapping[str, Check] = {check.id: check for check in (*wording.CHECKS, *object.CHECKS)}


@dataclass(frozen=True)
class Page:
    path: str  # the name for rules.ini and for the remarks
    text: str
    file: Path | None = None  # None: the text is in validation/catalog/
    address: str = ""  # of a page of the catalog: the section and the group

    @property
    def kind(self) -> str:
        if self.file is None:
            return "catalog"
        return "overview" if self.file.is_relative_to(OVERVIEW) else "guide"


def pages(language: str) -> list[Page]:
    """In the order of the site."""
    files = [*sorted((OVERVIEW / language).glob("*.md")), *sorted(ROOT.glob("*.md"))]
    texts = [(file, file.read_text(encoding="utf-8-sig")) for file in files]
    found = [
        Page(file.name, text, file)
        for file, text in texts
        if file.parent != ROOT or language == _language(text)
    ]
    for section in SECTIONS:
        said = getattr(section, language)
        folder = f"{CATALOG[language]}/{said[0]}"
        groups = [f"- {getattr(group, language)[0]}" for group in section.groups]
        found.append(
            Page(f"{folder}/{said[0]}.md", _start(said) + "\n".join(groups) + "\n", address=section.id)
        )
        for group in section.groups:
            said = getattr(group, language)
            rules = [_rule(CHECKS[id], language) for id in group.rules.split()]
            text = _start(said) + "\n\n".join(rules) + "\n"
            found.append(Page(f"{folder}/{said[0]}.md", text, address=f"{section.id}/{group.id}"))
    return found


def _start(said: Said) -> str:
    title, purpose, *marks = said
    return "\n".join(
        [f"# {title}", "", purpose, *(f"<!-- проверено ИИ: {mark} -->" for mark in marks), "", ""]
    )


def _rule(check: Check, language: str) -> str:
    title, note = check.ru if language == "ru" else check.en
    table = TABLES[check.id][language].strip() if check.id in TABLES else ""
    return "\n\n".join(part for part in (f"## {title}", note, table) if part)


def _language(text: str) -> str:
    """A file in the root says it by its letters."""
    return "ru" if len(re.findall("[а-яё]", text, re.I)) > len(re.findall("[a-z]", text, re.I)) else "en"
