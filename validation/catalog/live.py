"""Run one rule on a text from the page. The site calls it in the browser, with the same scripts as in CI."""

from __future__ import annotations

import json
from functools import cache

from validation.catalog import algorithm, object, wording
from validation.catalog.model import Example, fragments, script
from validation.catalog.steps import picking
from validation.report import Note

EXAMPLES = {
    check.id: check.example
    for module in (wording, algorithm, object)
    for check in module.CHECKS
    if check.checked
}


def run(id: str, fragment: str, file: str = "") -> str:
    """Put the fragment into its document and check the whole document. JSON: remarks of this rule and other ones."""
    before, _, good, after = fragments(EXAMPLES[id])
    notes = _notes(EXAMPLES[id], before + fragment + after, file)
    usual = _good_notes(id, before + good + after)
    return json.dumps(
        {
            "own": [{"level": level, "text": note.text} for level, note in notes if note.id == id],
            "others": [
                {"level": level, "id": note.id, "text": note.text}
                for level, note in notes
                if note.id != id and (level, note) not in usual
            ],
        },
        ensure_ascii=False,
    )


@cache
def _good_notes(id: str, text: str) -> list[tuple[str, Note]]:
    """The good example shows one rule and can have remarks of other rules. They are not about the reader's text."""
    return _notes(EXAMPLES[id], text, "")


def _notes(example: Example, text: str, file: str) -> list[tuple[str, Note]]:
    """The cases are picked only for the document of an object without errors, like in a project."""
    report = script(example, text, file)
    if not example.run and not report.errors:
        report.add(picking(text, file or example.file, example.others))
    return [("error", note) for note in report.errors] + [("question", note) for note in report.questions]
