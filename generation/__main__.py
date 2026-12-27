"""python -m generation <specs folder> <test file>: check the specification, pick the cases, write the tests."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.__main__ import cases_of, explain, is_off
from generation.writer import write
from validation.settings import TESTS, SettingsError, read_settings
from validation.spec import SpecError


def main(arguments: list[str]) -> int:
    if len(arguments) != 2 or not Path(arguments[0]).is_dir():
        print("usage: python -m generation <specs folder> <test file>", file=sys.stderr)
        return 2
    folder = Path(arguments[0])
    try:
        settings = read_settings(folder)
        if is_off(settings, TESTS):
            return 0
        cases = cases_of(folder, TESTS, settings)
    except (SpecError, SettingsError) as error:
        explain(error)
        return 1
    Path(arguments[1]).write_text(write(cases), encoding="utf-8")
    print(f"{arguments[1]}: {sum(len(group.cases) for group in cases)} tests")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
