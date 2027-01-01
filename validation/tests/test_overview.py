"""The overview of the site: both languages say the same and every link to a rule leads to a group."""

import re
import unittest
from pathlib import Path

from validation.catalog.sections import SECTIONS

OVERVIEW = Path(__file__).parents[2] / "site" / "overview"
CATALOG = OVERVIEW.parent / "src" / "data" / "catalog.mjs"
PAGES = re.findall(
    r"^  (?:''|\w+): \{ en: '([^']+)', ru: '([^']+)' \},$", CATALOG.read_text(encoding="utf-8"), re.MULTILINE
)
SITE = "https://merkurevsergei.github.io/spec-driven-development/"


def shape(page: Path) -> list[str]:
    """Headings, rows of tables and list items, without their words. Paragraphs may differ: English explains keywords."""
    return re.findall(r"^(?:#+ |\||- |\d\. )", page.read_text(encoding="utf-8"), re.MULTILINE)


class Overview(unittest.TestCase):
    def test_both_languages_have_the_same_pages_and_tables(self) -> None:
        files = {lang: {p.stem: p for p in (OVERVIEW / lang).glob("*.md")} for lang in ("en", "ru")}
        self.assertEqual(files["en"].keys(), {english for english, _ in PAGES})
        self.assertEqual(files["ru"].keys(), {russian for _, russian in PAGES})
        for english, russian in PAGES:
            with self.subTest(page=english):
                self.assertEqual(shape(files["ru"][russian]), shape(files["en"][english]))

    def test_every_component_stands_on_the_site_once(self) -> None:
        for language in ("en", "ru"):
            texts = "\n".join(p.read_text(encoding="utf-8") for p in (OVERVIEW / language).glob("*.md"))
            found = re.findall(r"^<!-- (\w+) -->$", texts, re.MULTILINE)
            self.assertEqual(sorted(found), ["Home", "Off", "Pages"], language)

    def test_links_to_rules_lead_to_groups(self) -> None:
        groups = {f"{section.id}/{group.id}/" for section in SECTIONS for group in section.groups}
        for page in OVERVIEW.glob("*/*.md"):
            root = SITE + ("ru/" if page.parent.name == "ru" else "")
            for link in re.findall(re.escape(SITE) + r"[^)]*", page.read_text(encoding="utf-8")):
                with self.subTest(page=page.name, link=link):
                    self.assertIn(link.removeprefix(root), groups)


if __name__ == "__main__":
    unittest.main()
