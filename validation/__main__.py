"""python -m validation <folder>: check every .md file of a folder with the scripts that fit it.

A document with «**Вход:**» is an algorithm: "Wording" and "Algorithm". A document with «## Техническое
соответствие» describes an object: "Wording" for its comments and descriptions, "Object" for the rest. Any other
document gets "Wording". Exit code 1 means there are errors; questions do not change it.

`rules.ini` in the folder says which rules are off: see validation/settings.py.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from validation import algorithm, object, wording
from validation.report import Report
from validation.settings import CHECK, FILE, OFF, TITLES, Settings, SettingsError, read_settings

PROPOSED = "предлагаемые-изменения"  # the generator skips this folder too
ALGORITHM = re.compile(r"^\*\*Вход:\*\*$", re.MULTILINE)
OBJECT = re.compile(r"^## Техническое соответствие$", re.MULTILINE)


def check(folder: Path) -> dict[str, Report]:
    """Path of a document → its report."""
    texts = {
        path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted(folder.rglob("*.md"))
        if PROPOSED not in path.relative_to(folder).parts[:-1]
    }
    names = {path: Path(path).stem for path in texts}
    algorithms = {path for path, text in texts.items() if ALGORITHM.search(text)}
    objects = {path for path, text in texts.items() if OBJECT.search(text)}
    fields = algorithm.objects(texts.values())
    reports = {}
    for path, text in texts.items():
        others = {names[p]: t for p, t in texts.items() if p != path}
        rest = wording.Documents(texts=others)
        if path in objects:
            reports[path] = wording.check_notes(notes_of(text), rest)
            continue
        report = wording.check(names[path], path in algorithms, text, rest)
        if path in algorithms:
            callable_ = {names[p]: texts[p] for p in algorithms if p != path}
            logic = algorithm.check(names[path], text, callable_, fields)
            logic.add(report)
            report = logic
        reports[path] = report
    if objects:
        for path, report in object.check(folder).items():
            reports[path].add(report)
    return reports


def notes_of(text: str) -> list[str]:
    """What people write in the document of an object: comments and cells «Описание». Links become their text."""
    notes = [line.removeprefix("\\#").strip() for line in text.split("\n") if line.startswith("\\#")]
    for block in algorithm.blocks_of(text):
        rows = algorithm.table(block)
        if rows and "Описание" in rows[0]:
            column = rows[0].index("Описание")
            notes += [row[column] for row in rows[1:] if column < len(row)]
    return [re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", note) for note in notes]


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or not Path(arguments[0]).is_dir():
        print("usage: python -m validation <folder>", file=sys.stderr)
        return 2
    folder = Path(arguments[0])
    try:
        settings = read_settings(folder)
    except SettingsError as error:
        print(error, file=sys.stderr)
        return 1
    if not settings.runs(CHECK):
        print(f"Этап «{TITLES[CHECK]}» выключен в {FILE}")
        return 0
    silent = settings.silent(CHECK)
    reports = {path: report.without(silent) for path, report in check(folder).items()}
    for path, report in reports.items():
        for level, notes in (("error", report.errors), ("question", report.questions)):
            for note in notes:
                print(f"{path}: {level}: {note}")
    errors = sum(len(r.errors) for r in reports.values())
    questions = sum(len(r.questions) for r in reports.values())
    print(f"{len(reports)} documents: {errors} errors, {questions} questions")
    if silent:
        print(_silent(settings, silent))
    return 1 if errors else 0


def _silent(settings: Settings, silent: frozenset[str]) -> str:
    """A rule that is off is easy to forget, so every run names it. With «all = off» the list is too long to read."""
    if settings.all == OFF:
        return f"Включено правил: {len(settings.known) - len(silent)} из {len(settings.known)}"
    return f"Выключено правил: {len(silent)} ({', '.join(sorted(silent))})"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
