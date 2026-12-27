"""The overview of the site: both languages say the same and every link to a rule leads to a group."""

import re
import unittest
from pathlib import Path

from validation.catalog.__main__ import SCRIPTS

OVERVIEW = Path(__file__).parents[2] / "site" / "overview"
SITE = "https://merkurevsergei.github.io/spec-driven-development/"


def shape(page: Path) -> list[str]:
    """Headings, rows of tables and list items, without their words. Paragraphs may differ: English explains keywords."""
    return re.findall(r"^(?:#+ |\||- |\d\. )", page.read_text(encoding="utf-8"), re.MULTILINE)


class Overview(unittest.TestCase):
    def test_both_languages_have_the_same_pages_and_tables(self) -> None:
        pages = {lang: {p.name: p for p in (OVERVIEW / lang).glob("*.md")} for lang in ("en", "ru")}
        self.assertEqual(pages["en"].keys(), pages["ru"].keys())
        for name, page in pages["ru"].items():
            with self.subTest(page=name):
                self.assertEqual(shape(page), shape(pages["en"][name]))

    def test_links_to_rules_lead_to_groups(self) -> None:
        groups = {f"{script}/{group.id}/" for script, groups in SCRIPTS.items() for group in groups}
        for page in OVERVIEW.glob("*/*.md"):
            root = SITE + ("ru/" if page.parent.name == "ru" else "")
            for link in re.findall(re.escape(SITE) + r"[^)]*", page.read_text(encoding="utf-8")):
                with self.subTest(page=page.name, link=link):
                    self.assertIn(link.removeprefix(root), groups)


if __name__ == "__main__":
    unittest.main()
