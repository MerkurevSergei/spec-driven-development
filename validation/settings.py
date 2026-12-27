"""`rules.ini` in the folder of the specification: how far every rule goes in this project.

    [rules]
    all = check                # the last step for the rules that are not named here
    no-pronouns = off

The word names the last step where the rule stops the work. A step runs when some rule reaches it. Without the
file every rule goes to the end. The names stand in `known_rules.ini`, `python -m validation.catalog` writes it.
"""

from __future__ import annotations

import configparser
import difflib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

FILE = "rules.ini"
KNOWN = Path(__file__).with_name("known_rules.ini")
SECTION = "rules"
ALL = "all"
OFF, CHECK, CASES, TESTS = WORDS = ("off", "check", "cases", "tests")
TITLES = {CHECK: "Проверка", CASES: "Случаи", TESTS: "Тесты"}


class SettingsError(Exception):
    """The file is written wrong. The text says where."""


@dataclass(frozen=True)
class Settings:
    known: Mapping[str, str]  # rule → the last step where any script knows it; off: no script checks it yet
    all: str = TESTS
    rules: Mapping[str, str] = field(default_factory=dict)

    def last_step(self, rule: str) -> str:
        return self.rules.get(rule, self.all)

    def silent(self, step: str) -> frozenset[str]:
        """Rules that say nothing at this step."""
        return frozenset(r for r in self.known if WORDS.index(self.last_step(r)) < WORDS.index(step))

    def runs(self, step: str) -> bool:
        """A step runs when it is reached by at least one rule that can say something there."""
        number = WORDS.index(step)
        return any(
            min(WORDS.index(self.last_step(rule)), WORDS.index(can)) >= number
            for rule, can in self.known.items()
        )


def read_settings(folder: Path) -> Settings:
    known = dict(_read(KNOWN)[SECTION])
    path = folder / FILE
    if not path.is_file():
        return Settings(known)
    parsed = _read(path)
    for section in parsed.sections():
        if section != SECTION:
            raise SettingsError(f"{FILE}: раздела [{section}] не бывает, есть только [{SECTION}]")
    if not parsed.has_section(SECTION):
        raise SettingsError(f"{FILE}: нет раздела [{SECTION}]")
    rules = dict(parsed[SECTION])
    for name, word in rules.items():
        if name != ALL and name not in known:
            near = difflib.get_close_matches(name, known, 1)
            hint = f"; может быть, «{near[0]}»?" if near else ""
            raise SettingsError(f"{FILE}: правила «{name}» нет{hint}")
        if word not in WORDS:
            raise SettingsError(f"{FILE}: {name}: слово «{word}» неизвестно: бывают {', '.join(WORDS)}")
    return Settings(known, rules.pop(ALL, TESTS), rules)


def _read(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(
        delimiters=("=",), inline_comment_prefixes=("#",), interpolation=None, default_section=""
    )
    try:
        parser.read_string(path.read_text(encoding="utf-8-sig"))
    except configparser.DuplicateOptionError as error:
        raise SettingsError(f"{path.name}: «{error.option}» записано дважды") from None
    except configparser.DuplicateSectionError as error:
        raise SettingsError(f"{path.name}: раздел [{error.section}] записан дважды") from None
    except configparser.MissingSectionHeaderError:
        raise SettingsError(f"{path.name}: первая строка — [{SECTION}]") from None
    except configparser.ParsingError as error:
        lines = ", ".join(str(number) for number, _ in error.errors)
        raise SettingsError(f"{path.name}: строка {lines}: нужно «правило = слово»") from None
    except UnicodeDecodeError:
        raise SettingsError(f"{path.name}: файл не в кодировке UTF-8") from None
    return parser
