# Types and limits

A type says how a value is stored. Limits and invariants say which values are allowed.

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
| `Число(10)`, `Число(15,2)` (number) | The first number is how many digits in total, the second is how many of them stand after the decimal point |
| `Булево` (boolean) | True or false |
| `Дата` (date) | Date and time |

## Fields

An example, the object “Заказ” (order):

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия заказа | [Ссылка."СтатусЗаказа"](#статусзаказа) = Новый | — |
| Сумма | Сумма к оплате в рублях | Число(15,2) | ≥ 0 |
| Оплачено | Сколько оплачено | Число(15,2) | ≥ 0 |
| Долг | Сколько осталось оплатить | Число(15,2) | ≥ 0 «Оплата больше долга» |
| Комментарий | Пожелание покупателя | Строка(500) | Длина ≤ 300 «Не больше 300 символов»; ≠ «—» |
| ДатаОплаты | Когда оплачен; пусто до оплаты | Дата? | — |

The fields are the status, the total, the paid sum, the debt, the comment and the payment date.

## Limit

A condition on one field. The name of the field is not repeated: `≥ 0`, `Длина ≥ 1` (length), `∈ [Новый, Оплачен]`.

| Case | How it is written |
|---|---|
| Length of a string or a list | `Длина ≥ 1` |
| Several conditions | With `;`, all of them must hold: `≥ 18; ≤ 120` |
| Your own error text | After the condition: `≥ 18 «Только для взрослых»` (adults only). Without it the text is “Возраст: ≥ 18”: the field and the condition |
| Optional field | The limit is checked when the field has a value |
| Parameter of a method | It has no limit. A row of the method answers `Ошибка «текст»` (error) to a bad value |

## Invariant

A condition on several fields. It stands in the subsection “Инварианты”.

| Правило | Условие | Ошибка |
|---|---|---|
| СуммаСходится | Оплачено + Долг = Сумма | — |
| ДатаТолькоУОплаченного | ДатаОплаты = null или Статус = Оплачен | «Дата оплаты только у оплаченного заказа» |

The first one says: paid plus debt is the total. If the error text is `—`, the name of the rule becomes the text. When limits and invariants are checked: see [“How a rule runs”](execution.md#limits-and-invariants).

## Enum

A subsection with the name of the type, a comment and a table of values.

### СтатусЗаказа

| Имя | Описание |
|---|---|
| Новый | Оформлен, не оплачен |
| Оплачен | Оплата получена, конечное состояние |

If the values are states of an object, the last one is called so: «конечное состояние» (the last state). Otherwise nobody sees whether it is meant or a method is forgotten.

A value may have properties. Each property is one more column, and its header holds a name and a type: `Баллы: Число(3)` (points).

Not working yet: a rule cannot read a property ([#33](https://github.com/MerkurevSergei/spec-driven-development/issues/33)).

## Where an object ends

| When | Where to describe it |
|---|---|
| People see it, search for it or count it on its own | Its own document |
| It means nothing without its owner, like a line of an order | A nested type in the document of the owner, even if it has its own table in the database |
| Another object already describes this data | A link to that object, not a copy of its fields |
| A rule must hold at every moment, not “a little later”: the order sum equals the sum of its lines | Everything that the rule names stands in one document: an invariant protects only its own object |

One thing has one name everywhere: in descriptions, fields, methods, code and speech. A script does not see synonyms: “client” and “buyer” are two words for it.

For those who know domain-driven design (DDD):

| In DDD | Here |
|---|---|
| Aggregate | The document of an object. Only the object changes its fields, the others call its methods |
| Nested entity, value object | A nested type |
| Reference to another aggregate | `Ссылка."Заказ"`: it reads a field and calls a method, but does not assign |
| Consistency between aggregates | A step table: undo instead of a shared transaction |
| Domain service: a calculation that belongs to no single object | The document [“Алгоритм”](algorithms.md) |
| Someone else's system | [External object](document.md#external-object) |
| Ubiquitous language | Names of fields, methods and terms |
| Bounded context | The folder of the specification: inside it one name is one object. Two contexts are two folders ([#150](https://github.com/MerkurevSergei/spec-driven-development/issues/150)) |

Not working yet: the generator does not understand a nested type everywhere ([#32](https://github.com/MerkurevSergei/spec-driven-development/issues/32)).

Rules with examples: [types](https://merkurevsergei.github.io/spec-driven-development/model/types/), [always true](https://merkurevsergei.github.io/spec-driven-development/model/always-true/), [borders of an object](https://merkurevsergei.github.io/spec-driven-development/model/borders-of-an-object/), [one name, one thing](https://merkurevsergei.github.io/spec-driven-development/model/one-name-one-thing/), [a value fits](https://merkurevsergei.github.io/spec-driven-development/values/value-fits/), [life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/).
