"""A defined term stands somewhere outside its definition."""

from __future__ import annotations

import re

from validation.page import DEFINITION, Answer, Others, Page
from validation.words import mentions


def check(page: Page, others: Others) -> Answer:
    body = [re.sub(r"[«»*]", "", DEFINITION.sub("", one)) for one in (page.text, *others.texts.values())]
    remarks = []
    for term in page.defined:
        short = re.search(
            rf"\*\*{re.escape(term)}\*\* \(([^)]+)\) — ", page.text
        )  # «**Пункт выдачи** (ПВЗ) — …»
        names = (term, *(short.groups() if short else ()))
        if not any(mentions(text, name) for text in body for name in names):
            remarks.append(f"понятие «{term}» нигде не используется")
    return Answer(len(page.defined), remarks)
