"""A rule in JavaScript for the site gives the same answers as the rule in Python for CI."""

import json
import subprocess
import unittest
from pathlib import Path

import validation
from validation.catalog.live import EXAMPLES, run
from validation.catalog.model import RULES_IN_JS, fragments

FOLDER = Path(validation.__file__).parent / "js"
ANSWERS = """
import { readFileSync } from 'node:fs';
const { default: check } = await import(process.argv[1]);
console.log(JSON.stringify(JSON.parse(readFileSync(0, 'utf8')).map(([text, file]) => check(text, file))));
"""
TITLES = [
    "# Дело",
    "# Задача",
    "#  Задача  ",
    "#Задача",
    "## Задача",
    "# ",
    "",
    "Задача",
    "# Задача\n\n# Дело",
    " # Задача",
]
DOCUMENTS = {
    "title-matches-file": [
        (title, file)
        for title in TITLES
        for file in ("Задача.md", "Дело.md", "Архив/Задача.md", "Задача.новая.md")
    ]
}


class JavaScript(unittest.TestCase):
    def test_the_answers_are_the_same_as_in_python(self) -> None:
        self.assertEqual(set(DOCUMENTS), RULES_IN_JS)
        for id, documents in DOCUMENTS.items():
            _, bad, good, _ = fragments(EXAMPLES[id])
            texts = [(bad, "Задача.md"), (good, "Задача.md"), *documents]
            command = ["node", "--input-type=module", "-e", ANSWERS, (FOLDER / f"{id}.mjs").as_uri()]
            answer = subprocess.run(
                command, input=json.dumps(texts), capture_output=True, encoding="utf-8", check=True
            )
            for (text, file), said in zip(texts, json.loads(answer.stdout)):
                with self.subTest(check=id, text=text, file=file):
                    own = [note["text"] for note in json.loads(run(id, text, file))["own"]]
                    self.assertEqual(said, own)


if __name__ == "__main__":
    unittest.main()
