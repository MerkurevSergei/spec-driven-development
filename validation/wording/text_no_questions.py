"""A question of the author waits for an answer. A text for the user, code, an address and the type «Дата?» are not questions."""

from __future__ import annotations

import re

from validation.page import INNER_QUOTE, LINK_ADDRESS, Answer, Others, Page

# «| Дата? |», «(Срок: Дата?)»: the type of a value that can be empty
OPTIONAL_TYPE = re.compile(
    r"(?:^|[|\[(.:]) *(?:(?:Строка|Число|Булево|Дата)(?:\([^)]*\))?|Ссылка\.\"[^\"]*\" *)\?(?= *(?:[|\]),=]|$))"
)
ASKED = re.compile(r"(?<!\?)\?+(?![A-Za-z0-9?/=&])")  # not a part of an address
WHAT = "вопрос в тексте, записать ответ утверждением (текст экрана — в «ёлочках»)"


def check(page: Page, others: Others) -> Answer:
    """The whole document is read. «???» in an object is a question too: text_no-stubs reads only its notes."""
    lines, remarks = [line for line in page.text.split("\n") if line], []
    for line in lines:
        bare = re.sub(r"`[^`]*`", _blank, line)
        for allowed in (
            INNER_QUOTE,
            INNER_QUOTE,
            LINK_ADDRESS,
            OPTIONAL_TYPE,
        ):  # twice: «Удалить «Лампу»?»
            bare = allowed.sub(_blank, bare)
        for mark in ASKED.finditer(bare):
            if len(mark[0]) > 2 and not page.is_object:
                continue
            starts = [end.start() + 1 for end in re.finditer(r"[.!?|]\s", bare[: mark.start()])]
            asked = line[starts[-1] if starts else 0 : mark.start()].strip(" #|>*_\\-")
            shown = f"{asked}?" if len(asked) <= 60 else f"{asked[:60]}…"
            if not re.search(r"\w", asked):  # a cell «?»: only the line up to the mark says where it is
                before = line[: mark.end()].strip()
                shown = before if len(before) <= 60 else f"{before[:30]}…{before[-29:]}"
            remarks.append(f"{WHAT}: {shown}")
    return Answer(len(lines), remarks)


def _blank(match: re.Match[str]) -> str:
    """Spaces of the same length: places in the line stay the same."""
    return " " * len(match[0])
