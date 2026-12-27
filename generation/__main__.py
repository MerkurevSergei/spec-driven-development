"""python -m generation <specs folder> <test file>: check the specification, pick the cases, write the tests."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.build import build
from generation.writer import write
from validation.document import read_folder
from validation.spec import SpecError


def main(arguments: list[str]) -> int:
    if len(arguments) != 2 or not Path(arguments[0]).is_dir():
        print("usage: python -m generation <specs folder> <test file>", file=sys.stderr)
        return 2
    try:
        cases = build(read_folder(Path(arguments[0])))
    except SpecError as error:
        print(f"спецификация: {error}", file=sys.stderr)
        return 1
    Path(arguments[1]).write_text(write(cases), encoding="utf-8")
    print(f"{arguments[1]}: {sum(len(group.cases) for group in cases)} tests")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
