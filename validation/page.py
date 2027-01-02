"""What a rule gets and what it answers.

Every rule has the same input, a page and the other pages of the folder, and the same output: how many places it has
read and the remarks. Zero places — the page has nothing for the rule.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field
from functools import cached_property, lru_cache

from validation.markdown import table_of, tidy, without_blocks_of_code, without_title
from validation.words import QUOTED, every, some, words

MONTHS = "января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря"
MARK = re.compile(
    r"^[ \t]*<!-- проверено ИИ: [0-9a-f]{12} -->[ \t]*\r?\n?", re.MULTILINE
)  # of ai.py: not a text
DEFINITION = re.compile(r"^ *(?:[-*+] |\d+\. )?\*\*([^*]+)\*\*(?: \([^)]+\))? — ", re.MULTILINE)
EMPHASIS = re.compile(r"\*+|(?<!\w)_+(?=\w)|(?<=\w)_+(?!\w)")  # «**каждого** товара», «__каждого__ товара»
INNER_QUOTE = re.compile(r"«[^«»]*»")
LINK_ADDRESS = re.compile(r"\]\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|https?://[^\s<>«»|]*[^\s<>«»|.,;:!?)]")
LINK = re.compile(rf"\[([^\]]+){LINK_ADDRESS.pattern}")


@dataclass(frozen=True)
class Answer:
    places: int  # how many sentences, lines, terms the rule has read
    remarks: list[str]


@dataclass(frozen=True)
class Others:
    """The other documents: names and repeats are compared with them."""

    texts: Mapping[str, str] = field(default_factory=dict)  # name of another document → its text
    names: Collection[str] = ()  # names defined outside the documents

    def clean(self) -> Others:
        return Others({name: clean(text) for name, text in self.texts.items()}, self.names)


@dataclass(frozen=True)
class Clause:
    text: str
    words: list[str]
    said: list[str]  # without «это» after a dash: «Неделя — это семь дней»


@dataclass(frozen=True)
class Sentence:
    source: str

    @cached_property
    def text(self) -> str:
        """Without bold and italics."""
        return EMPHASIS.sub("", self.source)

    @cached_property
    def prose(self) -> str:
        """The author's own words: no `code`, no «quoted names», «ё» is «е»."""
        return QUOTED.sub(" ", self.text.lower()).replace("ё", "е")

    @cached_property
    def clauses(self) -> list[Clause]:
        found = []
        for dash, clause in re.findall(r"(—?)([^.,;:—()]*)", self.prose):
            its = words(clause)
            is_definition = dash and its[:1] == ["это"] and _is_thing(its[1:])
            found.append(Clause(clause, its, its[1:] if is_definition else its))
        return found


@dataclass(frozen=True)
class Page:
    name: str
    text: str  # the whole document
    prose: str  # what people write there as a text: in an object these are only the descriptions
    notes: tuple[str, ...] | None = None  # the descriptions, when the document is about an object

    @property
    def is_object(self) -> bool:
        return self.notes is not None

    @cached_property
    def sentences(self) -> list[Sentence]:
        """Outside tables and in every cell. A description is a text by itself, whatever sign it starts with."""
        if self.notes is not None:
            return [Sentence(part) for note in self.notes for part in split(note.strip().removeprefix("- "))]
        cells = [
            part for rows in tables_of(self.prose) for row in rows for cell in row for part in split(cell)
        ]
        return [Sentence(visible(part)) for part in (*sentences_of(self.prose), *cells)]

    @cached_property
    def terms(self) -> list[str]:
        """«**Крупный заказ** — от 10 000 рублей». In an object a limit stands in its tables, not in a description."""
        return [] if self.is_object else bold_names(self.prose)

    @cached_property
    def defined(self) -> list[str]:
        """Terms of the whole document except its own name."""
        return [*dict.fromkeys(term for term in bold_names(self.text) if term.lower() != self.name.lower())]

    def each(self, found: Callable[[Sentence], Iterable[str]]) -> Answer:
        """Read sentence by sentence. A remark ends with the sentence it is about."""
        remarks = [f"{said}: {one.source[:60]}" for one in self.sentences for said in found(one)]
        return Answer(len(self.sentences), remarks)

    def each_line(self, found: Callable[[str], Iterable[str]]) -> Answer:
        """Read line by line, a row of a table is a line."""
        lines = [line for line in self.prose.split("\n") if line.strip()]
        remarks = [f"{said}: {line.strip()[:60]}" for line in lines for said in found(_no_address(line))]
        return Answer(len(lines), remarks)


def page_of(name: str, text: str, notes: Collection[str] | None = None) -> Page:
    """notes: the descriptions of an object, when the document is about it."""
    text = clean(text)
    prose = text if notes is None else "\n\n".join(notes)
    return Page(unicodedata.normalize("NFC", name), text, prose, None if notes is None else tuple(notes))


@lru_cache(maxsize=2_000)
def clean(text: str) -> str:
    """Every rule about words reads this text: paragraphs in one line, no blocks of code, no marks of agents."""
    return without_blocks_of_code(tidy(MARK.sub("", text)))


def without_code(line: str, sign: str = " ") -> str:
    return re.sub(r"`[^`]*`", sign, line)


def _no_address(line: str) -> str:
    return LINK_ADDRESS.sub(lambda link: "]" if link[0][0] == "]" else "`", line)


def visible(text: str) -> str:
    """The text of a link without its address."""
    return LINK.sub(lambda link: link[1] or link[0], text)


def _is_thing(tokens: list[str]) -> bool:
    """«семь дней», but not «повышает цену заказа»."""
    return any(some(w, "NOUN") for w in tokens) and not any(
        every(w, lambda p: "VERB" in p.tags) for w in tokens
    )


def tables_of(text: str) -> list[list[list[str]]]:
    """A table can stand right under a heading, without an empty line."""
    return [
        rows
        for lines in re.findall(r"(?:^\|.*\n?)+", text, re.MULTILINE)
        if (rows := table_of(lines.strip()))
    ]


def sentences_of(text: str) -> list[str]:
    """Sentences outside tables: a full stop, a space, then a capital letter, a quote or bold."""
    lines = [
        line.strip().removeprefix("- ")
        for line in without_title(text).split("\n")
        if line and not line.startswith("|")
    ]
    return [part for line in lines for part in split(line)]


def split(line: str) -> list[str]:
    return [part for part in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ«*])|(?<=[а-яё]{5}\.)\s+(?=\d)", line) if part]


def bold_names(text: str) -> list[str]:
    """Terms that a document defines: «**Имя** — …» at the start of a paragraph or a list item. A subheading
    «**Название.**» is not a term."""
    return DEFINITION.findall(text)
