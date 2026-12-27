"""The catalog: every bad example triggers its check, every good one does not."""

import unittest

from validation.catalog.__main__ import SCRIPTS, build
from validation.catalog.model import as_json


class Catalog(unittest.TestCase):
    def test_every_example_shows_its_rule(self) -> None:
        for name, groups in SCRIPTS.items():
            for check in (c for group in groups for c in group.checks):
                with self.subTest(script=name, check=check.id):
                    as_json(check)

    def test_every_shown_line_is_translated(self) -> None:
        build()

    def test_groups_are_short_and_ids_are_unique(self) -> None:
        for name, groups in SCRIPTS.items():
            ids = [check.id for group in groups for check in group.checks]
            with self.subTest(script=name):
                self.assertEqual(len(ids), len(set(ids)))
                self.assertLessEqual(max(len(group.checks) for group in groups), 8)


if __name__ == "__main__":
    unittest.main()
