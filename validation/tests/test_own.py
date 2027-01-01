"""The texts of the standard follow its general rules, and nothing leaves the check in silence."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from validation import ai
from validation.catalog import own, sections
from validation.catalog import pages as texts
from validation.catalog.fixtures import GUIDES
from validation.catalog.pages import CHECKS, LANGUAGES, OVERVIEW, ROOT, Page, pages
from validation.catalog.sections import SECTIONS
from validation.report import Report

LINE, NEXT = "text_no-pronouns = check\n", "text_exact-reference = check\n"


class Own(unittest.TestCase):
    def test_every_file_and_every_group_is_a_page(self) -> None:
        places = len(SECTIONS) + sum(len(section.groups) for section in SECTIONS)
        found = {language: pages(language) for language in LANGUAGES}
        for language, its in found.items():
            files = len([*(OVERVIEW / language).glob("*.md")])
            self.assertEqual(sum(page.kind != "guide" for page in its), files + places)
            self.assertEqual(len({page.path for page in its}), len(its))
        guides = [page.path for its in found.values() for page in its if page.kind == "guide"]
        self.assertEqual(sorted(guides), sorted(file.name for file in ROOT.glob("*.md")))

    def test_a_page_on_every_kind_of_text_hears_every_rule(self) -> None:
        """The bad example of a rule in place of the text: the rule must speak there, or the number on the site is a lie."""
        for language in LANGUAGES:
            its = pages(language)
            kinds = {state.page.kind: state for state in own.states(language, its) if not state.skipped}
            self.assertEqual(kinds.keys(), {"overview", "catalog", "guide"})
            for kind, state in kinds.items():
                for rule in state.on:
                    with self.subTest(language=language, kind=kind, rule=rule):
                        example = CHECKS[rule].example
                        bad = replace(state.page, text=example.bad)
                        others = [Page(f"{name}.md", text) for name, text in dict(example.others).items()]
                        others.append(Page("Справочники.md", GUIDES))  # the texts of the examples know it
                        self.assertTrue(self.says(language, its, bad, others, rule))

    def says(self, language: str, its: list[Page], bad: Page, others: list[Page], rule: str) -> bool:
        """`rules.ini` names some documents, so they stay, without their texts."""
        rest = [Page(page.path, "# Пусто", page.file) for page in its if page.file and page.path != bad.path]
        found = own.states(language, [bad, *rest, *others])
        return any(f"[{rule}]" in problem for problem in found[0].problems) and rule not in found[0].on


class Settings(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.overview = Path(folder.name, "overview")
        shutil.copytree(OVERVIEW, self.overview)
        self.rules = self.overview / "ru" / "rules.ini"
        for module in (own, texts):
            change = patch.object(module, "OVERVIEW", self.overview)
            change.start()
            self.addCleanup(change.stop)

    def change(self, old: str, new: str) -> None:
        text = self.rules.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1)
        self.rules.write_text(text.replace(old, new), encoding="utf-8")

    def page(self, name: str) -> own.State:
        """Only this page has its text: a check of all of them takes seconds."""
        its = [page if page.path == name else replace(page, text="# Пусто") for page in pages("ru")]
        return next(state for state in own.states("ru", its) if state.page.path == name)

    def test_a_new_page_is_checked_by_itself(self) -> None:
        before = len(pages("ru"))
        self.overview.joinpath("ru", "Новая.md").write_text(
            "# Новая\n\nКурьер привозит его.\n", encoding="utf-8"
        )
        self.assertEqual(len(pages("ru")), before + 1)
        self.assertIn("местоимение «его»", "\n".join(self.page("Новая.md").problems))

    def test_a_page_in_a_folder_is_checked_too(self) -> None:
        folder = self.overview / "ru" / "Папка"
        folder.mkdir()
        folder.joinpath("Новая.md").write_text("# Новая\n\nКурьер привозит его.\n", encoding="utf-8")
        self.assertIn("местоимение «его»", "\n".join(self.page("Папка/Новая.md").problems))

    def test_a_reason_is_a_text_of_the_site(self) -> None:
        self.change(LINE, LINE.replace("check", "off  # Курьер привозит его."))
        self.change("text_impersonal = check", "text_impersonal = off  # Около пяти дней.")
        self.assertIn("около", "\n".join(self.page("Проверка текстов стандарта.md").problems))

    def test_a_comment_to_a_rule_that_is_on_is_not_shown(self) -> None:
        self.change(LINE, LINE.replace("check", "check  # Курьер привозит его."))
        self.assertEqual(self.page("Проверка текстов стандарта.md").problems, [])

    def test_a_rule_that_has_not_run_is_not_counted(self) -> None:
        """Without the scripts for wording there are no remarks, and there must be no numbers either."""
        with patch("validation.wording.check", return_value=Report()):
            state = self.page("Алгоритмы.md")
        self.assertNotIn("text_no-pronouns", state.on)
        self.assertIn("включённое правило не выполнялось [text_no-pronouns]", "\n".join(state.problems))

    def test_a_rule_with_nothing_to_read_is_named(self) -> None:
        self.assertIn("fmt_section-description", self.page("Алгоритмы.md").idle)
        self.assertNotIn("text_no-pronouns", self.page("Алгоритмы.md").idle)

    def test_a_new_group_is_checked_by_itself(self) -> None:
        group = replace(SECTIONS[0].groups[0], id="new", ru=("Новая", "Курьер привозит его."))
        with patch.object(texts, "SECTIONS", [replace(SECTIONS[0], groups=[group]), *SECTIONS[1:]]):
            found = own.states("ru")
        self.assertIn("местоимение «его»", "\n".join(problem for one in found for problem in one.problems))

    def test_a_rule_needs_a_decision_and_a_decision_needs_a_reason(self) -> None:
        name = "Алгоритмы.md"
        self.assertIn("text_no-pronouns", self.page(name).on)
        for line, said in (
            ("", "нет решения"),
            ("text_no-pronouns = off\n", "отключено без причины"),
            ("text_no-pronouns = off  # Причина\n", ""),
        ):
            with self.subTest(line=line):
                self.change(LINE + NEXT, line + NEXT)
                state = self.page(name)
                self.change(line + NEXT, LINE + NEXT)
                self.assertNotIn("text_no-pronouns", state.on)
                self.assertIn(said, "\n".join(state.problems))
                self.assertEqual(bool(state.problems), bool(said))
                self.assertEqual(
                    state.off.get("text_no-pronouns"), "" if "без" in said else None if said else "Причина"
                )

    def test_a_whole_document_needs_a_reason_too(self) -> None:
        self.assertEqual(self.page("AGENTS.md").problems, [])
        self.change("all = off  # Порядок работы участников, а не текст стандарта", "all = off")
        self.assertIn("AGENTS.md: страница не проверена", self.page("AGENTS.md").problems)

    def test_a_page_is_an_ordinary_text_with_any_heading(self) -> None:
        text = (
            "# Алгоритмы\n\nОписание.\n\n## Техническое соответствие\n\n### Раздел\n\nКурьер привозит его.\n"
        )
        self.overview.joinpath("ru", "Алгоритмы.md").write_text(text, encoding="utf-8")
        said = "\n".join(self.page("Алгоритмы.md").problems)
        self.assertIn("[text_no-pronouns]", said)
        self.assertIn("[fmt_section-description]", said)

    def test_the_reason_stands_above_the_lines_or_in_the_line(self) -> None:
        self.rules.write_text(
            "# О файле\n\n[rules]\nall = off\n\n[A.md]\n# Две\n# строки\nx = off\ny = off  # Своя\n\nz = off\n"
            "# Чужая\n[B.md]\nx = off\n",
            encoding="utf-8",
        )
        found = texts.reasons(self.rules)
        self.assertEqual([found["A.md", rule] for rule in "xyz"], ["Две строки", "Своя", ""])
        self.assertEqual(found["B.md", "x"], "")

    def test_a_rule_without_a_script_can_not_be_on(self) -> None:
        self.change("text_unit-is-named = off", "text_unit-is-named = check")
        self.assertIn("у правила нет скрипта", "\n".join(self.page("Алгоритмы.md").problems))

    def test_a_page_of_the_site_can_not_be_skipped(self) -> None:
        self.rules.write_text(
            self.rules.read_text(encoding="utf-8") + "\n[Алгоритмы.md]\nall = off  # Причина\n",
            encoding="utf-8",
        )
        self.assertIn("Алгоритмы.md: страница не проверена", self.page("Алгоритмы.md").problems)


class Record(unittest.TestCase):
    def test_a_mark_stands_next_to_the_purpose(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder, "sections.py")
            file.write_text(
                'A = ("Имя", "Одна "\n    "строка")\nB = ("Имя", "Другая", "0")\n', encoding="utf-8"
            )
            place = next(iter(ai.places("# Имя\n\nОдна строка\n")))
            with patch.object(sections, "__file__", str(file)):
                own._mark_in_catalog(place)
                own._mark_in_catalog(place)
            said: dict[str, tuple[str, ...]] = {}
            exec(file.read_text(encoding="utf-8"), said)
        self.assertEqual(said["A"], ("Имя", "Одна строка", place.fingerprint))
        self.assertEqual(said["B"], ("Имя", "Другая", "0"))

    def test_an_unknown_fingerprint(self) -> None:
        command = [sys.executable, "-m", "validation.catalog.own", "record", "0" * 12]
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 1)
        self.assertIn("отпечатков нет", done.stderr)


if __name__ == "__main__":
    unittest.main()
