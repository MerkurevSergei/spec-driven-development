"""An agent checks a description once: its mark is valid until the rule or the description changes."""

import contextlib
import io
import re
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from validation import ai
from validation.__main__ import main as check_main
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
        self.document.write_bytes(text.encode("utf-8"))  # Windows keeps the ends of lines

    def settings(self, rules: str) -> None:
        (self.folder / "rules.ini").write_text(f"[rules]\n{rules}\n", encoding="utf-8")

    def check(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = check_main([str(self.folder)])
        return code, out.getvalue()

    def record(self) -> None:
        """An agent says that every description is good."""
        found = [place.fingerprint for place in ai.places(self.text())]
        self.assertEqual(self.command("record", str(self.document), *found), (0, ""))

    def text(self) -> str:
        return self.document.read_bytes().decode("utf-8")

    def command(self, *arguments: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            return ai.main([*arguments]), out.getvalue()

    def test_a_description_without_a_mark(self) -> None:
        code, said = self.check()
        self.assertEqual(code, 1)
        for heading, rule in zip(("Доставка", "Город"), BY_AI, strict=True):
            self.assertIn(f"нужна проверка ИИ: «{heading}» [{rule}]", said)
        self.assertNotIn("Днём", said)
        self.assertIn("Нужна проверка ИИ: 2", self.command("todo", str(self.folder))[1])

    def test_a_mark_is_valid_until_the_description_changes(self) -> None:
        self.record()
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.command("todo", str(self.folder)), (0, "Нужна проверка ИИ: 0\n"))
        marked = self.text()
        for name, old, new, asked in (
            ("the rest of the text", "Три часа.", "Два часа.", []),
            ("a line break", "Сроки в городе.", "Сроки\nв городе.", []),
            ("the description", "Сроки в городе.", "Сроки по городу.", ["Город"]),
            ("the heading", "## Город", "## Центр", ["Центр"]),
            ("a nested heading", "### Днём", "### Ночью", ["Город"]),
        ):
            with self.subTest(name):
                self.write(marked.replace(old, new))
                said = self.check()[1]
                self.assertEqual(said.count("нужна проверка ИИ"), len(asked))
                for heading in asked:
                    self.assertIn(f"«{heading}»", said)

    def test_a_mark_is_valid_until_the_rule_changes(self) -> None:
        self.record()
        new = tuple(replace(rule, table=rule.table + "\n| Ещё | Одно |") for rule in all_rules())
        with mock.patch("validation.ai.all_rules", return_value=new):
            self.assertEqual(self.check()[1].count("нужна проверка ИИ"), 2)

    def test_a_mark_stands_under_the_description(self) -> None:
        first, second = [place.fingerprint for place in ai.places(TEXT)]
        self.record()
        good = TEXT.replace("сроки.", f"сроки.\n<!-- проверено ИИ: {first} -->").replace(
            "городе.", f"городе.\n<!-- проверено ИИ: {second} -->"
        )
        self.assertEqual(self.text(), good)
        self.record()  # the second time changes nothing
        self.assertEqual(self.text(), good)

    def test_places_of_marks(self) -> None:
        for name, text in (
            ("ends of lines of Windows and a BOM", "\ufeff" + TEXT.replace("\n", "\r\n")),
            ("no line after the description", "# Доставка\n\nСроки доставки."),
            ("two lines of a description", TEXT.replace("сроки.", "сроки\nдоставки.")),
            ("comments and pictures above", "<!-- а\nб -->\n# Доставка\n![](a.png)\n\nСроки.\n\nЕщё.\n"),
        ):
            with self.subTest(name):
                self.document.write_bytes(text.encode("utf-8"))
                self.record()
                self.assertEqual(self.check()[0], 0)
                lines = self.text().splitlines()
                for place in ai.places(self.text()):
                    self.assertIn(place.fingerprint, lines[place.end])
                    self.assertTrue(place.description.endswith(lines[place.end - 1]))
                self.assertEqual(re.sub(r"\r?\n?<!-- проверено ИИ: \w+ -->", "", self.text()), text)

    def test_a_mark_in_an_example(self) -> None:
        example = f"\n```markdown\n<!-- проверено ИИ: {next(ai.places(TEXT)).fingerprint} -->\n```\n"
        self.write(TEXT + example)
        self.assertEqual(self.check()[1].count("нужна проверка ИИ"), 2)
        self.record()
        self.assertTrue(self.text().endswith(example))

    def test_a_mark_in_an_example_inside_a_list(self) -> None:
        mark = next(ai.places(TEXT)).fingerprint
        self.write(f"{TEXT}\n- ~~~\n  <!-- проверено ИИ: {mark} -->\n  ~~~\n")
        self.assertEqual(self.check()[1].count("нужна проверка ИИ"), 2)

    def test_a_mark_inside_a_line_is_an_example(self) -> None:
        mark = f"<!-- проверено ИИ: {next(ai.places(TEXT)).fingerprint} -->"
        self.write(f"{TEXT}\nОтметка — `{mark}`.\n")
        self.assertEqual(self.check()[1].count("нужна проверка ИИ"), 2)

    def test_old_marks_after_a_block_of_code_with_ends_of_lines_of_windows(self) -> None:
        text = TEXT.replace("## Город", "```text\nКод\n```\n\n## Город")
        self.write(text.replace("\n", "\r\n"))
        self.record()
        self.write(self.text().replace("Сроки в городе.", "Сроки по городу."))
        self.record()
        self.assertEqual(self.text().count("<!--"), 2)

    def test_the_rule_works_only_when_it_is_named(self) -> None:
        self.settings("all = check")
        code, said = self.check()
        self.assertEqual((code, RULE in said), (0, False))

    def test_old_marks_are_removed(self) -> None:
        self.record()
        self.write(self.text().replace("Сроки в городе.", "Сроки по городу."))
        self.record()
        self.assertEqual(self.text().count("<!--"), 2)

    def test_a_new_heading_needs_a_check(self) -> None:
        self.record()
        self.write(self.text() + "\n## Область\n\nСроки в области.\n\n### Ночью\n\nДва часа.\n")
        said = self.check()[1]
        self.assertEqual(said.count("нужна проверка ИИ"), 1)
        self.assertIn("«Область»", said)

    def test_an_answer_about_an_old_text(self) -> None:
        old = next(ai.places(TEXT)).fingerprint
        new = TEXT.replace("Устанавливает сроки.", "Устанавливает цены.")
        self.write(new)
        code, said = self.command("record", str(self.document), old)
        self.assertEqual((code, self.text()), (1, new))
        self.assertIn("текст изменился", said)

    def test_a_folder_instead_of_a_document(self) -> None:
        code, said = self.command("record", str(self.folder), "0" * 12)
        self.assertEqual(code, 1)
        self.assertIn("нужен один документ", said)

    def test_the_rule_is_off(self) -> None:
        self.settings("all = check")
        self.assertIn("Проверка ИИ выключена", self.command("todo", str(self.folder))[1])

    def test_agents_record_at_the_same_time(self) -> None:
        self.write(
            "# Доставка\n\nСроки.\n" + "".join(f"\n## Город {n}\n\nСрок {n}.\n\n### Днём\n" for n in range(5))
        )
        found = [*ai.places(self.document.read_text(encoding="utf-8"))]
        command = [sys.executable, "-m", "validation.ai", "record", str(self.document)]
        root = Path(__file__).parents[2]
        running = [subprocess.Popen([*command, place.fingerprint], cwd=root) for place in found]
        self.assertEqual([one.wait() for one in running], [0] * len(found))
        self.assertEqual(self.check()[0], 0)

    def test_an_object_has_places_for_the_title_the_methods_and_the_types(self) -> None:
        found = [*ai.places((SPECS / "Задача.md").read_text(encoding="utf-8"))]
        self.assertEqual({place.kind for place in found}, {"document", "method", "type"})


if __name__ == "__main__":
    unittest.main()
