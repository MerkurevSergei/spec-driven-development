"""«от 1 до 5»: are 1 and 5 inside?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import is_lemma, some, words

NUMBER = r"\d[\d\s]*(?:[.,:]\d+)?\s*(?:[а-я%₽$€]+\s+){0,2}"  # with a unit: «1000 рублей», «9:00»
MONTHS = "января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря"
RANGE = re.compile(
    rf"\b(?:от|с)\s+{NUMBER}до\s+\d[\d\s:]*|\bмежду\s+{NUMBER}и\s+\d[\d\s:]*"
    rf"|(?<![\d.–])\d+\s*–\s*\d+(?=\s+(?!(?:{MONTHS})\b)[а-я]|\s*[%₽$€])"
)
# In a condition a single end is a limit too: «если сумма до 5000», «если вес 5–10 кг»
LIMIT_IN_CONDITION = re.compile(rf"\bдо\s+{NUMBER}|(?<![\d.])\d+\s*–\s*\d+(?![\d.])")
# «пункты 1–4» are numbers of things, both ends are among them
NUMBERED = frozenset(
    {"вопрос", "глава", "номер", "правило", "пункт", "раздел", "рисунок"}
    | {"статья", "страница", "строка", "таблица", "шаг"}
)
ENDS_ARE_NAMED = re.compile(r"\b(?:включительно|включая|исключая)\b")


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    ranges, condition = [*RANGE.finditer(sentence.prose)], sentence.prose
    if not ranges:
        _, _, condition = sentence.prose.partition("если ")
        ranges = [*LIMIT_IN_CONDITION.finditer(condition)]
    for limit, after in zip(ranges, [*ranges[1:], None]):  # «от 1 до 2 включительно, от 3 до 4»
        named = re.search(r"([а-я]+)\s+$", condition[: limit.start()])
        if named and limit[0][0].isdigit() and is_lemma(named[1], NUMBERED):
            of_what = words(condition[: named.start()])[-1:]  # «длина строки 10–20 символов» is an amount
            if not (of_what and some(of_what[0], "NOUN") and some(named[1], "gent", "sing")):
                continue
        last_digit = limit.start() + max(i for i, sign in enumerate(limit[0]) if sign.isdigit())
        if not ENDS_ARE_NAMED.search(condition[last_digit : after.start() if after else None]):
            yield f"«{limit[0].strip()}»: входит ли сама граница?"
