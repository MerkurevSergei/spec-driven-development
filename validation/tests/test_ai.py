"""An agent checks a description once: its record is valid until the rule or the description changes."""

import contextlib
import io
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from validation import ai
from validation.__main__ import main as check_main
from validation.ai_records import FILE
from validation.catalog.fixtures import SPECS
from validation.rules import all_rules

RULE = "fmt_description-fits-heading"
TEXT = "# Доставка\n\nУстанавливает сроки.\n\n## Город\n\nСроки в городе.\n\n### Днём\n\nТри часа.\n"


class Ai(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.document = self.folder / "Доставка.md"
        self.write(TEXT)
        self.settings(f"all = off\n{RULE} = check")

    def write(self, text: str) -> None:
        self.document.write_text(text, encoding="utf-8")

    def settings(self, rules: str) -> None:
        (self.folder / "rules.ini").write_text(f"[rules]\n{rules}\n", encoding="utf-8")

    def check(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = check_main([str(self.folder)])
        return code, out.getvalue()

    def record(self, result: str = "ok", reason: str = "Указана тема") -> None:
        """An agent gives the same answer about every place."""
        for place in [*ai.places(self.document.read_text(encoding="utf-8"))]:
            self.assertEqual(
                self.command("record", str(self.document), place.fingerprint[:12], result, reason)[0],
                0,
            )

    def command(self, *arguments: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            return ai.main([*arguments]), out.getvalue()

    def test_a_description_without_a_record(self) -> None:
        code, said = self.check()
        self.assertEqual(code, 1)
        for heading in (
            "Доставка",
            "Город",
        ):  # «Днём» has no nested headings: its paragraph is not a description
            self.assertIn(f"нужна проверка ИИ: «{heading}» [{RULE}]", said)
        self.assertNotIn("Днём", said)
        self.assertIn("Нужна проверка ИИ: 2", self.command("todo", str(self.folder))[1])

    def test_a_record_is_valid_until_the_description_changes(self) -> None:
        self.record()
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.command("todo", str(self.folder)), (0, "Нужна проверка ИИ: 0\n"))
        for name, old, new, asked in (
            ("the rest of the text", "Три часа.", "Два часа.", []),
            ("a line break", "Сроки в городе.", "Сроки\nв городе.", []),
            ("the description", "Сроки в городе.", "Сроки по городу.", ["Город"]),
            ("the heading", "## Город", "## Центр", ["Центр"]),
            ("a nested heading", "### Днём", "### Ночью", ["Город"]),
        ):
            with self.subTest(name):
                self.write(TEXT.replace(old, new))
                said = self.check()[1]
                self.assertEqual(said.count("нужна проверка ИИ"), len(asked))
                for heading in asked:
                    self.assertIn(f"«{heading}»", said)

    def test_a_record_is_valid_until_the_rule_changes(self) -> None:
        self.record()
        new = tuple(replace(rule, table=rule.table + "\n| Ещё | Одно |") for rule in all_rules())
        with mock.patch("validation.ai.all_rules", return_value=new):
            self.assertEqual(self.check()[1].count("нужна проверка ИИ"), 2)

    def test_a_violation_shows_its_reason(self) -> None:
        self.record("broken", "Не указано назначение")
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"«Доставка»: Не указано назначение [{RULE}]", said)

    def test_the_rule_works_only_when_it_is_named(self) -> None:
        self.settings("all = check")
        code, said = self.check()
        self.assertEqual((code, RULE in said), (0, False))

    def test_old_records_are_dropped(self) -> None:
        self.record()
        self.write(TEXT.replace("Сроки в городе.", "Сроки по городу."))
        self.record()
        self.assertEqual((self.folder / FILE).read_text(encoding="utf-8").count("fingerprint"), 2)

    def test_an_answer_about_an_old_text(self) -> None:
        old = next(ai.places(TEXT)).fingerprint
        self.write(TEXT.replace("Устанавливает сроки.", "Устанавливает цены."))
        code, said = self.command("record", str(self.document), old, "ok", "Указана тема")
        self.assertEqual(code, 1)
        self.assertIn("текст изменился", said)
        self.assertFalse((self.folder / FILE).exists())

    def test_an_answer_without_a_reason(self) -> None:
        fingerprint = next(ai.places(TEXT)).fingerprint
        self.assertEqual(self.command("record", str(self.document), fingerprint, "ok", " ")[0], 1)
        self.assertEqual(self.command("record", str(self.document), fingerprint, "да", "Верно")[0], 1)

    def test_a_broken_file(self) -> None:
        for text in ("<<<<<<< HEAD", '[{"document": "Доставка.md"}]', "[1]"):
            with self.subTest(text):
                (self.folder / FILE).write_text(text, encoding="utf-8")
                code, said = self.check()
                self.assertEqual(code, 1)
                self.assertIn(f"{FILE}: файл повреждён", said)

    def test_an_object_has_places_for_the_title_the_methods_and_the_types(self) -> None:
        found = [*ai.places((SPECS / "Задача.md").read_text(encoding="utf-8"))]
        self.assertEqual({place.kind for place in found}, {"document", "method", "type"})


if __name__ == "__main__":
    unittest.main()
