"""`rules.ini` of a project: a word for every rule, and what each step does with it."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from cases.__main__ import main as cases_main
from generation.__main__ import main as generation_main
from validation.__main__ import main as check_main
from validation.catalog import object
from validation.catalog.fixtures import SPECS
from validation.catalog.steps import specs_with
from validation.settings import CASES, CHECK, TESTS, SettingsError, read_settings

TASK = (SPECS / "Задача.md").read_text(encoding="utf-8")
SECTIONS = TASK.replace("## Техническое соответствие", "## Заметки\n\n## Техническое соответствие")  # soft
UNKNOWN_TYPE = TASK.replace("Булево = Ложь", "Логическое = Ложь")  # nothing can be done without the type
NOT_REACHED = TASK.replace("| База | N = 0 |", "| База | N < -5 |")  # only the second step sees it


class Settings(unittest.TestCase):
    def run_steps(self, rules: str, task: str = TASK) -> dict[str, tuple[int, str]]:
        """Step → its exit code and everything that it prints."""
        result = {}
        with specs_with(task) as folder:
            Path(folder, "rules.ini").write_text(f"[rules]\n{rules}\n", encoding="utf-8")
            tests = Path(folder, "tests.py")
            for step, main, more in (
                (CHECK, check_main, []),
                (CASES, cases_main, []),
                (TESTS, generation_main, [str(tests)]),
            ):
                out = io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                    code = main([str(folder), *more])
                result[step] = (code, out.getvalue())
            self.written = tests.exists()
        return result

    def codes(self, rules: str, task: str = TASK) -> list[int]:
        return [code for code, _ in self.run_steps(rules, task).values()]

    def test_the_word_is_the_last_step_of_a_rule(self) -> None:
        for word, codes in (
            ("off", [0, 0, 0]),
            ("check", [1, 0, 0]),
            ("cases", [1, 1, 0]),
            ("tests", [1, 1, 1]),
        ):
            with self.subTest(word=word):
                self.assertEqual(self.codes(f"known-sections = {word}", SECTIONS), codes)
                self.assertEqual(self.written, codes[2] == 0)

    def test_a_project_goes_step_by_step(self) -> None:
        for word, off in (("off", 3), ("check", 2), ("cases", 1), ("tests", 0)):
            with self.subTest(word=word):
                steps = list(self.run_steps(f"all = {word}").values())
                self.assertEqual([code for code, _ in steps], [0, 0, 0])
                said = ["выключен в rules.ini" in text for _, text in steps]
                self.assertEqual(said, [False] * (3 - off) + [True] * off)
                self.assertEqual(self.written, word == "tests")

    def test_rules_are_turned_on_one_by_one(self) -> None:
        both = SECTIONS.replace("| Модуль |", "| Файл |")
        code, out = self.run_steps("all = off\nknown-sections = check", both)[CHECK]
        self.assertEqual((code, out.count("error:")), (1, 1))
        self.assertIn("[known-sections]", out)
        self.assertIn("Включено правил: 1 из ", out)

    def test_a_rule_of_the_text_does_not_start_the_next_steps(self) -> None:
        self.assertIn("выключен", self.run_steps("all = check\nno-pronouns = tests")[CASES][1])

    def test_what_is_off_is_named(self) -> None:
        out = self.run_steps("no-pronouns = off\nlength-limit = off")[CHECK][1]
        self.assertIn("Выключено правил: 2 (length-limit, no-pronouns)\n", out)

    def test_a_step_that_can_not_go_on_says_why(self) -> None:
        steps = self.run_steps("known-types = off", UNKNOWN_TYPE)
        self.assertEqual([code for code, _ in steps.values()], [0, 1, 1])
        self.assertIn("«Логическое» [known-types] (правило выключено, но без этого места", steps[CASES][1])

    def test_a_row_without_an_input_has_no_case_when_the_rule_is_off(self) -> None:
        self.assertEqual(self.codes("", NOT_REACHED), [0, 1, 1])
        self.assertIn("[reachable-row]", self.run_steps("", NOT_REACHED)[CASES][1])
        steps = self.run_steps("reachable-row = off", NOT_REACHED)
        self.assertEqual([code for code, _ in steps.values()], [0, 0, 0])
        self.assertNotIn("База:", steps[CASES][1])

    def test_all_the_mistakes_are_shown_at_once(self) -> None:
        several = SECTIONS.replace("| Модуль |", "| Файл |").replace("Булево = Ложь", "Логическое = Ложь")
        _, out = self.run_steps("", several)[CHECK]
        for rule in ("known-sections", "known-properties", "module-is-named", "known-types"):
            with self.subTest(rule=rule):
                self.assertEqual(out.count(f"[{rule}]"), 1)

    def test_any_rule_can_be_off(self) -> None:
        """The check is silent, and the next steps either work or say what they miss."""
        for check in (c for group in object.GROUPS for c in group.checks if c.checked):
            example = check.example
            with (
                self.subTest(rule=check.id),
                specs_with(example.bad, example.bad_file or example.file, example.others) as folder,
            ):
                Path(folder, "rules.ini").write_text(f"[rules]\n{check.id} = off\n", encoding="utf-8")
                for main, more in ((check_main, []), (generation_main, [str(folder / "tests.py")])):
                    out, said = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(said):
                        code = main([str(folder), *more])
                    self.assertNotIn(f"[{check.id}]\n", out.getvalue())
                    self.assertEqual(bool(code and main is generation_main), bool(said.getvalue()))

    def test_mistakes_in_the_file(self) -> None:
        for text, says in (
            ("[rules]\nno-pronoun = off", "правила «no-pronoun» нет; может быть, «no-pronouns»?"),
            ("[rules]\nno-pronouns = on", "слово «on» неизвестно: бывают off, check, cases, tests"),
            ("[rules]\nno-pronouns = off\nno-pronouns = check", "«no-pronouns» записано дважды"),
            ("[rules]\nno-pronouns", "строка 2: нужно «правило = слово»"),
            ("[steps]\ncheck = off", "раздела \\[steps\\] не бывает"),
            ("no-pronouns = off", "первая строка — \\[rules\\]"),
            ("", "нет раздела \\[rules\\]"),
        ):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as folder:
                Path(folder, "rules.ini").write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(SettingsError, says):
                    read_settings(Path(folder))

    def test_a_comment_and_a_mark_of_windows_are_fine(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            text = "[rules]\r\n# в описаниях можно\r\nno-pronouns = off  # пока\r\n"
            Path(folder, "rules.ini").write_text(text, encoding="utf-8-sig", newline="")
            self.assertEqual(read_settings(Path(folder)).last_step("no-pronouns"), "off")


if __name__ == "__main__":
    unittest.main()
