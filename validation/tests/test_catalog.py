"""The catalog: every bad example triggers its check, every good one does not."""

import ast
import re
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import validation
from validation import javascript, wording
from validation.__main__ import check as check_documents
from validation.catalog.__main__ import SCRIPTS, build, known_rules, titles
from validation.catalog.fixtures import GUIDES, TASK
from validation.catalog.model import BadExample, as_json, script
from validation.catalog.sections import SECTIONS
from validation.catalog.tables import TABLES
from validation.catalog.steps import reached, specs_with
from validation.documents import open_documents
from validation.report import Report
from validation.rules import FILE, KINDS, LEVELS, all_rules
from validation.settings import CASES, KNOWN, TESTS

ROOT = Path(validation.__file__).parents[1]
FILES = {  # where the remarks of a script are made
    "object": [
        *(f"validation/{name}.py" for name in ("document", "expressions", "markdown", "names", "questions")),
        "cases/build.py",
        "cases/interpreter.py",
    ],
}
PREFIX = {  # the first word of a rule says where it stands on the site
    "format": "fmt",
    "wording": "text",
    "model": "model",
    "behavior": "behavior",
    "data": "data",
    "examples": "example",
}
PAGES = {name: {check.id for check in checks if check.checked} for name, checks in SCRIPTS.items()}


def names_in_code(script: str) -> set[str]:
    """Names of the remarks: every text like `model_known-types` and the first argument of error(…), question(…), note(…)."""
    if script == "wording":  # a file is a rule
        return set(wording.RULES)
    names = set(javascript.RULES)
    for file in FILES[script]:
        for node in ast.walk(ast.parse((ROOT / file).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and re.fullmatch("[a-z]+_[a-z]+(-[a-z]+)+", str(node.value)):
                names.add(str(node.value))
            elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
                function = getattr(node.func, "attr", getattr(node.func, "id", ""))
                if function in ("error", "question", "note", "Note"):
                    names.add(str(node.args[0].value))
    return names


class Catalog(unittest.TestCase):
    def test_a_name_starts_with_the_prefix_of_its_section(self) -> None:
        for section in SECTIONS:
            for id in " ".join(group.rules for group in section.groups).split():
                with self.subTest(id=id):
                    self.assertRegex(id, rf"^{PREFIX[section.id]}_[a-z]+(-[a-z]+)*$")

    def test_every_example_shows_its_rule(self) -> None:
        for name, checks in SCRIPTS.items():
            for check in checks:
                with self.subTest(script=name, check=check.id):
                    as_json(check)

    def test_a_rule_has_read_the_place_that_it_speaks_about(self) -> None:
        """The site says «nothing to check» by this number."""
        for check in (check for checks in SCRIPTS.values() for check in checks):
            if check.id in {*wording.RULES, *javascript.RULES}:
                with self.subTest(check=check.id):
                    example = check.example
                    report = script(example, example.bad, example.bad_file)
                    self.assertGreater(report.looked[check.id], 0)

    def test_a_rule_does_not_need_another_rule(self) -> None:
        for file in (ROOT / "validation" / "wording").glob("*_*.py"):
            with self.subTest(file=file.name):
                self.assertNotIn("validation.wording", file.read_text(encoding="utf-8"))

    def test_an_example_shows_only_its_rule(self) -> None:
        """Both documents go through the whole check: the good one is correct, the bad one breaks one rule."""
        for check in (check for checks in SCRIPTS.values() for check in checks):
            example = check.example
            for text, file, own in (
                (example.good, example.file, set[str]()),
                (example.bad, example.bad_file or example.file, {check.id}),
            ):
                with self.subTest(check=check.id, good=not own):
                    report = Report()
                    if example.run:  # a plain text next to the reference tables
                        with tempfile.TemporaryDirectory() as folder:
                            title = text.split("\n")[0].removeprefix("# ")
                            Path(folder, f"{title}.md").write_text(text, encoding="utf-8")
                            Path(folder, "Справочники.md").write_text(GUIDES, encoding="utf-8")
                            report.add(check_documents(open_documents([Path(folder)]))[f"{title}.md"])
                    else:
                        with specs_with(text, file, example.others) as folder:
                            for one in check_documents(open_documents([folder])).values():
                                report.add(one)
                    found = {note.id for note in (*report.errors, *report.questions)}
                    if (
                        check.id == "fmt_required-sections"
                    ):  # without its last section it is not an object any more
                        found -= {"text_typing-slips"}
                    self.assertLessEqual(found, own)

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

    def test_a_rule_that_is_checked_can_not_be_marked_as_unchecked(self) -> None:
        checks = SCRIPTS["object"]
        with self.assertRaisesRegex(BadExample, "remove checked=False"):
            as_json(replace(next(check for check in checks if check.checked), checked=False))
        with self.assertRaisesRegex(BadExample, "the bad example gives"):
            as_json(replace(next(check for check in checks if not check.checked), checked=True))

    def test_a_table_belongs_to_a_rule_and_both_languages_have_the_same_rows(
        self,
    ) -> None:
        self.assertLessEqual(
            TABLES.keys(),
            {check.id for checks in SCRIPTS.values() for check in checks},
        )
        for rule, text in TABLES.items():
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
