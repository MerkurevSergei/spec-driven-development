"""What a script says about a document."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Note:
    """id: the name of the check in the catalog. Search for it to find the rule, its example and its page."""

    id: str
    text: str

    def __str__(self) -> str:
        return f"{self.text} [{self.id}]" if self.id else self.text


@dataclass
class Report:
    errors: list[Note] = field(default_factory=list)
    questions: list[Note] = field(default_factory=list)

    def error(self, id: str, text: str) -> None:
        self.errors.append(Note(id, text))

    def question(self, id: str, text: str) -> None:
        self.questions.append(Note(id, text))

    def add(self, other: Report, before: str = "", after: str = "") -> None:
        """Take the notes of another report and say what they are about."""
        self.errors += _around(other.errors, before, after)
        self.questions += _around(other.questions, before, after)

    def as_questions(self) -> Report:
        return Report(questions=self.errors + self.questions)


def _around(notes: Iterable[Note], before: str, after: str) -> list[Note]:
    return [Note(note.id, f"{before}{note.text}{after}") for note in notes]
