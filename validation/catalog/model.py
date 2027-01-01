"""How the catalog is built: a check is a rule, a bad and a good example, and what the script must say."""

from __future__ import annotations

import difflib
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from validation import javascript
from validation.catalog.steps import (
    Others,
    checking,
    everything,
    picking,
    reached,
)
from validation.markdown import table_of
from validation.report import Note, Report
from validation.settings import BY_AI, CASES, CHECK

Words = tuple[str, str]  # title and note of a rule, title and purpose of a group or a section
Run = Callable[[str], Report]
# what a rule is about → the kinds of documents where it works
WHERE = {
    "any": ("text", "object"),
    "object": ("object",),
    "external": ("object",),
    "described": ("object",),  # an entity or an external object
    "change": ("object",),  # a proposed change
}


@dataclass(frozen=True)
class Part:
    """What a reader sees of an example: lines, then a piece of a table."""

    text: list[str] = field(default_factory=list)
    head: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class Example:
    """The bad document must give a remark with the name of the check, the good one must not."""

    good: str  # the whole document given to the script
    bad: str
    run: Run | None = None  # the script; None: "Object", it reads a folder
    underline: str = ""
    shown: tuple[Part, Part] | None = None  # bad and good; None: the lines that differ
    file: str = "{title}.md"  # path of the document in the specification
    bad_file: str = ""  # when the path is what is wrong
    others: Others = ()  # more documents of the specification
    only_heading: bool = (
        False  # a paragraph under a heading is the matter: the page does not show what follows
    )
    with_heading: bool = False  # the page shows the place together with the heading above it
    whole_method: bool = False  # the page shows the method from its heading to the next one


@dataclass(frozen=True)
class Check:
    id: str
    en: Words
    ru: Words
    example: Example
    checked: bool = True  # False: a rule of the standard that no script checks yet
    where: str = ""  # what the rule is about, a key of WHERE; empty: the usual place of its script


class BadExample(Exception):
    """An example does not show its rule."""


def as_json(check: Check) -> dict[str, Any]:
    """Run both examples and describe the check for the site."""
    example = check.example
    if not check.checked:
        return _unchecked(check)

    def about(report: Report) -> list[Note]:
        return [note for note in (*report.errors, *report.questions) if note.id == check.id]

    bad_file, others = example.bad_file or example.file, example.others
    found_by, report, after = (
        CHECK,
        script(example, example.bad, bad_file),
        script(example, example.good),
    )
    if not about(report):
        found_by = CASES
        report, after = (
            picking(example.bad, bad_file, others),
            picking(example.good, example.file, others),
        )
    found, left = about(report), about(after)
    if not found or left:
        raise BadExample(f"{check.id}: the bad example gives {report}, the good one gives {left}")
    return {
        "steps": [CHECK, *reached(example.good, example.file, others)],
        "foundBy": found_by,
        "level": "error" if found[0] in report.errors else "question",
        "message": found[0].text,
        "run": {
            "language": "JavaScript" if check.id in javascript.RULES else "Python",
            **_editor(example),
        },
        **_page(check),
    }


def script(example: Example, text: str, file: str = "") -> Report:
    """What the script of the example says about this text."""
    return example.run(text) if example.run else checking(text, file or example.file, example.others)


def _editor(example: Example) -> dict[str, Any]:
    """What a reader can change and check on the page. The path is there only when it is what is wrong."""
    _, bad, good, _ = fragments(example)
    paths = {"badFile": example.bad_file, "goodFile": example.file} if example.bad_file else {}
    return {
        "bad": bad,
        "good": good,
        "at": _place(bad, good, example.underline),
        **paths,
    }


def _place(bad: str, good: str, underline: str) -> int:
    """Where the underlined words start in the fragment, -1 when they are not there.

    They are looked for in the lines that only the bad example has, first as a whole cell.
    """
    start, usual = 0, good.split("\n")
    changed: list[tuple[int, str]] = []
    same: list[tuple[int, str]] = []
    for line in bad.split("\n"):
        (same if line in usual else changed).append((start, line))
        start += len(line) + 1
    for text in (f"| {underline} |", underline):
        for at, line in changed + same:
            if underline and text in line:
                return at + line.index(text) + text.index(underline)
    return -1


