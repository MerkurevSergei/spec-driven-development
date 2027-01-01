"""Checks of the document of an object as a whole: sections, text, links, the technical part."""

from __future__ import annotations

from validation import javascript, wording
from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Example, Part
from validation.catalog.object_example import (
    CASE,
    DECISIONS,
    WITH_PART,
    add,
    change,
    lines,
)
from validation.report import Report

LINES = TASK.split("\n")
DESCRIPTION = next(line for line in LINES[1:] if line)
CLOSE_DESCRIPTION = LINES[LINES.index("### Закрыть()") + 2]
STATUS_DESCRIPTION = LINES[LINES.index("### СтатусЗадачи") + 2]
GUARD = next(line for line in LINES if line.startswith("| ЗакрытиеЗакрытой"))
CLOSE = next(line for line in LINES if line.startswith("| Закрытие |"))
MODULE = next(line for line in LINES if line.startswith("| Модуль"))
TECHNICAL = TASK[TASK.index("## Техническое соответствие") :]


MAIL = """# Журнал

Служба записи событий.

## Методы

### Записать(Текст: Строка(200))

Записать событие в журнал.

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Внешний объект |
| Модуль | `код/интеграции/журнал.py` |
"""
OUTSIDE = "Интеграции/{title}.md"

CHANGE = """# Срок

Другой текст ответа.

## [Задача: Закрыть()](../Задача.md#Закрыть())

| Изменение | Правило | Условие | Действия | Ответ |
|---|---|---|---|---|
| Изменить | ЗакрытиеЗакрытой | Статус = Закрыта | — | Ошибка «Задачу закрыли раньше» |
"""
PROPOSED = "предлагаемые-изменения/срок.md"
CHANGE_ROW = CHANGE.split("\n")[-2] + "\n"
CURRENT_ROW = "| Изменить | ЗакрытиеЗакрытой | Статус ≠ Открыта | — | Ошибка «Задача уже закрыта» |\n"
MOVED = "| Удалить | Закрытие | — | Статус := Закрыта; ДатаЗакрытия := Сейчас | — |\n"

IMPORTANCE = """
### Важность

Ступени важности.

| Имя | Описание |
|---|---|
| Высокая | Сделать сегодня |
"""
TWO_LISTS = add("| Закрыта | Сделана, конечное состояние |\n", IMPORTANCE)
CLOSED = "| Закрытая | Статус = Закрыта | — | Ошибка «Задача в архиве» |"
GUARDED = add(
    "### ПовыситьПриоритет()\n\nПовысить приоритет на 1. Охранной строки нет: если приоритет уже 5, метод отвечает ошибкой по ограничению реквизита.\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n",
    CLOSED + "\n",
)
EXAMPLES = "| Правило | Реквизиты | Параметры |\n|---|---|---|\n| Шаг | — | {N: 5} |"

DELIVERY = """# Порядок доставки

Устанавливает сроки и условия доставки заказов.

## Сроки доставки

### Доставка по городу

Курьер доставляет заказ в день оплаты.
"""


def check_text(text: str) -> Report:
    """A plain text with nothing next to it."""
    title = text.split("\n")[0].removeprefix("# ")
    report = wording.check(title, text, wording.Documents())
    for note in javascript.check(text, f"{title}.md"):
        report.error(note.id, note.text)
    return report


