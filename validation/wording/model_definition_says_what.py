"""The first sentence says what the document is about, a line «**Термин** — …» what the term is."""

from __future__ import annotations

import re

from validation.page import DEFINITION, Answer, Others, Page, sentences_of
from validation.words import some, words

# a comment, a picture, a picture with a link, a line of links and the address of a link, the same as in «fmt_document-description»
BEFORE_DESCRIPTION = re.compile(
    r"<!--.*?(?:-->|\Z)|\[?!\[[^\]\n]*\]\([^)\n]*\)(?:\]\([^)\n]*\))?"
    r"|^ *(?:\[[^\]\n]+\]\([^)\n]*\)[ ·,|/]*)+$|^ {0,3}\[[^\]\n]+\]:[ \t]*\S+(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*$",
    re.DOTALL | re.MULTILINE,
)
# «Партия — это не заказ», but not «Партия — не менее десяти упаковок»
NOT_WHAT_IT_IS = re.compile(
    r"(?:это )?не (?!(?:менее|более|больше|меньше|выше|ниже|позже|позднее|раньше|ранее|дольше|короче|дальше|ближе)\b)",
    re.IGNORECASE,
)


def check(page: Page, others: Others) -> Answer:
    first = next(iter(sentences_of(BEFORE_DESCRIPTION.sub("", page.text))), "")
    lines = [line for line in page.text.split("\n") if DEFINITION.match(line)]
    definitions = [line.partition(" — ")[2] for line in lines]
    if first and not any(first in line for line in lines):
        definitions.append(re.sub(rf"^{re.escape(page.name)} — ", "", first, flags=re.IGNORECASE))
    wrong = any(map(_only_denies, definitions))
    said = "определение говорит, что это, а не чем это не является"
    return Answer(len(definitions), [said] if wrong else [])


def _only_denies(definition: str) -> bool:
    """«не заказ», but not «не сообщать код»: this is a ban."""
    found = NOT_WHAT_IT_IS.match(definition)
    return found is not None and not some(next(iter(words(definition[found.end() :])), ""), "INFN")
