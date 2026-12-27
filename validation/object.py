"""Script "Object": is the document of an object written by the rules.

It reads the folder and runs nothing. The reading stops at the first broken rule, so there is at most one error.
"""

from __future__ import annotations

from pathlib import Path

from validation.document import read_folder
from validation.report import Note, Report
from validation.spec import SpecError


def check(folder: Path) -> Report:
    try:
        read_folder(folder)
    except SpecError as error:
        return Report(errors=[Note("", str(error))])  # these errors have no names yet
    return Report()
