"""An agent checks a description once: its record is valid until the rule or the description changes."""

import contextlib
import io
import subprocess
import sys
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

PURPOSE, RULE = BY_AI = "fmt_document-description-states-purpose", "fmt_description-fits-heading"
TEXT = "# Доставка\n\nУстанавливает сроки.\n\n## Город\n\nСроки в городе.\n\n### Днём\n\nТри часа.\n"


class Ai(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.document = self.folder / "Доставка.md"
        self.write(TEXT)
        self.settings(f"all = off\n{PURPOSE} = check\n{RULE} = check")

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
        for heading, rule in zip(("Доставка", "Город"), BY_AI, strict=True):
            self.assertIn(f"нужна проверка ИИ: «{heading}» [{rule}]", said)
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
        self.assertIn(f"«Доставка»: Не указано назначение [{PURPOSE}]", said)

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

    def test_a_folder_instead_of_a_document(self) -> None:
        code, said = self.command("record", str(self.folder), "0" * 12, "ok", "Указана тема")
        self.assertEqual(code, 1)
        self.assertIn("нужен один документ", said)

    def test_the_rule_is_off(self) -> None:
        self.settings("all = check")
        self.assertIn("Проверка ИИ выключена", self.command("todo", str(self.folder))[1])

    def test_two_answers_after_a_merge(self) -> None:
        self.record("broken", "Не указано назначение")
        path = self.folder / FILE
        lines = path.read_text(encoding="utf-8").strip("[]\n").split(",\n")
        path.write_text(
            f"[{','.join(lines + [line.replace('broken', 'ok') for line in lines])}]", encoding="utf-8"
        )
        self.assertEqual(self.check()[1].count("Не указано назначение"), 2)

    def test_agents_record_at_the_same_time(self) -> None:
        self.write(
            "# Доставка\n\nСроки.\n" + "".join(f"\n## Город {n}\n\nСрок {n}.\n\n### Днём\n" for n in range(5))
        )
        found = [*ai.places(self.document.read_text(encoding="utf-8"))]
        command = [sys.executable, "-m", "validation.ai", "record", str(self.document)]
        root = Path(__file__).parents[2]
        running = [
            subprocess.Popen([*command, place.fingerprint[:12], "ok", "Указана тема"], cwd=root)
            for place in found
        ]
        self.assertEqual([one.wait() for one in running], [0] * len(found))
        self.assertEqual(self.check()[0], 0)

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
