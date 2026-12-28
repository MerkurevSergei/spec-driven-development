# The document

One document describes one object: its data and its behavior. The number of classes in the code does not matter.

The kind of the document is written in the row `Вид` (kind) of the section “Техническое соответствие” (technical part). There are two kinds: `Объект` (object) and `Внешний объект` (external object). A complete document: [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md).

Keywords of the standard are in Russian. On these pages every keyword has its English meaning next to it.

## The folder

| What | Where |
|---|---|
| The specification | All `.md` files in the folder of the specification and in its subfolders |
| External objects | `Интеграции/` (integrations) |
| Proposed changes | `предлагаемые-изменения/` (proposed changes). They give no tests |

The file has the name of the object, and so does the heading of the document: `Заказ.md`, `# Заказ` (order). The class in the code and the names of the tests use this name too.

## Headings

| Heading | Part | Where it ends |
|---|---|---|
| `#` | Document | At the end of the file |
| `##` | Section | Before the next `##` |
| `###` | Subsection | Before the next `###` or `##` |
| `####` | Item | Before the next `####`, `###` or `##` |

A part has either one table or smaller parts. The only other thing allowed is a comment: a line that starts with `\#`. The generator skips comments, so no rules are written there.

## Sections of an object

| Section | What it holds | Subsections | Required |
|---|---|---|---|
| Реквизиты и инварианты (fields and invariants) | The data of the object and the rules that keep it consistent | Реквизиты (fields), Инварианты (invariants) | Yes, with the subsection “Реквизиты” |
| Методы (methods) | The behavior of the object | One for each method | If there is behavior |
| Типы и перечисления (types and enums) | Enums and nested types of this object | One for each type | If there are any |
| Техническое соответствие (technical part) | Kind, module, storage | None | Yes |

## Tables

The generator knows a table by its header: the same columns in the same order. A cell with nothing to say holds `—`.

| Where | Columns | In English |
|---|---|---|
| Fields | `Имя \| Описание \| Тип \| Ограничение` | Name, description, type, limit |
| Invariants | `Правило \| Условие \| Ошибка` | Rule, condition, error |
| Method with a decision table | `Правило \| Условие \| Действия \| Ответ` | Rule, condition, actions, answer |
| Method with a step table | `Правило \| Шаг \| Условие \| Действия \| Компенсация` | Rule, step, condition, actions, undo |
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

Names from the code stand only here. The owner reads the rest of the document without the code.

## External object

An external object is a mail server, a payment gateway, a log: something whose behavior we do not describe. Its document names only the methods that the code calls.

| Section | What it holds | Required |
|---|---|---|
| Методы (methods) | Headings of methods, without tables | Yes |
| Типы и перечисления (types and enums) | Only enums for parameters and answers | If there are any |
| Техническое соответствие (technical part) | `Вид` and `Модуль` | Yes |

## Links

A link looks like this: `[Clear name](path.md#Heading)`. The path starts from the document, a space in the heading is `%20`. A linked heading is used once in its document. HTML anchors are not used: editors such as Obsidian do not see them.

## Proposed change

A specification has no statuses. CI shows the state of the work: green means that the specification and the code agree, red means that the work is not finished. Ideas for the future live outside the specification.

A proposed change is work that starts now. It is a file `предлагаемые-изменения/<topic>.md`. It has one section for each changed part, and the heading of the section is a link to that part. The table is the same as in the changed part, with the column `Изменение` (change) in front.

Example: `### [Заказ: Оплатить()](../Заказ.md#Оплатить())` (order: pay)

| Изменение | Правило | Условие | Действия | Ответ |
|---|---|---|---|---|
| Изменить | Оплата | — | Статус := Оплачен; ДатаОплаты := Сейчас | — |

| Word | What the row holds |
|---|---|
| Добавить (add) | A new row |
| Изменить (change) | The whole new version of the row |
| Удалить (remove) | A row that will be gone |

When the change is done, the row moves into the document and leaves the change. An empty file is removed.

When the whole document changes, its new version stands next to it: `<name of the document>.предлагаемое-изменение.md`, in the usual format, without the column `Изменение`. If the name changes too, first rename the document and all links to it in a separate commit.

Not working yet: test generation stops when it meets such a file ([#30](https://github.com/MerkurevSergei/spec-driven-development/issues/30)).

Rules with examples: [document parts](https://merkurevsergei.github.io/spec-driven-development/notation/document-parts/), [headings](https://merkurevsergei.github.io/spec-driven-development/notation/headings/), [tables](https://merkurevsergei.github.io/spec-driven-development/notation/tables/), [links](https://merkurevsergei.github.io/spec-driven-development/notation/links/), [proposed changes](https://merkurevsergei.github.io/spec-driven-development/notation/proposed-changes/), [external systems](https://merkurevsergei.github.io/spec-driven-development/model/external-systems/), [link to the code](https://merkurevsergei.github.io/spec-driven-development/model/code/).
