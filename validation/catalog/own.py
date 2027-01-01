"""The standard checks its own texts: every page of the site and every guide, in the way a project checks its documents.

    python -m validation.catalog.own
    python -m validation.catalog.own todo
    python -m validation.catalog.own record <fingerprint> [<fingerprint> ...]

`site/overview/<language>/rules.ini` decides which general rules work there. A rule without a decision, a rule that is
off without a reason, a page that nobody checked and a remark make the exit code 1, and the site is not published.
The site shows the answer as it is here: nobody writes the numbers by hand. `todo` and `record` are for the rules that
an AI agent checks, see validation/ai.py: they know the texts of the catalog too.
"""

from __future__ import annotations

import ast
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from validation import ai
from validation.__main__ import check
from validation.catalog import sections
from validation.catalog.pages import LANGUAGES, OVERVIEW, Page, pages
from validation.console import use_utf8
from validation.documents import Documents
from validation.rules import all_rules
from validation.settings import (
    ALL,
    CHECK,
    FILE,
    OFF,
    ON,
    SECTION,
    UNSET,
    Settings,
    SettingsError,
    read_settings,
)

RULE = re.compile(r"([\w*-]+)\s*=\s*\w+\s*(?:#\s*(.*))?")


@dataclass
class State:
    """What the check says about a page."""

    page: Page
    on: list[str] = field(default_factory=list)  # checked on this page, no remarks
    off: dict[str, str] = field(default_factory=dict)  # rule → why
    unset: list[str] = field(default_factory=list)
    skipped: str = ""  # why the whole document is not checked
    problems: list[str] = field(default_factory=list)


def states(language: str, texts: Sequence[Page] | None = None) -> list[State]:
    """texts: what to check instead of the texts of the standard."""
    texts = pages(language) if texts is None else texts
    documents, why = _documents(language, texts), reasons(OVERVIEW / language / FILE)
    reports, found = check(documents), []
    for page in texts:
        rules, state = documents.settings.of(page.path), State(page)
        found.append(state)
        if not rules.runs(CHECK):
            state.skipped = _reason(documents.settings, why, page.path, ALL)
            if page.kind != "guide" or not state.skipped:
                state.problems.append(f"{page.path}: страница не проверена")
            continue
        report = reports[page.path]
        notes = [*report.errors, *report.questions]
        state.problems += [f"{page.path}: {note}" for note in notes]
        for rule in all_rules():
            if "text" not in rule.kinds:
                continue
            choice = rules.choice(rule.id)
            if choice == UNSET:
                state.unset.append(rule.id)
                state.problems.append(f"{page.path}: нет решения в {FILE} [{rule.id}]")
            elif choice == OFF:
                state.off[rule.id] = _reason(documents.settings, why, page.path, rule.id)
                if not state.off[rule.id]:
                    state.problems.append(f"{page.path}: правило отключено без причины [{rule.id}]")
            elif rule.level == "unchecked":
                state.problems.append(f"{page.path}: у правила нет скрипта, включить нельзя [{rule.id}]")
            elif all(note.id != rule.id for note in notes):
                state.on.append(rule.id)
    return found


def _documents(language: str, texts: Sequence[Page]) -> Documents:
    settings = read_settings(OVERVIEW / language, [page.path for page in texts])
    kept = {page.path: page.text for page in texts if settings.of(page.path).runs(CHECK)}
    return Documents(kept, [*kept], settings)


def reasons(path: Path) -> dict[tuple[str, str], str]:
    """(section, rule) → the comment in its line, or the comment above its lines up to an empty line."""
    found, section, above, previous = {}, "", "", ""
    for line in (line.strip() for line in path.read_text(encoding="utf-8").split("\n")):
        if not line:
            above = ""
        elif line.startswith("#"):
            said = line.lstrip("# ")
            above = f"{above} {said}" if previous.startswith("#") and above else said
        elif line.startswith("["):
            section = line.strip("[]")
        elif rule := RULE.fullmatch(line):
            found[section, rule[1]] = rule[2] or above
        previous = line
    return found


