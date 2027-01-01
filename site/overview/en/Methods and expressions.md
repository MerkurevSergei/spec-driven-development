# Methods and expressions

The notation of methods, tables, and expressions, which the author of a specification uses to describe the behavior of an object.
<!-- проверено ИИ: 39910602cd61 -->

A method describes the observable behavior of an object. The code decides how it works inside.

## Method header

`Name(Parameter: Type, Parameter: Type): Type`

| Part | Example |
|---|---|
| A method without parameters still needs brackets | `Оплатить()` (pay) |
| Parameters | `Отправить(Адрес: Строка(100), Текст: Строка(200))` (send an address and a text) |
| The type of the answer, if the method returns a value | `Факториал(N: Число(3)): Число(10)` |

## Decision table

A decision table is for a method that chooses one result by conditions.

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| ОплатаОплаченного | Статус = Оплачен | — | Ошибка «Заказ уже оплачен» |
| Оплата | — | Статус := Оплачен; ДатаОплаты := Сейчас | — |

A paid order answers with an error. Any other order becomes paid and gets today's date.

## Step table

A step table is for a method that runs several actions in a row, and any of them can fail. The column “Компенсация” (compensation) says how to undo the step if any later step fails.

| Правило | Шаг | Условие | Действия | Компенсация |
|---|---|---|---|---|
| Закрыть | 1 | — | Закрыть() | Статус := Прежнее(Статус); ДатаЗакрытия := Прежнее(ДатаЗакрытия) |
| Уведомить | 2 | Срочная | Почта.Отправить(Адрес, «Задача выполнена») | — |

Step 1 closes the task, step 2 sends a letter if the task is urgent.

## Examples

An example is needed when the generator cannot find the input for a row, such as a list of ten lines. An example gives only the input. The expected result is computed from the specification, not from the code.

| Правило | Реквизиты | Параметры |
|---|---|---|
| Шаг | — | {N: 5} |

“Реквизиты” holds only what differs from the default values. “Параметры” names every parameter.

Not working yet: an example cannot set the fields of another object ([#34](https://github.com/MerkurevSergei/spec-driven-development/issues/34)).

## Special methods

The program itself calls special methods.

| Name | Moment of the call | Purpose |
|---|---|---|
| `ПриСоздании()` (on create) | The object is created but not saved yet | Initial values that `= value` in a type cannot express |
| `ПередУдалением()` (before delete) | Before the object is deleted | Cancel related work or forbid the deletion with `Ошибка «текст»` |
| `ПриОбновлении()` (on update) | The first start of a new version, for each stored object, before `ПриЗапуске()` | Move the data when a field is renamed, removed or changes its type |
| `ПриЗапуске()` (on start) | The start of the program, for each stored object, before the first request | Restore a consistent state of the object after a restart |

## The language of expressions

Conditions, actions and answers use one language. No other notation is allowed.

| Notation | Meaning |
|---|---|
| `Реквизит` | The value of a field of this object: `Статус` |
| `Реквизит.Реквизит` | A field through a link or a nested type: `Покупатель.Баллы`. An empty link gives `null` |
| `Параметр` | A parameter of the method, by its name in the heading |
| Value of an enum | The name from its table: `Статус = Оплачен` |
| `=`, `≠`, `<`, `>`, `≤`, `≥` | Comparisons |
| `∈`, `∉` | In the list, not in the list: `Статус ∈ [Новый, Оплачен]` |
| `и`, `или`, `не` | And, or, not |
| `null` | No value |
| `+`, `-`, `*`, `/` | Arithmetic. `+` joins strings and adds an element or another list to a list |
| `[]`, `[1, 2]` | A list |
| `{Реквизит: значение}` | A value of a nested type or an object |
| `Длина(Список)` | How many elements; for a string, how many characters |
| `Первый(Список)` | The first element; `null` for an empty list |
| `КромеПервого(Список)` | The list without its first element |
| `Последние(Список, N)` | The last N elements |
| `Отбор(Список, условие)` | The elements for which the condition is true. The element is called `Э`: `Отбор(Позиции, Э.Сумма > 100)` |
| `Сейчас` | The current date and time |
| `Метод(параметры)` | A call of a method of the same object. In the answer a method can call itself |
| `Реквизит.Метод(параметры)` | A call of a method of another object through a link |
| `Реквизит := значение` | Action: set a value |
| `Для каждого Э из Список: действия` | Action: do it for each element. The actions go on to the end of the cell |
| `;` | Separates actions |
| `Прежнее(Реквизит)` | The value before this step. Only in the column “Компенсация” |
| `Ошибка «текст»` | Answer: a refusal with a text for the user |
| `—` | No condition, no action or no answer |

The only call allowed in a condition is `Длина`. The generator cannot find an input for a condition with any other call.

## Values

| Value | Notation |
|---|---|
| Number | `10`, `10.5`. The decimal mark is a point, because a comma separates parameters |
| String | `«text»` |
| Boolean | `Истина` (true), `Ложь` (false) |
| Date | `Дата«2026-10-17 15:00»` |

## Order of operations

From first to last: `.`, a minus before a number, `*` and `/`, `+` and `-`, comparisons, `не` (not), `и` (and), `или` (or). Brackets change the order.

`не` (not) stands before a yes-or-no value or before brackets: `не Срочная`, `не (А или Б)`. Before a comparison, write the opposite sign instead: `Статус ≠ Отгружен`.

A name is searched in this order: `Э`, a parameter, a field, a value of an enum.

Rules with examples: [choice by conditions](https://merkurevsergei.github.io/spec-driven-development/behavior/conditions/), [order of steps](https://merkurevsergei.github.io/spec-driven-development/behavior/steps/), [failures and compensation](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/), [special methods](https://merkurevsergei.github.io/spec-driven-development/behavior/special-methods/), [conditions and signs](https://merkurevsergei.github.io/spec-driven-development/format/expressions/), [methods](https://merkurevsergei.github.io/spec-driven-development/format/methods/), [existence of fields and names](https://merkurevsergei.github.io/spec-driven-development/data/names/), [calls of methods](https://merkurevsergei.github.io/spec-driven-development/data/calls/).
