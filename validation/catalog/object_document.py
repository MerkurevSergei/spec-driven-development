"""Checks of the document of an object as a whole: sections, text, links, the technical part."""

from __future__ import annotations

from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Example, Group, Part
from validation.catalog.object_example import (
    CASE,
    WITH_PART,
    add,
    change,
    lines,
)

LINES = TASK.split("\n")
PURPOSE = next(line for line in LINES if line.startswith("\\#"))
MODULE = next(line for line in LINES if line.startswith("| Модуль"))
TECHNICAL = TASK[TASK.index("## Техническое соответствие") :]


MAIL = """# Журнал

\\# Служба записи событий.

## Методы

### Записать(Текст: Строка(200))

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Внешний объект |
| Модуль | `код/интеграции/журнал.py` |
"""
OUTSIDE = "Интеграции/{title}.md"

CHANGE = """# Срок

\\# Другой текст ответа.

## [Задача: Закрыть()](../Задача.md#Закрыть())

| Изменение | Правило | Условие | Действия | Ответ |
|---|---|---|---|---|
| Изменить | ЗакрытиеЗакрытой | Статус = Закрыта | — | Ошибка «Задачу закрыли раньше» |
"""
PROPOSED = "предлагаемые-изменения/срок.md"
CHANGE_ROW = CHANGE.split("\n")[-2] + "\n"

IMPORTANCE = """
### Важность

\\# Ступени важности.

| Имя | Описание |
|---|---|
| Высокая | Сделать сегодня |
"""
TWO_LISTS = add("| Закрыта | Сделана |\n", IMPORTANCE)
CLOSED = "| Закрытая | Статус = Закрыта | — | Ошибка «Задача в архиве» |"
GUARDED = add(
    "### ПовыситьПриоритет()\n\n\\# Охранной строки нет: если приоритет уже 5, метод отвечает ошибкой по ограничению реквизита.\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n",
    CLOSED + "\n",
)
EXAMPLES = "| Правило | Реквизиты | Параметры |\n|---|---|---|\n| Шаг | — | {N: 5} |"


