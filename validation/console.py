"""What the commands print is Russian, and Windows writes a redirected output in its own encoding."""

import io
import sys


def use_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
