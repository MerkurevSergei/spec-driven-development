"""`rules.ini` of a project: a word for every rule, and what each step does with it."""

import contextlib
import io
import tempfile
import unicodedata
import unittest
from collections.abc import Callable
from pathlib import Path

from cases.__main__ import main as cases_main
from generation.__main__ import main as generation_main
from validation.__main__ import main as check_main
from validation.catalog import object
from validation.catalog.fixtures import GUIDES, SPECS
from validation.catalog.object_example import CASE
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
                self.assertEqual(self.codes(f"fmt_known-sections = {word}", SECTIONS), codes)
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
        code, out = self.run_steps("all = off\nfmt_known-sections = check", both)[CHECK]
        self.assertEqual((code, out.count("error:")), (1, 1))
        self.assertIn("[fmt_known-sections]", out)
        self.assertIn("Включено правил: 1 из ", out)

    def test_a_rule_of_the_text_does_not_start_the_next_steps(self) -> None:
        self.assertIn("выключен", self.run_steps("all = check\ntext_no-pronouns = tests")[CASES][1])

    def test_what_is_off_is_named(self) -> None:
        out = self.run_steps("text_no-pronouns = off\ntext_sentence-length = off")[CHECK][1]
        self.assertIn("Выключено правил: 2 (text_no-pronouns, text_sentence-length)\n", out)

    def test_a_step_that_can_not_go_on_says_why(self) -> None:
        steps = self.run_steps("model_known-types = off", UNKNOWN_TYPE)
        self.assertEqual([code for code, _ in steps.values()], [0, 1, 1])
        self.assertIn(
            "«Логическое» [model_known-types] (правило выключено, но без этого места",
            steps[CASES][1],
        )

    def test_a_row_without_an_input_has_no_case_when_the_rule_is_off(self) -> None:
        self.assertEqual(self.codes("", NOT_REACHED), [0, 1, 1])
        self.assertIn("[behavior_reachable-row]", self.run_steps("", NOT_REACHED)[CASES][1])
        steps = self.run_steps("behavior_reachable-row = off", NOT_REACHED)
        self.assertEqual([code for code, _ in steps.values()], [0, 0, 0])
        self.assertNotIn("База:", steps[CASES][1])

    def test_all_the_mistakes_are_shown_at_once(self) -> None:
        several = SECTIONS.replace("| Модуль |", "| Файл |").replace("Булево = Ложь", "Логическое = Ложь")
        _, out = self.run_steps("", several)[CHECK]
        for rule in (
            "fmt_known-sections",
            "fmt_known-properties",
            "model_module-is-named",
            "model_known-types",
        ):
            with self.subTest(rule=rule):
                self.assertEqual(out.count(f"[{rule}]"), 1)

    def test_any_rule_can_be_off(self) -> None:
        """The check is silent, and the next steps either work or say what they miss."""
        for check in (c for c in object.CHECKS if c.checked):
            example = check.example
            with (
                self.subTest(rule=check.id),
                specs_with(example.bad, example.bad_file or example.file, example.others) as folder,
            ):
                Path(folder, "rules.ini").write_text(f"[rules]\n{check.id} = off\n", encoding="utf-8")
                for main, more in (
                    (check_main, []),
                    (generation_main, [str(folder / "tests.py")]),
                ):
                    out, said = io.StringIO(), io.StringIO()
                    with (
                        contextlib.redirect_stdout(out),
                        contextlib.redirect_stderr(said),
                    ):
                        code = main([str(folder), *more])
                    self.assertNotIn(f"[{check.id}]\n", out.getvalue())
                    if main is check_main:
                        self.assertEqual(
                            (code, said.getvalue()),
                            (int(": error: " in out.getvalue()), ""),
                        )
                    else:
                        self.assertEqual(bool(code), bool(said.getvalue()))

    def test_mistakes_in_the_file(self) -> None:
        for text, says in (
            (
                "[rules]\nno-pronoun = off",
                "правила «no-pronoun» нет; может быть, «text_no-pronouns»?",
            ),
            (
                "[rules]\ntext_no-pronouns = on",
                "слово «on» неизвестно: бывают off, check, cases, tests",
            ),
            (
                "[rules]\ntext_no-pronouns = off\ntext_no-pronouns = check",
                "«text_no-pronouns» записано дважды",
            ),
            ("[rules]\ntext_no-pronouns", "строка 2: нужно «правило = слово»"),
            ("[steps]\ncheck = off", "раздел \\[steps\\]: такого документа нет"),
            (
                "[Задачи.md]\nall = off",
                "раздел \\[Задачи.md\\]: .* может быть, «Задача.md»?",
            ),
            (
                "[Правила/*]\nall = off",
                "раздел \\[Правила/\\*\\]: такого документа нет",
            ),
            ("text_no-pronouns = off", "первая строка — \\[rules\\]"),
        ):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as folder:
                Path(folder, "rules.ini").write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(SettingsError, says):
                    read_settings(Path(folder), ["Задача.md"])

    def test_a_comment_and_a_mark_of_windows_are_fine(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            text = "[rules]\r\n# в описаниях можно\r\ntext_no-pronouns = off  # пока\r\n"
            Path(folder, "rules.ini").write_text(text, encoding="utf-8-sig", newline="")
            self.assertEqual(
                read_settings(Path(folder), []).of("Задача.md").last_step("text_no-pronouns"),
                "off",
            )


class OfDocuments(unittest.TestCase):
    """Every document has its own rules, and a command can be about some of them."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        for path in SPECS.rglob("*.md"):
            self.write(path.relative_to(SPECS).as_posix(), path.read_text(encoding="utf-8"))

    def write(self, path: str, text: str) -> None:
        (self.folder / path).parent.mkdir(parents=True, exist_ok=True)
        (self.folder / path).write_text(text, encoding="utf-8")

    def run_step(self, main: Callable[[list[str]], int], *paths: str) -> tuple[int, str]:
        out = io.StringIO()
        more = [str(self.folder / "tests.py")] if main is generation_main else []
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main([*(str(self.folder / path) for path in paths or (".",)), *more])
        return code, out.getvalue()

    def words(self, text: str, document: str = "Задача.md") -> tuple[str, str]:
        """The words for all rules and for one of them."""
        self.write("rules.ini", text)
        rules = read_settings(self.folder, ["Задача.md", "Правила/Скидка.md"]).of(document)
        return rules.all, rules.last_step("model_known-types")

    def test_a_section_makes_the_common_words_more_exact(self) -> None:
        common = "[rules]\nall = check\nmodel_known-types = off\n"
        self.assertEqual(self.words(common), ("check", "off"))
        self.assertEqual(self.words(common + "[Задача.md]\nmodel_known-types = cases"), ("check", "cases"))
        self.assertEqual(self.words(common + "[Задача.md]\nall = tests"), ("tests", "tests"))
        self.assertEqual(self.words(common + "[Правила/*]\nall = tests"), ("check", "off"))
        self.assertEqual(self.words("[Правила/*]\nall = off", "Правила/Скидка.md"), ("off", "off"))

    def test_a_rule_that_the_file_does_not_name(self) -> None:
        self.write(
            "rules.ini",
            "[rules]\nall = off\nfmt_document-starts-with-title = check\ntext_no-pronouns = off\n[Счёт.md]\nall = cases",
        )
        settings = read_settings(self.folder, ["Счёт.md"])
        named = {"fmt_document-starts-with-title": "on", "text_no-pronouns": "off", "text_no-stubs": "unset"}
        self.assertEqual({rule: settings.of("").choice(rule) for rule in named}, named)
        self.assertEqual(settings.of("").choice("fmt_document-starts-with-title", "cases"), "off")
        self.assertEqual(
            settings.of("Счёт.md").choice("fmt_document-starts-with-title"), "unset"
        )  # `all` starts it again

    def test_the_name_of_a_document_is_stronger_than_a_pattern(self) -> None:
        text = "[Правила/Скидка.md]\nall = tests\n[*]\nall = off\n[Правила/*]\nall = check"
        self.assertEqual(self.words(text, "Правила/Скидка.md")[0], "tests")
        self.assertEqual(self.words(text)[0], "off")

    def test_a_path_from_another_system(self) -> None:
        self.assertEqual(self.words("[Правила\\Скидка.md]\nall = off", "Правила/Скидка.md")[0], "off")
        self.write("rules.ini", "[Файл й.md]\nall = off")
        apart = unicodedata.normalize("NFD", "Файл й.md")
        self.assertEqual(read_settings(self.folder, [apart]).of(apart).all, "off")

    def test_every_document_goes_as_far_as_it_is_ready(self) -> None:
        self.write("Правила/Дело.md", CASE)
        self.write("Правила/Справочники.md", GUIDES)
        self.write("Черновик.md", "# Черновик\n\nПока просто мысли и т. п.")
        self.write(
            "Счёт.md",
            TASK.replace("# Задача", "# Счёт").replace("Булево = Ложь", "Логическое"),
        )
        self.write(
            "rules.ini",
            "[rules]\nall = off\n[Задача.md]\nall = tests\n[Правила/*]\nall = check\n"
            "[Правила/Справочники.md]\nall = off",
        )
        code, out = self.run_step(check_main)
        self.assertEqual((code, "2 documents: 0 errors" in out), (0, True), out)
        self.assertIn("Пропущено документов: 4", out)
        for main in (cases_main, generation_main):
            code, out = self.run_step(main)
            self.assertEqual((code, "Счёт" in out), (0, False), out)
        self.write("Правила/Дело.md", CASE.replace("| Модуль |", "| Файл |"))
        self.assertIn("Правила/Дело.md: error: ", self.run_step(check_main)[1])

    def test_one_document_and_several(self) -> None:
        self.write("Дело.md", CASE.replace("| Модуль |", "| Файл |"))
        self.assertIn("1 documents: 0 errors", self.run_step(check_main, "Задача.md")[1])
        self.assertIn(
            "2 documents: 2 errors",
            self.run_step(check_main, "Задача.md", "Дело.md")[1],
        )
        self.assertIn("1 documents: 0 errors", self.run_step(check_main, "Интеграции/Почта.md")[1])
        self.assertIn("1 documents: 0 errors", self.run_step(check_main, "Интеграции")[1])
        self.assertEqual(self.run_step(generation_main)[0], 1)
        self.assertEqual(self.run_step(generation_main, "Задача.md")[0], 0)
        alone = (self.folder / "tests.py").read_text(encoding="utf-8")
        (self.folder / "Дело.md").unlink()
        self.run_step(generation_main)
        self.assertEqual(alone, (self.folder / "tests.py").read_text(encoding="utf-8"))

    def test_settings_are_found_above_the_document(self) -> None:
        self.write("rules.ini", "[rules]\nall = check\n[Интеграции/*]\nall = off")
        self.assertIn("выключен", self.run_step(check_main, "Интеграции/Почта.md")[1])
        self.assertIn("выключен", self.run_step(cases_main, "Задача.md")[1])

    def test_mistakes_of_a_linked_document(self) -> None:
        mail = (SPECS / "Интеграции" / "Почта.md").read_text(encoding="utf-8")
        self.write(
            "Интеграции/Почта.md",
            mail.replace("## Техническое", "## Заметки\n\n## Техническое"),
        )
        self.assertEqual(self.run_step(generation_main, "Задача.md")[0], 0)
        self.assertEqual(self.run_step(generation_main)[0], 1)
        self.write("Интеграции/Почта.md", mail.replace("Текст: Строка(200)", "Текст: Слова"))
        self.assertIn("1 documents: 0 errors", self.run_step(check_main, "Задача.md")[1])
        code, out = self.run_step(generation_main, "Задача.md")
        self.assertEqual(code, 1)
        self.assertIn("«Слова» [model_known-types] (на этот документ ссылаются", out)

    def test_a_section_for_proposed_changes_stays_without_them(self) -> None:
        for section in ("предлагаемые-изменения/*", "предлагаемые-изменения/*.md"):
            self.write("rules.ini", f"[{section}]\ntext_no-questions = off\n")
            for step in (check_main, cases_main, generation_main):
                with self.subTest(section=section, step=step.__module__):
                    self.assertEqual(self.run_step(step)[0], 0)
        for section in (
            "предлагаемые-изменения",
            "предлагаемые-изменения/",
        ):  # these would do nothing
            self.write("rules.ini", f"[{section}]\ntext_no-questions = off\n")
            self.assertIn(
                "может быть, «предлагаемые-изменения/*.md»?",
                self.run_step(check_main)[1],
            )

    def test_a_document_in_another_encoding(self) -> None:
        (self.folder / "Старая.md").write_bytes("Заметка".encode("cp1251"))
        self.assertEqual(self.run_step(check_main), (1, "Старая.md: файл не в кодировке UTF-8\n"))

    def test_wrong_paths(self) -> None:
        self.assertIn("нет такой папки или документа", self.run_step(check_main, "Нет.md")[1])
        self.write("предлагаемые-изменения/Задача.md", TASK)
        self.assertIn(
            "только всей папкой",
            self.run_step(check_main, "предлагаемые-изменения/Задача.md")[1],
        )
        self.assertIn("1 documents: 0 errors", self.run_step(check_main, "Задача.md")[1])
        for one in ("а", "б"):
            self.write(f"{one}/Дело.md", CASE)
            self.write(f"{one}/rules.ini", "[rules]\nall = check")
        self.assertIn("разные rules.ini", self.run_step(check_main, "а/Дело.md", "б/Дело.md")[1])


if __name__ == "__main__":
    unittest.main()
