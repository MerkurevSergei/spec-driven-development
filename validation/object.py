"""Script "Object": is the document of an object written by the rules. It reads the folder and runs nothing."""

from __future__ import annotations

from pathlib import Path

from validation.document import read_folder
from validation.report import Report


def check(folder: Path) -> dict[str, Report]:
    """Path of a document → what is wrong in it."""
    return read_folder(folder)[1]
