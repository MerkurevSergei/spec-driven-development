"""«при необходимости»: nobody knows when."""

from __future__ import annotations

from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.phrases import LOOPHOLES


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(LOOPHOLES.findall(sentence.prose)):
        yield f"оговорка «{word}»: назвать точное условие"
