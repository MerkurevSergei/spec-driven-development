"""How an example of the document of an object is made: a correct document and one place that changes."""

from __future__ import annotations

from validation.catalog.fixtures import TASK
from validation.catalog.model import Example, Part
from validation.catalog.steps import Others
from validation.markdown import table_of

DECISIONS = "| Правило | Условие | Действия | Ответ |"
FIELDS = "| Имя | Описание | Тип | Ограничение |"

# a second object, for the examples about two documents
CASE = """# Дело

Короткая запись о задаче.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Текст | Что записано | Строка(100) | — |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Сущность |
| Модуль | `код/дело.py` |
"""

# a task with a nested type
TECHNICAL_HEAD = "## Техническое соответствие"
PART = """### Часть

Кусок задачи.

#### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Готово | Сколько сделано | Число(3) | — |
| Всего | Размер части | Число(3) | — |

#### Инварианты

| Правило | Условие | Ошибка |
|---|---|---|
| НеБольшеВсего | Готово ≤ Всего | — |

"""
WITH_PART = TASK.replace(TECHNICAL_HEAD, PART + TECHNICAL_HEAD)


def change(
    *,
    good: str,
    bad: str,
    underline: str = "",
    shown: tuple[Part, Part] | None = None,
    base: str = TASK,
    file: str = "{title}.md",
    bad_file: str = "",
    others: Others = (),
    only_heading: bool = False,
    with_heading: bool = False,
    whole_method: bool = False,
) -> Example:
    """One place of the correct document changes from good to bad. The rest of the specification is the example."""
    assert good in base, good
    if base is TASK and file == "{title}.md":
        file = "Задача.md"  # also when the title is what changes

    return Example(
        good=base,
        bad=base.replace(good, bad, 1),
        underline=underline,
        shown=shown,
        file=file,
        bad_file=bad_file,
        others=others,
        only_heading=only_heading,
        with_heading=with_heading,
        whole_method=whole_method,
    )


def add(after: str, text: str, base: str = TASK) -> str:
    """The correct document with one more place."""
    assert after in base, after
    return base.replace(after, after + text, 1)


def decisions(*rows: str) -> Part:
    """An example that shows several rows of a table of decisions."""
    head, *cells = table_of("\n".join([DECISIONS, "|---|---|---|---|", *rows])) or [[]]
    return Part(head=head, rows=cells)


def lines(text: str) -> Part:
    """An example that is not one table: its lines as they are."""
    return Part(text=text.split("\n"))
