"""How far a document goes: the marks of the catalog come from a real run of the three steps, nobody sets them."""

from __future__ import annotations

import re
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path

from cases.build import build
from generation.writer import write
from validation import object
from validation.__main__ import check as check_folder
from validation.catalog.fixtures import SPECS
from validation.document import accept, read_folder
from validation.report import Note, Report
from validation.settings import CASES, TESTS
from validation.spec import SpecError

Others = tuple[tuple[str, str], ...]


@contextmanager
def specs_with(text: str, file: str = "{title}.md", others: Others = ()) -> Iterator[Path]:
    """The folder of the example with this document in it, and maybe with other documents: path, text."""
    title = re.match(r"# (.+)", text)
    file = file.replace("{title}", title.group(1) if title else "Документ")
    with tempfile.TemporaryDirectory() as folder:
        shutil.copytree(SPECS, folder, dirs_exist_ok=True)
        for path, content in (*others, (file, text)):
            Path(folder, path).parent.mkdir(parents=True, exist_ok=True)
            Path(folder, path).write_text(content, encoding="utf-8")
        yield Path(folder)


@cache
def reached(text: str, file: str = "{title}.md", others: Others = ()) -> list[str]:
    """Steps after the check that the document passes: its cases are picked, its tests are written and compile."""
    passed: list[str] = []
    with specs_with(text, file, others) as folder:
        try:
            cases = build(accept(*read_folder(folder), frozenset()))
        except SpecError:
            return passed
    passed.append(CASES)
    compile(write(cases), "tests", "exec")
    return [*passed, TESTS]


def checking(text: str, file: str, others: Others) -> Report:
    """What the script "Object" says about the specification."""
    with specs_with(text, file, others) as folder:
        report = Report()
        for of_document in object.check(folder).values():
            report.add(of_document)
        return report


def picking(text: str, file: str = "{title}.md", others: Others = ()) -> Report:
    """What the second step says about the document."""
    with specs_with(text, file, others) as folder:
        try:
            build(accept(*read_folder(folder), frozenset()))
        except SpecError as error:
            return Report(errors=[Note(error.id, str(error))])
    return Report()


def everything(text: str, file: str, others: Others) -> set[str]:
    """Every remark of every script about the specification, for the rules that nobody checks yet."""
    with specs_with(text, file, others) as folder:
        reports = [*check_folder(folder).values(), picking(text, file, others)]
    return {str(note) for report in reports for note in (*report.errors, *report.questions)}
