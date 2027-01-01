"""Spaces, commas and quotes stand as in a book."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, without_code

MIXED = re.compile(r"[а-яё][a-z]|[a-z][а-яё]", re.IGNORECASE)


def check(page: Page, others: Others) -> Answer:
    return page.each_line(_found)


def _found(line: str) -> Iterable[str]:
    bare, solid = without_code(line), without_code(line, "`")  # «`центр` ближе»: the code keeps its place
    if "<br" in bare:
        yield "перенос <br> в тексте"
    if any(re.search(r"\S {2,}\S", cell) for cell in (solid.split("|") if line.startswith("|") else [solid])):
        yield "двойной пробел"
    if re.search(r"[а-яёА-ЯЁ]{2,}\.(?:[а-яёА-ЯЁ]{2,}|[А-ЯЁ])", bare):
        yield "после точки нет пробела"
    if re.search(r"[а-яё0-9»)] +(?:[,;]|[.!?](?=\s|$))", solid, re.IGNORECASE):
        yield "пробел перед знаком"
    if re.search(r"[а-яё»)][,;][а-яё«]", solid, re.IGNORECASE):
        yield "после запятой нет пробела"
    if re.search(r"[а-яё»)]\.\.(?!\.)", solid, re.IGNORECASE):
        yield "две точки подряд"
    if MIXED.search(bare):
        yield "латинская буква в русском слове"
    if '"' in bare and re.search(r"[а-яё]", bare, re.IGNORECASE):
        yield "прямые кавычки вместо «ёлочек»"
