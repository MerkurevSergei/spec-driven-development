"""«его», «это»: what is it?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.words import is_lemma, some

PRONOUN = re.compile(
    r"\b(?:он|она|оно|они|его|ее|ему|ей|им|ими|их|него|нее|ней|нему|ним|ними|них|нем"
    r"|[а-я]+-(?:то|нибудь|либо)|кое-[а-я]+|то(?! же|\s+есть)|того(?! же)|тому(?! же| подобн)|те(?! же)|тех(?! же))\b"
)
# «После того как заказ оплачен»: a conjunction, it does not stand for a thing
CONJUNCTION = re.compile(
    r"\b(?:после|до|вместо|для|из-за|ввиду|кроме|более|помимо) того,? (?:как|что|чтобы)\b|\b(?:кроме|более|помимо) того(?=,)"
    r"|\b(?:перед|тем) тем,? как\b"
)
IF_THEN = re.compile(r"(\bесли\b.*?,) то\b(?! же)")  # «если …, то …»: a part of the conjunction
THIS = frozenset({"этот", "такой", "данный", "это"})


def check(page: Page, others: Others) -> Answer:
    return page.each(_found)


def _found(sentence: Sentence) -> Iterable[str]:
    for word in dict.fromkeys(PRONOUN.findall(IF_THEN.sub(r"\1", CONJUNCTION.sub(" ", sentence.prose)))):
        yield f"местоимение «{word}»: назвать предмет"
    for clause in sentence.clauses:
        for i, word in enumerate(clause.said):
            if stands_alone(word, clause.said[i + 1 :]):
                yield f"«{word}» — назвать предмет"
    for verb, what in re.findall(r"\b([а-я]+) (что|чего)\b", sentence.prose):
        if some(verb, "INFN") or some(verb, "VERB"):
            yield f"«{verb} {what}»: назвать предмет"


def stands_alone(word: str, rest: list[str]) -> bool:
    """«этот», «такой» without a noun. «Этот случай» has one: text_exact-reference asks about it."""
    if rest[:1] == ["же"]:
        return False
    has_noun = any(some(later, "NOUN") for later in rest)
    return (is_lemma(word, THIS) and not has_noun) or (word == "это" and not _can_be_about(rest))


def _can_be_about(tokens: list[str]) -> bool:
    """«это правило», «это склад»: the noun is in the same case as «это»."""
    noun = next(word for word in tokens if some(word, "NOUN"))
    return some(noun, "NOUN", "nomn") or some(noun, "NOUN", "accs")
