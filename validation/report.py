"""What a script says about a document."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import NoReturn


@dataclass(frozen=True)
class Note:
    """id: the name of the check in the catalog. Search for it to find the rule, its example and its page."""

    id: str
    text: str
    lost: bool = False  # a part of the document is not read: the next steps can not go on without it

    def __str__(self) -> str:
        return f"{self.text} [{self.id}]" if self.id else self.text


@dataclass
class Report:
    errors: list[Note] = field(default_factory=list)
    questions: list[Note] = field(default_factory=list)
    looked: dict[str, int] = field(
        default_factory=dict
    )  # rule → how many places it has read; no rule — it has not run

    def looks(self, places: int, *rules: str) -> None:
        """A rule says that it has run, even when it has nothing to read or to say."""
        for rule in rules:
            self.looked[rule] = self.looked.get(rule, 0) + places

    def error(self, id: str, text: str) -> None:
        self.errors.append(Note(id, text))

    def question(self, id: str, text: str) -> None:
        self.questions.append(Note(id, text))

    def add(self, other: Report, before: str = "", after: str = "") -> None:
        """Take the notes of another report and say what they are about."""
        self.errors += _around(other.errors, before, after)
        self.questions += _around(other.questions, before, after)
        for rule, places in other.looked.items():
            self.looks(places, rule)

    def without(self, silent: frozenset[str]) -> Report:
        """The report when these rules are off."""
        errors, questions = (
            [n for n in notes if n.id not in silent] for notes in (self.errors, self.questions)
        )
        return Report(errors, questions, {rule: n for rule, n in self.looked.items() if rule not in silent})

    def as_questions(self) -> Report:
        return Report(questions=self.errors + self.questions, looked=self.looked)


def _around(notes: Iterable[Note], before: str, after: str) -> list[Note]:
    return [Note(note.id, f"{before}{note.text}{after}", note.lost) for note in notes]


class Unread(Exception):
    """A part of a document can not be read. The report has the remark already, the reading goes on after the part."""


@dataclass(frozen=True)
class Place:
    """Where in a document: every message starts with it."""

    report: Report
    text: str = ""

    def at(self, inside: str) -> Place:
        return Place(self.report, f"{self.text}: {inside}" if self.text else inside)

    def error(self, id: str, text: str) -> None:
        """A rule is broken, but the document is read in full. When the rule is off, the tests can be written."""
        self._add(Note(id, self.at(text).text))

    def lost(self, id: str, text: str) -> None:
        """A rule is broken and something is not read: the tests can not be written even when the rule is off."""
        self._add(Note(id, self.at(text).text, lost=True))

    def stop(self, id: str, text: str) -> NoReturn:
        self.lost(id, text)
        raise Unread

    def question(self, id: str, text: str) -> None:
        """A sign of trouble: a person decides, the tests are written."""
        note = Note(id, self.at(text).text)
        if note not in self.report.questions:
            self.report.questions.append(note)

    def _add(self, note: Note) -> None:
        if note not in self.report.errors:  # one wrong name can stand in a row twice
            self.report.errors.append(note)
