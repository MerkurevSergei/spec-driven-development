# Формат документа

Один документ описывает один объект. Примеры объектов: заказ, алгоритм выбора службы доставки, термин «Район».

## Пример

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

Пример документа с каждым разделом — [Задача.md](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/спеки/Задача.md).

## Другие документы

| Документ | Назначение |
|---|---|
| Внешний объект | Система за пределами проекта, например почтовый сервер. Описаны только методы, которые вызывает код |
| [Алгоритм](algorithms.md) | Способ найти значение, записанный предложениями |
| Предлагаемое изменение | Правка, над которой уже работают, но которой ещё нет в коде |

## Точные требования

| О чём | Правила |
|---|---|
| Заголовок, имя файла, назначение | [Начало документа](https://merkurevsergei.github.io/spec-driven-development/ru/format/document-start/) |
| Состав и порядок разделов, подразделы | [Разделы](https://merkurevsergei.github.io/spec-driven-development/ru/format/sections/) |
| Данные объекта | [Реквизиты и инварианты](https://merkurevsergei.github.io/spec-driven-development/ru/format/fields/) |
| Таблица и примеры метода | [Методы](https://merkurevsergei.github.io/spec-driven-development/ru/format/methods/) |
| Вложенные типы и списки значений | [Типы и перечисления](https://merkurevsergei.github.io/spec-driven-development/ru/format/nested-types/) |
| Свойства и вид документа | [Техническое соответствие](https://merkurevsergei.github.io/spec-driven-development/ru/format/technical/) |
| Уровни заголовков, колонки и строки таблиц | [Заголовки и таблицы](https://merkurevsergei.github.io/spec-driven-development/ru/format/tables/) |
| Запись условий, имён и дат | [Условия и обозначения](https://merkurevsergei.github.io/spec-driven-development/ru/format/expressions/) |
| Запись ссылок | [Ссылки](https://merkurevsergei.github.io/spec-driven-development/ru/format/links/) |
| Внешний объект | [Внешние объекты](https://merkurevsergei.github.io/spec-driven-development/ru/model/external-objects/) |
| Имена из кода | [Связь с кодом](https://merkurevsergei.github.io/spec-driven-development/ru/model/code/) |
| Предлагаемое изменение | [Предлагаемые изменения](https://merkurevsergei.github.io/spec-driven-development/ru/format/proposed-changes/) |
