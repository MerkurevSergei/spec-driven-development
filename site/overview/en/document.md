# Document structure

One document describes one object: its data and its behavior. The number of classes in the code does not matter.

The kind of the document is written in the row `Вид` (kind) of the section “Техническое соответствие” (technical part). There are two kinds: `Объект` (object) and `Внешний объект` (external object). A complete document: [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md).

Keywords of the standard are in Russian. On these pages every keyword has its English meaning next to it.

## Folder structure

| Content | Location |
|---|---|
| The specification | All `.md` files in the folder of the specification and in its subfolders |
| External objects | `Интеграции/` (integrations) |
| Proposed changes | `предлагаемые-изменения/` (proposed changes). They give no tests |

The file has the name of the object, and so does the heading of the document: `Заказ.md`, `# Заказ` (order). The class in the code and the names of the tests use this name too.

## Heading levels

| Heading | Part | Where it ends |
|---|---|---|
| `#` | Document | At the end of the file |
| `##` | Section | Before the next `##` |
| `###` | Subsection | Before the next `###` or `##` |
| `####` | Item | Before the next `####`, `###` or `##` |

A part has either one table or smaller parts. The only other thing allowed is a comment: a line that starts with `\#`. The generator skips comments, so no rules are written there.

## Sections of an object document

| Section | What it holds | Subsections | Required |
|---|---|---|---|
| Реквизиты и инварианты (fields and invariants) | The data of the object and the rules that keep it consistent | Реквизиты (fields), Инварианты (invariants) | Yes, with the subsection “Реквизиты” |
| Методы (methods) | The behavior of the object | One for each method | If there is behavior |
| Типы и перечисления (types and enums) | Enums and nested types of this object | One for each type | If there are any |
| Техническое соответствие (technical part) | Kind, module, storage | None | Yes |

## Table columns

The generator recognises a table by the names and the order of its columns. A cell without a value holds `—`.

| Where | Columns | In English |
|---|---|---|
| Fields | `Имя \| Описание \| Тип \| Ограничение` | Name, description, type, constraint |
| Invariants | `Правило \| Условие \| Ошибка` | Rule, condition, error |
| Method with a decision table | `Правило \| Условие \| Действия \| Ответ` | Rule, condition, actions, answer |
| Method with a step table | `Правило \| Шаг \| Условие \| Действия \| Компенсация` | Rule, step, condition, actions, compensation |
| Examples of a method | `Правило \| Реквизиты \| Параметры` | Rule, fields, parameters |
| Enum | `Имя \| Описание`, then columns of properties | Name, description |
| Technical part | `Свойство \| Значение` | Property, value |

The table of a method stands right in its subsection. If the method has examples, both tables move into items: “Решения” (decisions) or “Шаги” (steps), then “Примеры” (examples). A nested type always has items: “Реквизиты”, then, if needed, “Инварианты”.

## Technical part

| Property | Value | When it is needed |
|---|---|---|
| Вид (kind) | `Объект` or `Внешний объект` | Always |
| Модуль (module) | The code file with the class of the object | Always |
| Хранение (storage) | Where and how the object is stored | Only for an object that is stored |

Names from the code stand only here. The rest of the document is read without knowing the code.

## External object

An external object is a mail server, a payment gateway, a log: a system whose behavior the specification does not describe. Its document names only the methods that the code calls.

| Section | What it holds | Required |
|---|---|---|
| Методы (methods) | Headings of methods, without tables | Yes |
| Типы и перечисления (types and enums) | Only enums for parameters and answers | If there are any |
| Техническое соответствие (technical part) | `Вид` and `Модуль` | Yes |

## Links

A link looks like this: `[Clear name](path.md#Heading)`. The path starts from the document, a space in the heading is `%20`. A linked heading is used once in its document. HTML anchors are not used: some editors, such as Obsidian, do not support them.

## Proposed changes

A specification has no statuses. CI shows the state of the work: a passed check means that the code agrees with the specification, a failed one means that the work is not finished. Ideas for the future are kept outside the specification.

A proposed change is work that starts now. It is a file `предлагаемые-изменения/<topic>.md`. It has one section for each changed part, and the heading of the section is a link to that part. The table is the same as in the changed part, with the column `Изменение` (change) in front.

Example: `### [Заказ: Оплатить()](../Заказ.md#Оплатить())` (order: pay)

| Изменение | Правило | Условие | Действия | Ответ |
|---|---|---|---|---|
| Изменить | Оплата | — | Статус := Оплачен; ДатаОплаты := Сейчас | — |

| Kind of change | Content of the row |
|---|---|
| Добавить (add) | A new row |
| Изменить (change) | The whole new version of the row |
| Удалить (delete) | The row to delete |

When the change is done, the row moves into the document and leaves the change. An empty file is removed.

When the whole document changes, its new version stands next to it: `<name of the document>.предлагаемое-изменение.md`, in the usual format, without the column `Изменение`. If the name changes too, first rename the document and all links to it in a separate commit.

Not working yet: test generation stops when it meets such a file ([#30](https://github.com/MerkurevSergei/spec-driven-development/issues/30)).

Rules with examples: [document parts](https://merkurevsergei.github.io/spec-driven-development/format/document-parts/), [hierarchy of sections](https://merkurevsergei.github.io/spec-driven-development/format/headings/), [tables](https://merkurevsergei.github.io/spec-driven-development/format/tables/), [links](https://merkurevsergei.github.io/spec-driven-development/format/links/), [proposed changes](https://merkurevsergei.github.io/spec-driven-development/format/proposed-changes/), [external objects](https://merkurevsergei.github.io/spec-driven-development/model/external-objects/), [link to the code](https://merkurevsergei.github.io/spec-driven-development/model/code/).
