"""«и т. д.»: a reader has to guess the rest of the list."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence

OPEN_LIST = re.compile(
    r"\bи т\. ?[пд]\.|\bи (?:др|пр)\.|\bи други[ехм]\w*|\bи подобн\w+|\bи прочее\b|\bи так далее\b|\bи тому подобн\w+"
)


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(OPEN_LIST.findall(sentence.prose)):
        yield f"открытый список «{word}»: назвать каждый случай"
