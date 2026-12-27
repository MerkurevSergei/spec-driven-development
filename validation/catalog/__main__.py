"""python -m validation.catalog <file>: run every example and write the catalog for the site."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from validation.catalog import algorithm, object, wording
from validation.catalog.english import ENGLISH
from validation.catalog.model import BadExample, as_json

SCRIPTS = {"wording": wording.GROUPS, "algorithm": algorithm.GROUPS, "object": object.GROUPS}


def build() -> dict[str, Any]:
    scripts = {
        name: [
            {
                "id": group.id,
                "en": {"title": group.en[0], "ask": group.en[1]},
                "ru": {"title": group.ru[0], "ask": group.ru[1]},
                "checks": [as_json(check) for check in group.checks],
            }
            for group in groups
        ]
        for name, groups in SCRIPTS.items()
    }
    shown = set()
    for groups in scripts.values():
        for check in (c for group in groups for c in group["checks"]):
            for part in (check["bad"], check["good"]):
                shown |= {*part["text"], *part["head"], *(cell for row in part["rows"] for cell in row)}
    russian = {text for text in shown if re.search("[а-яё]", text, re.IGNORECASE)}
    if russian != set(ENGLISH):
        raise BadExample(
            f"english.py: no translation {russian - set(ENGLISH)}, not needed {set(ENGLISH) - russian}"
        )
    return {"scripts": scripts, "english": ENGLISH}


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
    counts = {name: sum(len(g["checks"]) for g in groups) for name, groups in catalog["scripts"].items()}
    print(f"{path}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
