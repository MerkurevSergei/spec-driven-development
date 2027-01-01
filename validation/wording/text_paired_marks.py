"""Every bracket and every quote is closed."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, without_code


def check(page: Page, others: Others) -> Answer:
    return page.each_line(_found)


def _found(line: str) -> Iterable[str]:
    bare = without_code(line)
    if not all(
        _is_paired(one, *pair) for one, pair in ((_no_numbers(bare), "()"), (bare, "«»"), (bare, "[]"))
    ):
        yield "незакрытые скобки или «ёлочки»"


def _no_numbers(text: str) -> str:
    """«а)», «1)» is a number in a list, and the last bracket in «(1, 2 или 3)» is not."""
    while (shorter := re.sub(r"\([^()]*\)", " ", text)) != text:
        text = shorter
    return re.sub(r"(?<!\w)\w\)", "", text)


def _is_paired(text: str, opening: str, closing: str) -> bool:
    depth = 0
    for sign in text:
        depth += (sign == opening) - (sign == closing)
        if depth < 0:
            return False
    return depth == 0
