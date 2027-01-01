"""python -m generation <folder or documents> <test file>: check the documents, pick the cases, write the tests."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.__main__ import cases_of, explain, is_off
from generation.writer import write
from validation.console import use_utf8
from validation.documents import open_documents
from validation.settings import TESTS, SettingsError
from validation.spec import SpecError


def main(arguments: list[str]) -> int:
    if len(arguments) < 2 or not arguments[-1].endswith(".py"):
        print("usage: python -m generation <folder or documents> <test file .py>", file=sys.stderr)
        return 2
    *paths, tests = map(Path, arguments)
    try:
        documents = open_documents(paths)
        if is_off(documents, TESTS):
            return 0
        cases = cases_of(documents, TESTS)
    except (SpecError, SettingsError) as error:
        explain(error)
        return 1
    tests.write_text(write(cases), encoding="utf-8")
    print(f"{tests}: {sum(len(group.cases) for group in cases)} tests")
    return 0


if __name__ == "__main__":
    use_utf8()
    sys.exit(main(sys.argv[1:]))
