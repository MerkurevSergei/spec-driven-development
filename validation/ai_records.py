"""`ai_checks.json` next to `rules.ini`: what an agent said about the descriptions, a record on a line.

The file is written by `python -m validation.ai record`, see validation/ai.py.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from validation.settings import SettingsError

FILE = "ai_checks.json"
OK, BROKEN = RESULTS = ("ok", "broken")


@dataclass(frozen=True)
class Record:
    document: str
    heading: str
    rule: str
    result: str  # one of RESULTS
    reason: str
    fingerprint: str  # of the rule and of the text that the agent has read


def read_records(folder: Path) -> tuple[Record, ...]:
    path = folder / FILE
    if not path.is_file():
        return ()
    try:
        records = tuple(Record(**one) for one in json.loads(path.read_text(encoding="utf-8-sig")))
    except (ValueError, TypeError):  # a conflict of git too
        raise SettingsError(f"{FILE}: файл повреждён, его пишет `python -m validation.ai record`") from None
    for record in records:
        if record.result not in RESULTS or not all(
            isinstance(getattr(record, f.name), str) for f in fields(record)
        ):
            raise SettingsError(f"{FILE}: неверная запись: {record.document}, «{record.heading}»")
    return records


def write_records(folder: Path, records: Sequence[Record]) -> None:
    lines = [json.dumps(asdict(record), ensure_ascii=False) for record in records]
    (folder / FILE).write_text("[\n" + ",\n".join(lines) + "\n]\n", encoding="utf-8", newline="\n")


@contextmanager
def one_writer(folder: Path) -> Iterator[None]:
    """Agents can record at the same time: each one reads the file after the previous one has written it."""
    name = hashlib.sha256(str(folder.resolve()).encode()).hexdigest()
    with open(
        Path(tempfile.gettempdir(), f"spec-validation-{name[:16]}.lock"), "a+b"
    ) as file:  # closed: free again
        file.seek(0)
        if sys.platform == "win32":
            import msvcrt

            while True:  # it gives up after ten seconds, flock waits
                try:
                    msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    continue
        else:
            import fcntl

            fcntl.flock(file, fcntl.LOCK_EX)
        yield
