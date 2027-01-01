"""What the site says about the texts of the standard: a rule is on, off, not set or broken. The texts have their own job in CI."""

import unittest
from dataclasses import replace

from validation.catalog import own, wording
from validation.catalog.__main__ import state


class Own(unittest.TestCase):
    def test_a_text_that_breaks_a_rule(self) -> None:
        good = wording.CHECKS[0]
        bad = replace(good, id="new", ru=("Курьер привозит его", "Курьер привозит все заказы."))
        self.assertEqual(
            {rule for rule, places in own.broken([bad]).items() if any("new" in place for place in places)},
            {"text_no-pronouns", "text_each-not-all"},
        )

    def test_the_state_of_a_rule(self) -> None:
        for rule, level, places, said in (
            ("text_no-pronouns", "question", [], "on"),
            ("text_no-pronouns", "question", ["types.md: местоимение «его»"], "broken"),
            ("fmt_no-repeated-empty-lines", "error", [], "unset"),  # only `all` speaks about it
            ("text_unit-is-named", "unchecked", [], ""),  # no script: nothing can be on
        ):
            with self.subTest(rule=rule, said=said):
                self.assertEqual(state(rule, level, {rule: places} if places else {}), said)


if __name__ == "__main__":
    unittest.main()
