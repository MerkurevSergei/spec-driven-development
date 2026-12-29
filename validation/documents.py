"""What a command works with: the documents that it names, the settings of each one and the rest of the folder.

The rest is only read: a document can use the names of another one, but its mistakes are not shown.
"""

from __future__ import annotations

import os
import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from validation.document import INTEGRATIONS, PROPOSED
from validation.settings import CHECK, FILE, Settings, SettingsError, read_settings

ALGORITHM = re.compile(r"^\*\*Вход:\*\*[ \t]*$", re.MULTILINE)
OBJECT = re.compile(r"^##[^\S\n]+Техническое соответствие[^\S\n]*$", re.MULTILINE)
CODE = re.compile(r"^ *(`{3,}|~{3,})[^`\n]*\n.*?(?:^ *\1[`~]*[ \t]*$|\Z)", re.MULTILINE | re.DOTALL)


@dataclass(frozen=True)
class Documents:
    texts: dict[str, str]  # every document of the folder: path → text
    chosen: list[str]  # paths from the command
    settings: Settings
    proposed: dict[str, str] = field(default_factory=dict)  # changes that are not in force: path → text

    def at(self, step: str) -> dict[str, frozenset[str]]:
        """Documents that the step works with → rules that say nothing. Algorithms have only the check."""
        rules = {path: self.settings.of(path) for path in self.chosen}
        return {
            path: its.silent(step)
            for path, its in rules.items()
            if its.runs(step) and (step == CHECK or not self.is_algorithm(path))
        }

    def is_algorithm(self, path: str) -> bool:
        return bool(ALGORITHM.search(self._text(path))) and not self.is_object(path)

    def is_object(self, path: str) -> bool:
        return bool(OBJECT.search(self._text(path)))

    def _text(self, path: str) -> str:
        """Without blocks of code: an example inside them says nothing about the document."""
        return CODE.sub("", self.texts[path] if path in self.texts else self.proposed[path])

    def has_objects(self) -> bool:
        return any(self.is_object(path) and self.settings.of(path).runs(CHECK) for path in self.texts)

    def as_objects(self, step: str) -> dict[str, str]:
        """Texts for the reader of objects. Documents of the step go first: a repeat is a mistake of the other one."""
        first = [path for path in self.at(step) if not self.is_algorithm(path)]
        rest = [path for path in self.texts if path not in first and self.is_object(path)]
        return {path: self.texts[path] for path in (*first, *rest)}


def open_documents(paths: Sequence[Path]) -> Documents:
    """paths: folders and documents of one specification."""
    for path in paths:
        if not path.is_dir() and not (path.is_file() and path.suffix == ".md"):
            raise SettingsError(f"{path}: нет такой папки или документа .md")
    full = [path.resolve() for path in paths]
    root = _root(full)
    found = {path.relative_to(root): _read(path, root) for path in sorted(root.rglob("*.md"))}
    texts = {path.as_posix(): text for path, text in found.items() if PROPOSED not in path.parts[:-1]}
    changes = {path.as_posix(): text for path, text in found.items() if PROPOSED in path.parts[:-1]}

    def is_chosen(name: str) -> bool:
        return any(path in (root / name, *(root / name).parents) for path in full)

    chosen = [name for name in texts if is_chosen(name)]
    proposed = {name: text for name, text in changes.items() if is_chosen(name)}
    for given, path in zip(paths, full):
        if path.is_file() and path.relative_to(root).as_posix() not in chosen:
            raise SettingsError(f"{given}: документы из папки «{PROPOSED}» проверяются только всей папкой")
    # a section for all the proposed changes stays when the last of them is done
    settings = read_settings(root, [*texts, *changes, f"{PROPOSED}/*.md"])
    return Documents(texts, chosen, settings, proposed)


def _read(path: Path, root: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise SettingsError(f"{path.relative_to(root).as_posix()}: файл не в кодировке UTF-8") from None


def _root(paths: list[Path]) -> Path:
    """The folder with `rules.ini`: this one or the nearest above, inside the repository."""
    folders = [path if path.is_dir() else path.parent for path in paths]
    found = {_with_settings(folder) for folder in folders}
    if len(found) > 1:
        raise SettingsError(f"у документов разные {FILE}: проверьте их отдельными командами")
    root = found.pop()
    if root is not None:
        return root
    common = Path(os.path.commonpath(folders))
    for folder in (common, *common.parents):
        if folder.name in (
            INTEGRATIONS,
            PROPOSED,
        ):  # these are parts of a specification
            return folder.parent
    return common


def _with_settings(folder: Path) -> Path | None:
    for one in (folder, *folder.parents):
        if (one / FILE).is_file():
            return one
        if (one / ".git").exists():
            break
    return None
