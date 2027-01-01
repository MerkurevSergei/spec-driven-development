"""«5 %»: of what?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import some, words

PERCENT = re.compile(r"(?:(\S+)\s+|^\s*)(\d+(?:[.,]\d+)?\s*(?:%|процент[а-я]*))(?=\s*([^.,;:()\d]*))")
COMPARED = frozenset(
    {
        "больше",
        "меньше",
        "более",
        "менее",
        "выше",
        "ниже",
        "превышает",
        "до",
        "от",
        "равен",
        "равна",
        "равно",
    }
    | {"равны", "≥", "≤", ">", "<", "="}
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for share in PERCENT.finditer(sentence.prose):
        before, number, whose = share[1] or "", share[2], share[3]
        compared = before in COMPARED and not ("если" not in sentence.prose and before.startswith("рав"))
        base = re.search(
            r"\bот\s+([а-я]+)(?:(?! и )[^.,;:()])*$", sentence.prose[: share.start(2)]
        )  # «от суммы удерживают 5 %»
        if not (compared or _is_base(whose) or (base and some(base[1], "NOUN", "gent"))):
            yield f"«{number}» — от чего?"


def _is_base(after: str) -> bool:
    """«от суммы», «суммы заказа», «общей суммы»."""
    for word in words(after):
        if some(word, "PREP") and word != "от":  # «при» is a form of «пря» too
            return False
        if word == "от" or (len(word) > 1 and some(word, "NOUN", "gent")):
            return True
        if not some(word, "ADJF", "gent"):
            return False
    return False
