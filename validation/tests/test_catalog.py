"""The catalog: every bad example triggers its check, every good one does not."""

import ast
import re
import unittest
from dataclasses import replace
from pathlib import Path

import validation
from validation import javascript
from validation.catalog.__main__ import SCRIPTS, build, known_rules, titles
from validation.catalog.fixtures import SHIPMENT, TASK
from validation.catalog.model import BadExample, as_json
from validation.catalog.requirements import REQUIREMENTS
from validation.catalog.sections import SECTIONS
from validation.catalog.steps import reached
from validation.rules import FILE, KINDS, LEVELS, all_rules
from validation.settings import CASES, KNOWN, TESTS

ROOT = Path(validation.__file__).parents[1]
FILES = {  # where the remarks of a script are made
    "wording": ["validation/wording.py"],
    "algorithm": ["validation/algorithm.py"],
    "object": [
        *(f"validation/{name}.py" for name in ("document", "expressions", "markdown", "names", "questions")),
        "cases/build.py",
        "cases/interpreter.py",
    ],
}
PAGES = {name: {check.id for check in checks if check.checked} for name, checks in SCRIPTS.items()}


def names_in_code(script: str) -> set[str]:
    """Names of the remarks: every text like `known-types` and the first argument of error(…), question(…), note(…)."""
    names = set(javascript.RULES) if script == "object" else set()
    for file in FILES[script]:
        for node in ast.walk(ast.parse((ROOT / file).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and re.fullmatch("[a-z]+(-[a-z]+)+", str(node.value)):
                names.add(str(node.value))
            elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
                function = getattr(node.func, "attr", getattr(node.func, "id", ""))
                if function in ("error", "question", "note", "Note"):
                    names.add(str(node.args[0].value))
    return names


class Catalog(unittest.TestCase):
    def test_every_example_shows_its_rule(self) -> None:
        for name, checks in SCRIPTS.items():
            for check in checks:
                with self.subTest(script=name, check=check.id):
                    as_json(check)

    def test_every_remark_has_a_page_and_every_page_has_a_remark(self) -> None:
        for name, pages in PAGES.items():
            with self.subTest(script=name):
                self.assertEqual(names_in_code(name), pages)

    def test_every_shown_line_is_translated_and_settings_know_every_rule(self) -> None:
        catalog, text = (
            build(),
            "run: python -m validation.catalog site/src/data/checks.json",
        )
        self.assertEqual(KNOWN.read_text(encoding="utf-8"), known_rules(catalog), text)
        self.assertEqual(FILE.read_text(encoding="utf-8"), titles(catalog), text)
        self.assertTrue({rule.level for rule in all_rules()} <= set(LEVELS))
        self.assertEqual({kind for rule in all_rules() for kind in rule.kinds}, set(KINDS))

    def test_marks_of_the_steps_come_from_a_run(self) -> None:
        self.assertEqual(reached(TASK), [CASES, TESTS])
        self.assertEqual(reached(TASK.replace("| База | N = 0 |", "| База | N < -5 |")), [])  # no such input
        self.assertEqual(reached(SHIPMENT), [])  # steps in words: nobody can run them yet

    def test_a_rule_that_is_checked_can_not_be_marked_as_unchecked(self) -> None:
        checks = SCRIPTS["object"]
        with self.assertRaisesRegex(BadExample, "remove checked=False"):
            as_json(replace(next(check for check in checks if check.checked), checked=False))
        with self.assertRaisesRegex(BadExample, "the bad example gives"):
            as_json(replace(next(check for check in checks if not check.checked), checked=True))

    def test_a_requirement_belongs_to_a_rule_and_both_languages_have_the_same_rows(
        self,
    ) -> None:
        self.assertLessEqual(
            REQUIREMENTS.keys(),
            {check.id for checks in SCRIPTS.values() for check in checks},
        )
        for rule, text in REQUIREMENTS.items():
            with self.subTest(rule=rule):
                en, ru = (re.findall(r"^\|.*", text[language], re.MULTILINE) for language in ("en", "ru"))
                self.assertEqual(len(en), len(ru))
                for row, same in zip(ru, en, strict=True):  # a column of the standard has one name in both
                    self.assertLessEqual({*re.findall(r"`[^`]+`", row)}, {*re.findall(r"`[^`]+`", same)})

    def test_every_rule_stands_in_one_group_and_groups_are_short(self) -> None:
        groups = [group for section in SECTIONS for group in section.groups]
        placed = [rule for group in groups for rule in group.rules.split()]
        self.assertEqual(
            sorted(placed),
            sorted(check.id for checks in SCRIPTS.values() for check in checks),
        )
        self.assertEqual(len(groups), len({group.id for group in groups}))
        for group in groups:
            with self.subTest(group=group.id):
                self.assertLessEqual(len(group.rules.split()), 8)


if __name__ == "__main__":
    unittest.main()
