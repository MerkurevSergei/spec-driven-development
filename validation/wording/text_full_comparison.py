"""«дешевле»: than what?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import parses, some, words


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for clause in sentence.clauses:
        for word in _compared(clause.words, clause.text, sentence.prose):
            yield f"«{word}» — чем что?"


def _compared(tokens: list[str], clause: str, prose: str) -> list[str]:
    """«не больше 100» names a number, «больше не используется» compares nothing."""
    if "чем" in words(prose):
        return []
    return [
        w
        for i, w in enumerate(tokens)
        if "COMP" in parses(w)[0].tags
        and tokens[i + 1 : i + 2] != ["не"]
        and not re.search(rf"\b{w}\s+\d", clause)
        and (  # «дешевле почты», but «дешевле на 100 рублей»
            tokens[i + 1 : i + 2] == ["на"] or not any(some(n, "NOUN", "gent") for n in tokens[i + 1 : i + 3])
        )
    ]
