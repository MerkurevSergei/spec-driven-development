"""«если заказ большой»: from what number on?"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import names_in, parses, same_name, words

MEASURES = frozenset(
    {
        "большой",
        "маленький",
        "крупный",
        "мелкий",
        "дорогой",
        "дешевый",
        "долгий",
        "короткий",
        "высокий",
    }
    | {"низкий"}
)
HAS_NUMBER = re.compile(r"(?:\b(?:от|до|свыше|больше|более|меньше|менее)|[<>≤≥–-])\s*\d")


def check(page: Page, others: Others) -> Answer:
    def found(sentence: Sentence) -> Iterable[str]:
        for clause in sentence.clauses:
            for word in _unmeasured(clause.words, clause.text, page.terms):
                yield f"«{word}» — начиная с какого числа?"

    return page.each(found)


def _unmeasured(tokens: list[str], clause: str, terms: Collection[str]) -> list[str]:
    """«если заказ большой»: a measure in a condition without a number. «Самый большой» needs none."""
    if HAS_NUMBER.search(clause) or "чем" in tokens or not {"если", "когда", "для", "при"} & set(tokens):
        return []
    defined = {word for term in names_in(clause, terms) for word in tokens if _in_name(word, term)}
    return [
        word
        for before, word, after in zip(["", *tokens], tokens, [*tokens[1:], ""])
        if any(p.lemma in MEASURES and p.tags & {"ADJF", "ADJS"} for p in parses(word))
        and word not in defined
        and not any(p.lemma == "самый" for p in parses(before))
        and not any(p.lemma == "буква" for p in parses(after))
    ]


def _in_name(word: str, name: str) -> bool:
    return any(same_name(word, part) for part in words(name))
