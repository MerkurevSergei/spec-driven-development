"""A word is neither in the dictionary nor in the other documents."""

from __future__ import annotations

import re

from validation.page import Answer, Others, Page
from validation.words import QUOTED, in_dictionary, words


def check(page: Page, others: Others) -> Answer:
    """A capitalised word is checked only when it starts a sentence and stands nowhere else: the others are names."""
    known = {w for each in (*others.texts.values(), *others.names) for w in words(each)}
    texts, remarks = [sentence.source for sentence in page.sentences], []
    for first in [m[0] for m in map(re.compile(r"[А-ЯЁ][а-яё]{2,}(?![\w-])").match, texts) if m]:
        if len(re.findall(rf"\b{first}\b", page.prose)) == 1:
            texts.append(first.lower())
    bare = QUOTED.sub(" ", " . ".join(texts))
    found = [w for w in re.findall(r"(?<![\w-])[а-яё]{3,}(?![\w-])", bare) if w not in known]
    for whole in re.findall(r"(?<![\w-])[а-яё]+(?:-[а-яё]+)+(?![\w-])", bare):  # «интернет-магазин»
        if whole not in known and not in_dictionary(whole):
            found += [part for part in whole.split("-") if len(part) > 3 and part not in known]
    for word in dict.fromkeys(found):
        if not in_dictionary(word):
            remarks.append(f"опечатка? «{word}»")
    return Answer(len(page.sentences), remarks)
