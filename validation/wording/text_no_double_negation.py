"""«не может не»: say it without «не»."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

DOUBLE_NOT = re.compile(r"\bне (?:мо[гж][а-я]*|мочь|вправе|име[а-я]+ права) не\b|\bнельзя не\b")


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    if DOUBLE_NOT.search(sentence.prose):
        yield "двойное отрицание"
