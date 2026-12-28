"""The rules in JavaScript: their answers, and that the commands of a project run them."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import validation
from validation import javascript
from validation.catalog.fixtures import TASK

ROOT = Path(validation.__file__).parents[1]
NO_TITLE, OTHER = "нет заголовка документа", "заголовок «{}» не совпадает с именем файла"
TITLES = [  # a document, its path, what is wrong
    ("# Задача", "Задача.md", None),
    ("#  Задача  ", "Задача.md", None),
    ("# Задача", "Архив/Задача.md", None),
    ("# Задача", "Задача.новая.md", OTHER.format("Задача")),
    ("# Дело", "Задача.md", OTHER.format("Дело")),
    ("# Задача\n\n# Дело", "Задача.md", OTHER.format("Дело")),
    ("# ", "Задача.md", OTHER.format("")),
    ("", "Задача.md", NO_TITLE),
    ("Задача", "Задача.md", NO_TITLE),
    ("#Задача", "Задача.md", NO_TITLE),
    ("## Задача", "Задача.md", NO_TITLE),
]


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

    def test_every_command_stops_at_a_wrong_title_until_the_rule_is_off(self) -> None:
        for text in (TASK.replace("# Задача\n", "# Дело\n", 1), TASK.replace("# Задача\n", "", 1)):
            with tempfile.TemporaryDirectory() as folder:
                Path(folder, "Задача.md").write_text(text, encoding="utf-8")
                commands = [
                    ("validation", folder),
                    ("cases", folder),
                    ("generation", folder, f"{folder}/test.py"),
                ]
                for step in commands:
                    with self.subTest(step=step[0], text=text[:20]):
                        code, said = command(*step)
                        self.assertEqual(code, 1, said)
                        self.assertIn("[title-matches-file]", said)
                Path(folder, "rules.ini").write_text("[rules]\ntitle-matches-file = off\n", encoding="utf-8")
                for step in commands:
                    self.assertNotIn("[title-matches-file]", command(*step)[1])

    def test_without_node_the_rules_are_not_skipped(self) -> None:
        code, said = command("validation", "пример/спеки", path="")
        self.assertEqual(code, 1)
        self.assertIn("нужен Node.js", said)


if __name__ == "__main__":
    unittest.main()
