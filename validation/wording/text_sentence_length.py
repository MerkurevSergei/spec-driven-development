"""A sentence is short enough to read at once."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

MAX_SENTENCE = 200


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    length = len(re.sub(r"`[^`]*`", "", sentence.source))
    if length > MAX_SENTENCE:
        yield f"{length} знаков при пределе {MAX_SENTENCE}"
