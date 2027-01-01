"""«несколько», «часто»: how many?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

AMOUNT = re.compile(
    r"\b(?:несколько|нескольким?и?|нескольких|много|мало|некотор[а-я]+|иногда|часто|редко|примерно|регулярно|периодически)\b"
    r"|\bоколо(?=\s+(?:\d|(?:двух|трех|четырех|пяти|шести|семи|восьми|девяти|[а-я]*десяти|[а-я]+дцати|сорока|девяноста|ста|тысячи|полутора|половины|часа|суток|недели|месяца|года)\b))"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(AMOUNT.findall(sentence.prose)):
        yield f"«{word}» — сколько именно?"
