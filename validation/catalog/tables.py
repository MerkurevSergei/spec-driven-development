"""Tables of the rules: lists of allowed names, columns, kinds. The title and the note of a rule say what to do with the table.

A card shows the table right under the note. Each list is written once, here: the overview tells a story and links to the rules.
"""

from __future__ import annotations

TABLES: dict[str, dict[str, str]] = {
    "fmt_known-document-kind": {
        "en": """
| Kind | What the document describes |
|---|---|
| `Сущность` (entity) | The data and the behavior of an object of the subject area |
| `Внешний объект` (external object) | A system whose behavior the specification does not describe: a mail server, a payment gateway, a log |
""",
        "ru": """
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
| `Хранение` (storage) | Where and how the object is stored | Only for an entity that is stored |
""",
        "ru": """
| Свойство | Значение | Обязательность |
|---|---|---|
| `Вид` | `Сущность` или `Внешний объект` | Обязательно |
| `Модуль` | Файл кода с классом объекта | Обязательно |
| `Хранение` | Где и как хранится объект | Только у сущности, которая хранится |
""",
    },
    "fmt_known-sections": {
        "en": """
| Section | What it holds |
|---|---|
| `Реквизиты и инварианты` (fields and invariants) | The data of the object and the rules that the data must follow. `Реквизит` is a field of the object |
| `Методы` (methods) | The behavior of the object |
| `Типы и перечисления` (types and enums) | Enums and nested types of the entity. An external object has only enums |
| `Техническое соответствие` (technical part) | Kind, module, storage |
""",
        "ru": """
| Раздел | Что содержит |
|---|---|
| `Реквизиты и инварианты` | Данные объекта и требования к данным. Реквизит — это поле объекта |
| `Методы` | Поведение объекта |
| `Типы и перечисления` | Перечисления и вложенные типы сущности. У внешнего объекта — только перечисления |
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
| `Типы и перечисления` (types and enums) | One for each type, with the name of the type. An external object has only enums |
| `Техническое соответствие` (technical part) | None |
""",
        "ru": """
| Раздел | Подразделы |
|---|---|
| `Реквизиты и инварианты` | `Реквизиты`, `Инварианты` |
| `Методы` | По одному на каждый метод, с заголовком метода |
| `Типы и перечисления` | По одному на каждый тип, с именем типа. У внешнего объекта — только перечисления |
| `Техническое соответствие` | Нет |
""",
    },
    "fmt_method-items": {
        "en": """
| Method | Where its tables stand |
|---|---|
| Without examples | One table right under the description of the method, without the heading of an item |
| With examples | The item `Решения` (decisions) or `Шаги` (steps), then the item `Примеры` (examples) |
""",
        "ru": """
| Метод | Где находятся таблицы |
|---|---|
| Без примеров | Одна таблица сразу под описанием метода, без заголовка пункта |
| С примерами | Пункт `Решения` или `Шаги`, затем пункт `Примеры` |
""",
    },
    "fmt_data-table-columns": {
        "en": """
| Table | Columns | In English |
|---|---|---|
| Fields | `Имя \\| Описание \\| Тип \\| Ограничение` | Name, description, type, constraint |
| Invariants | `Правило \\| Условие \\| Ошибка` | Rule, condition, error |
| Enum | `Имя \\| Описание`, then one column for each property. The heading of the column has the name and the type, for example `Баллы: Число(3)` | Name, description, points: number |
| Technical part | `Свойство \\| Значение` | Property, value |
""",
        "ru": """
| Таблица | Колонки |
|---|---|
| Реквизиты | `Имя \\| Описание \\| Тип \\| Ограничение` |
| Инварианты | `Правило \\| Условие \\| Ошибка` |
| Перечисление | `Имя \\| Описание`, затем по одной колонке на каждое свойство. Заголовок колонки содержит имя и тип, например `Баллы: Число(3)` |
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
    "fmt_change-action": {
        "en": """
| Kind of change | Content of the row |
|---|---|
| `Добавить` (add) | A new row |
| `Изменить` (change) | The whole new version of the row |
| `Удалить` (delete) | The row to delete |
""",
        "ru": """
| Вид изменения | Содержание строки |
|---|---|
| `Добавить` | Новая строка |
| `Изменить` | Полная новая редакция строки |
| `Удалить` | Удаляемая строка |
""",
    },
    "fmt_description-fits-heading": {
        "en": """
| Heading | What the description says |
|---|---|
| Title of the document of an entity, an external object, or one term | A definition of the object: “An item on a list” |
| Title of any other document | The topic and the purpose of the document. The topic is the question that the document covers. The purpose is what a reader uses the document for |
| Heading of a type in the document of an entity or of an external object | A definition of the type: “Stages of a task” |
| Heading of a method in the document of an entity or of an external object | The action of the method: “Mark the task as done and record the closing date” |
| A name from the standard in the document of an entity or of an external object, for example `Методы` (methods) | No description is needed: the standard says what this part holds |
| Any other heading with nested headings | The common topic of the nested parts |
| Any other heading without nested headings | No requirements for the content: the paragraph under the heading is the start of the text |
""",
        "ru": """
| Заголовок | Что указывает описание |
|---|---|
| Заголовок документа сущности, внешнего объекта или одного термина | Определение объекта: «Дело из списка» |
| Заголовок другого документа | Тему и назначение документа. Тема — вопрос, который рассматривает документ. Назначение — цель, для которой читатель использует документ |
| Заголовок типа в документе сущности или внешнего объекта | Определение типа: «Стадии задачи» |
| Заголовок метода в документе сущности или внешнего объекта | Действие метода: «Отметить задачу выполненной и записать дату закрытия» |
| Название из стандарта в документе сущности или внешнего объекта, например `Методы` | Описание не требуется: стандарт определяет содержание части |
| Другой заголовок с вложенными заголовками | Общую тему вложенных частей |
| Другой заголовок без вложенных заголовков | Требований к содержанию нет: абзац под заголовком — начало текста |
""",
    },
    "text_no-questions": {
        "en": """
| Place | Example |
|---|---|
| Text of the screen in the quotation marks « » | «Удалить заказ?» (delete the order?) |
| Code | `Удалить заказ?` |
| Type of a value that can be empty | `Дата?` (a date) |
| Address of a link | `https://example.com/?page=1` |
""",
        "ru": """
| Место | Пример |
|---|---|
| Текст экрана в кавычках « » | «Удалить заказ?» |
| Код | `Удалить заказ?` |
| Тип значения, которое может быть пустым | `Дата?` |
| Адрес ссылки | `https://example.com/?page=1` |
""",
    },
}
