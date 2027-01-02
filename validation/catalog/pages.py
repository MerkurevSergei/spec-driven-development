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
from validation.catalog.sections import SECTIONS, Said, Section
from validation.catalog.tables import TABLES
from validation.markdown import without_blocks_of_code
from validation.settings import FILE, OFF

ROOT = Path(__file__).parents[2]
OVERVIEW = ROOT / "site" / "overview"
LANGUAGES = ("en", "ru")
CATALOG = {"en": "Catalog", "ru": "Каталог"}
REASONS = "<!-- Off -->"  # the table of the rules that are off
RULE = re.compile(r"([\w*-]+)\s*=\s*(\w+)\s*(?:#\s*(.*))?")
CHECKS: Mapping[str, Check] = {check.id: check for check in (*wording.CHECKS, *object.CHECKS)}


@dataclass(frozen=True)
class Page:
    path: str  # the name for rules.ini and for the remarks
    text: str
    file: Path | None = None  # None: the text is in validation/catalog/
    address: str = ""  # of a page of the catalog: the section and the group
    source: str = ""  # the text of the file, when the page shows more than the file has

    @property
    def kind(self) -> str:
        if self.file is None:
            return "catalog"
        return "overview" if self.file.is_relative_to(OVERVIEW) else "guide"


def pages(language: str) -> list[Page]:
    """In the order of the site."""
    folder = OVERVIEW / language
    found = [_overview(file, folder) for file in sorted(folder.rglob("*.md"))]
    for file in sorted(ROOT.glob("*.md")):
        text = file.read_text(encoding="utf-8-sig")
        if language == _language(text):
            found.append(Page(file.name, text, file))
    for section in SECTIONS:
        said = getattr(section, language)
        place = f"{CATALOG[language]}/{said[0]}"
        found.append(Page(f"{place}/{said[0]}.md", _contents(section, language), address=section.id))
        for group in section.groups:
            said = getattr(group, language)
            rules = [_rule(CHECKS[id], language) for id in group.rules.split()]
            text = _start(said) + "\n\n".join(rules) + "\n"
            found.append(Page(f"{place}/{said[0]}.md", text, address=f"{section.id}/{group.id}"))
    return found


def _overview(file: Path, folder: Path) -> Page:
    """The reasons from rules.ini stand on the page of the check, so they are a part of its text."""
    source = file.read_text(encoding="utf-8-sig")
    said = dict.fromkeys(why for word, why in _said(folder / FILE).values() if word == OFF and why)
    shown = source.replace(REASONS, "\n".join(f"- {one}" for one in said))
    return Page(file.relative_to(folder).as_posix(), shown, file, source=source)


def _contents(section: Section, language: str) -> str:
    """The headings are the same as on the site. The purpose of a group and the names of its rules stand there too, but
    they are texts of the page of the group and are checked there."""
    parts, block = [_start(getattr(section, language)).strip()], None
    for group in section.groups:
        if group.block and group.block != block:
            parts.append(_start(getattr(group.block, language), "##").strip())
        block = group.block
        parts.append(f"{'###' if block else '##'} {getattr(group, language)[0]}")
    return "\n\n".join(parts) + "\n"


def reasons(path: Path) -> dict[tuple[str, str], str]:
    return {place: why for place, (_, why) in _said(path).items()}


def _said(path: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """(section, rule) → its word and the comment in its line, or the comment above its lines: inside the section, up to an empty line."""
    found, section, above, previous = {}, "", "", ""
    for line in (line.strip() for line in path.read_text(encoding="utf-8").split("\n")):
        if not line:
            above = ""
        elif line.startswith("#"):
            said = line.lstrip("# ")
            above = f"{above} {said}" if previous.startswith("#") and above else said
        elif line.startswith("["):
            section, above = line.partition("#")[0].strip()[1:-1], ""
        elif rule := RULE.fullmatch(line):
            found[section, rule[1]] = rule[2], rule[3] or above
        previous = line
    return found


def _start(said: Said, signs: str = "#") -> str:
    title, purpose, *marks = said
    return "\n".join(
        [f"{signs} {title}", "", purpose, *(f"<!-- проверено ИИ: {mark} -->" for mark in marks), "", ""]
    )


def _rule(check: Check, language: str) -> str:
    title, note = check.ru if language == "ru" else check.en
    table = TABLES[check.id][language].strip() if check.id in TABLES else ""
    return "\n\n".join(part for part in (f"## {title}", note, table) if part)


def _language(text: str) -> str:
    """A file in the root says it by its letters. Commands and addresses are in English in any text."""
    text = re.sub(
        r"<!--.*?-->|`[^`\n]+`|\]\([^)\n]*\)|(?m:^ *\[[^\]\n]+\]:.*?$)",
        "",
        without_blocks_of_code(text),
        flags=re.DOTALL,
    )
    return "ru" if len(re.findall("[а-яё]", text, re.I)) > len(re.findall("[a-z]", text, re.I)) else "en"
