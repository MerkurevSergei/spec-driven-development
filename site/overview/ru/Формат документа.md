# Формат документа

Один документ описывает один объект. Примеры объектов: заказ, служба доставки, термин «Район».

## Пример: документ сущности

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

Пример документа с каждым разделом — [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md).

## Виды объектов

| Вид объекта | Назначение |
|---|---|
| Сущность | Описание данных и поведения объекта предметной области |
| [Внешний объект](https://merkurevsergei.github.io/spec-driven-development/ru/model/external-objects/) | Описание методов внешней системы, которые вызывает проект |
| [Термин](https://merkurevsergei.github.io/spec-driven-development/ru/model/terms/) | Определение понятия предметной области |

Строку `Вид` содержат только документы сущности и внешнего объекта.

Предлагаемое изменение описывают в отдельном документе, пока изменения нет в коде.

## Точные требования

| О чём | Правила |
|---|---|
| Заголовок документа, имя файла, описание | [Заголовок и описание документа](https://merkurevsergei.github.io/spec-driven-development/ru/format/document-start/) |
| Состав и порядок разделов, подразделы | [Разделы](https://merkurevsergei.github.io/spec-driven-development/ru/format/sections/) |
| Данные сущности | [Реквизиты и инварианты](https://merkurevsergei.github.io/spec-driven-development/ru/format/fields/) |
| Таблица и примеры метода | [Методы](https://merkurevsergei.github.io/spec-driven-development/ru/format/methods/) |
| Вложенные типы и списки значений | [Типы и перечисления](https://merkurevsergei.github.io/spec-driven-development/ru/format/nested-types/) |
| Свойства и вид документа | [Техническое соответствие](https://merkurevsergei.github.io/spec-driven-development/ru/format/technical/) |
| Уровни заголовков, текст под заголовком и пустые строки | [Заголовки, пояснения и пустые строки](https://merkurevsergei.github.io/spec-driven-development/ru/format/headings/) |
| Колонки и строки таблиц | [Таблицы](https://merkurevsergei.github.io/spec-driven-development/ru/format/tables/) |
| Запись условий, имён и дат | [Условия и обозначения](https://merkurevsergei.github.io/spec-driven-development/ru/format/expressions/) |
| Запись ссылок | [Ссылки](https://merkurevsergei.github.io/spec-driven-development/ru/format/links/) |
| Внешний объект | [Внешние объекты](https://merkurevsergei.github.io/spec-driven-development/ru/model/external-objects/) |
| Имена из кода | [Связь с кодом](https://merkurevsergei.github.io/spec-driven-development/ru/model/code/) |
| Предлагаемое изменение | [Предлагаемые изменения](https://merkurevsergei.github.io/spec-driven-development/ru/format/proposed-changes/) |
