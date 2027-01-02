"""Markdown of an object document: sections with their tables. Other text is only a description: one paragraph under a heading."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass, field

from validation.report import Place

TITLE = re.compile(r"\A\s*#\s[^\n]*(?:\n|\Z)")
NOT_A_PARAGRAPH = re.compile(
    r"\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~)"
)  # a table, a heading, a list, a code

INDENTED = re.compile(r"^ {1,3}(?=\||#{1,6}\s)")  # Markdown allows them before a table and a heading
IN_PARAGRAPH = re.compile(
    r"\s*(?!1[.)])\d+[.)]\s"
)  # «в версии⏎2. Поиск»: only «1.» starts a list inside a paragraph
LIST_ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s+\S")
RULER = re.compile(r"\s*[-=*_]{3,}\s*$")
ONE_DEFINITION = re.compile(r"\s*\*\*[^*]+\*\*[^—]* — ")  # it stands in a line of its own
OPENS = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)*(`{3,}|~{3,})[^`]*$")  # «- ```» in a list too
ITEM = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)+")

Table = list[list[str]]  # rows of cells, the first row is the header


@dataclass
class Section:
    level: int
    title: str
    tables: list[Table] = field(default_factory=list)
    items: list[Section] = field(default_factory=list)  # «####» inside «###»
    has_note: bool = False  # a paragraph follows the heading
    unread: bool = False  # a row of a table is not here: it has too few or too many cells


def read_sections(text: str, place: Place) -> tuple[str | None, list[Section]]:
    """The title of the document and its sections in one list, items included."""
    title = None
    sections: list[Section] = []
    table: Table | None = None
    just_opened = in_note = False  # nothing after the heading yet; inside the paragraph under it
    under_header = False  # the next line is `|---|`
    for number, line in enumerate(text.splitlines(), 1):
        line_place = place.at(f"строка {number}")
        line = INDENTED.sub("", line)
        is_text = _is_text(line, in_note)
        if is_text and (just_opened or in_note):
            if line.lstrip().startswith("\\#"):
                line_place.error(
                    "fmt_text-in-tables",
                    "знак «\\#» не нужен: описание записывают обычным абзацем сразу под заголовком",
                )
            if re.search(r"\w", re.sub(r"<!--.*?(?:-->|$)", "", line)):  # «—» says nothing
                if sections:  # «fmt_document-description» looks under the title itself
                    sections[-1].has_note = True
            just_opened, in_note = False, True
            continue
        in_note = False
        just_opened = just_opened and not line.strip()
        if line.startswith("|"):
            cells = _cells(line)
            if under_header:
                under_header = False
                if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                    continue
                line_place.error(
                    "fmt_text-in-tables",
                    "под шапкой таблицы нет строки `|---|`: без неё это не таблица",
                )
            if table is None:
                table, under_header = [], True
                if sections:
                    sections[-1].tables.append(table)
                else:
                    place.lost("fmt_one-table-per-part", "таблица до первого раздела")
            table.append(cells)
            continue
        table, under_header = None, False
        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            just_opened = True
            level, name = len(heading.group(1)), heading.group(2).strip()
            if level == 1:
                if title is not None:
                    line_place.error("fmt_heading-levels", f"второй заголовок документа «{name}»")
                else:
                    title = name
            elif level == 4:
                parent = next((s for s in reversed(sections) if s.level < 4), None)
                if parent is None or parent.level == 2:
                    line_place.lost("fmt_heading-levels", f"пункт «{name}» бывает только в подразделе")
                    sections.append(Section(4, name))
                    continue
                item = Section(4, name)
                parent.items.append(item)
                sections.append(item)
            else:
                sections.append(Section(level, name))
        elif line.startswith("#####"):
            line_place.error(
                "fmt_heading-levels",
                f"заголовок «{line.strip()}» — заголовки бывают только «#», «##», «###» и «####»",
            )
        elif line.strip() and (
            title is not None or sections
        ):  # above the title: see «fmt_document-starts-with-title»
            line_place.error(
                "fmt_text-in-tables",
                f"текст вне таблицы «{line.strip()}» — "
                "правило записывают строкой таблицы, описание — одним абзацем сразу под заголовком",
            )
    for section in sections:
        for rows in section.tables:
            section.unread |= _drop_wrong_rows(rows, place.at(section.title))
            section.unread |= _check_empty_cells(rows, place.at(section.title))
    return title, sections


def _is_text(line: str, in_paragraph: bool) -> bool:
    if in_paragraph and IN_PARAGRAPH.match(line):
        return True
    return bool(line.strip()) and not NOT_A_PARAGRAPH.match(line) and not RULER.match(line)


def code_in(lines: Sequence[str]) -> list[bool]:
    """Which lines are a block of code, together with its marks. The same as `linesOf` in js/lines.mjs: both are
    checked with tests/code.json."""
    fence, end = "", 0  # the signs that have opened the block; a line with a smaller indent ends it
    item = 0  # the indent of the text in the last item of a list
    comment, found = False, []
    for line in lines:
        said, indent = line.strip(), _width(line[: len(line) - len(line.lstrip())])
        if fence and said and indent < end:
            fence = ""  # a block ends together with its item
        if fence:
            found.append(True)
            if said.startswith(fence) and not said.strip(fence[0]):
                fence = ""
            continue
        mark, marker = None if comment else OPENS.match(line), ITEM.match(line)
        if said:
            item = _width(marker[0]) if marker else min(item, indent)
        if mark:
            fence, end = mark[1], item
        else:
            comment = _opens_comment(line, comment)
        found.append(bool(mark))
    return found


def _width(spaces: str) -> int:
    return len(spaces.replace("\t", "    "))


def _opens_comment(line: str, comment: bool) -> bool:
    """Is the next line inside «<!-- … -->». A sign in `code` is an example."""
    rest = line if comment else re.sub(r"`[^`]+`", "", line)
    _, sign, after = rest.partition("-->" if comment else "<!--")
    return _opens_comment(after, not comment) if sign else comment


def without_blocks_of_code(text: str) -> str:
    lines = text.split("\n")
    return "\n".join("" if is_code else line for line, is_code in zip(lines, code_in(lines), strict=True))


def tidy(text: str) -> str:
    """The text as a reader sees it: a paragraph or an item of a list is one line, a table has no spaces before it."""
    lines: list[str] = []
    joins = in_list = False  # the next line can continue this one
    given = re.sub("[\u00a0\u202f]", " ", unicodedata.normalize("NFC", text)).split("\n")
    for line, is_code in zip(given, code_in(given), strict=True):
        if is_code:
            lines.append(line)
            joins = False
            continue
        line = INDENTED.sub("", line)
        is_text = _is_text(line, joins and not in_list)
        if joins and is_text and not ONE_DEFINITION.match(line):
            lines[-1] = f"{lines[-1].rstrip()} {line.strip()}"
        else:
            lines.append(line)
        in_list = bool(LIST_ITEM.match(line)) or (in_list and is_text)
        joins = is_text or in_list
    return "\n".join(lines)


def _drop_wrong_rows(table: Table, where: Place) -> bool:
    """A row with too few or too many cells: nobody knows which cell belongs to which column."""
    wrong = [row for row in table[1:] if len(row) != len(table[0])]
    for row in wrong:
        where.lost(
            "fmt_table-full-rows",
            f"строка «{row[0]}»: колонок {len(row)}, а в шапке {len(table[0])}",
        )
        table.remove(row)
    return bool(wrong)


def _check_empty_cells(table: Table, where: Place) -> bool:
    """A row without a name is dropped: nothing can refer to it."""
    if not all(table[0]):
        where.error("fmt_table-no-empty-cells", f"в шапке «{' | '.join(table[0])}» пустая ячейка")
    nameless = [row for row in table[1:] if not row[0]]
    for row in nameless:
        where.lost("fmt_table-no-empty-cells", f"в строке «{' | '.join(row)}» пуста первая ячейка")
        table.remove(row)
    for row in table[1:]:
        for name, cell in zip(header(table), row, strict=True):
            if not cell:
                where.error("fmt_table-no-empty-cells", f"строка «{row[0]}»: пуста ячейка «{name}»")
            elif cell in ("-", "–"):
                text = f"строка «{row[0]}»: в ячейке «{name}» стоит «{cell}», а нужно тире «—»"
                where.error("fmt_table-no-empty-cells", text)
    return bool(nameless)


def header(table: Table) -> list[str]:
    return [without_links(cell) for cell in table[0]]


def without_links(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).strip()


def _cells(line: str) -> list[str]:
    body = line.strip().removeprefix("|").removesuffix("|")
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", body)]


def table_of(block: str) -> list[list[str]] | None:
    """Cells of a Markdown table without the `---` row; None if it is not a table. `|` inside code and `\\|` do not split a cell."""
    lines = block.split("\n")
    if len(lines) < 2 or not all(line.startswith("|") for line in lines):
        return None
    rows = []
    for line in lines:
        cells, code = [""], False
        for char in re.findall(r"\\\||.", line.strip().removeprefix("|").removesuffix("|")):
            code ^= char == "`"
            if char == "\\|":
                cells[-1] += "|"
            elif char == "|" and not code:
                cells.append("")
            else:
                cells[-1] += char
        rows.append([c.strip() for c in cells])
    if not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
        return None
    return [rows[0], *rows[2:]]


def without_title(text: str) -> str:
    """The title «# Имя» is the name of the document, not a sentence."""
    return TITLE.sub("", text)
