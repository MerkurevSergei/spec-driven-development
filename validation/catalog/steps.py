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
from validation.catalog.fixtures import SPECS
from validation.document import read_folder
from validation.report import Note, Report
from validation.spec import SpecError

CHECK, CASES, TESTS = STEPS = ("check", "cases", "tests")


@contextmanager
def specs_with(text: str, file: str = "") -> Iterator[Path]:
    """The folder of the example with this document in it. The name of the file is the title of the document."""
    title = re.match(r"# (.+)", text)
    file = file or f"{title.group(1) if title else 'Документ'}.md"
    with tempfile.TemporaryDirectory() as folder:
        shutil.copytree(SPECS, folder, dirs_exist_ok=True)
        Path(folder, file).write_text(text, encoding="utf-8")
        yield Path(folder)


@cache
def reached(text: str) -> list[str]:
    """Steps after the check that the document passes: its cases are picked, its tests are written and compile."""
    passed: list[str] = []
    with specs_with(text) as folder:
        try:
            cases = build(read_folder(folder))
        except SpecError:
            return passed
    passed.append(CASES)
    compile(write(cases), "tests", "exec")
    return [*passed, TESTS]


def picking(text: str) -> Report:
    """What the second step says about the document."""
    with specs_with(text) as folder:
        try:
            build(read_folder(folder))
        except SpecError as error:
            return Report(errors=[Note("", str(error))])
    return Report()
