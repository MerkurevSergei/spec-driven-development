"""«этот случай», «остальные слова»: which one?"""

from __future__ import annotations

from collections.abc import Iterable
from itertools import dropwhile

from validation.page import Answer, Others, Page, Sentence
from validation.wording.text_no_pronouns import stands_alone
from validation.words import is_lemma, some

POINTING = frozenset({"этот", "такой", "данный", "указанный", "соответствующий", "остальной", "прочий"})


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for clause in sentence.clauses:
        for i, word in enumerate(clause.said):
            if _is_vague(word, clause.said[i + 1 :]):
                yield f"«{word}» — какой именно?"


def _is_vague(word: str, rest: list[str]) -> bool:
    if rest[:1] == ["же"] or stands_alone(word, rest):
        return False
    return is_lemma(word, {"остальной"}) or (is_lemma(word, POINTING) and _starts_with_noun(rest))


def _starts_with_noun(tokens: list[str]) -> bool:
    """«товаров», «хрупких товаров»."""
    rest = dropwhile(lambda w: not some(w, "NOUN") and some(w, "ADJF"), tokens)
    return some(next(rest, ""), "NOUN")
