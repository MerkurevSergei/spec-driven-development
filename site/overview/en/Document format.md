# Document format

The kinds of objects and an example of an entity document, both of which the author of a specification uses to create a new document.
<!-- проверено ИИ: e939c0f398b2 -->

One document describes one object. Examples of objects: an order, a delivery service, the term “district”.

Keywords of the standard are in Russian. On these pages every keyword has its English meaning next to it.

## Example: the document of an entity

An order is created with the status “Новый” (new). The method “Оплатить” (pay) makes it “Оплачен” (paid) and refuses a second payment.

```markdown
# Заказ

Покупка в магазине: заказ оформляют и оплачивают.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия заказа | [Ссылка."СтатусЗаказа"](#СтатусЗаказа) = Новый | — |
| Сумма | Цена в рублях | Число(7) | ≥ 0 |

## Методы

### Оплатить()

Записать оплату, когда деньги получены. Возврат денег метод не выполняет.

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| ПовторнаяОплата | Статус ≠ Новый | — | Ошибка «Заказ уже оплачен» |
| Оплата | — | Статус := Оплачен | — |

## Типы и перечисления

### СтатусЗаказа

Стадии заказа.

| Имя | Описание |
|---|---|
| Новый | Оформлен, не оплачен |
| Оплачен | Оплата получена, конечное состояние |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Сущность |
| Модуль | `код/заказ.py` |
```

A document with every section: [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md) (task).

## Kinds of objects

| Kind of object | Purpose |
|---|---|
| Entity | Describes the data and the behavior of an object of the subject area |
| [External object](https://merkurevsergei.github.io/spec-driven-development/model/external-objects/) | Describes the methods of an outside system that the project calls |
| [Term](https://merkurevsergei.github.io/spec-driven-development/model/terms/) | Defines a concept of the subject area |

Only the documents of an entity and of an external object have the row `Вид` (kind).

A proposed change is described in a separate document until the change is in the code.

## Exact requirements

| About | Rules |
|---|---|
| Title of the document, file name, description | [Title and description of a document](https://merkurevsergei.github.io/spec-driven-development/format/document-start/) |
| Data of the entity | [Fields and invariants](https://merkurevsergei.github.io/spec-driven-development/format/fields/) |
| Table and examples of a method | [Methods](https://merkurevsergei.github.io/spec-driven-development/format/methods/) |
| Nested types and lists of values | [Types and enumerations](https://merkurevsergei.github.io/spec-driven-development/format/nested-types/) |
| Properties and kind of the document | [Technical part](https://merkurevsergei.github.io/spec-driven-development/format/technical/) |
| List of sections, their order, and subsections | [Sections](https://merkurevsergei.github.io/spec-driven-development/format/sections/) |
| Heading levels, the description under a heading, and empty lines | [Headings, descriptions, and empty lines](https://merkurevsergei.github.io/spec-driven-development/format/headings/) |
| Columns and rows of tables | [Tables](https://merkurevsergei.github.io/spec-driven-development/format/tables/) |
| How to write conditions, names, and dates | [Conditions and signs](https://merkurevsergei.github.io/spec-driven-development/format/expressions/) |
| How to write links | [Links](https://merkurevsergei.github.io/spec-driven-development/format/links/) |
| External object | [External objects](https://merkurevsergei.github.io/spec-driven-development/model/external-objects/) |
| Names from the code | [Link to the code](https://merkurevsergei.github.io/spec-driven-development/model/code/) |
| Proposed change | [Proposed changes](https://merkurevsergei.github.io/spec-driven-development/format/proposed-changes/) |
