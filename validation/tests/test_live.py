"""The run button of the site: the same answer as in the catalog, and an archive that needs nothing else."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from validation.catalog.live import EXAMPLES, run
from validation.catalog.model import fragments
from validation.catalog.pack import pack

ALONE = """
import json, sys
sys.path.insert(0, sys.argv[1])
from validation.catalog.live import run
print(len(json.loads(run("no-pronouns", "Сложить его с зоной."))["own"]))
"""


class Live(unittest.TestCase):
    def test_the_bad_fragment_breaks_the_rule_and_the_good_one_has_no_remarks(self) -> None:
        for id, example in EXAMPLES.items():
            with self.subTest(check=id):
                before, bad, good, after = fragments(example)
                self.assertEqual((before + bad + after, before + good + after), (example.bad, example.good))
                self.assertTrue(json.loads(run(id, bad, example.bad_file))["own"])
                self.assertEqual(json.loads(run(id, good)), {"own": [], "others": []})

    def test_a_reader_can_leave_anything_in_the_editor(self) -> None:
        for id in EXAMPLES:
            for text in ("", "Просто текст.", "| а |", "## Методы\n\n### "):
                with self.subTest(check=id, text=text):
                    run(id, text)

    def test_the_archive_runs_without_installed_packages(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            pack(Path(folder, "scripts.zip"))
            with ZipFile(Path(folder, "scripts.zip")) as archive:
                archive.extractall(folder)
            command = [sys.executable, "-I", "-S", "-X", "utf8", "-c", ALONE, folder]
            answer = subprocess.run(command, check=False, capture_output=True, text=True)
            self.assertEqual(answer.stdout, "1\n", answer.stderr)


if __name__ == "__main__":
    unittest.main()
