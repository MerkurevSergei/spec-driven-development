"""«его», «это»: what is it?"""

from __future__ import annotations

import re
from collections.abc import Iterable

from validation.page import Answer, Others, Page, Sentence
from validation.phrases import stands_alone
from validation.words import some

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
