"""`rules.ini` in the folder of the specification: how far every rule goes, for all the documents and for some.

    [rules]
    all = check

    [Задача.md]
    all = tests
    text_no-pronouns = off

The word names the last step where the rule stops the work. `[rules]` is about every document, the section of a
document makes it more exact, `*` is any text in a path. `all` is every rule: it cancels what the sections before
it say. A step works with a document when some rule reaches it. Without the file every rule goes to the end.
The names stand in `known_rules.ini`, `python -m validation.catalog` writes it.
A rule of `BY_AI` needs its own line with its name: see validation/ai.py.
"""

from __future__ import annotations

import configparser
import difflib
import re
import unicodedata
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path

FILE = "rules.ini"
KNOWN = Path(__file__).with_name("known_rules.ini")
SECTION = "rules"
ALL = "all"
OFF, CHECK, CASES, TESTS = WORDS = ("off", "check", "cases", "tests")
ON, UNSET = "on", "unset"
# Only a reader who understands the text can check these. `all` does not turn them on: a project decides to call an agent.
BY_AI: Mapping[str, Collection[str]] = {  # rule → kinds of headings from js/description.mjs
    "fmt_document-description-states-purpose": ("document",),
    "fmt_description-fits-heading": ("type", "method", "part"),
}
TITLES = {CHECK: "Проверка", CASES: "Случаи", TESTS: "Тесты"}


class SettingsError(Exception):
    """The file or the command is written wrong. The text says where."""


@dataclass(frozen=True)
class Rules:
    """The words for one document."""

    known: Mapping[str, str]  # rule → the last step where any script knows it; off: no script checks it yet
    all: str = TESTS
    named: Mapping[str, str] = field(default_factory=dict)

    def last_step(self, rule: str) -> str:
        return self.named.get(rule, OFF if rule in BY_AI else self.all)

    def choice(self, rule: str, step: str = CHECK) -> str:
        """What the file says about this very rule: `on` at the step, `off`, or `unset`: the word of `all` works.
        A rule of `BY_AI` is off when it is `unset`."""
        if rule not in self.named:
            return UNSET
        return ON if WORDS.index(self.named[rule]) >= WORDS.index(step) else OFF

    def silent(self, step: str) -> frozenset[str]:
        """Rules that say nothing at this step."""
        return frozenset(r for r in self.known if WORDS.index(self.last_step(r)) < WORDS.index(step))

    def runs(self, step: str) -> bool:
        """The step works with the document when at least one rule can say something there."""
        number = WORDS.index(step)
        return any(
            min(WORDS.index(self.last_step(rule)), WORDS.index(can)) >= number
            for rule, can in self.known.items()
        )


@dataclass(frozen=True)
class Settings:
    known: Mapping[str, str]
    common: Mapping[str, str] = field(default_factory=dict)
    documents: Mapping[str, Mapping[str, str]] = field(default_factory=dict)  # path or pattern → its words

    def of(self, document: str) -> Rules:
        """Patterns go in the order of the file, the section with the name of the document goes last."""
        everything = TESTS
        named: dict[str, str] = {}
        for words in (self.common, *(self.documents[name] for name in self.sections_of(document))):
            if ALL in words:
                everything, named = words[ALL], {}
            named.update({rule: word for rule, word in words.items() if rule != ALL})
        return Rules(self.known, everything, named)

    def sections_of(self, document: str) -> list[str]:
        """The last one is the strongest."""
        fits = [name for name in self.documents if _fits(document, name)]
        return sorted(fits, key=lambda name: "*" not in name)


def read_settings(folder: Path, documents: Collection[str]) -> Settings:
    """documents: paths of all the documents in the folder. A section that fits none of them is a mistake."""
    known = dict(_read(KNOWN)[SECTION])
    path = folder / FILE
    if not path.is_file():
        return Settings(known)
    parsed = _read(path)
    sections = {name: dict(parsed[name]) for name in parsed.sections()}
    for section, words in sections.items():
        if section != SECTION and not any(_fits(document, section) for document in documents):
            near = difflib.get_close_matches(section, [SECTION, *documents], 1)
            raise SettingsError(f"{FILE}: раздел [{section}]: такого документа нет{_maybe(near)}")
        for name, word in words.items():
            if name != ALL and name not in known:
                near = difflib.get_close_matches(name, known, 1)
                raise SettingsError(f"{FILE}: [{section}]: правила «{name}» нет{_maybe(near)}")
            if word not in WORDS:
                text = f"слово «{word}» неизвестно: бывают {', '.join(WORDS)}"
                raise SettingsError(f"{FILE}: [{section}]: {name}: {text}")
    return Settings(known, sections.pop(SECTION, {}), sections)


def _maybe(near: list[str]) -> str:
    return f"; может быть, «{near[0]}»?" if near else ""


def _fits(document: str, section: str) -> bool:
    """macOS writes «й» in names of files as two signs, Windows writes a path with «\\»."""
    document, section = (
        unicodedata.normalize("NFC", text) for text in (document, section.replace("\\", "/"))
    )
    pattern = section.replace("[", "[[]").replace("?", "[?]")  # only «*» is special
    return fnmatchcase(document, pattern) if "*" in section else document == section


def _read(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(
        delimiters=("=",),
        inline_comment_prefixes=("#",),
        interpolation=None,
        default_section="",
    )
    try:
        text = path.read_text(encoding="utf-8-sig")
        extra = re.search(r"^\[.*\][ \t]*[^#\s\]][^\]\n]*$", text, re.MULTILINE)
        if extra:  # configparser drops the rest of the line
            raise SettingsError(
                f"{path.name}: «{extra[0].strip()}»: после названия раздела нужна новая строка"
            )
        parser.read_string(text)
    except configparser.DuplicateOptionError as error:
        raise SettingsError(f"{path.name}: [{error.section}]: «{error.option}» записано дважды") from None
    except configparser.DuplicateSectionError as error:
        raise SettingsError(f"{path.name}: раздел [{error.section}] записан дважды") from None
    except configparser.MissingSectionHeaderError:
        raise SettingsError(f"{path.name}: первая строка — [{SECTION}] или документ в скобках") from None
    except configparser.ParsingError as error:
        lines = ", ".join(str(number) for number, _ in error.errors)
        raise SettingsError(f"{path.name}: строка {lines}: нужно «правило = слово»") from None
    except UnicodeDecodeError:
        raise SettingsError(f"{path.name}: файл не в кодировке UTF-8") from None
    return parser
