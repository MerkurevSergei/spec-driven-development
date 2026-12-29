"""python -m validation <folder or documents>: check documents with the scripts that fit them.

A document with «**Вход:**» is an algorithm: "Wording" and "Algorithm". A document with «## Техническое
соответствие» describes an object: "Wording" for its comments and descriptions, "Object" for the rest. Any other
document gets "Wording", and "Object" too if there are objects next to it. Questions of the author are looked for
in the whole document of an object and in proposed changes, which nothing else reads. Exit code 1 means there are
errors; questions do not change it.

`rules.ini` in the folder says which rules are off and for which documents: see validation/settings.py.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

from validation import algorithm, javascript, object, wording
from validation.documents import Documents, open_documents
from validation.report import Report
from validation.settings import CHECK, FILE, OFF, TITLES, Rules, SettingsError

QUESTIONS = "no-questions"  # the only rule for the text of a proposed change


def check(documents: Documents) -> dict[str, Report]:
    """Path of a document → its report, for the documents where some rule is on."""
    texts, checked = documents.texts, documents.at(CHECK)
    names = {path: Path(path).stem for path in texts}
    same = Counter(names.values())
    shown = {path: name if same[name] == 1 else path for path, name in names.items()}
    algorithms = {path for path in texts if documents.is_algorithm(path)}
    fields = algorithm.objects(texts.values())
    objects = {}
    if documents.has_objects():
        objects = object.check(documents.as_objects(CHECK))
    reports = {}
    for path in checked:
        text = texts[path]
        rest = wording.Documents(texts={shown[p]: t for p, t in texts.items() if p != path})
        if documents.is_object(path):
            report = wording.check_notes(notes_of(text), rest)
            report.add(wording.check_questions(text, stubs=True).as_questions())
        elif path in algorithms:
            callable_ = {names[p]: texts[p] for p in algorithms if p != path}
            report = algorithm.check(names[path], text, callable_, fields)
            report.add(wording.check(names[path], True, text, rest))
        else:
            report = wording.check(names[path], False, text, rest)
        if path in objects and path not in algorithms:
            report.add(objects[path])
        else:  # the reader of objects runs them too
            for note in javascript.check(text, path):
                report.error(note.id, note.text)
        reports[path] = report.without(checked[path])
    for path, text in documents.proposed.items():
        if QUESTIONS not in documents.settings.of(path).silent(CHECK):
            report = wording.check_questions(text, documents.is_algorithm(path), stubs=True)
            reports[path] = report.as_questions()
    return reports


def notes_of(text: str) -> list[str]:
    """What people write in the document of an object: paragraphs and cells «Описание». Links become their text."""
    notes = [line.strip() for line in text.split("\n") if line.strip() and not line.startswith(("|", "#"))]
    for rows in wording.tables_of(text):
        if "Описание" in rows[0]:
            column = rows[0].index("Описание")
            notes += [row[column] for row in rows[1:] if column < len(row)]
    return [
        re.sub(rf"\[([^\]]+){wording.LINK_ADDRESS.pattern}", lambda link: link[1] or link[0], note)
        for note in notes
    ]


def main(arguments: list[str]) -> int:
    if not arguments:
        print("usage: python -m validation <folder or documents>", file=sys.stderr)
        return 2
    try:
        documents = open_documents([Path(argument) for argument in arguments])
        reports = check(documents)
    except SettingsError as error:
        print(error, file=sys.stderr)
        return 1
    if (documents.chosen or documents.proposed) and not reports:
        print(f"Этап «{TITLES[CHECK]}» выключен в {FILE}")
        return 0
    for path, report in reports.items():
        for level, notes in (("error", report.errors), ("question", report.questions)):
            for note in notes:
                print(f"{path}: {level}: {note}")
    errors = sum(len(r.errors) for r in reports.values())
    questions = sum(len(r.questions) for r in reports.values())
    print(f"{len(reports)} documents: {errors} errors, {questions} questions")
    for line in _what_is_off(documents, [path for path in reports if path in documents.texts]):
        print(line)
    return 1 if errors else 0


def _what_is_off(documents: Documents, checked: list[str]) -> list[str]:
    """What is off is easy to forget, so every run names it. Documents with the same rules share a line."""
    same: dict[str, list[str]] = {}
    for path in checked:
        same.setdefault(_off(documents.settings.of(path)), []).append(path)
    lines = []
    for line, paths in same.items():
        if line:
            whose = ", ".join(paths) if len(paths) <= 3 else f"документов: {len(paths)}"
            lines.append(line if len(same) == 1 else f"{line} — {whose}")
    skipped = len(documents.chosen) - len(checked)
    return (
        [
            *lines,
            f"Пропущено документов: {skipped}, в {FILE} у них все правила выключены",
        ]
        if skipped
        else lines
    )


def _off(rules: Rules) -> str:
    silent = rules.silent(CHECK)
    if rules.all == OFF:  # the list is too long to read
        return f"Включено правил: {len(rules.known) - len(silent)} из {len(rules.known)}"
    return f"Выключено правил: {len(silent)} ({', '.join(sorted(silent))})" if silent else ""


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
