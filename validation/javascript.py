"""The rules that are written in JavaScript: the site runs them in the page, the commands run them with Node.js."""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Collection
from functools import cache
from importlib.util import find_spec
from pathlib import Path
from threading import Lock
from typing import Any

from validation.report import Note, Report
from validation.settings import SettingsError

FOLDER = Path(__file__).parent / "js"
RULES = frozenset(path.stem for path in (FOLDER / "rules").glob("*.mjs"))
_one_at_a_time = Lock()  # a server can check two texts at once, and an answer has no name of its question


class NodeMissing(SettingsError):
    """There is no Node.js. A command says it and stops, a server goes on without these rules if it wants to."""


def check(text: str, file: str = "", only: Collection[str] = RULES) -> list[Note]:
    """file: path of the document in the specification. only: names of the rules, a text without a file has
    no use for fmt_document-title-matches-file."""
    return [note for note in report(text, file).errors if note.id in only]


def report(text: str, file: str = "", plain: bool = False) -> Report:
    """The remarks and how many places every rule has read. plain: an ordinary text, whatever headings it has."""
    if sys.platform == "emscripten":  # Python in the browser: the page runs these rules without it
        return Report()
    found = Report()
    for rule, answer in _ask({"text": text, "file": file, "plain": plain}).items():
        found.looks(answer["places"], rule)
        for remark in answer["remarks"]:
            found.error(rule, remark)
    return found


def descriptions(text: str, plain: bool = False) -> list[dict[str, Any]]:
    """Headings that need a description: kind, title, description, nested. See js/description.mjs."""
    found: list[dict[str, Any]] = _ask({"text": text, "plain": plain, "descriptions": True})
    return found


def _ask(question: dict[str, Any]) -> Any:
    with _one_at_a_time:
        try:
            node = _node()
            assert node.stdin and node.stdout
            node.stdin.write(json.dumps(question) + "\n")
            node.stdin.flush()
            answer = node.stdout.readline()
        except OSError:  # Windows says «Invalid argument» about a closed pipe
            answer = ""
        if not answer:
            _node.cache_clear()  # the next check starts a new process
            raise RuntimeError("Node.js stopped, its error is above")
    return json.loads(answer)


@cache
def _node() -> subprocess.Popen[str]:
    """One process for all the documents: it stops together with Python, when its input closes."""
    command = [_program(), str(FOLDER / "run.mjs")]
    try:
        return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
    except FileNotFoundError:
        raise NodeMissing("для проверки нужен Node.js 18 или новее: https://nodejs.org") from None


def _program() -> str:
    """Node.js from the package nodejs-wheel-binaries, if a project has it, or the one of the system."""
    package = find_spec("nodejs_wheel")
    if package is None or package.origin is None:
        return "node"
    folder = Path(package.origin).parent
    return str(folder / "node.exe" if sys.platform == "win32" else folder / "bin" / "node")
