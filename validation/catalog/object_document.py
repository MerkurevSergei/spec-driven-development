"""Checks of the document of an object as a whole: sections, text, links, the technical part."""

from __future__ import annotations

from functools import partial

from validation import wording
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
            underline="Дело из списка",
            shown=(
                Part(
                    [
                        "Дело из списка.",
                        "## Реквизиты и инварианты",
                    ]
                ),
                Part(
                    [
                        "# Задача",
                        "Дело из списка.",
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
                        "Дело из списка.",
                    ]
                ),
            ),
        ),
    ),
    Check(
        "fmt_description-topic-and-purpose",
        where="any",
        en=(
            "The description states the topic and the purpose of the document",
            "The topic is the question that the document covers. The purpose is what a reader uses the document for. The document of an object has no purpose in it: the description holds a definition of the object, for example “An item on a list”.",
        ),
        ru=(
            "Описание указывает тему и назначение документа",
            "Тема — вопрос, который рассматривает документ. Назначение — цель, для которой читатель использует документ. В документе объекта назначение не указывают: описание содержит определение объекта, например «Дело из списка».",
        ),
        example=Example(
            run=partial(wording.check, "Порядок доставки", rest=wording.Documents()),
            good="# Порядок доставки\n\nУстанавливает сроки и условия доставки заказов. По документу курьер определяет время доставки.\n",
            bad="# Порядок доставки\n\nПеревозка заказов покупателям.\n",
            with_heading=True,
            shown=(
                Part(["# Порядок доставки", "Перевозка заказов покупателям."]),
                Part(
                    [
                        "# Порядок доставки",
                        "Устанавливает сроки и условия доставки заказов. По документу курьер определяет время доставки.",
                    ]
                ),
            ),
        ),
        checked=False,
    ),
    Check(
        "fmt_description-without-title",
        where="any",
        en=(
            "A description does not start with the name from the heading",
            "The name is already in the heading of the document, the type, or the method. Whole words are compared, the case does not matter. The description of a method may start with the name of the action, for example “Закрыть задачу” (close the task) under the heading `Закрыть()`.",
        ),
        ru=(
            "Описание не начинается с названия из заголовка",
            "Название уже указано в заголовке документа, типа или метода. Сравниваются целые слова без учёта регистра. Описание метода допускается начинать с названия действия, например «Закрыть задачу» под заголовком `Закрыть()`.",
        ),
        example=change(
            good=DESCRIPTION,
            bad="Задача — дело из списка.",
            underline="Задача —",
            with_heading=True,
            shown=(
                Part(["# Задача", "Задача — дело из списка."]),
                Part(["# Задача", "Дело из списка."]),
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
                Part(["# Задача", "", "", "", "Дело из списка."]),
                Part(["# Задача", "", "Дело из списка."]),
            ),
        ),
    ),
    Check(
        "fmt_type-description",
        en=(
            "A type has a description under the heading",
            "The description holds a definition of the type, for example “Stages of a task”.",
        ),
        ru=(
            "Под заголовком типа указано описание",
            "Описание содержит определение типа, например «Стадии задачи».",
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
            "The description names the action of the method, for example “Mark the task as done and record the closing date”.",
        ),
        ru=(
            "Под заголовком метода указано описание",
            "Описание называет действие метода, например «Отметить задачу выполненной и записать дату закрытия».",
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
            "The standard has no section “Behaviour”. The behaviour of an object belongs to the section “Methods”.",
        ),
        ru=(
            "Названия разделов соответствуют стандарту",
            "Раздела «Поведение» в стандарте нет. Поведение объекта описывают в разделе «Методы».",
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
            "The order: data, methods, types, technical part.",
        ),
        ru=(
            "Порядок разделов соответствует стандарту",
            "Порядок: данные, методы, типы, техническая часть.",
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
            "Without the technical part it is not known where the code is.",
        ),
        ru=(
            "Документ содержит обязательные разделы",
            "Без технической части неизвестно, где находится код.",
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
            "The document Архив/Задача.md repeats the name of Задача.md.",
        ),
        ru=(
            "Объект описан один раз",
            "Документ Архив/Задача.md повторяет имя документа Задача.md.",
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
            "A paragraph under a heading is an explanation for people. The facts about an object go into tables.",
        ),
        ru=(
            "Текст допускается только под заголовком, одним абзацем",
            "Абзац под заголовком — пояснение для человека. Сведения об объекте записывают в таблицах.",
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
            "The standard gives no meaning to the fifth level.",
        ),
        ru=(
            "В документе не больше четырёх уровней заголовков",
            "У заголовка пятого уровня в стандарте нет значения.",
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
            "The data section cannot have a subsection “Правила” (rules).",
        ),
        ru=(
            "Названия подразделов соответствуют стандарту",
            "В разделе данных нет подраздела «Правила».",
        ),
        example=change(
            good="### Инварианты",
            bad="### Правила",
            underline="Правила",
        ),
    ),
    Check(
        "fmt_one-table-per-part",
        en=(
            "Every part has at most one table",
            "A second table needs its own heading.",
        ),
        ru=(
            "В каждой части не больше одной таблицы",
            "Для второй таблицы нужен отдельный заголовок.",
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
            "Each table needs its own heading.",
        ),
        ru=(
            "Метод с примерами разделён на два пункта",
            "Каждой таблице нужен свой заголовок.",
        ),
        example=change(
            good="#### Решения\n\n",
            bad="",
            underline="| Правило | Условие | Действия | Ответ |",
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
            "The rest of the document is read without knowing the code.",
        ),
        ru=(
            "Имена из кода указаны только в технической части",
            "Разделы выше читают без знания кода.",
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
        en=("The linked file exists", "The document is in the folder Интеграции/."),
        ru=("Файл по ссылке существует", "Документ находится в папке Интеграции/."),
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
        en=("The linked heading exists", "The document has no heading “Statuses”."),
        ru=("Заголовок по ссылке существует", "В документе нет заголовка «Статусы»."),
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
            "The kind decides which sections the document needs.",
        ),
        ru=(
            "Вид документа указан из списка допустимых",
            "Вид определяет обязательные разделы документа.",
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
            "A property with a typo in its name would look missing.",
        ),
        ru=(
            "Свойства документа указаны из списка допустимых",
            "Свойство с опечаткой в названии считалось бы пропущенным.",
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
            "The folder Интеграции/ shows which systems the project depends on.",
        ),
        ru=(
            "Документы внешних объектов находятся в папке «Интеграции»",
            "Папка Интеграции/ показывает, от каких систем зависит проект.",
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
            "The specification does not describe how an external system works inside.",
        ),
        ru=(
            "У метода внешнего объекта нет таблиц",
            "Внутреннюю работу внешней системы спецификация не описывает.",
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
            "The document says how the system must work, and not who does what now.",
        ),
        ru=(
            "Спецификация не содержит статусов работы",
            "Документ описывает, как должна работать система, а не ход разработки.",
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
            "Next to the documents the change reads like a second document of the object.",
        ),
        ru=(
            "Предлагаемое изменение находится в отдельной папке",
            "Рядом с документами изменение выглядит как ещё один документ объекта.",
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
            "The heading of a change links to the changed part",
            "Without the link it is not known which document changes.",
        ),
        ru=(
            "Заголовок изменения содержит ссылку на изменяемую часть",
            "Без ссылки неизвестно, какой документ меняется.",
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
            "The kind says what to do with the row of the document.",
        ),
        ru=(
            "Для каждой строки указан вид изменения",
            "Вид изменения показывает, что сделать со строкой документа.",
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
            "The document already has this text.",
        ),
        ru=(
            "Перенесённая строка удалена из изменения",
            "Текст изменения уже есть в документе.",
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
            "All its rows are already in the document.",
        ),
        ru=(
            "Выполненное изменение удалено",
            "Каждая строка изменения уже перенесена в документ.",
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
            "The current version stays in force until the work is finished.",
        ),
        ru=(
            "Новая редакция документа находится в папке документа",
            "Прежняя редакция действует, пока работа не закончена.",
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
