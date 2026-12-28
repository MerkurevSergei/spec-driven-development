"""The rules that are written in JavaScript: the site runs them in the page, the commands run them with Node.js."""

from __future__ import annotations

import json
import subprocess
import sys
from functools import cache
from pathlib import Path

from validation.report import Note

FOLDER = Path(__file__).parent / "js"
RULES = frozenset(path.stem for path in (FOLDER / "rules").glob("*.mjs"))


def check(text: str, file: str) -> list[Note]:
    """file: path of the document in the specification."""
    if sys.platform == "emscripten":  # Python in the browser: the page runs these rules without it
        return []
    node = _node()
    assert node.stdin and node.stdout
    node.stdin.write(json.dumps({"text": text, "file": file}) + "\n")
    node.stdin.flush()
    answer = node.stdout.readline()
    if not answer:
        raise RuntimeError("Node.js stopped, its error is above")
    return [Note(id, said) for id, said in json.loads(answer)]


@cache
def _node() -> subprocess.Popen[str]:
    """One process for all the documents: it stops together with Python, when its input closes."""
    command = ["node", str(FOLDER / "run.mjs")]
    try:
        return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit("для проверки нужен Node.js 18 или новее: https://nodejs.org") from None
