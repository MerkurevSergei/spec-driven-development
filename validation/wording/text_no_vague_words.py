"""«быстро», «удобный»: two readers see two different things."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.wording.text_no_escape_clauses import LOOPHOLES

SOFT = re.compile(r"\b(?:обычно|самостоятельно)\b")
VAGUE = re.compile(
    r"\b(?!достаточно\s+(?:\d|одн|двух|трех))(?:достаточно|правильно|кратко|быстро|понятно|возможно|скорее всего"
    r"|нужно(?!\s+[а-я]+(?:ть|ти|чь)\b)"  # «нужно сделать» is a duty
    r"|(?:достаточн|правильн|быстр|понятн|типичн|недостающ|похож|важн|удобн|подходящ)[а-я]{1,3}|нужн(?!о\b)[а-я]{1,3})\b"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(
        VAGUE.findall(LOOPHOLES.sub(" ", sentence.prose))
    ):  # text_no-escape-clauses says it
        yield f"неточное «{word}»: сказать точнее?"
    for word in dict.fromkeys(SOFT.findall(sentence.prose)):
        yield f"«{word}» — уточнить?"