def _reason(settings: Settings, why: dict[tuple[str, str], str], page: str, rule: str) -> str:
    """Of the last section that names the rule: its word works."""
    for section in reversed([SECTION, *settings.sections_of(page)]):
        words = settings.common if section == SECTION else settings.documents[section]
        if rule in words:
            return why.get((section, rule), "")
    return ""


def as_json(found: Sequence[State]) -> list[dict[str, Any]]:
    """For the site. It shows the very text that was checked."""
    return [
        {
            "path": state.page.path,
            "kind": state.page.kind,
            "address": state.page.address,
            "text": state.page.text if state.page.kind == "overview" else "",
            "on": state.on,
            "off": state.off,
            "unset": state.unset,
            "skipped": state.skipped,
        }
        for state in found
    ]


def record(fingerprints: Sequence[str]) -> None:
    """Put the mark next to the description: in the document, or in sections.py for a page of the catalog."""
    left = {*fingerprints}
    for page in (page for language in LANGUAGES for page in pages(language)):
        for place in ai.places(page.text):
            if place.fingerprint in left:
                left.remove(place.fingerprint)
                if page.file:
                    ai.mark(page.file, [place.fingerprint])
                else:
                    _mark_in_catalog(place)
    if left:
        raise SettingsError(
            f"отпечатков нет: {', '.join(sorted(left))}. Текст изменился, получите новые командой todo"
        )


def _mark_in_catalog(place: ai.Place) -> None:
    """The mark is the third text after the title and the purpose. The three texts are written anew, each in its line."""
    file = Path(sections.__file__)
    lines = file.read_bytes().splitlines(keepends=True)
    found = [
        one
        for one in ast.walk(ast.parse(b"".join(lines)))
        if isinstance(one, ast.Tuple)
        and [getattr(said, "value", None) for said in one.elts[:2]] == [place.heading, place.description]
    ]
    if len(found) != 1:
        raise SettingsError(f"{file.name}: описание «{place.description}» найдено раз: {len(found)}")
    one, end = found[0], "\r\n" if lines[0].endswith(b"\r\n") else "\n"
    inside = " " * (len(lines[one.lineno - 1]) - len(lines[one.lineno - 1].lstrip()))
    texts = [
        json.dumps(said, ensure_ascii=False) for said in (place.heading, place.description, place.fingerprint)
    ]
    written = end.join(["(", *(f"{inside}    {text}," for text in texts), f"{inside})"])
    first, last = one.lineno - 1, (one.end_lineno or 0) - 1
    before, after = lines[first][: one.col_offset], lines[last][one.end_col_offset :]
    file.write_bytes(b"".join([*lines[:first], before, written.encode(), after, *lines[last + 1 :]]))


def main(arguments: Sequence[str]) -> int:
    try:
        match arguments:
            case []:
                return _check()
            case ["todo"]:
                for language in LANGUAGES:
                    print(ai.todo(_documents(language, pages(language))))
            case ["record", *fingerprints] if fingerprints:
                record(fingerprints)
            case _:
                print((__doc__ or "").split("\n\n")[1], file=sys.stderr)
                return 2
    except SettingsError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


def _check() -> int:
    wrong = 0
    for language in LANGUAGES:
        found = states(language)
        problems = [problem for state in found for problem in state.problems]
        print(*problems, sep="\n", end="\n" if problems else "")
        checked = [state for state in found if not state.skipped]
        on = sum(len(state.on) for state in checked)
        off = sum(len(state.off) for state in checked)
        unset = sum(len(state.unset) for state in checked)
        print(f"{language}: страниц {len(checked)}, включено {on}, отключено {off}, не определено {unset}")
        wrong += len(problems)
    return 1 if wrong else 0


if __name__ == "__main__":
    use_utf8()
    sys.exit(main(sys.argv[1:]))
