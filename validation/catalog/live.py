"""Run one rule on a text from the page. The site calls it in the browser, with the same scripts as in CI."""

from __future__ import annotations

import json

from validation.catalog import algorithm, object, wording
from validation.catalog.model import fragments, script
from validation.catalog.steps import picking

EXAMPLES = {
    check.id: check.example
    for module in (wording, algorithm, object)
    for check in module.CHECKS
    if check.checked
}


def run(id: str, fragment: str, file: str = "") -> str:
    """Put the fragment into its document, check the whole document and return the remarks of this rule as JSON."""
    example = EXAMPLES[id]
    before, _, _, after = fragments(example)
    text = before + fragment + after
    report = script(example, text, file)
    if (
        not example.run and not report.errors
    ):  # the cases are picked only for a correct object, like in a project
        report.add(picking(text, file or example.file, example.others))
    own = [
        {"level": level, "text": note.text}
        for level, notes in (("error", report.errors), ("question", report.questions))
        for note in notes
        if note.id == id
    ]
    return json.dumps({"own": own}, ensure_ascii=False)
