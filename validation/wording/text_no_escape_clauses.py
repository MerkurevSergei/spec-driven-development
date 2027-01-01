"""«при необходимости»: nobody knows when."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

LOOPHOLES = re.compile(
    r"\b(?:при необходимости|в случае необходимости|по мере (?:необходимости|возможности)|по возможности"
    r"|если (?:возможно|нужно|необходимо|потребуется|понадобится)|как правило|желательно|по усмотрению"
    r"|на выбор|по желанию)\b"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(LOOPHOLES.findall(sentence.prose)):
        yield f"оговорка «{word}»: назвать точное условие"
