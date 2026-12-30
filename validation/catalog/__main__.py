"""python -m validation.catalog <file>: run every example and write the catalog for the site.

The names of all the rules go to validation/known_rules.ini: the scripts check `rules.ini` of a project by it.
Their titles go to validation/rules.json: a project shows them to people, see validation/rules.py.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Collection
from pathlib import Path
from typing import Any

from validation.catalog import object, own, wording
from validation.catalog.english import ENGLISH
from validation.catalog.model import WHERE, BadExample, Check, Words, as_json
from validation.catalog.tables import TABLES
from validation.catalog.sections import SECTIONS
from validation.rules import FILE
from validation.settings import CHECK, KNOWN, OFF, TESTS

SCRIPTS = {
    "wording": wording.CHECKS,
    "object": object.CHECKS,
}
USUAL_PLACE = {
    "wording": "any",
    "object": "object",
}  # keys of WHERE


def build() -> dict[str, Any]:
    rules = {check.id: _rule(script, check) for script, checks in SCRIPTS.items() for check in checks}
    sections = [
        {
            "id": section.id,
            **_titles(section.en, section.ru),
            "groups": [
                {
                    "id": group.id,
                    **_titles(group.en, group.ru),
                    "block": group.block and dict(zip(("en", "ru"), group.block, strict=True)),
                    "checks": [rules[id] for id in group.rules.split()],
                }
                for group in section.groups
            ],
        }
        for section in SECTIONS
    ]
    shown = set()
    for check in rules.values():
        for part in (check["bad"], check["good"]):
            shown |= {
                *part["text"],
                *part["head"],
                *(cell for row in part["rows"] for cell in row),
            }
    broken = own.broken([check for checks in SCRIPTS.values() for check in checks])
    for id, check in rules.items():
        check["own"] = state(id, check["level"], broken)
    russian = {text for text in shown if re.search("[а-яё]", text, re.IGNORECASE)}
    if russian != set(ENGLISH):
        raise BadExample(
            f"english.py: no translation {russian - set(ENGLISH)}, not needed {set(ENGLISH) - russian}"
        )
    return {"sections": sections, "english": ENGLISH}


def state(rule: str, level: str, broken: Collection[str]) -> str:
    """The rule for the texts of the standard itself: `on`, `off`, `broken`, or nothing when no script checks it."""
    if level == "unchecked":
        return ""
    return "broken" if rule in broken else "on" if own.is_on(rule) else "off"


def _rule(script: str, check: Check) -> dict[str, Any]:
    where = check.where or USUAL_PLACE[script]
    page = {**as_json(check), "where": where, "kinds": WHERE[where]}
    for language, text in TABLES.get(check.id, {}).items():
        page[language]["table"] = text.strip()
    return page


def _titles(en: Words, ru: Words) -> dict[str, dict[str, str]]:
    return {
        "en": {"title": en[0], "purpose": en[1]},
        "ru": {"title": ru[0], "purpose": ru[1]},
    }


def known_rules(catalog: dict[str, Any]) -> str:
    """All the rules by groups. The word is the last step where the rule can stop the work."""
    lines = [
        "# Все правила стандарта и последний этап, который правило может остановить; off — скрипта ещё нет.",
        "# Файл пишет `python -m validation.catalog`. В свой rules.ini берите только строки, которые меняете.",
        "",
        "[rules]",
    ]
    for section in catalog["sections"]:
        for group in section["groups"]:
            lines += ["", f"# {section['ru']['title']}. {group['ru']['title']}"]
            lines += [f"{c['id']} = {_last_step(c)}  # {c['ru']['title']}" for c in group["checks"]]
    return "\n".join(lines) + "\n"


def titles(catalog: dict[str, Any]) -> str:
    """The rules for validation/rules.py, a rule on a line."""
    rules = [
        {
            "id": check["id"],
            "title": check["ru"]["title"],
            "note": check["ru"]["note"],
            "table": check["ru"].get("table", ""),
            "level": check["level"],
            "kinds": check["kinds"],
            "group": group["id"],
            "group_title": group["ru"]["title"],
            "section": section["id"],
            "section_title": section["ru"]["title"],
        }
        for section in catalog["sections"]
        for group in section["groups"]
        for check in group["checks"]
    ]
    return "[\n" + ",\n".join(json.dumps(rule, ensure_ascii=False) for rule in rules) + "\n]\n"


def _last_step(rule: dict[str, Any]) -> str:
    """A question stops nothing, and only objects go further than the check."""
    if rule["level"] == "unchecked":
        return OFF
    return TESTS if TESTS in rule["steps"] and rule["level"] == "error" else CHECK


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print("usage: python -m validation.catalog <file>", file=sys.stderr)
        return 2
    try:
        catalog = build()
    except BadExample as error:
        print(error, file=sys.stderr)
        return 1
    path = Path(arguments[0])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    KNOWN.write_text(known_rules(catalog), encoding="utf-8")
    FILE.write_text(titles(catalog), encoding="utf-8")
    counts = {one["id"]: sum(len(group["checks"]) for group in one["groups"]) for one in catalog["sections"]}
    print(f"{path}: {sum(counts.values())} rules {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
