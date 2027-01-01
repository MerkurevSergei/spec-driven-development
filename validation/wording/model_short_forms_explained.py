"""A short form is explained once in the folder: «Пункт выдачи (ПВЗ)», «(далее — ПВЗ)», «**ПВЗ** — …» or
a row of a table, «| ПВЗ | Пункт выдачи заказов |»."""

from __future__ import annotations

import re

from validation.page import Answer, Others, Page
from validation.words import QUOTED, in_dictionary

SHORT_FORM = re.compile(r"(?<![\w-])(?:[А-ЯЁ]{2,5}|[A-Z]{2,5})(?![\w-])")
# Roman numerals, sizes of clothes and forms that nobody reads in full
KNOWN_FORM = re.compile(r"TODO|[IVXLC]+|X*[SL]|OK|ID|PDF|QR|URL|SMS|USB|GPS|API|HTTPS?|HTML|XML|JSON|CSV")


def check(page: Page, others: Others) -> Answer:
    everything = "\n".join([page.prose, *others.texts.values()])
    said = QUOTED.sub(" ", " . ".join(sentence.source for sentence in page.sentences))
    forms = [
        form
        for form in dict.fromkeys(SHORT_FORM.findall(said))
        if not in_dictionary(form) and not KNOWN_FORM.fullmatch(form)
    ]
    unknown = [form for form in forms if not re.search(_explained(form), everything)]
    return Answer(len(forms), [f"«{form}» — как читается полностью?" for form in unknown])


def _explained(form: str) -> str:
    return (
        rf"\((?:далее\s*[—–-]?\s*)?\**{form}\**\)|(?m:(?:^[^а-яёa-z\n]*|[(.!?;:]\s*\**)\b{form}\**\s—)"
        rf"|\b{form}\**\s\([^)]*[а-яёa-z]+ [а-яёa-z]+"
        rf"|(?m:^\|\s*\**{form}\**\s*\|\s*[а-яёА-ЯЁa-zA-Z]+ [а-яёa-zA-Z]+)"
    )
