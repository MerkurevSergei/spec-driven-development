"""The rules about sentences and terms of any document.

A rule is a file of this folder with its name: `text_no_pronouns.py` is the rule `text_no-pronouns`. Each has
`check(page, others) -> Answer`, see validation/page.py. A new file is a new rule by itself.

The rules come from guides on writing requirements: INCOSE Guide to Writing Requirements, ISO/IEC/IEEE 29148,
NASA SE Handbook (appendix C). Every remark is a question, and a person decides.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from importlib import import_module
from pathlib import Path

from validation.page import Answer, Others, Page, page_of
from validation.report import Report

Documents = Others
Rule = Callable[[Page, Others], Answer]


def _name(file: str) -> str:
    prefix, _, gist = file.partition("_")
    return f"{prefix}_{gist.replace('_', '-')}"


RULES: Mapping[str, Rule] = {
    _name(file.stem): import_module(f"{__name__}.{file.stem}").check
    for file in sorted(Path(__file__).parent.glob("[a-z]*.py"))
}


def check(
    name: str,
    text: str,
    rest: Documents,
    notes: Collection[str] | None = None,
    only: Collection[str] = RULES.keys(),
) -> Report:
    """notes: the descriptions of an object, when the document is about it. only: names of the rules."""
    page, others, report = page_of(name, text, notes), rest.clean(), Report()
    for rule, its in RULES.items():
        if rule in only:
            answer = its(page, others)
            report.looks(answer.places, rule)
            for remark in answer.remarks:
                report.question(rule, remark)
    return report
