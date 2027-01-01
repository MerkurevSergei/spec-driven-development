"""«всегда», «весь склад»: what exactly?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

TOTAL_ONE = re.compile(r"(?<!скорее )\b(?:весь|вся|всю|всей|всего|всему|всегда|никогда)\b")
IN_TOTAL = re.compile(r"\bвсего(?=\s+(?:\d|[а-я]+(?:ов|ев|ей|ий)\b))")  # «всего 5», «всего товаров»


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(TOTAL_ONE.findall(IN_TOTAL.sub(" ", sentence.prose))):
        yield f"«{word}» — что именно?"
