"""python -m validation.catalog.pack <file.zip>: the scripts with everything they need to run in a browser.

zipfile writes the Russian names of files so that Python in the browser reads them, the zip command does not.
"""

from __future__ import annotations

import sys
from importlib.metadata import files
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from validation.catalog.fixtures import SPECS

ROOT = Path(__file__).parents[2]
# with the metadata: pymorphy3 finds its dictionary by it, and the licenses are there
PACKAGES = ("pymorphy3", "pymorphy3-dicts-ru", "dawg2-python")


def pack(file: Path) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(file, "w", ZIP_DEFLATED) as archive:
        for folder in ("validation", "cases", "generation"):
            for path in sorted((ROOT / folder).rglob("*.py")):
                if "tests" not in path.parts:
                    archive.write(path, path.relative_to(ROOT))
        for path in (ROOT / "validation" / "known_rules.ini", *sorted(SPECS.rglob("*.*"))):
            archive.write(path, path.relative_to(ROOT))
        for package in PACKAGES:
            for installed in files(package) or ():
                if ".." not in installed.parts and installed.suffix != ".pyc":
                    archive.write(str(installed.locate()), str(installed))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m validation.catalog.pack <file.zip>")
    pack(Path(sys.argv[1]))
