"""python -m cases <specs folder>: print the cases that the tests will check."""

from __future__ import annotations

import sys
from pathlib import Path

from cases.build import build
from cases.model import Group
from validation.document import accept, read_folder
from validation.settings import CASES, FILE, TITLES, Settings, SettingsError, read_settings
from validation.spec import SpecError


def cases_of(folder: Path, step: str, settings: Settings) -> list[Group]:
    """Cases of the specification, for this step or for the next one."""
    silent = settings.silent(step)
    objects = accept(*read_folder(folder), silent)
    try:
        return build(objects, silent)
    except SpecError as error:
        name = f" [{error.id}]" if error.id else ""
        off = " (правило выключено, но без этого места дальше не пойти)" if error.id in silent else ""
        raise SpecError(f"{error}{name}{off}", error.id) from None


def is_off(settings: Settings, step: str) -> bool:
    """Say that the project has not reached the step yet: its command can stand in CI from the first day."""
    if settings.runs(step):
        return False
    print(f"Этап «{TITLES[step]}» выключен в {FILE}")
    return True


def explain(error: SpecError | SettingsError) -> None:
    for line in str(error).split("\n"):
        print(f"спецификация: {line}", file=sys.stderr)


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or not Path(arguments[0]).is_dir():
        print("usage: python -m cases <specs folder>", file=sys.stderr)
        return 2
    folder = Path(arguments[0])
    try:
        settings = read_settings(folder)
        if is_off(settings, CASES):
            return 0
        groups = cases_of(folder, CASES, settings)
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
    sys.exit(main(sys.argv[1:]))
