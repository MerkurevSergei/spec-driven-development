"""The rules as the site shows them: section, group, title, level, kinds of documents, address of the card.

A project that shows its settings to people takes them from here. `rules.json` is written by
`python -m validation.catalog`, do not edit it by hand.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path

FILE = Path(__file__).with_name("rules.json")
SITE = "https://merkurevsergei.github.io/spec-driven-development/ru"
LEVELS = {"error": "Ошибка", "question": "Вопрос", "ai": "Проверка ИИ", "unchecked": "Без проверки"}
KINDS = {
    "object": "Спецификация",
    "text": "Обычный текст",
}


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    note: str
    table: str  # Markdown, the note refers to it; most rules have none
    level: str  # a key of LEVELS; ai: an agent checks it, see validation/ai.py; unchecked: no script finds it yet
    kinds: tuple[str, ...]  # keys of KINDS: documents where the rule works
    group: str
    group_title: str
    section: str
    section_title: str

    @property
    def url(self) -> str:
        return f"{SITE}/{self.section}/{self.group}/#{self.id}"


@cache
def all_rules() -> tuple[Rule, ...]:
    """In the order of the site."""
    return tuple(
        Rule(**{**rule, "kinds": tuple(rule["kinds"])})
        for rule in json.loads(FILE.read_text(encoding="utf-8"))
    )
