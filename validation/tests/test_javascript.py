"""The rules in JavaScript: their answers, and that the commands of a project run them."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import validation
from validation import javascript
from validation.catalog.fixtures import DAY, GUIDES, TASK

ROOT = Path(validation.__file__).parents[1]
NOT_FIRST, OTHER = "первой строкой нужен заголовок «# Название»", "заголовок «{}» не совпадает с именем файла"
TITLES = [  # a document, its path, what is wrong
    ("# Задача", "Задача.md", None),
    ("#  Задача  ", "Задача.md", None),
    ("# Задача", "Архив/Задача.md", None),
    ("# Задача", "Задача.новая.md", OTHER.format("Задача")),
    ("# Дело", "Задача.md", OTHER.format("Дело")),
    ("# Задача\n\n# Дело", "Задача.md", OTHER.format("Дело")),
    ("# ", "Задача.md", OTHER.format("")),
    ("Задача", "Задача.md", None),  # no title at all: another rule says it
]
FIRST_LINES = [  # a document, is the title its first line
    ("# Задача\n\nТекст", True),
    ("\n  \n# Задача", True),
    ("\r\n# Задача\r\n", True),
    ("", False),
    ("Задача", False),
    ("#Задача", False),
    ("# ", False),
    ("## Методы\n\n# Задача", False),
    ("\\# Дело из списка.\n\n# Задача", False),
]
TITLE_RULES = ("title-first", "title-matches-file")
KINDS = {"объект": TASK, "алгоритм": DAY, "текст": GUIDES}


def command(step: str, *arguments: str, path: str = os.environ["PATH"]) -> tuple[int, str]:
    environment = {**os.environ, "PATH": path, "PYTHONUTF8": "1"}
    run = [sys.executable, "-m", step, *arguments]
    answer = subprocess.run(
        run, cwd=ROOT, env=environment, check=False, capture_output=True, encoding="utf-8"
    )
    return answer.returncode, answer.stdout + answer.stderr


class JavaScript(unittest.TestCase):
    def test_the_title_is_the_name_of_the_file(self) -> None:
        for text, file, wrong in TITLES:
            with self.subTest(text=text, file=file):
                said = [note.text for note in javascript.check(text, file) if note.id == "title-matches-file"]
                self.assertEqual(said, [wrong] if wrong else [])

    def test_the_title_is_the_first_line(self) -> None:
        for text, right in FIRST_LINES:
            with self.subTest(text=text):
                said = [note.text for note in javascript.check(text, "Задача.md") if note.id == "title-first"]
                self.assertEqual(said, [] if right else [NOT_FIRST])

    def test_every_kind_of_document_has_a_title(self) -> None:
        for kind, text in KINDS.items():
            title = text.split("\n")[0]
            for changed, rule in (
                (text, None),
                (text.replace(title, "", 1), "title-first"),
                (text.replace(title, "# Другое", 1), "title-matches-file"),
            ):
                with self.subTest(kind=kind, rule=rule), tempfile.TemporaryDirectory() as folder:
                    path = Path(folder, f"{title.removeprefix('# ')}.md")
                    path.write_text(changed, encoding="utf-8")
                    said = command("validation", folder)[1]
                    self.assertEqual(
                        [said.count(f"[{id}]") for id in TITLE_RULES], [id == rule for id in TITLE_RULES]
                    )

    def test_every_command_stops_at_a_wrong_title_until_the_rule_is_off(self) -> None:
        for title, rule in (("# Дело\n", "title-matches-file"), ("", "title-first")):
            text = TASK.replace("# Задача\n", title, 1)
            with tempfile.TemporaryDirectory() as folder:
                Path(folder, "Задача.md").write_text(text, encoding="utf-8")
                commands = [
                    ("validation", folder),
                    ("cases", folder),
                    ("generation", folder, f"{folder}/test.py"),
                ]
                for step in commands:
                    with self.subTest(step=step[0], rule=rule):
                        code, said = command(*step)
                        self.assertEqual(code, 1, said)
                        self.assertIn(f"[{rule}]", said)
                Path(folder, "rules.ini").write_text(f"[rules]\n{rule} = off\n", encoding="utf-8")
                for step in commands:
                    self.assertNotIn(f"[{rule}]", command(*step)[1])

    def test_without_node_the_rules_are_not_skipped(self) -> None:
        code, said = command("validation", "пример/спеки", path="")
        self.assertEqual(code, 1)
        self.assertIn("нужен Node.js", said)


if __name__ == "__main__":
    unittest.main()
