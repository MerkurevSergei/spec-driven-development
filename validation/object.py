"""Script "Object": is the document of an object written by the rules. It reads documents and runs nothing."""

from __future__ import annotations

from validation.document import read
from validation.report import Report


def check(texts: dict[str, str]) -> dict[str, Report]:
    """Path of a document → what is wrong in it. texts: path → text."""
    return read(texts).reports