CHECKS = [
    Check(
        "fmt_document-starts-with-title",
        where="any",
        en=(
            "The document starts with a title",
            "The first line of the document is `# Заголовок документа` (title of the document).",
        ),
        ru=(
            "Документ начинается с заголовка",
            "Первая строка документа — `# Заголовок документа`.",
        ),
        example=change(
            good="# Задача\n\n",
            bad="",
            underline="Дело, которое",
            shown=(
                Part(
                    [
                        DESCRIPTION,
                        "## Реквизиты и инварианты",
                    ]
                ),
                Part(
                    [
                        "# Задача",
                        DESCRIPTION,
                        "## Реквизиты и инварианты",
                    ]
                ),
            ),
        ),
    ),
    Check(
        "fmt_document-title-matches-file",
        where="any",
        en=(
            "The name in the title matches the file name without its extension",
            "One document describes one subject. A document with the title `# Название` (name) is in the file `Название.md`.",
        ),
        ru=(
            "Название из заголовка совпадает с именем файла без расширения",
            "Один документ описывает один предмет. Документ с заголовком `# Название` лежит в файле `Название.md`.",
        ),
        example=change(
            good="# Задача\n",
            bad="# Поручение\n",
            underline="Поручение",
            bad_file="Задача.md",  # the page shows the path: the rule is about it too
        ),
    ),
    Check(
        "fmt_document-description",
        where="any",
        en=(
            "A document has a description under the title",
            "The description is the paragraph right under the title of the document. Only pictures, comments, and a line of links may stand before it.",
        ),
        ru=(
            "Под заголовком документа указано описание",
            "Описание — абзац сразу под заголовком документа. Перед описанием допустимы только рисунки, комментарии и строка из ссылок.",
        ),
        example=change(
            good=DESCRIPTION + "\n\n",
            bad="",
            underline="# Задача",
            only_heading=True,
            shown=(
                Part(["# Задача"]),
                Part(
                    [
                        "# Задача",
                        DESCRIPTION,
                    ]
                ),
            ),
        ),
    ),
    Check(
        "fmt_document-description-states-purpose",
        where="any",
        en=(
            "The description of a document states the subject and the purpose",
            "The description of a document gives its subject and its purpose: what the document is about, and what the subject or the document is for.",
        ),
        ru=(
            "В описании документа указаны предмет и назначение",
            "Описание документа содержит сведения о предмете и назначении: чему посвящён документ и для чего служит предмет или документ.",
        ),
        example=Example(
            run=check_text,
            good="# Зоны доставки\n\nКоды зон доставки, по которым оператор рассчитывает стоимость доставки.\n",
            bad="# Зоны доставки\n\nКоды зон доставки по городам.\n",
            with_heading=True,
            shown=(
                Part(["# Зоны доставки", "Коды зон доставки по городам."]),
                Part(
                    [
                        "# Зоны доставки",
                        "Коды зон доставки, по которым оператор рассчитывает стоимость доставки.",
                    ]
                ),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_section-description",
        where="any",
        en=(
            "A section with subsections has a description under the heading",
            "The description is the paragraph right under the heading of the section, before the heading of the first subsection. The rule works for every heading from the second level down that has nested headings. The document of an entity or of an external object is an exception: the standard says what each section holds.",
        ),
        ru=(
            "Под заголовком раздела с подразделами указано описание",
            "Описание — абзац сразу под заголовком раздела, перед заголовком первого подраздела. Правило действует для каждого заголовка со второго уровня, который содержит вложенные заголовки. Исключение — документ сущности или внешнего объекта: стандарт определяет содержание каждого раздела.",
        ),
        example=Example(
            run=check_text,
            good=DELIVERY.replace(
                "## Сроки доставки\n", "## Сроки доставки\n\nВремя от оплаты заказа до вручения покупателю.\n"
            ),
            bad=DELIVERY,
            underline="## Сроки доставки",
            shown=(
                Part(["## Сроки доставки", "### Доставка по городу"]),
                Part(
                    [
                        "## Сроки доставки",
                        "Время от оплаты заказа до вручения покупателю.",
                        "### Доставка по городу",
                    ]
                ),
            ),
        ),
    ),
    Check(
        "fmt_description-fits-heading",
        where="any",
        en=(
            "The description fits the kind of its heading",
            "The description is the paragraph right under a heading. What it says depends on the kind of the heading. The table has the requirement for each kind.",
        ),
        ru=(
            "Содержание описания соответствует виду заголовка",
            "Описание — абзац сразу под заголовком. Содержание описания зависит от вида заголовка. Требование для каждого вида указано в таблице.",
        ),
        example=change(
            good=CLOSE_DESCRIPTION,
            bad="Дата закрытия задачи.",
            underline="Дата закрытия",
            with_heading=True,
            shown=(
                Part(["### Закрыть()", "Дата закрытия задачи."]),
                Part(["### Закрыть()", CLOSE_DESCRIPTION]),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_description-without-heading",
        where="any",
        en=(
            "The description does not start with the name from the heading",
            "The heading already gives the name. The rule is about the description of the document, of a type, of a method, and of every part with nested headings. Whole words are compared, capital letters do not matter: the name `СтатусЗадачи` is the same as the words «Статус задачи» (status of a task). The description of a method may start with the name of the action: “Закрыть задачу” (close the task) under the heading `Закрыть()` (close), but not with the name of the method: “Закрыть() меняет статус” (Close() changes the status).",
        ),
        ru=(
            "Описание не начинается с названия из заголовка",
            "Название уже указано в заголовке. Правило действует для описания документа, типа, метода и каждой части с вложенными заголовками. Сравниваются целые слова без учёта регистра: название `СтатусЗадачи` совпадает со словами «Статус задачи». Описание метода допускается начинать с названия действия, например «Закрыть задачу» под заголовком `Закрыть()`, но не с имени метода: «Закрыть() меняет статус».",
        ),
        example=change(
            good=DESCRIPTION,
            bad="Задача — дело, которое пользователь записывает в список для контроля выполнения.",
            underline="Задача —",
            with_heading=True,
            shown=(
                Part(
                    [
                        "# Задача",
                        "Задача — дело, которое пользователь записывает в список для контроля выполнения.",
                    ]
                ),
                Part(["# Задача", DESCRIPTION]),
            ),
        ),
    ),
    Check(
        "fmt_no-repeated-empty-lines",
        where="any",
        en=(
            "Empty lines do not repeat",
            "One empty line stands between the parts of a document.",
        ),
        ru=(
            "Пустые строки не повторяются подряд",
            "Между частями документа стоит одна пустая строка.",
        ),
        example=change(
            good=f"# Задача\n\n{DESCRIPTION}\n\n",
            bad=f"# Задача\n\n\n\n{DESCRIPTION}\n\n",
            shown=(
                Part(["# Задача", "", "", "", DESCRIPTION]),
                Part(["# Задача", "", DESCRIPTION]),
            ),
        ),
    ),
    Check(
        "fmt_type-description",
        en=(
            "A type has a description under the heading",
            "The description is the paragraph right under the heading of the type, before the table and the items.",
        ),
        ru=(
            "Под заголовком типа указано описание",
            "Описание — абзац сразу под заголовком типа, перед таблицей и пунктами.",
        ),
        example=change(
            good=f"### СтатусЗадачи\n\n{STATUS_DESCRIPTION}\n\n",
            bad="### СтатусЗадачи\n\n",
            underline="### СтатусЗадачи",
            only_heading=True,
            shown=(
                Part(["### СтатусЗадачи"]),
                Part(["### СтатусЗадачи", STATUS_DESCRIPTION]),
            ),
        ),
    ),
    Check(
        "fmt_method-description",
        en=(
            "A method has a description under the heading",
            "The description is the paragraph right under the heading of the method, before the table and the items.",
        ),
        ru=(
            "Под заголовком метода указано описание",
            "Описание — абзац сразу под заголовком метода, перед таблицей и пунктами.",
        ),
        example=change(
            good=f"### Закрыть()\n\n{CLOSE_DESCRIPTION}\n\n",
            bad="### Закрыть()\n\n",
            underline="### Закрыть()",
            only_heading=True,
            shown=(
                Part(["### Закрыть()"]),
                Part(["### Закрыть()", CLOSE_DESCRIPTION]),
            ),
        ),
    ),
    Check(
        "fmt_known-sections",
        en=(
            "The names of sections follow the standard",
            "The document of an entity or of an external object has only the sections from the table. The document of an external object has no section `Реквизиты и инварианты` (fields and invariants).",
        ),
        ru=(
            "Названия разделов соответствуют стандарту",
            "Документ сущности или внешнего объекта содержит только разделы из таблицы. В документе внешнего объекта нет раздела `Реквизиты и инварианты`.",
        ),
        example=change(
            good="## Методы",
            bad="## Поведение",
            underline="Поведение",
        ),
    ),
    Check(
        "fmt_section-order",
        en=(
            "The order of sections follows the standard",
            "The order: «Реквизиты и инварианты» (fields and invariants), «Методы» (methods), «Типы и перечисления» (types and enums), «Техническое соответствие» (technical part).",
        ),
        ru=(
            "Порядок разделов соответствует стандарту",
            "Порядок: «Реквизиты и инварианты», «Методы», «Типы и перечисления», «Техническое соответствие».",
        ),
        example=Example(
            file="Задача.md",
            good=TASK,
            bad=TASK.replace(TECHNICAL, "").replace("## Методы", TECHNICAL.rstrip() + "\n\n## Методы", 1),
            underline="## Техническое соответствие",
            shown=(
                Part(
                    [
                        "## Реквизиты и инварианты",
                        "## Техническое соответствие",
                        "## Методы",
                        "## Типы и перечисления",
                    ]
                ),
                Part(
                    [
                        "## Реквизиты и инварианты",
                        "## Методы",
                        "## Типы и перечисления",
                        "## Техническое соответствие",
                    ]
                ),
            ),
        ),
    ),
    Check(
        "fmt_required-sections",
        en=(
            "The document has the required sections",
            "The kind of the document decides which sections are required.",
        ),
        ru=(
            "Документ содержит обязательные разделы",
            "Состав обязательных разделов зависит от вида документа.",
        ),
        example=change(
            good=TECHNICAL,
            bad="",
            shown=(
                Part(["## Методы", "## Типы и перечисления"]),
                Part(
                    [
                        "## Методы",
                        "## Типы и перечисления",
                        "## Техническое соответствие",
                    ]
                ),
            ),
        ),
    ),
    Check(
        "model_module-is-named",
        en=(
            "The module file is given",
            "The tests look for the class with the name of the object in this file, for example `Задача` (task). The names of the tests start with `test_Задача_`.",
        ),
        ru=(
            "Указан файл модуля",
            "В этом файле тесты ищут класс с названием объекта, например `Задача`. Имена тестов начинаются с `test_Задача_`.",
        ),
        example=change(
            good=MODULE + "\n",
            bad="",
            shown=(
                Part(head=["Свойство", "Значение"], rows=[["Вид", "Сущность"]]),
                Part(
                    head=["Свойство", "Значение"],
                    rows=[["Вид", "Сущность"], ["Модуль", "`код/задача.py`"]],
                ),
            ),
        ),
    ),
    Check(
        "fmt_table-full-rows",
        en=(
            "A row has as many cells as the table has columns",
            "The value “Closed” has no description.",
        ),
        ru=(
            "Число ячеек в строке равно числу колонок",
            "У значения «Закрыта» нет описания.",
        ),
        example=change(
            good="| Закрыта | Сделана, конечное состояние |",
            bad="| Закрыта |",
            underline="Закрыта",
        ),
    ),
    Check(
        "fmt_table-no-empty-cells",
        en=(
            "A table has no empty cells",
            "If there is no value, the cell holds a dash: `—`. An empty cell can mean an omission.",
        ),
        ru=(
            "В таблице нет пустых ячеек",
            "Если значения нет, в ячейке ставят тире: `—`. Пустая ячейка может означать пропуск.",
        ),
        example=change(
            good="| Адрес | Куда слать уведомление | Строка(100) | — |",
            bad="| Адрес | Куда слать уведомление | Строка(100) |  |",
        ),
    ),
    Check(
        "model_object-described-once",
        en=(
            "An object is described once",
            "The specification is every `.md` file in its folder and in the subfolders. Files of the folder `предлагаемые-изменения/` (proposed changes) are not a part of it. The name of an object from the title `# Название` (name) does not repeat in the specification.",
        ),
        ru=(
            "Объект описан один раз",
            "Спецификация — это каждый файл `.md` в папке спецификации и во вложенных папках. Файлы из папки `предлагаемые-изменения/` в спецификацию не входят. Название объекта из заголовка `# Название` в спецификации не повторяется.",
        ),
        example=change(
            good="# Дело\n",
            bad="# Задача\n",
            underline="Задача",
            base=CASE,
            file="Архив/{title}.md",
        ),
    ),
    Check(
        "fmt_text-in-tables",
        en=(
            "Text is allowed only under a heading, as one paragraph",
            "The paragraph right under a heading is a description. The facts about an object go into tables. The generator skips descriptions, so a description has no rules.",
        ),
        ru=(
            "Текст допускается только под заголовком, одним абзацем",
            "Абзац сразу под заголовком — описание. Сведения об объекте записывают в таблицах. Генератор пропускает описания, поэтому правила в описаниях не записывают.",
        ),
        example=change(
            good=f"{GUARD}\n{CLOSE}\n",
            bad=f"{GUARD}\n{CLOSE}\n\nЗадачу закрывают один раз.\n",
            underline="Задачу закрывают один раз.",
            shown=(
                lines(f"{DECISIONS}\n|---|---|---|---|\n{GUARD}\n{CLOSE}\n\nЗадачу закрывают один раз."),
                lines(f"{DECISIONS}\n|---|---|---|---|\n{GUARD}\n{CLOSE}"),
            ),
        ),
    ),
    Check(
        "fmt_heading-levels",
        en=(
            "A document has at most four levels of headings",
            "The level of a heading decides which part of the document it opens. The fifth level has no part. A document has one heading of the first level. An item stands only inside a subsection.",
        ),
        ru=(
            "В документе не больше четырёх уровней заголовков",
            "Уровень заголовка определяет часть документа. Для пятого уровня часть не предусмотрена. Заголовок первого уровня в документе один. Пункт находится только внутри подраздела.",
        ),
        example=change(
            good="#### Примеры\n",
            bad="##### Проверка\n\n#### Примеры\n",
            underline="##### Проверка",
        ),
    ),
    Check(
        "fmt_known-subsections",
        en=(
            "The names of subsections follow the standard",
            "A section has only the subsections from the table.",
        ),
        ru=(
            "Названия подразделов соответствуют стандарту",
            "Раздел содержит только подразделы из таблицы.",
        ),
        example=change(
            good="## Реквизиты и инварианты",
            bad="### Заметки\n\nЗаметки к задаче.\n\n## Реквизиты и инварианты",
            underline="### Заметки",
        ),
    ),
    Check(
        "fmt_one-table-per-part",
        en=(
            "Every part has at most one table",
            "A part of the document with a table has no smaller parts. Besides a table and smaller parts only a description is allowed. A second table needs its own heading. The sections “Методы” (methods) and “Типы и перечисления” (types and enums) have at least one subsection.",
        ),
        ru=(
            "В каждой части не больше одной таблицы",
            "Часть документа с таблицей не содержит вложенных частей. Кроме таблицы и вложенных частей допустимо только описание. Для второй таблицы нужен отдельный заголовок. Разделы «Методы» и «Типы и перечисления» содержат не меньше одного подраздела.",
        ),
        example=change(
            good=IMPORTANCE,
            bad=IMPORTANCE.replace("### Важность\n\nСтупени важности.\n\n", ""),
            underline="| Высокая | Сделать сегодня |",
            base=TWO_LISTS,
            shown=(
                lines(
                    "### СтатусЗадачи\n| Имя | Описание |\n| Закрыта | Сделана, конечное состояние |\n\n| Имя | Описание |\n| Высокая | Сделать сегодня |"
                ),
                lines(
                    "### СтатусЗадачи\n| Имя | Описание |\n| Закрыта | Сделана, конечное состояние |\n\n### Важность\n| Имя | Описание |\n| Высокая | Сделать сегодня |"
                ),
            ),
        ),
    ),
    Check(
        "fmt_method-has-rules",
        en=(
            "A method has at least one rule",
            "A method without rules defines neither actions nor an answer.",
        ),
        ru=(
            "У метода не меньше одного правила",
            "Метод без правил не определяет ни действия, ни ответ.",
        ),
        example=change(
            good="| Повышение | — | Приоритет := Приоритет + 1 | — |\n",
            bad="",
            underline="| Правило | Условие | Действия | Ответ |",
            shown=(
                lines("### ПовыситьПриоритет()\n| Правило | Условие | Действия | Ответ |"),
                Part(
                    ["### ПовыситьПриоритет()"],
                    ["Правило", "Условие", "Действия", "Ответ"],
                    [["Повышение", "—", "Приоритет := Приоритет + 1", "—"]],
                ),
            ),
        ),
    ),
    Check(
        "fmt_method-items",
        en=(
            "A method with examples has two items",
            "In a method with examples every table stands under its own heading.",
        ),
        ru=(
            "Метод с примерами разделён на два пункта",
            "В методе с примерами каждая таблица находится под отдельным заголовком.",
        ),
        example=change(
            good="#### Решения\n\n",
            bad="",
            underline="| Правило | Условие | Действия | Ответ |",
            whole_method=True,
            shown=(
                lines(
                    "### Факториал(N: Число(3)): Число(10)\n| Правило | Условие | Действия | Ответ |\n#### Примеры"
                ),
                lines(
                    "### Факториал(N: Число(3)): Число(10)\n#### Решения\n| Правило | Условие | Действия | Ответ |\n#### Примеры"
                ),
            ),
        ),
    ),
    Check(
        "fmt_method-examples-only",
        en=(
            "The item “Примеры” (examples) holds only examples",
            "A second table of decisions replaces the first one without a warning.",
        ),
        ru=(
            "Пункт «Примеры» содержит только примеры",
            "Вторая таблица решений заменит первую без предупреждения.",
        ),
        example=change(
            good=EXAMPLES,
            bad="| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Плохое | N < 0 | — | 0 |\n| Другая | — | — | N |",
            underline="Условие",
        ),
    ),
    Check(
        "model_code-in-technical-part",
        en=(
            "Names from the code are only in the technical part",
            "Paths of code files and names of database tables stand only in the section “Техническое соответствие” (technical part). The other sections are read without knowing the code.",
        ),
        ru=(
            "Имена из кода указаны только в технической части",
            "Пути к файлам с кодом и имена таблиц базы данных указывают только в разделе «Техническое соответствие». Другие разделы читают без знания кода.",
        ),
        example=change(
            good="Чем больше, тем раньше браться",
            bad="Поле `task.priority`",
            underline="`task.priority`",
        ),
        checked=False,
    ),
    Check(
        "behavior_no-repeated-rows",
        en=("A rule is written once", "The method “Close” already has the same row."),
        ru=(
            "Правило записано один раз",
            "Такая же строка уже есть в методе «Закрыть».",
        ),
        example=change(
            good=CLOSED,
            bad="| ЗакрытиеЗакрытой | Статус ≠ Открыта | — | Ошибка «Задача уже закрыта» |",
            underline="Ошибка «Задача уже закрыта»",
            base=GUARDED,
        ),
        checked=False,
    ),
    Check(
        "fmt_link-file-exists",
        en=(
            "The linked file exists",
            "A link to a document looks like this: `[Name](path.md)`. A link to a part of a document looks like this: `[Name](path.md#Heading)`. A link to a part of the same document has no path: `[Name](#Heading)`. The path starts from the folder of the document with the link.",
        ),
        ru=(
            "Файл по ссылке существует",
            "Ссылку на документ записывают в виде `[Название](путь.md)`, а ссылку на часть документа — в виде `[Название](путь.md#Заголовок)`. В ссылке на часть того же документа путь не указывают: `[Название](#Заголовок)`. Путь указывают от папки документа, который содержит ссылку.",
        ),
        example=change(
            good="(Интеграции/Почта.md)",
            bad="(Почта.md)",
            underline="(Почта.md)",
            shown=(
                lines('[Ссылка."Почта"](Почта.md)'),
                lines('[Ссылка."Почта"](Интеграции/Почта.md)'),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_link-heading-exists",
        en=(
            "The linked heading exists",
            "The text after `#` in the address of the link is the same as the heading in the document. A space in the address is written as `%20`.",
        ),
        ru=(
            "Заголовок по ссылке существует",
            "Текст после знака `#` в адресе ссылки совпадает с заголовком в документе. Пробел в адресе записывают как `%20`.",
        ),
        example=change(
            good="(#СтатусЗадачи)",
            bad="(#Статусы)",
            underline="(#Статусы)",
            shown=(
                lines('[Ссылка."СтатусЗадачи"](#Статусы)'),
                lines('[Ссылка."СтатусЗадачи"](#СтатусЗадачи)'),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_linked-heading-is-unique",
        en=(
            "A linked heading is not repeated",
            "The document has two headings “Реквизиты”: of the task and of its part.",
        ),
        ru=(
            "Заголовок, на который ведёт ссылка, не повторяется",
            "В документе два заголовка «Реквизиты»: у задачи и у части задачи.",
        ),
        example=change(
            good="Кусок задачи.",
            bad="Кусок задачи: [Реквизиты](#Реквизиты).",
            underline="(#Реквизиты)",
            base=WITH_PART,
            shown=(
                lines("### Часть\nКусок задачи: [Реквизиты](#Реквизиты)."),
                lines("### Часть\nКусок задачи."),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_no-html-anchors",
        en=(
            "A link leads to a heading, not to an HTML anchor",
            "Some editors, such as Obsidian, do not support HTML anchors.",
        ),
        ru=(
            "Ссылка ведёт на заголовок, а не на якорь HTML",
            "Часть редакторов не поддерживает якоря HTML. Пример редактора: Obsidian.",
        ),
        example=change(
            good="(#СтатусЗадачи)",
            bad="(#статус)",
            underline="(#статус)",
            shown=(
                lines('<a id="статус"></a>\n[Ссылка."СтатусЗадачи"](#статус)'),
                lines('### СтатусЗадачи\n[Ссылка."СтатусЗадачи"](#СтатусЗадачи)'),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_field-links-in-type-column",
        en=(
            "In a table of fields only the column “Тип” (type) has links",
            "A description is plain text.",
        ),
        ru=(
            "В таблице реквизитов ссылки стоят только в колонке «Тип»",
            "Описание записывают обычным текстом.",
        ),
        example=change(
            good="| Почта | Служба отправки писем |",
            bad="| Почта | Служба [отправки](Интеграции/Почта.md) писем |",
            underline="[отправки](Интеграции/Почта.md)",
        ),
        checked=False,
    ),
    Check(
        "fmt_no-links-to-changes",
        en=(
            "A document does not link to proposed changes",
            "The file of a change is deleted when the change is done.",
        ),
        ru=(
            "Документ не ссылается на предлагаемые изменения",
            "Файл изменения удаляют, когда изменение выполнено.",
        ),
        example=change(
            good="Стадии задачи.",
            bad="Стадии задачи: [срок](предлагаемые-изменения/срок.md).",
            underline="предлагаемые-изменения/срок.md",
        ),
        checked=False,
    ),
    Check(
        "fmt_known-document-kind",
        en=(
            "The kind of the document is in the list of allowed kinds",
            "The kind is written in the row `Вид` (kind) of the section “Техническое соответствие” (technical part). The kind decides which sections the document needs.",
        ),
        ru=(
            "Вид документа указан из списка допустимых",
            "Вид указывают в строке `Вид` раздела «Техническое соответствие». Вид определяет обязательные разделы документа.",
        ),
        example=change(
            good="| Вид | Сущность |",
            bad="| Вид | Справочник |",
            underline="Справочник",
        ),
    ),
    Check(
        "fmt_known-properties",
        en=(
            "The properties of the document are in the list of allowed ones",
            "The section “Техническое соответствие” (technical part) has the table `Свойство | Значение` (property, value) and only the properties from the list below.",
        ),
        ru=(
            "Свойства документа указаны из списка допустимых",
            "Раздел «Техническое соответствие» содержит таблицу `Свойство | Значение` и только свойства из списка ниже.",
        ),
        example=change(
            good="| Хранение |",
            bad="| Хранения |",
            underline="Хранения",
            base=TASK.rstrip("\n") + "\n| Хранение | таблица `задачи` |\n",
        ),
    ),
    Check(
        "model_module-exists",
        en=(
            "The module file exists",
            "The project has the file задача.py, not задачи.py.",
        ),
        ru=(
            "Файл модуля существует",
            "В проекте есть файл задача.py, файла задачи.py нет.",
        ),
        example=change(good="`код/задача.py`", bad="`код/задачи.py`", underline="`код/задачи.py`"),
        checked=False,
    ),
    Check(
        "model_external-folder",
        en=(
            "Documents of external objects are in the folder “Интеграции” (integrations)",
            "The folder `Интеграции/` (integrations) is at the root of the specification and has only documents of external objects. It shows which systems the project depends on.",
        ),
        ru=(
            "Документы внешних объектов находятся в папке «Интеграции»",
            "Папка `Интеграции/` находится в корне папки спецификации и содержит только документы внешних объектов. Состав папки показывает, от каких систем зависит проект.",
        ),
        example=change(
            good="# Журнал\n",
            bad="# Журнал\n",
            underline="Журнал.md",
            base=MAIL,
            file=OUTSIDE,
            bad_file="Журнал.md",
            shown=(lines("Журнал.md"), lines("Интеграции/Журнал.md")),
        ),
        where="external",
    ),
    Check(
        "model_external-has-method",
        en=(
            "An external object has a method",
            "Without a method the object cannot be called.",
        ),
        ru=("У внешнего объекта есть метод", "Без метода к объекту нельзя обратиться."),
        example=change(
            good="### Записать(Текст: Строка(200))\n\n",
            bad="",
            underline="## Методы",
            base=MAIL,
            file=OUTSIDE,
            shown=(
                lines("## Методы"),
                lines("## Методы\n### Записать(Текст: Строка(200))"),
            ),
        ),
        where="external",
    ),
    Check(
        "model_external-no-tables",
        en=(
            "A method of an external object has no tables",
            "The document of an external object names only the methods that the code calls. Only a description stands under the heading of a method, without items and tables. The specification does not describe how an external system works inside.",
        ),
        ru=(
            "У метода внешнего объекта нет таблиц",
            "Документ внешнего объекта называет только методы, которые вызывает код. Под заголовком метода находится только описание, без пунктов и таблиц. Внутреннюю работу внешней системы спецификация не описывает.",
        ),
        example=change(
            good="Записать событие в журнал.\n",
            bad="Записать событие в журнал.\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Запись | Текст ≠ null | — | — |\n",
            underline="| Запись | Текст ≠ null | — | — |",
            base=MAIL,
            file=OUTSIDE,
            shown=(
                lines("### Записать(Текст: Строка(200))\n| Запись | Текст ≠ null | — | — |"),
                lines("### Записать(Текст: Строка(200))"),
            ),
        ),
        where="external",
    ),
    Check(
        "model_external-no-storage",
        en=(
            "An external object has no property “Хранение” (storage)",
            "An external system keeps its data itself.",
        ),
        ru=(
            "У внешнего объекта нет свойства «Хранение»",
            "Внешняя система хранит свои данные сама.",
        ),
        example=change(
            good="| Вид | Внешний объект |\n",
            bad="| Вид | Внешний объект |\n| Хранение | таблица `журнал` |\n",
            underline="Хранение",
            base=MAIL,
            file=OUTSIDE,
            shown=(
                Part(
                    head=["Свойство", "Значение"],
                    rows=[["Вид", "Внешний объект"], ["Хранение", "таблица `журнал`"]],
                ),
                Part(head=["Свойство", "Значение"], rows=[["Вид", "Внешний объект"]]),
            ),
        ),
        where="external",
    ),
    Check(
        "model_external-module-folder",
        en=(
            "The module of an external object is in the folder “интеграции” (integrations)",
            "The folder код/интеграции/ holds the code that talks to external systems.",
        ),
        ru=(
            "Модуль внешнего объекта находится в папке «интеграции»",
            "В папке код/интеграции/ находится код обмена с внешними системами.",
        ),
        example=change(
            good="`код/интеграции/журнал.py`",
            bad="`код/журнал.py`",
            underline="`код/журнал.py`",
            base=MAIL,
            file=OUTSIDE,
        ),
        checked=False,
        where="external",
    ),
    Check(
        "fmt_no-work-status",
        en=(
            "The specification has no statuses of work",
            "The document says how the system must work, not how the development goes. CI shows the state of the work: the results of the checks and tests. Ideas for the future are kept outside the specification.",
        ),
        ru=(
            "Спецификация не содержит статусов работы",
            "Документ описывает требования к системе, а не ход разработки. Состояние работы показывает CI: результаты проверок и тестов. Идеи на будущее хранят вне спецификации.",
        ),
        example=change(
            good="| Статус | Открыта или закрыта |",
            bad="| Статус | Открыта или закрыта (в разработке) |",
            underline="(в разработке)",
        ),
        checked=False,
    ),
    Check(
        "fmt_change-in-own-folder",
        en=(
            "A proposed change is in its own folder",
            "One change is one file: `предлагаемые-изменения/<topic>.md` (proposed changes). A proposed change describes work that starts now. No tests are created from it.",
        ),
        ru=(
            "Предлагаемое изменение находится в отдельной папке",
            "Одно изменение записывают в одном файле: `предлагаемые-изменения/<тема>.md`. Предлагаемое изменение описывает работу, которую начинают сразу. Тесты по предлагаемому изменению не создаются.",
        ),
        example=change(
            good="# Срок",
            bad="# Срок",
            underline="срок.md",
            shown=(lines("срок.md"), lines(PROPOSED)),
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-names-its-place",
        en=(
            "The heading of a section in the file of a change links to the changed part",
            "The file has one section for each changed part. The heading of the section is a link to that part: `## [Заказ: Оплатить()](../Заказ.md#Оплатить())` (order: pay).",
        ),
        ru=(
            "Заголовок раздела в файле изменения содержит ссылку на изменяемую часть",
            "Для каждой изменяемой части файл содержит отдельный раздел. Заголовок раздела — ссылка на изменяемую часть: `## [Заказ: Оплатить()](../Заказ.md#Оплатить())`.",
        ),
        example=change(
            good="## [Задача: Закрыть()](../Задача.md#Закрыть())",
            bad="## Закрыть()",
            underline="## Закрыть()",
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-action",
        en=(
            "Every row has a kind of change",
            "The table has the column `Изменение` (change) and the columns of the changed table. The column `Изменение` is the first one and holds one of the three kinds of change.",
        ),
        ru=(
            "Для каждой строки указан вид изменения",
            "Таблица содержит колонку `Изменение` и колонки изменяемой таблицы. Колонка `Изменение` стоит первой и содержит один из трёх видов изменения.",
        ),
        example=change(
            good="| Изменить |",
            bad="| Поправить |",
            underline="Поправить",
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-target-exists",
        en=(
            "The changed rule exists",
            "The method “Close” has no rule “Opening”. A new rule needs “Добавить” (add).",
        ),
        ru=(
            "Изменяемое правило существует",
            "В методе «Закрыть» нет правила «Открытие». Для нового правила указывают «Добавить».",
        ),
        example=change(
            good="| ЗакрытиеЗакрытой |",
            bad="| Открытие |",
            underline="Открытие",
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-moved-rows-removed",
        en=(
            "A moved row is removed from the change",
            "When the change is done, an added or changed row is written into the document, and a deleted row is removed from the document. Then the row is deleted from the file of the change.",
        ),
        ru=(
            "Перенесённая строка удалена из изменения",
            "После выполнения изменения добавленную или изменённую строку записывают в документ, а удаляемую строку убирают из документа. Затем строку удаляют из файла изменения.",
        ),
        example=change(
            good=MOVED,
            bad=MOVED + CURRENT_ROW,
            underline="ЗакрытиеЗакрытой",
            base=CHANGE.replace(CHANGE_ROW, MOVED),
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-done-removed",
        en=(
            "A finished change is deleted",
            "The file of a change is deleted when its tables have no rows with changes left.",
        ),
        ru=(
            "Выполненное изменение удалено",
            "Файл изменения удаляют, когда в таблицах файла не осталось строк с изменениями.",
        ),
        example=change(
            good=CHANGE_ROW,
            bad="",
            underline="предлагаемые-изменения/срок.md",
            shown=(
                lines("предлагаемые-изменения/срок.md\n## [Задача: Закрыть()](../Задача.md#Закрыть())"),
                lines(
                    "предлагаемые-изменения/срок.md\n## [Задача: Закрыть()](../Задача.md#Закрыть())\n"
                    + CHANGE_ROW.strip()
                ),
            ),
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
    Check(
        "fmt_change-new-version-folder",
        en=(
            "The new version of a whole document stands next to the document",
            "A new version is written when the whole document changes. The file is called `<name of the document>.предлагаемое-изменение.md` (proposed change) and has the usual format, without the column `Изменение` (change). The title stays the name of the object. The current version stays in force until the work is finished. If the name of the document changes too, a separate commit renames the document and the links to it first. Not working yet: test generation stops at the file of a new version (#30).",
        ),
        ru=(
            "Новая редакция документа находится в папке документа",
            "Новую редакцию создают, если документ меняется полностью. Файл называется `<имя документа>.предлагаемое-изменение.md` и записан в обычном формате, без колонки `Изменение`. Заголовок остаётся названием объекта. Прежняя редакция действует до окончания работы. Если меняется и имя документа, сначала переименовывают документ и ссылки на документ. Переименование сохраняют в git отдельно от изменения. Пока не работает: генерация тестов останавливается на файле новой редакции (#30).",
        ),
        example=change(
            good="# Срок",
            bad="# Срок",
            underline="предлагаемые-изменения/Задача.md",
            shown=(
                lines("предлагаемые-изменения/Задача.md"),
                lines("Задача.md\nЗадача.предлагаемое-изменение.md"),
            ),
            base=CHANGE,
            file=PROPOSED,
        ),
        checked=False,
    ),
]
