# Types and constraints

A type defines how a value is stored. Constraints and invariants define which values are allowed.

## Kinds of types

| Kind | How it is written | Where it is defined |
|---|---|---|
| Basic | `Строка`, `Число(10)`, `Булево`, `Дата` | In the table below |
| Object | `Ссылка."Заказ"` (link to an order) | In the document “Заказ” |
| Enum | `Ссылка."СтатусЗаказа"` (link to an order status) | In the section “Типы и перечисления” |
| Nested | `Ссылка."ПозицияЗаказа"` (link to an order line) | In the section “Типы и перечисления” of the owner |
| List | `Список.Ссылка."ПозицияЗаказа"` (list of order lines) | By the type of its element |
| Optional | `?` at the end: `Дата?`. In a link it stands inside the text: `[Ссылка."Покупатель"?](Покупатель.md)` | Without `?` the value is required |
| With a default | After the type: `Ссылка."СтатусЗаказа" = Новый` | A value in the [language of expressions](methods.md#the-language-of-expressions) |

## Basic types

| Type | Meaning |
|---|---|
| `Строка`, `Строка(100)` (string) | Text. The number is the maximum length |
| `Число(10)`, `Число(15,2)` (number) | The first number is the maximum number of digits, the second is how many of them stand after the decimal point |
| `Булево` (boolean) | True or false |
| `Дата` (date) | Date and time |

## Fields

An example, the object “Заказ” (order):

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия заказа | `[Ссылка."СтатусЗаказа"](#СтатусЗаказа) = Новый` | — |
| Сумма | Сумма к оплате в рублях | Число(15,2) | ≥ 0 |
| Оплачено | Оплаченная сумма в рублях | Число(15,2) | ≥ 0 |
| Долг | Остаток к оплате в рублях | Число(15,2) | ≥ 0 «Оплата больше долга» |
| Комментарий | Пожелание покупателя | Строка(500) | Длина ≤ 300 «Не больше 300 символов»; ≠ «—» |
| ДатаОплаты | Дата оплаты. До оплаты значения нет | Дата? | — |

The fields are the status, the total, the paid sum, the debt, the comment and the payment date.

## Constraints

A constraint is a condition on one field. The name of the field is not given in it: `≥ 0`, `Длина ≥ 1` (length), `∈ [Новый, Оплачен]`.

| Case | How it is written |
|---|---|
| Length of a string or a list | `Длина ≥ 1` |
| Several conditions | With `;`, all of them must hold: `≥ 18; ≤ 120` |
| Your own error text | After the condition: `≥ 18 «Только для взрослых»` (adults only). Without it the text is “Возраст: ≥ 18”: the field and the condition |
| Optional field | The constraint is checked when the field has a value |
| Parameter of a method | It has no constraint. A row of the method answers `Ошибка «текст»` (error) to a wrong value |

## Invariants

An invariant is a condition on several fields. It stands in the subsection “Инварианты”.

| Правило | Условие | Ошибка |
|---|---|---|
| СуммаСходится | Оплачено + Долг = Сумма | — |
| ДатаТолькоУОплаченного | ДатаОплаты = null или Статус = Оплачен | «Дата оплаты только у оплаченного заказа» |

The first one says: paid plus debt is the total. If the error text is `—`, the name of the rule becomes the text. The section [“Execution of rules”](execution.md#constraints-and-invariants) says when constraints and invariants are checked.

## Enums

An enum is a subsection with the name of the type, a description and a table of values.

### СтатусЗаказа

Стадии заказа.

| Имя | Описание |
|---|---|
| Новый | Оформлен, не оплачен |
| Оплачен | Оплата получена, конечное состояние |

If an enum describes the states of an object, every state without further transitions is marked with the words «конечное состояние» (final state). Without the mark it is not known whether the missing transition is intended.

A value may have properties. Each property is one more column, and its header holds a name and a type: `Баллы: Число(3)` (points).

Not working yet: a rule cannot read a property ([#33](https://github.com/MerkurevSergei/spec-driven-development/issues/33)).

## Object boundaries

| Condition | Where to describe it |
|---|---|
| The thing is shown, searched for or counted separately | A separate document |
| The thing does not exist without another object: a line of an order | A nested type in the document of that object, even if the database has a separate table for it |
| Another object already describes this data | A link to that object, not a copy of its fields |
| A rule must hold after every method: `Оплачено + Долг = Сумма` (paid plus debt is the total) | All data of the rule is in one document, because an invariant checks only its own object |

One concept has one name in descriptions, fields, methods, code and speech. A script does not find synonyms: “client” and “buyer” are different words for it.

The terms of domain-driven design (DDD) and their counterparts:

| Term in DDD | Counterpart in the standard |
|---|---|
| Aggregate | The document of an entity. Only the entity changes its fields, the others call its methods |
| Nested entity, value object | A nested type |
| Reference to another aggregate | `Ссылка."Заказ"`: it reads a field and calls a method, but does not assign |
| Consistency between aggregates | A step table: compensation instead of a shared transaction. A refusal of another object does not start it yet ([#91](https://github.com/MerkurevSergei/spec-driven-development/issues/91)) |
| Domain service: a calculation that belongs to no single object | The document of an entity with methods and an empty table of fields |
| A system outside the project | [External object](https://merkurevsergei.github.io/spec-driven-development/model/external-objects/) |
| Ubiquitous language | Names of fields, methods and terms |
| Bounded context | The folder of the specification: inside it one name is one object. Two contexts are two folders ([#150](https://github.com/MerkurevSergei/spec-driven-development/issues/150)) |

Not working yet: the script does not find an assignment to a field of another object ([#81](https://github.com/MerkurevSergei/spec-driven-development/issues/81)).

Not working yet: the generator does not support a nested type in every case ([#32](https://github.com/MerkurevSergei/spec-driven-development/issues/32)).

Rules with examples: [data types](https://merkurevsergei.github.io/spec-driven-development/model/types/), [constraints and invariants](https://merkurevsergei.github.io/spec-driven-development/model/constraints/), [object boundaries](https://merkurevsergei.github.io/spec-driven-development/model/object-boundaries/), [unique names](https://merkurevsergei.github.io/spec-driven-development/model/unique-names/), [allowed values](https://merkurevsergei.github.io/spec-driven-development/data/allowed-values/), [object life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/).
