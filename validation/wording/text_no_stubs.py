"""«TODO», «уточнить»: the text is not ready."""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, without_code

STUB = re.compile(
    r"\bTODO\b|\?\?\?|\((?:уточнить|дописать)[^)]*\)|^(?:уточнить|дописать)\.?$",
    re.IGNORECASE,
)


def check(page: Page, others: Others) -> Answer:
    def found(line: str) -> Iterable[str]:
        if any(STUB.search(cell.strip()) for cell in without_code(line).split("|")):
            yield "заглушка"

    return page.each_line(found)
