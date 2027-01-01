"""python -m cases <folder or documents>: print the cases that the tests will check."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.build import build
from cases.model import Group
from validation.console import use_utf8
from validation.document import accept, read
from validation.documents import Documents, open_documents
from validation.settings import CASES, FILE, TITLES, SettingsError
from validation.spec import SpecError


def cases_of(documents: Documents, step: str) -> list[Group]:
    """Cases of the documents that this step or the next one works with."""
    silent = documents.at(step)
    parsed = read(documents.as_objects(step))
    objects = accept(parsed, silent)
    return build(objects, {one: silent[file] for one, file in parsed.files.items() if file in silent})


def is_off(documents: Documents, step: str) -> bool:
    """Say that no document has reached the step yet: its command can stand in CI from the first day."""
    if documents.at(step) or not documents.chosen:
        return False
    print(f"Этап «{TITLES[step]}» выключен в {FILE}")
    return True


def explain(error: SpecError | SettingsError) -> None:
    for line in str(error).split("\n"):
        print(f"спецификация: {line}", file=sys.stderr)


def main(arguments: list[str]) -> int:
    if not arguments:
        print("usage: python -m cases <folder or documents>", file=sys.stderr)
        return 2
    try:
        documents = open_documents([Path(argument) for argument in arguments])
        if is_off(documents, CASES):
            return 0
        groups = cases_of(documents, CASES)
    except (SpecError, SettingsError) as error:
        explain(error)
        return 1
    for group in groups:
        print(group.title)
        for case in group.cases:
            print("  " + "\n    ".join(case.about))
        print()
    print(f"{sum(len(group.cases) for group in groups)} cases")
    return 0


if __name__ == "__main__":
    use_utf8()
    sys.exit(main(sys.argv[1:]))
