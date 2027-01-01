"""«мы», «принимаем»: a specification has no author in the text."""

from __future__ import annotations

from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import every, words

PERSONAL, OURS = frozenset({"1per", "2per"}), frozenset({"наш", "ваш"})


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    if any(_is_personal(word) for word in words(sentence.prose)):
        yield "форма безличная"


def _is_personal(word: str) -> bool:
    """«мы», «наш», «принимаем»: the last one is a rare participle too."""
    return every(word, lambda p: bool(p.tags & (PERSONAL | {"PRTS"})) or p.lemma in OURS) and not every(
        word, lambda p: "PRTS" in p.tags
    )
