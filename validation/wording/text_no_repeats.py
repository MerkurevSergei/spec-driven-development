"""A sentence stands in one place: a change of one copy forgets the other."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable

from validation.page import Answer, Others, Page, sentences_of


def check(page: Page, others: Others) -> Answer:
    mine = Counter(_bare(s) for s in _long(page.prose))
    remarks = []
    for sentence, count in mine.items():
        if count > 1:
            remarks.append(f"повтор: {sentence[:60]}")
    for other, other_text in others.texts.items():
        for bare, sentence in {_bare(s): s for s in _long(other_text)}.items():
            if bare in mine:
                remarks.append(f"та же фраза в документе «{other}»: {sentence[:60]}")
    return Answer(len(mine), remarks)


def _long(text: str) -> Iterable[str]:
    return (s for s in sentences_of(text) if len(s.split()) > 7)


def _bare(text: str) -> str:
    return re.sub(r"[^а-яёa-z0-9`<>≤≥=≠_ ]", "", re.sub(r"(?<=\d),(?=\d)", "_", text.lower()))
