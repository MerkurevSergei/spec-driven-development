# Document format

One document describes one object: for example, an order, an invoice or a customer.

Keywords of the standard are in Russian. On these pages every keyword has its English meaning next to it.

## Example

An order is created with the status “Новый” (new). The method “Оплатить” (pay) makes it “Оплачен” (paid) and refuses a second payment.

```markdown
# Заказ

\# Покупка в магазине: заказ оформляют и оплачивают.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия заказа | [Ссылка."СтатусЗаказа"](#СтатусЗаказа) = Новый | — |
| Сумма | Цена в рублях | Число(7) | ≥ 0 |

## Методы

### Оплатить()

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| ПовторнаяОплата | Статус ≠ Новый | — | Ошибка «Заказ уже оплачен» |
| Оплата | — | Статус := Оплачен | — |

## Типы и перечисления

### СтатусЗаказа

\# Стадии заказа.

| Имя | Описание |
|---|---|
| Новый | Оформлен, не оплачен |
| Оплачен | Оплата получена, конечное состояние |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Объект |
| Модуль | `код/заказ.py` |
```

A larger document: [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md) (task).

## Other documents

| Document | Purpose |
|---|---|
| External object | A system outside the project, such as a mail server. It names only the methods that the code calls |
| [Algorithm](algorithms.md) | A way to find a value, written in sentences |
| Proposed change | A change that is in work but is not in the code yet |

## Exact requirements

| About | Rules |
|---|---|
| File name, kind of document, list of sections and properties | [Document parts](https://merkurevsergei.github.io/spec-driven-development/format/document-parts/) |
| Heading levels, subsections, place of tables | [Hierarchy of sections](https://merkurevsergei.github.io/spec-driven-development/format/headings/) |
| Columns of each table | [Tables](https://merkurevsergei.github.io/spec-driven-development/format/tables/) |
| How to write links | [Links](https://merkurevsergei.github.io/spec-driven-development/format/links/) |
| External object | [External objects](https://merkurevsergei.github.io/spec-driven-development/model/external-objects/) |
| Names from the code | [Link to the code](https://merkurevsergei.github.io/spec-driven-development/model/code/) |
| Proposed change | [Proposed changes](https://merkurevsergei.github.io/spec-driven-development/format/proposed-changes/) |
