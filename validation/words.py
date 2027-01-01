"""Russian words for the scripts: dictionary forms, parts of speech, names in any grammatical case.

A name cannot be recognised by its first letters: «видно» was read as the column «Вид». So the scripts use the
morphological dictionary pymorphy3; it is loaded on the first check (under a second, about 20 MB).

One word can have several readings («том» is "volume" and also a form of "that"). A violation is reported with
`every`: only when each reading of the word is a violation.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable
from dataclasses import dataclass
from functools import cache, lru_cache
from typing import Any

WORD = re.compile(r"[а-яё]+(?:-[а-яё]+)*|[a-z]+", re.IGNORECASE)
QUOTED = re.compile(r"`[^`]*`|«[^»]*»")
# The condition of the remaining case: its words are not names of columns


@dataclass(frozen=True)
class Parse:
    lemma: str
    tags: frozenset[str]  # part of speech, case, number, person in OpenCorpora terms: NOUN, gent, plur, 1per


@cache
def _dictionary() -> Any:
    import pymorphy3

    return pymorphy3.MorphAnalyzer()


@lru_cache(maxsize=20_000)
def parses(word: str) -> tuple[Parse, ...]:
    """Readings of a word, the likely ones first."""
    found = _dictionary().parse(word.lower())
    return tuple(
        Parse(p.normal_form.replace("ё", "е"), frozenset(re.split(r"[, ]", str(p.tag)))) for p in found
    )


def every(word: str, test: Callable[[Parse], bool]) -> bool:
    return all(test(p) for p in parses(word))


def some(word: str, *tags: str) -> bool:
    """Is there a reading that has all these tags."""
    return any(p.tags >= set(tags) for p in parses(word))


def in_dictionary(word: str) -> bool:
    return bool(_dictionary().word_is_known(word.lower()))


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD.findall(text)]


def plain(text: str) -> str:
    """The author's own words: no «quoted names» and no `code`."""
    return QUOTED.sub(" ", text.lower())


@lru_cache(maxsize=20_000)
def _same_word(a: str, b: str) -> bool:
    if a.replace("ё", "е") == b.replace("ё", "е"):
        return True
    return bool({p.lemma for p in parses(a)} & {p.lemma for p in parses(b)})


def same_name(a: str, b: str) -> bool:
    """The same name in different cases: «тарифам доставки» is «Тарифы доставки»."""
    first, second = words(a), words(b)
    return (
        bool(first)
        and len(first) == len(second)
        and all(_same_word(x, y) for x, y in zip(first, second, strict=True))
    )


def names_in(text: str, names: Iterable[str]) -> list[str]:
    """Names from the list that the text mentions in any case, in order; of nested names the longer one."""
    tokens, found = words(plain(text)), []
    known = sorted(((words(n), n) for n in names), key=lambda pair: -len(pair[0]))
    i = 0
    while i < len(tokens):
        for name_words, name in known:
            part = tokens[i : i + len(name_words)]
            if (
                name_words
                and len(part) == len(name_words)
                and all(_same_word(x, y) for x, y in zip(part, name_words, strict=True))
            ):
                found.append(name)
                i += len(name_words)
                break
        else:
            i += 1
    return found


def mentions(text: str, name: str) -> bool:
    return bool(names_in(text, [name]))


def is_lemma(word: str, lemmas: Collection[str]) -> bool:
    if "данный" in lemmas and re.fullmatch(r"данн(?:ый|ая|ое|ого|ой|ому|ую|ом)", word):
        return True  # a form of «дать» too; «данным» is often «данные»
    return every(word, lambda p: p.lemma in lemmas)
