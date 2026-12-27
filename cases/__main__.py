"""python -m cases <specs folder>: print the cases that the tests will check."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.build import build
from validation.document import read_folder
from validation.spec import SpecError


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or not Path(arguments[0]).is_dir():
        print("usage: python -m cases <specs folder>", file=sys.stderr)
        return 2
    try:
        groups = build(read_folder(Path(arguments[0])))
    except SpecError as error:
        print(f"спецификация: {error}", file=sys.stderr)
        return 1
    for group in groups:
        print(group.title)
        for case in group.cases:
            print("  " + "\n    ".join(case.about))
        print()
    print(f"{sum(len(group.cases) for group in groups)} cases")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
