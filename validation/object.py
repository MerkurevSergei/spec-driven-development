"""Script "Object": is the document of an object ready for the test generator.

The rules live in the generator, so there is one source: this script runs it and does not write the tests.
The generator stops at the first broken rule, so there is at most one error at a time.
"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Mapping
from pathlib import Path

from validation.report import Note, Report
from генератор.генерация import Генератор
from генератор.парсер import ОшибкаСпецификации, прочитать_спецификации


def check(folder: Path, changed: Mapping[str, str] | None = None) -> Report:
    """Check a folder of specifications. changed: texts that replace files of the folder, path → text."""
    if changed:
        with tempfile.TemporaryDirectory() as copy:
            shutil.copytree(folder, copy, dirs_exist_ok=True)
            for path, text in changed.items():
                Path(copy, path).write_text(text, encoding="utf-8")
            return check(Path(copy))
    try:
        Генератор(прочитать_спецификации(folder)).все()
    except ОшибкаСпецификации as error:
        return Report(errors=[Note("", str(error))])  # the generator does not name its checks yet
    return Report()
