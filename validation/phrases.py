"""What two rules know together, so that only one of them speaks about a place. A rule never imports another rule."""

from __future__ import annotations

import re

from validation.words import is_lemma, some

# text_no-escape-clauses asks about them, text_no-vague-words does not repeat it
LOOPHOLES = re.compile(
    r"\b(?:при необходимости|в случае необходимости|по мере (?:необходимости|возможности)|по возможности"
    r"|если (?:возможно|нужно|необходимо|потребуется|понадобится)|как правило|желательно|по усмотрению"
    r"|на выбор|по желанию)\b"
)
THIS = frozenset({"этот", "такой", "данный", "это"})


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
