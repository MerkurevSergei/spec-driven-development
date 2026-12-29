"""The Russian texts of the site and the guides follow the rules of the standard: "Wording" has no remarks to them."""

import re
import unittest
from collections.abc import Iterator

from validation import wording
from validation.catalog.__main__ import SCRIPTS
from validation.catalog.fixtures import SPECS
from validation.catalog.requirements import REQUIREMENTS
from validation.catalog.sections import SECTIONS

ROOT = SPECS.parents[1]
OVERVIEW = ROOT / "site" / "overview" / "ru"
GUIDES = [ROOT / "README.ru.md", ROOT / "Подключение-к-проекту.md"]
NOTATION = re.compile(r"Число\(|Ссылка\.|:=|\.Отправить\(")  # a cell of an example, not a sentence
# the texts name the word that the rule is about
ABOUT_WORDS = {
    ("each-not-all", "name-after-each"),
    ("name-after-each", "name-after-each"),
}
DATA = "Can you help?"  # an example of data in the requirement of `no-questions`
# names of works, standards and licenses
NAMES = {
    "sources.md": {"closed-list", "short-forms-explained"},
    "types.md": {"short-forms-explained"},
    "Подключение-к-проекту.md": {"no-history"},  # "Python 3.12" is taken for a date: #172
}


def catalog() -> Iterator[tuple[str, str]]:
    for section in SECTIONS:
        yield from ((section.id, text) for text in section.ru)
        yield from ((group.id, text) for group in section.groups for text in group.ru)
    for checks in SCRIPTS.values():
        yield from ((check.id, text) for check in checks for text in check.ru)
    for rule, requirement in REQUIREMENTS.items():
        yield from ((rule, text) for text in sentences(requirement["ru"]))


def sentences(markdown: str) -> Iterator[str]:
    """Paragraphs, items of lists and cells without examples in blocks of code. A link becomes its text."""
    text = re.sub(r"```.*?```", "", markdown, flags=re.DOTALL)
    for line in re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text).split("\n"):
        cells = re.split(r"(?<!\\)\|", line.strip("|")) if line.startswith("|") else [line]
        yield from (re.sub(r"^\s*(#+|-|\d+\.)\s+", "", cell) for cell in cells if not NOTATION.search(cell))


class Texts(unittest.TestCase):
    def check(self, place: str, text: str, allowed: set[str]) -> None:
        report = wording.check_notes([text], wording.Documents(texts={}))
        if text.strip() != DATA:
            report.add(wording.check_questions(text))
        said = [note for note in (*report.errors, *report.questions) if note.id not in allowed]
        self.assertEqual(said, [], f"{place}: {text}")

    def test_the_catalog(self) -> None:
        for rule, text in catalog():
            with self.subTest(rule=rule):
                self.check(
                    rule,
                    text,
                    {remark for about, remark in ABOUT_WORDS if about == rule},
                )

    def test_the_overview_and_the_guides(self) -> None:
        for path in (*OVERVIEW.glob("*.md"), *GUIDES):
            for text in sentences(path.read_text(encoding="utf-8")):
                with self.subTest(page=path.name):
                    self.check(path.name, text, NAMES.get(path.name, set()))


if __name__ == "__main__":
    unittest.main()
