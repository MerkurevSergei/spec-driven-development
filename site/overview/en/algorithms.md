# Algorithms

There are several kinds of algorithms, and each one is written in its own way. Choose the kind by what can go wrong.

## Kinds of algorithms

| Kind | When | How it breaks | In an object | In the document “Алгоритм” (algorithm) |
|---|---|---|---|---|
| Calculation | A formula gives the answer | Division by zero, a number that does not fit its size | The answer of a method: `Цена * Количество` (price times quantity) | The row «Сложить цену и доставку.» (add the price and the delivery) |
| [Decision](https://merkurevsergei.github.io/spec-driven-development/behavior/decision/) | Conditions choose the outcome | A case is forgotten and silently falls into the last row | A decision table: the first row with a true condition works | Several rows of one column: the value of the last row that has worked stays |
| [Choice of one](https://merkurevsergei.github.io/spec-driven-development/behavior/choice/) | One of many is needed | Nothing is found, or two are equally good | `Первый(Отбор(Позиции, Э.Сумма > 100))` (the first of the selected lines), `null` for an empty list | «Найти район заказа в «Тарифах доставки».» (find the district) and the row «Если район не найден, записать «нет».» (if it is not found, write “none”) |
| [Steps with undo](https://merkurevsergei.github.io/spec-driven-development/behavior/failure-and-undo/) | Several actions in a row, and any can fail | A step fails, and the earlier ones stay done | A step table | None: an algorithm changes nothing, it only finds values |
| [Repetition](https://merkurevsergei.github.io/spec-driven-development/behavior/repetition/) | The same for every element | It never ends | `Для каждого Э из Список: …` (for each) or a call of itself in the answer | «Разделить строку по товарам заказа.» (split the row): row 1 becomes 1.1 and 1.2 |
| [Life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/) | What is allowed depends on what has happened | A state cannot be reached or left, an action works at the wrong time | An enum of states. An event is a method, waiting is a state | None: an algorithm has no memory |

One method is one kind. If a decision needs half a page of calculation, the calculation goes to its own method or its own algorithm.

A process with several participants, as in BPMN, is written as a life cycle: an event is a method, waiting is a state. The same goes for work where a person chooses the next step: the conditions of the methods say what is allowed now.

Not working yet: there is no single view of such a process and no time limit for waiting ([#149](https://github.com/MerkurevSergei/spec-driven-development/issues/149)).

## A method or the document “Алгоритм”

| When | Where to write it |
|---|---|
| The rule changes the data of an object or answers by its fields | A method of the object: it is written in expressions, and tests are generated |
| The rule finds a value by its input, and words describe it better: how to choose a delivery service, how to build a title | The document “Алгоритм”: it is written in sentences, and the scripts check the words, the cases and the worked example. No tests come from it |

## Parts of the document “Алгоритм”

The document begins with a definition: `**Отправка** — алгоритм, который находит службу доставки.` (Shipment is an algorithm that finds the delivery service.) Then the parts go in this order:

| Part | What it holds | Required |
|---|---|---|
| `**Вход:**` (input) | A table `Параметр \| Описание \| Обязателен`: parameter, description, required. The last column holds «да» (yes), «нет» (no) or «да, если …» (yes, if) | Yes |
| `**Выход:**` (output) | A table `Параметр \| Описание` | Yes |
| `**Понятия:**` (terms) | A list `- **Имя** — описание.` (name, description) | If the algorithm needs its own words |
| `**Шаг 1. Имя**` (step 1, its name) | A table `Заполняется \| Действие \| Пример`: what is filled, action, example | Yes, at least one |
| `**Результат:**` (result) | A table with `№` and the columns: what the example gives | Yes, after every step |

## How to read the document “Алгоритм”

1. An algorithm fills a table. Its columns are the input and everything that stands in “Заполняется”.
2. Columns are filled in order. An action takes values from its own row of the table.
3. Actions of one column go from top to bottom: with «Если» (if) when the condition is true, without it always. The value of the last action that has worked stays. If none has worked, the column holds «нет» (none).
4. An action gives one value. To go through several, write «Разделить строку» (split the row).
5. «Завершить алгоритм» (end the algorithm) ends the current row: columns that are not filled hold «нет».
6. Another algorithm is called like this: `«Имя»(параметр, параметр)`. The column has the same name as its output.

Rules with examples: [input](https://merkurevsergei.github.io/spec-driven-development/values/input/), [answer](https://merkurevsergei.github.io/spec-driven-development/values/answer/), [calls](https://merkurevsergei.github.io/spec-driven-development/values/calls/), [one thing in a row](https://merkurevsergei.github.io/spec-driven-development/words/one-thing/), [form of an action](https://merkurevsergei.github.io/spec-driven-development/words/form-of-an-action/), [correct example](https://merkurevsergei.github.io/spec-driven-development/examples/correct-example/).
