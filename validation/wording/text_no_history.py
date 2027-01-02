"""«Решено 01.02.2026»: git keeps the history, the document says what is true now."""

from __future__ import annotations

import re

from validation.page import MONTHS, Answer, Others, Page, split

# A date alone can be a rule: «Срок оплаты — 31.12.2026»
DATE = (
    r"\b(?:\d{1,2}\.\d{2}\.\d{4}|[0-3]\d\.(?:0[1-9]|1[0-2])(?!\.\d)|\d{4}-\d{2}-\d{2}|\d{1,2} (?:"
    + MONTHS
    + r") \d{4})\b"
)
DECIDED = (
    r"\b(?:решен|изменен|добавлен|обновлен|утвержден|удален|исправлен|перенесен|согласован|убран)[аоы]?\b"
)
HISTORY = re.compile(rf"{DECIDED}[^|]*{DATE}|{DATE}[^|]*{DECIDED}|владел(?:ец|ьца) решил")


def check(page: Page, others: Others) -> Answer:
    lines = [line for line in page.prose.split("\n") if line.strip()]
    found = [sentence for line in lines for sentence in split(line) if _is_history(sentence)]
    return Answer(len(lines), ["дата или история решения: в документе не нужна"] if found else [])


def _is_history(sentence: str) -> bool:
    """«Если адрес изменён после 01.01.2026» is a condition."""
    prose = sentence.lower().replace("ё", "е")
    found = HISTORY.search(prose)
    return bool(found) and not re.search(r"\b(?:если|когда)\b", prose[: found.start()] if found else "")
