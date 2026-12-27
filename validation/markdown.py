"""Markdown of an object document: sections with their tables. No other text is allowed."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from validation.spec import SpecError

Table = list[list[str]]  # rows of cells, the first row is the header


@dataclass
class Section:
    level: int
    title: str
    tables: list[Table] = field(default_factory=list)
    items: list[Section] = field(default_factory=list)  # «####» inside «###»
    has_purpose: bool = False  # the first line after the title is a comment «\# …»


def read_sections(text: str, file: str) -> tuple[str, list[Section]]:
    """The title of the document and its sections in one list, items included."""
    title = None
    has_purpose = False
    sections: list[Section] = []
    table: Table | None = None
    just_opened: Section | None = None  # no line after its title yet
    for number, line in enumerate(text.splitlines(), 1):
        if just_opened is not None and line.strip():
            just_opened.has_purpose = line.startswith("\\#")
            just_opened = None
        if title is not None and not sections and line.strip() and not has_purpose:
            if not line.startswith("\\#"):
                raise SpecError(
                    f"{file}: после заголовка ожидается комментарий о назначении (строка «\\# …»)"
                )
            has_purpose = True
            continue
        if line.startswith("|"):
            cells = _cells(line)
            if all(re.fullmatch(r":?-+:?", cell) for cell in cells if cell):
                continue  # the line under the header
            if table is None:
                table = []
                if not sections:
                    raise SpecError(f"{file}: таблица до первого раздела")
                sections[-1].tables.append(table)
            table.append(cells)
            continue
        table = None
        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            level, name = len(heading.group(1)), heading.group(2).strip()
            if level == 1:
                title = name
            elif level == 4:
                parent = next((s for s in reversed(sections) if s.level < 4), None)
                if parent is None or parent.level == 2:
                    raise SpecError(f"{file}, строка {number}: пункт «{name}» бывает только в подразделе")
                item = Section(4, name)
                parent.items.append(item)
                sections.append(item)
            else:
                just_opened = Section(level, name)
                sections.append(just_opened)
        elif line.startswith("#####"):
            raise SpecError(
                f"{file}, строка {number}: заголовок «{line.strip()}» — "
                "заголовки бывают только «#», «##», «###» и «####»"
            )
        elif line.strip() and not line.startswith("\\#"):
            raise SpecError(
                f"{file}, строка {number}: текст вне таблицы «{line.strip()}» — "
                "правило пишется строкой таблицы, пояснение — комментарием «\\# …»"
            )
    if title is None:
        raise SpecError(f"{file}: нет заголовка документа")
    if not has_purpose:
        raise SpecError(f"{file}: нет комментария о назначении после заголовка")
    for section in sections:
        for rows in section.tables:
            _check_cells(rows, f"{file}: {section.title}")
    return title, sections


def _check_cells(table: Table, where: str) -> None:
    for row in table[1:]:
        if len(row) != len(table[0]):
            raise SpecError(f"{where}: строка «{row[0]}»: колонок {len(row)}, а в шапке {len(table[0])}")


def header(table: Table) -> list[str]:
    return [without_links(cell) for cell in table[0]]


def without_links(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).strip()


def _cells(line: str) -> list[str]:
    body = line.strip().removeprefix("|").removesuffix("|")
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", body)]
