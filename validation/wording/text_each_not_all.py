"""«все заказы», «любой заказ»: each of them or all together?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

# Words in the form they are searched in: «ё» is replaced with «е», so «всё» is «все»
TOTAL = re.compile(
    r"\b(?:все(?!\s+(?:еще|равно|же)\b|-таки)|всех|всем|всеми|люб(?:ой|ая|ое|ые|ого|ую|ых|ому|ым|ыми|ом|ою)|оба|обе|обоих|обеих|обоим|обеим|обоими|обеими)\b"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(TOTAL.findall(sentence.prose)):
        yield f"вместо «{word}» — «каждый» и что именно"