GROUPS = [
    Group(
        "document",
        en=("Document", "Is every section here, in the right order?"),
        ru=("Документ", "Все ли разделы на месте и по порядку?"),
        checks=[
            Check(
                "title-matches-file",
                en=("The title matches the file name", "The file is Задача.md."),
                ru=("Заголовок совпадает с именем файла", "Файл называется Задача.md."),
                example=change(
                    good="# Задача\n",
                    bad="# Дело\n",
                    script_says="не совпадает с именем файла",
                    underline="Дело",
                ),
            ),
            Check(
                "purpose-line",
                en=(
                    "The document starts with its purpose",
                    "One comment line under the title says what the object is for.",
                ),
                ru=(
                    "Документ начинается с назначения",
                    "Одна строка под заголовком говорит, зачем нужен объект.",
                ),
                example=change(
                    good=PURPOSE + "\n\n",
                    bad="",
                    script_says="комментар",
                    shown=(
                        Part(["# Задача", "## Реквизиты и инварианты"]),
                        Part(
                            [
                                "# Задача",
                                "# Дело из списка: его можно закрыть один раз…",
                                "## Реквизиты и инварианты",
                            ]
                        ),
                    ),
                ),
            ),
            Check(
                "known-sections",
                en=("Sections have fixed names", "The generator does not know a section called “Behaviour”."),
                ru=("У разделов постоянные названия", "Раздела «Поведение» генератор не знает."),
                example=change(
                    good="## Методы",
                    bad="## Поведение",
                    script_says="неизвестный раздел",
                    underline="Поведение",
                ),
            ),
            Check(
                "section-order",
                en=("Sections go in a fixed order", "Data, methods, types, technical part."),
                ru=("Разделы идут в одном порядке", "Данные, методы, типы, техническая часть."),
                example=Example(
                    file="Задача.md",
                    good=TASK,
                    bad=TASK.replace(TECHNICAL, "").replace(
                        "## Методы", TECHNICAL.rstrip() + "\n\n## Методы", 1
                    ),
                    script_says="разделы идут в порядке",
                    underline="## Техническое соответствие",
                    shown=(
                        Part(["## Реквизиты и инварианты", "## Техническое соответствие", "## Методы"]),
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
                "required-sections",
                en=(
                    "Required sections are present",
                    "Without the technical part it is not known where the code is.",
                ),
                ru=("Есть все обязательные разделы", "Без технической части неизвестно, где лежит код."),
                example=change(
                    good=TECHNICAL,
                    bad="",
                    script_says="нет раздела",
                    shown=(
                        Part(["## Методы", "## Типы и перечисления"]),
                        Part(["## Методы", "## Типы и перечисления", "## Техническое соответствие"]),
                    ),
                ),
            ),
            Check(
                "module-is-named",
                en=("The module is named", "The tests need the file with the class."),
                ru=("Модуль назван", "Тестам нужен файл с классом."),
                example=change(
                    good=MODULE + "\n",
                    bad="",
                    script_says="нет свойства «Модуль»",
                    shown=(
                        Part(head=["Свойство", "Значение"], rows=[["Вид", "Объект"]]),
                        Part(
                            head=["Свойство", "Значение"],
                            rows=[["Вид", "Объект"], ["Модуль", "`код/задача.py`"]],
                        ),
                    ),
                ),
            ),
            Check(
                "full-rows",
                en=("A row has a cell for every column", "The description of “Closed” is missing."),
                ru=("В строке есть клетка для каждой колонки", "У значения «Закрыта» пропало описание."),
                example=change(
                    good="| Закрыта | Сделана |",
                    bad="| Закрыта |",
                    script_says="а в шапке",
                    underline="Закрыта",
                ),
            ),
            Check(
                "object-once",
                en=(
                    "An object is described once",
                    "Архив/Задача.md repeats the name of the document Задача.md.",
                ),
                ru=("Объект описан один раз", "Архив/Задача.md повторяет имя документа Задача.md."),
                example=change(
                    good="# Дело\n",
                    bad="# Задача\n",
                    script_says="описан дважды",
                    underline="Задача",
                    base=CASE,
                    file="Архив/{title}.md",
                ),
            ),
        ],
    ),
    Group(
        "text",
        en=("Text and headings", "Is everything in its place?"),
        ru=("Текст и заголовки", "Всё ли стоит на своём месте?"),
        checks=[
            Check(
                "text-in-tables",
                en=(
                    "No text outside the tables",
                    "Nobody runs a rule in a paragraph. An explanation starts with \\#.",
                ),
                ru=(
                    "Вне таблиц нет текста",
                    "Правило в абзаце никто не выполнит. Пояснение начинается с \\#.",
                ),
                example=change(
                    good="### Закрыть()\n\n\\# Задачу закрывают один раз.\n",
                    bad="### Закрыть()\n\nЗадачу закрывают один раз.\n",
                    script_says="текст вне таблицы",
                    underline="Задачу закрывают один раз.",
                    base=add("### Закрыть()\n", "\n\\# Задачу закрывают один раз.\n"),
                ),
            ),
            Check(
                "heading-levels",
                en=(
                    "Headings have four levels",
                    "A document, a section, a subsection, an item. There is no fifth level.",
                ),
                ru=("У заголовков четыре уровня", "Документ, раздел, подраздел, пункт. Пятого уровня нет."),
                example=change(
                    good="#### Решения",
                    bad="##### Решения",
                    script_says="заголовки бывают только",
                    underline="#####",
                ),
            ),
            Check(
                "known-subsections",
                en=("Subsections have fixed names", "The data section holds “Fields” and “Invariants”."),
                ru=("У подразделов постоянные названия", "В разделе данных — «Реквизиты» и «Инварианты»."),
                example=change(
                    good="### Инварианты",
                    bad="### Правила",
                    script_says="подразделы раздела",
                    underline="Правила",
                ),
            ),
            Check(
                "one-table-per-part",
                en=("One part, one table", "The second table needs its own heading."),
                ru=("В одной части одна таблица", "Второй таблице нужен свой заголовок."),
                example=change(
                    good=IMPORTANCE,
                    bad=IMPORTANCE.replace("### Важность\n\n\\# Ступени важности.\n\n", ""),
                    script_says="в элементе документа одна таблица",
                    underline="| Высокая | Сделать сегодня |",
                    base=TWO_LISTS,
                    shown=(
                        lines("### СтатусЗадачи\n| Закрыта | Сделана |\n| Высокая | Сделать сегодня |"),
                        lines(
                            "### СтатусЗадачи\n| Закрыта | Сделана |\n### Важность\n| Высокая | Сделать сегодня |"
                        ),
                    ),
                ),
            ),
            Check(
                "tables-in-items",
                en=("A method with examples has two items", "“Decisions” or “Steps”, then “Examples”."),
                ru=("У метода с примерами два пункта", "«Решения» или «Шаги», затем «Примеры»."),
                example=change(
                    good="#### Решения\n\n",
                    bad="",
                    script_says="одна таблица или вложенные элементы",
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
                "examples-table",
                en=(
                    "The item “Examples” holds examples",
                    "A second table of decisions here silently replaces the first one.",
                ),
                ru=("В пункте «Примеры» стоят примеры", "Вторая таблица решений здесь молча заменит первую."),
                example=change(
                    good=EXAMPLES,
                    bad="| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Другая | — | — | N |",
                    underline="Условие",
                ),
                checked=False,
            ),
            Check(
                "code-in-technical-part",
                en=(
                    "Names of code stay in the technical part",
                    "The owner reads the description, not the database.",
                ),
                ru=("Имена кода только в технической части", "Описание читает владелец, а не база данных."),
                example=change(
                    good="Чем больше, тем раньше браться",
                    bad="Поле `task.priority`",
                    underline="`task.priority`",
                ),
                checked=False,
            ),
            Check(
                "no-repeated-rows",
                en=("A rule is written once", "The same row already stands in the method “Close”."),
                ru=("Правило записано один раз", "Такая же строка уже есть в методе «Закрыть»."),
                example=change(
                    good=CLOSED,
                    bad="| ЗакрытиеЗакрытой | Статус = Закрыта | — | Ошибка «Задача уже закрыта» |",
                    underline="Ошибка «Задача уже закрыта»",
                    base=GUARDED,
                ),
                checked=False,
            ),
        ],
    ),
    Group(
        "links",
        en=("Links", "Does every link lead to its place?"),
        ru=("Ссылки", "Ведёт ли каждая ссылка на место?"),
        checks=[
            Check(
                "link-file-exists",
                en=("The file of a link exists", "The document is in the folder Интеграции/."),
                ru=("Файл по ссылке существует", "Документ лежит в папке Интеграции/."),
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
                "link-heading-exists",
                en=("The heading of a link exists", "The document has no heading “Statuses”."),
                ru=("Заголовок по ссылке существует", "Заголовка «Статусы» в документе нет."),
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
                "linked-heading-is-unique",
                en=(
                    "A linked heading is used once",
                    "Two headings are “Реквизиты”: of the task and of its part.",
                ),
                ru=(
                    "Заголовок, на который ссылаются, один",
                    "Заголовков «Реквизиты» два: у задачи и у её части.",
                ),
                example=change(
                    good="Кусок задачи.",
                    bad="Кусок задачи: [Реквизиты](#Реквизиты).",
                    underline="(#Реквизиты)",
                    base=WITH_PART,
                    shown=(
                        lines("### Часть\n# Кусок задачи: [Реквизиты](#Реквизиты)."),
                        lines("### Часть\n# Кусок задачи."),
                    ),
                ),
                checked=False,
            ),
            Check(
                "no-html-anchors",
                en=(
                    "A link leads to a heading, not to an HTML anchor",
                    "Editors such as Obsidian do not see HTML.",
                ),
                ru=(
                    "Ссылка ведёт на заголовок, а не на якорь HTML",
                    "Редакторы вроде Obsidian якорей HTML не видят.",
                ),
                example=change(
                    good="\\# Стадии задачи.",
                    bad="\\# Стадии задачи. <a id=статус></a>",
                    underline="<a id=статус></a>",
                ),
                checked=False,
            ),
            Check(
                "links-in-type-column",
                en=("In a table of fields only the type has links", "A description is plain text."),
                ru=("В таблице реквизитов ссылка только в типе", "Описание — обычный текст."),
                example=change(
                    good="| Почта | Служба отправки писем |",
                    bad="| Почта | Служба [отправки](Интеграции/Почта.md) писем |",
                    underline="[отправки](Интеграции/Почта.md)",
                ),
                checked=False,
            ),
            Check(
                "no-links-to-changes",
                en=("No links to proposed changes", "The file disappears when the change is done."),
                ru=("Нет ссылок на предлагаемые изменения", "Файл исчезнет, когда изменение сделают."),
                example=change(
                    good="\\# Стадии задачи.",
                    bad="\\# Стадии задачи: [срок](предлагаемые-изменения/срок.md).",
                    underline="предлагаемые-изменения/срок.md",
                ),
                checked=False,
            ),
        ],
    ),
    Group(
        "technical-part",
        en=("Technical part", "Does the program know what this document is?"),
        ru=("Техническая часть", "Знает ли программа, что это за документ?"),
        checks=[
            Check(
                "known-kind",
                en=(
                    "The kind of the document is known",
                    "An object or an external object. The rules depend on it.",
                ),
                ru=("Вид документа известен", "Объект или внешний объект. От вида зависят правила."),
                example=change(
                    good="| Вид | Объект |",
                    bad="| Вид | Справочник |",
                    script_says="неизвестен",
                    underline="Справочник",
                ),
            ),
            Check(
                "known-properties",
                en=("Only known properties", "Kind, module, storage."),
                ru=("Свойства только известные", "Вид, модуль, хранение."),
                example=change(good="| Модуль |", bad="| Файл |", script_says="неизвестно", underline="Файл"),
            ),
            Check(
                "module-exists",
                en=("The file of the module exists", "The project has задача.py, not задачи.py."),
                ru=("Файл модуля существует", "В проекте есть задача.py, а не задачи.py."),
                example=change(good="`код/задача.py`", bad="`код/задачи.py`", underline="`код/задачи.py`"),
                checked=False,
            ),
        ],
    ),
    Group(
        "external-object",
        en=("External object", "Is the outside service described from the outside only?"),
        ru=("Внешний объект", "Описана ли чужая служба только снаружи?"),
        checks=[
            Check(
                "external-folder",
                en=(
                    "External objects have their own folder",
                    "Интеграции/ shows what the project depends on.",
                ),
                ru=(
                    "Внешние объекты лежат в своей папке",
                    "По папке Интеграции/ видно, от чего зависит проект.",
                ),
                example=change(
                    good="# Журнал\n",
                    bad="# Журнал\n",
                    script_says="лежит в папке",
                    underline="Журнал.md",
                    base=MAIL,
                    file=OUTSIDE,
                    bad_file="Журнал.md",
                    shown=(lines("Журнал.md"), lines("Интеграции/Журнал.md")),
                ),
            ),
            Check(
                "external-has-method",
                en=("An external object has a method", "Without a method nobody can call it."),
                ru=("У внешнего объекта есть метод", "Без метода его нельзя вызвать."),
                example=change(
                    good="### Записать(Текст: Строка(200))\n\n",
                    bad="",
                    script_says="есть хотя бы один метод",
                    underline="## Методы",
                    base=MAIL,
                    file=OUTSIDE,
                    shown=(lines("## Методы"), lines("## Методы\n### Записать(Текст: Строка(200))")),
                ),
            ),
            Check(
                "external-only-headers",
                en=(
                    "A method of an external object is only a header",
                    "What happens inside is not ours to describe.",
                ),
                ru=("У метода внешнего объекта только заголовок", "Что происходит внутри, описываем не мы."),
                example=change(
                    good="### Записать(Текст: Строка(200))\n",
                    bad="### Записать(Текст: Строка(200))\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Запись | Текст ≠ null | — | — |\n",
                    script_says="только заголовок",
                    underline="| Запись | Текст ≠ null | — | — |",
                    base=MAIL,
                    file=OUTSIDE,
                    shown=(
                        lines("### Записать(Текст: Строка(200))\n| Запись | Текст ≠ null | — | — |"),
                        lines("### Записать(Текст: Строка(200))"),
                    ),
                ),
            ),
            Check(
                "external-properties",
                en=("An external object is not stored", "The service keeps its data itself."),
                ru=("У внешнего объекта нет хранения", "Свои данные служба хранит сама."),
                example=change(
                    good="| Вид | Внешний объект |\n",
                    bad="| Вид | Внешний объект |\n| Хранение | таблица `журнал` |\n",
                    script_says="у внешнего объекта свойства",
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
            ),
            Check(
                "external-module-folder",
                en=(
                    "The module has its own folder too",
                    "код/интеграции/ holds the code that talks to services.",
                ),
                ru=("У модуля тоже своя папка", "В код/интеграции/ лежит код, который говорит со службами."),
                example=change(
                    good="`код/интеграции/журнал.py`",
                    bad="`код/журнал.py`",
                    underline="`код/журнал.py`",
                    base=MAIL,
                    file=OUTSIDE,
                ),
                checked=False,
            ),
        ],
    ),
    Group(
        "proposed-changes",
        en=("Proposed changes", "Can the change be moved into the document?"),
        ru=("Предлагаемые изменения", "Можно ли перенести изменение в документ?"),
        checks=[
            Check(
                "change-names-its-place",
                en=(
                    "The heading links to the changed part",
                    "Without the link nobody knows which document changes.",
                ),
                ru=("Заголовок ведёт на изменяемую часть", "Без ссылки неизвестно, какой документ меняется."),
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
                "change-action",
                en=("A change adds, replaces or removes", "Three words: Добавить, Изменить, Удалить."),
                ru=("Изменение добавляет, меняет или удаляет", "Три слова: Добавить, Изменить, Удалить."),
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
                "change-target-exists",
                en=(
                    "The changed rule exists",
                    "The method “Close” has no rule “Opening”. A new rule needs Добавить.",
                ),
                ru=(
                    "Изменяемое правило существует",
                    "Правила «Открытие» в методе «Закрыть» нет. Новому правилу нужно «Добавить».",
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
                "moved-rows-are-removed",
                en=(
                    "A moved row leaves the change",
                    "The document already has this text: the change is done.",
                ),
                ru=(
                    "Перенесённая строка уходит из изменения",
                    "В документе уже стоит этот текст: изменение сделано.",
                ),
                example=change(
                    good="Ошибка «Задачу закрыли раньше»",
                    bad="Ошибка «Задача уже закрыта»",
                    underline="Ошибка «Задача уже закрыта»",
                    base=CHANGE,
                    file=PROPOSED,
                ),
                checked=False,
            ),
            Check(
                "empty-change-is-removed",
                en=("An empty change is removed", "All its rows are in the document: the work is done."),
                ru=("Пустое изменение удаляют", "Все строки уже в документе: работа закончена."),
                example=change(
                    good=CHANGE_ROW,
                    bad="",
                    underline="предлагаемые-изменения/срок.md",
                    shown=(
                        lines(
                            "предлагаемые-изменения/срок.md\n## [Задача: Закрыть()](../Задача.md#Закрыть())"
                        ),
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
        ],
    ),
]
