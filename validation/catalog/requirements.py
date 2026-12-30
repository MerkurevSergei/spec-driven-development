"""The full text of a requirement, when the title and the note of a rule do not hold it: lists, columns, definitions.

A card shows it between the note and the examples. It is Markdown without headings. Each list is written once, here:
the overview tells a story and links to the rules.
"""

from __future__ import annotations

REQUIREMENTS: dict[str, dict[str, str]] = {
    # --- parts of a document
    "fmt_document-title-matches-file": {
        "en": """
A document describes one subject, for example an object, a term, or the order of delivery. The heading and the file have the name of the subject.

| Place | Name for the object “Заказ” (order) |
|---|---|
| Heading of the document | `# Заказ` |
| File | `Заказ.md` |
| Class in the code | `Заказ` |
| Names of the tests | They start with `test_Заказ_` |
""",
        "ru": """
Один документ описывает один предмет, например объект, термин или порядок доставки. Заголовок документа и имя файла совпадают с названием предмета.

| Место | Имя для объекта «Заказ» |
|---|---|
| Заголовок документа | `# Заказ` |
| Файл | `Заказ.md` |
| Класс в коде | `Заказ` |
| Имена тестов | Начинаются с `test_Заказ_` |
""",
    },
    "fmt_description-without-title": {
        "en": """
The rule is for the description of a document, a type, and a method. `Закрыть()` (close) with the description “Закрыть задачу” (close the task) is allowed: the description names the action.
""",
        "ru": """
Правило действует для описания документа, типа и метода. Описание «Закрыть задачу» под заголовком `Закрыть()` допустимо: описание называет действие.
""",
    },
    "model_object-described-once": {
        "en": """
The specification is all `.md` files in its folder and in the subfolders. Files in `предлагаемые-изменения/` (proposed changes) are not a part of it.
""",
        "ru": """
Спецификация — это каждый файл `.md` в папке спецификации и во вложенных папках. Файлы из папки `предлагаемые-изменения/` в спецификацию не входят.
""",
    },
    "fmt_known-document-kind": {
        "en": """
The kind is written in the row `Вид` (kind) of the section “Техническое соответствие” (technical part).

| Kind | What the document describes |
|---|---|
| `Сущность` (entity) | The data and the behavior of an object of the subject area |
| `Внешний объект` (external object) | A system whose behavior the specification does not describe: a mail server, a payment gateway, a log |
""",
        "ru": """
Вид записывают в строке `Вид` раздела «Техническое соответствие».

| Вид | Что описывает документ |
|---|---|
| `Сущность` | Данные и поведение объекта предметной области |
| `Внешний объект` | Систему, поведение которой спецификация не описывает: почтовый сервер, платёжный шлюз, журнал |
""",
    },
    "fmt_known-properties": {
        "en": """
| Property | Value | When it is needed |
|---|---|---|
| `Вид` (kind) | `Сущность` (entity) or `Внешний объект` (external object) | Always |
| `Модуль` (module) | The code file with the class of the object | Always |
| `Хранение` (storage) | Where and how the object is stored | Only for an object that is stored |
""",
        "ru": """
| Свойство | Значение | Обязательность |
|---|---|---|
| `Вид` | `Сущность` или `Внешний объект` | Обязательно |
| `Модуль` | Файл кода с классом объекта | Обязательно |
| `Хранение` | Где и как хранится объект | Только у объекта, который хранится |
""",
    },
    "fmt_known-sections": {
        "en": """
| Section | What it holds |
|---|---|
| `Реквизиты и инварианты` (fields and invariants) | The data of the object and the rules that the data must follow. `Реквизит` is a field of the object |
| `Методы` (methods) | The behavior of the object |
| `Типы и перечисления` (types and enums) | Enums and nested types of this object |
| `Техническое соответствие` (technical part) | Kind, module, storage |
""",
        "ru": """
| Раздел | Что содержит |
|---|---|
| `Реквизиты и инварианты` | Данные объекта и требования к данным. Реквизит — это поле объекта |
| `Методы` | Поведение объекта |
| `Типы и перечисления` | Перечисления и вложенные типы этого объекта |
| `Техническое соответствие` | Вид, модуль, хранение |
""",
    },
    "fmt_required-sections": {
        "en": """
| Section | Entity | External object |
|---|---|---|
| `Реквизиты и инварианты` (fields and invariants) | Always, with the subsection `Реквизиты` (fields) | Not allowed |
| `Методы` (methods) | If there is behavior | Always |
| `Типы и перечисления` (types and enums) | If there are any | If there are any, only enums for parameters and answers |
| `Техническое соответствие` (technical part) | Always | Always |
""",
        "ru": """
| Раздел | Сущность | Внешний объект |
|---|---|---|
| `Реквизиты и инварианты` | Обязателен вместе с подразделом `Реквизиты` | Не допускается |
| `Методы` | Если есть поведение | Обязателен |
| `Типы и перечисления` | Если есть | Если есть, только перечисления для параметров и ответов |
| `Техническое соответствие` | Обязателен | Обязателен |
""",
    },
    # --- headings
    "fmt_heading-levels": {
        "en": """
| Heading | Part | Where it ends |
|---|---|---|
| `#` | Document | At the end of the file |
| `##` | Section | Before the next `##` |
| `###` | Subsection | Before the next `###` or `##` |
| `####` | Item | Before the next `####`, `###` or `##` |
""",
        "ru": """
| Заголовок | Часть | Где заканчивается |
|---|---|---|
| `#` | Документ | В конце файла |
| `##` | Раздел | Перед следующим `##` |
| `###` | Подраздел | Перед следующим `###` или `##` |
| `####` | Пункт | Перед следующим `####`, `###` или `##` |
""",
    },
    "fmt_known-subsections": {
        "en": """
| Section | Subsections |
|---|---|
| `Реквизиты и инварианты` (fields and invariants) | `Реквизиты` (fields), `Инварианты` (invariants) |
| `Методы` (methods) | One for each method, with the header of the method |
| `Типы и перечисления` (types and enums) | One for each type, with the name of the type |
| `Техническое соответствие` (technical part) | None |
""",
        "ru": """
| Раздел | Подразделы |
|---|---|
| `Реквизиты и инварианты` | `Реквизиты`, `Инварианты` |
| `Методы` | По одному на каждый метод, с заголовком метода |
| `Типы и перечисления` | По одному на каждый тип, с именем типа |
| `Техническое соответствие` | Нет |
""",
    },
    "fmt_one-table-per-part": {
        "en": """
A part has either one table or smaller parts. Besides them only a note is allowed.
""",
        "ru": """
Часть содержит либо одну таблицу, либо вложенные части. Кроме таблицы и вложенных частей допустимо только пояснение.
""",
    },
    "fmt_method-items": {
        "en": """
| Method | Where its tables stand |
|---|---|
| Without examples | One table right under the header of the method |
| With examples | The item `Решения` (decisions) or `Шаги` (steps), then the item `Примеры` (examples) |
""",
        "ru": """
| Метод | Где находятся таблицы |
|---|---|
| Без примеров | Одна таблица сразу под заголовком метода |
| С примерами | Пункт `Решения` или `Шаги`, затем пункт `Примеры` |
""",
    },
    "fmt_nested-type-has-fields": {
        "en": """
The item `Реквизиты` (fields) is required, the item `Инварианты` (invariants) stands after it, if there are any.
""",
        "ru": """
Пункт `Реквизиты` обязателен. Если у типа есть инварианты, после пункта `Реквизиты` идёт пункт `Инварианты`.
""",
    },
    # --- tables
    "fmt_text-in-tables": {
        "en": """
A note is one paragraph right under a heading. The generator skips notes, so a note has no rules.
""",
        "ru": """
Пояснение — это один абзац сразу под заголовком. Генератор пропускает пояснения, поэтому правила в пояснениях не записывают.
""",
    },
    "fmt_data-table-columns": {
        "en": """
| Table | Columns | In English |
|---|---|---|
| Fields | `Имя \\| Описание \\| Тип \\| Ограничение` | Name, description, type, constraint |
| Invariants | `Правило \\| Условие \\| Ошибка` | Rule, condition, error |
| Enum | `Имя \\| Описание`, then the columns of properties | Name, description |
| Technical part | `Свойство \\| Значение` | Property, value |
""",
        "ru": """
| Таблица | Колонки |
|---|---|
| Реквизиты | `Имя \\| Описание \\| Тип \\| Ограничение` |
| Инварианты | `Правило \\| Условие \\| Ошибка` |
| Перечисление | `Имя \\| Описание`, затем колонки свойств |
| Техническое соответствие | `Свойство \\| Значение` |
""",
    },
    "fmt_method-table-columns": {
        "en": """
| Table | Columns | In English |
|---|---|---|
| Decisions | `Правило \\| Условие \\| Действия \\| Ответ` | Rule, condition, actions, answer |
| Steps | `Правило \\| Шаг \\| Условие \\| Действия \\| Компенсация` | Rule, step, condition, actions, compensation |
| Examples | `Правило \\| Реквизиты \\| Параметры` | Rule, fields, parameters |
""",
        "ru": """
| Таблица | Колонки |
|---|---|
| Решения | `Правило \\| Условие \\| Действия \\| Ответ` |
| Шаги | `Правило \\| Шаг \\| Условие \\| Действия \\| Компенсация` |
| Примеры | `Правило \\| Реквизиты \\| Параметры` |
""",
    },
    # --- external objects and the code
    "model_external-folder": {
        "en": """
The folder is called `Интеграции/` (integrations) and is at the root of the specification. The folder contains only documents of external objects.
""",
        "ru": """
Папка называется `Интеграции/` и находится в корне папки спецификации. Папка содержит только документы внешних объектов.
""",
    },
    "model_external-no-tables": {
        "en": """
The document of an external object names only the methods that the code calls, without tables.
""",
        "ru": """
Документ внешнего объекта называет только методы, которые вызывает код, и не содержит таблиц методов.
""",
    },
    "model_code-in-technical-part": {
        "en": """
Paths of code files and names of database tables stand only in the section `Техническое соответствие` (technical part).
""",
        "ru": """
Пути к файлам с кодом и имена таблиц базы данных указывают только в разделе `Техническое соответствие`.
""",
    },
    # --- links
    "fmt_link-file-exists": {
        "en": """
A link looks like this: `[Clear name](path.md#Heading)`. The path starts from the folder of the document with the link.
""",
        "ru": """
Ссылку записывают так: `[Понятное имя](путь.md#Заголовок)`. Путь считают от папки документа, в котором стоит ссылка.
""",
    },
    "fmt_link-heading-exists": {
        "en": """
The heading stands after `#` as it is in the document. A space in it is written as `%20`.
""",
        "ru": """
Заголовок записывают после `#` так же, как в документе. Пробел в заголовке заменяют на `%20`.
""",
    },
    # --- proposed changes
    "fmt_no-work-status": {
        "en": """
CI shows the state of the work: the result of the checks and tests that the project has turned on. Ideas for the future are kept outside the specification.
""",
        "ru": """
Состояние работы показывает CI: результат проверок и тестов, которые включил проект. Идеи на будущее хранят вне спецификации.
""",
    },
    "fmt_change-in-own-folder": {
        "en": """
A proposed change describes work that starts now. One change is one file: `предлагаемые-изменения/<topic>.md` (proposed changes). No tests are created from it.
""",
        "ru": """
Предлагаемое изменение описывает работу, которую начинают сразу. Одно изменение — один файл: `предлагаемые-изменения/<тема>.md`. Тесты по предлагаемому изменению не создаются.
""",
    },
    "fmt_change-names-its-place": {
        "en": """
The file has one section for each changed part. The heading of the section is a link to that part: `## [Заказ: Оплатить()](../Заказ.md#Оплатить())` (order: pay).
""",
        "ru": """
Для каждой изменяемой части в файле есть отдельный раздел. Заголовок раздела — ссылка на изменяемую часть: `## [Заказ: Оплатить()](../Заказ.md#Оплатить())`.
""",
    },
    "fmt_change-action": {
        "en": """
The table has the columns of the changed table. The column `Изменение` (change) stands before them.

| Kind of change | Content of the row |
|---|---|
| `Добавить` (add) | A new row |
| `Изменить` (change) | The whole new version of the row |
| `Удалить` (delete) | The row to delete |
""",
        "ru": """
Таблица содержит колонки изменяемой таблицы. Первой стоит колонка `Изменение`.

| Вид изменения | Содержание строки |
|---|---|
| `Добавить` | Новая строка |
| `Изменить` | Полная новая редакция строки |
| `Удалить` | Удаляемая строка |
""",
    },
    "fmt_change-moved-rows-removed": {
        "en": """
When the change is done, the row is deleted from the file of the change. An added or changed row is written into the document, a deleted one is removed from it.
""",
        "ru": """
Когда изменение выполнено, строку удаляют из файла изменения. Добавленную или изменённую строку записывают в документ, а удалённую убирают из документа.
""",
    },
    "fmt_change-done-removed": {
        "en": """
A file without rows is deleted.
""",
        "ru": """
Файл, в котором не осталось строк, удаляют.
""",
    },
    "fmt_change-new-version-folder": {
        "en": """
This way is used when the whole document changes. The new version is called `<name of the document>.предлагаемое-изменение.md` (proposed change) and has the usual format, without the column `Изменение` (change). The title stays the name of the object.

If the name of the document changes too, first a separate commit renames the document and all links to it.

Not working yet: test generation stops when it meets such a file ([#30](https://github.com/MerkurevSergei/spec-driven-development/issues/30)).
""",
        "ru": """
Так поступают, если документ меняется полностью. Новая редакция называется `<имя документа>.предлагаемое-изменение.md` и записана в обычном формате, без колонки `Изменение`. Заголовок остаётся названием объекта.

Если меняется и имя документа, сначала переименовывают документ и каждую ссылку на документ. Переименование сохраняют в git отдельно от изменения.

Пока не работает: если в папке есть новая редакция, генерация останавливается ([#30](https://github.com/MerkurevSergei/spec-driven-development/issues/30)).
""",
    },
    "text_no-questions": {
        "en": """
The script finds a question by the sign `?`. The sign is allowed in four places:

| Place | Example |
|---|---|
| Text of the screen in the quotation marks « » | «Удалить заказ?» (delete the order?) |
| Code | `Удалить заказ?` |
| Type of a value that can be empty | `Дата?` (a date) |
| Address of a link | `https://example.com/?page=1` |

Proposed changes are checked too.
""",
        "ru": """
Скрипт находит вопрос по знаку `?`. Знак допустим в четырёх местах:

| Место | Пример |
|---|---|
| Текст экрана в кавычках « » | «Удалить заказ?» |
| Код | `Удалить заказ?` |
| Тип значения, которое может быть пустым | `Дата?` |
| Адрес ссылки | `https://example.com/?page=1` |

Предлагаемые изменения тоже проверяются.
""",
    },
}