def fragments(example: Example) -> tuple[str, str, str, str]:
    """The text before the place that differs, the place in both documents, the text after it.

    The place is whole paragraphs and tables, with the one above when a document has nothing there.
    """
    if example.bad == example.good:
        return "", example.bad, example.good, ""
    bad, good = example.bad.split("\n"), example.good.split("\n")
    start, end = _common(bad, good), _common(bad[::-1], good[::-1])
    end = min(end, len(bad) - start, len(good) - start)
    if example.only_heading:
        end += 1  # the empty line too
    while not example.only_heading and end and bad[-end].strip():
        end -= 1
    if [line for line in bad if line.strip()] == [line for line in good if line.strip()]:
        start -= 1  # only empty lines differ: the paragraph above them shows the place
    start = _paragraph(bad, start)
    if not all("".join(lines[start : len(lines) - end]).strip() for lines in (bad, good)):
        while start and not bad[start - 1].strip():
            start -= 1
        start = _paragraph(bad, start)
    if example.underline not in "\n".join(bad[start : len(bad) - end]):  # the reader has to see it too
        for at in [n for n, line in enumerate(bad) if example.underline in line][:1]:
            start, end = min(start, at), min(end, len(bad) - at - 1)
    while example.with_heading and start and not bad[start].startswith("#"):
        start -= 1
    kept = good[start : len(good) - end]
    if (
        kept[0].startswith("#")
        and bad[start : len(bad) - end][-len(kept) :] == kept
        and len(kept) < len(bad) - end - start
    ):
        end += len(kept)  # the good one only lacks something: show the part above it, not the next heading
        while start and not bad[start].startswith("#"):
            start -= 1
        if bad[start : len(bad) - end] and good[start : len(good) - end] == []:
            start = next(n for n in range(start - 1, -1, -1) if bad[n].startswith("#"))
    while example.whole_method and not bad[start].startswith("### "):
        start -= 1
    while example.whole_method and end and not bad[-end].startswith(("## ", "### ")):
        end -= 1
    before, after = bad[:start], bad[len(bad) - end :]
    return (
        "".join(f"{line}\n" for line in before),
        "\n".join(bad[start : len(bad) - end]),
        "\n".join(good[start : len(good) - end]),
        "".join(f"\n{line}" for line in after),
    )


def _common(a: list[str], b: list[str]) -> int:
    """How many first lines are the same."""
    return next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def _paragraph(lines: list[str], at: int) -> int:
    """The first line of the paragraph or the table that ends above this line."""
    while at and lines[at - 1].strip():
        at -= 1
    return at


def _unchecked(check: Check) -> dict[str, Any]:
    """A rule without a script. When some script starts to find the bad example, the mark in the catalog is stale."""
    example = check.example
    good = everything(example.good, example.file, example.others)
    found = everything(example.bad, example.bad_file or example.file, example.others) - good
    if found:
        raise BadExample(f"{check.id}: a script already finds it, remove checked=False: {found}")
    if script(example, example.good).errors:
        raise BadExample(f"{check.id}: the good example has errors")
    return {
        "steps": [CHECK] if check.id in BY_AI else [],
        "foundBy": "",
        "level": "ai" if check.id in BY_AI else "unchecked",
        "message": "",
        **_page(check),
    }


def _page(check: Check) -> dict[str, Any]:
    """What a reader sees whether the rule is checked or not."""
    example = check.example
    bad, good = example.shown or difference(example.bad, example.good)
    if not any(example.underline in t for t in [*bad.text, *bad.head, *(c for row in bad.rows for c in row)]):
        raise BadExample(f"{check.id}: «{example.underline}» is not in the shown part {bad}")
    return {
        "id": check.id,
        "en": {"title": check.en[0], "note": check.en[1]},
        "ru": {"title": check.ru[0], "note": check.ru[1]},
        "bad": vars(bad),
        "good": vars(good),
        "mark": example.underline,
    }


def difference(bad: str, good: str) -> tuple[Part, Part]:
    """The lines that differ; a row of a table is shown with its header."""
    a, b = bad.split("\n"), good.split("\n")
    changes = [
        o for o in difflib.SequenceMatcher(None, b, a, autojunk=False).get_opcodes() if o[0] != "equal"
    ]
    good_from, good_to, bad_from, bad_to = (
        changes[0][1],
        changes[-1][2],
        changes[0][3],
        changes[-1][4],
    )
    # a row that continues the column above, or a row that only one side has, needs the row above
    while good_from and _is_row(b[good_from - 1]) and not _is_line(b[good_from - 1]):
        one_side = good_from == good_to or bad_from == bad_to
        if not (one_side or b[good_from].startswith("|  |") or a[bad_from].startswith("|  |")):
            break
        good_from, bad_from = good_from - 1, bad_from - 1
        if not b[good_from].startswith("|  |"):
            break
    return _part(a, bad_from, bad_to), _part(b, good_from, good_to)


def _is_row(line: str) -> bool:
    return line.startswith("|")


def _is_line(line: str) -> bool:
    return bool(re.fullmatch(r"[|\s:-]+", line))


def _part(lines: list[str], start: int, end: int) -> Part:
    if start < end and _is_row(lines[start]):
        head = start
        while head and _is_row(lines[head - 1]):
            head -= 1
        shown = [lines[head], lines[head + 1], *lines[max(start, head + 2) : end]]
        rows = table_of("\n".join(line for line in shown if _is_row(line))) or []
        bare = [[re.sub(r"^\*\*(.+)\*\*$", r"\1", cell) for cell in row] for row in rows]
        return Part(head=bare[0], rows=bare[1:])
    return Part(text=[line for line in lines[start:end] if line.strip()])
