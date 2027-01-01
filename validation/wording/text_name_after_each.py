"""After «каждый» stands the name of a thing."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import WORD, parses, some

# «каждый» alone in quotes is the name of the word
EACH = re.compile(r"(?<!«)\bкажд[а-я]+|\bкажд[а-я]+\b(?!»)", re.IGNORECASE)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    if any(not _names_thing(sentence.text[each.end() :]) for each in EACH.finditer(sentence.text)):
        yield "после «каждый» назвать предмет"


def _names_thing(rest: str) -> bool:
    """After «каждый» comes a noun or a name, with only adjectives before it."""
    tokens = re.findall(r"`[^`]*`|«[^»]*»|[а-яё]+(?:-[а-яё]+)*|[a-z]+|\S", rest.lower())
    for i, token in enumerate(tokens):
        if token.isdigit():  # «каждые 5 минут»
            continue
        if token[0] in "`«" or re.fullmatch(r"[a-z]+", token):
            return True
        if i == 0 and tokens[0] == "из":
            continue
        if not WORD.fullmatch(token):
            return False
        if some(token, "NOUN") and not some(token, "Anum"):  # «каждый второй»
            return True
        if not any(p.tags & {"ADJF", "PRTF", "NUMR", "ADVB"} for p in parses(token)):
            return False
    return False
