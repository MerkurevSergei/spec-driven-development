"""«вовремя», «скоро»: in what time?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

SOON = re.compile(
    r"\b(?:своевременн[а-я]+|вовремя|вскоре|скоро|срочно|оперативно|немедленно|незамедлительно|в ближайшее время"
    r"|в кратчайш(?:ие сроки|ий срок)|как можно скорее)\b"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(SOON.findall(sentence.prose)):
        yield f"«{word}» — через какое время?"
