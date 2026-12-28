# Algorithms

The notation of an algorithm depends on its kind. Each kind has its typical errors.

## Kinds of algorithms

| Kind | Purpose | Typical error | Notation in an object | Notation in the document “Алгоритм” (algorithm) |
|---|---|---|---|---|
| Calculation | Compute a value by a formula | Division by zero, a number that does not fit its size | The answer of a method: `Цена * Количество` (price times quantity) | The row «Сложить цену и доставку.» (add the price and the delivery) |
| [Choice by conditions](https://merkurevsergei.github.io/spec-driven-development/behavior/conditions/) | Choose a result by conditions | A case is not described, and the last row runs for it | A decision table: the first row with a true condition runs | Several rows of one column: the value of the last row that has run stays |
| [Selection of one value](https://merkurevsergei.github.io/spec-driven-development/behavior/selection/) | Find one value among several | No value is found, or two are equal | `Первый(Отбор(Позиции, Э.Сумма > 100))` (the first of the selected lines), `null` for an empty list | «Найти район заказа в «Тарифах доставки».» (find the district) and the row «Если район не найден, записать «нет».» (if it is not found, write “none”) |
| [Steps with compensation](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/) | Run several actions, each of which can fail | After a failure the earlier steps are not undone | A step table | None: an algorithm changes no data, it only finds values |
| [Loop](https://merkurevsergei.github.io/spec-driven-development/behavior/termination/) | Run one action for every element | The loop does not end | `Для каждого Э из Список: …` (for each) or a call of itself in the answer | «Разделить строку по товарам заказа.» (split the row): row 1 becomes 1.1 and 1.2 |
| [Object life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/) | Allow an action depending on the state | A state cannot be reached or left, or an action runs in a wrong state | An enum of states. An event is a method, waiting is a state | None: an algorithm keeps no state |

One method can combine several kinds: for example, a row of a decision table holds a formula. A complex calculation goes to a separate method or algorithm.

A process with several participants, which BPMN (Business Process Model and Notation) shows as a diagram, is written as an object life cycle. Every parallel branch has its own field with a state. Work where a person chooses the next step is described in the same way: the conditions of the methods define the allowed actions.

Not working yet: a script checks the selection of one value only in a document “Алгоритм” (algorithm). In a method the author checks the case `null` and the rule for a tie ([#153](https://github.com/MerkurevSergei/spec-driven-development/issues/153)).

Not working yet: the standard has no common diagram of a process and no time limit for waiting ([#149](https://github.com/MerkurevSergei/spec-driven-development/issues/149)).

## Choice between a method and the document “Алгоритм”

| Condition | Where to describe it |
|---|---|
| The rule changes the data of an object or answers by its fields | A method of the object: it is written in expressions, and tests are generated |
| The rule finds a value by its input, and words describe it better: how to choose a delivery service, how to build a title | The document “Алгоритм”: it is written in sentences, and the scripts check the words, the cases and the worked example. No tests come from it |

## Parts of the document “Алгоритм”

The document begins with a title that is the name of the file, `# Отправка`. Under it stands a definition: `**Отправка** — алгоритм, который находит службу доставки.` (Shipment is an algorithm that finds the delivery service.) Then the parts go in this order:

| Part | Content | Required |
|---|---|---|
| `**Вход:**` (input) | A table `Параметр \| Описание \| Обязателен`: parameter, description, required. The last column holds «да» (yes), «нет» (no) or «да, если …» (yes, if) | Yes |
| `**Выход:**` (output) | A table `Параметр \| Описание` | Yes |
| `**Понятия:**` (terms) | A list `- **Имя** — описание.` (name, description) | If the algorithm needs its own words |
| `**Шаг 1. Имя**` (step 1, its name) | A table `Заполняется \| Действие \| Пример`: what is filled, action, example | Yes, at least one |
| `**Результат:**` (result) | A table with `№` and the columns: what the example gives | Yes, after every step |

## Reading order of the document “Алгоритм”

1. An algorithm fills a table. Its columns are the input and everything that stands in “Заполняется”.
2. Columns are filled in order. An action takes values from its own row of the table.
3. Actions of one column go from top to bottom: with «Если» (if) when the condition is true, without it in every case. The value of the last action that has run stays. If none has run, the column holds «нет» (none).
4. An action gives one value. To go through several, write «Разделить строку» (split the row).
5. «Завершить алгоритм» (end the algorithm) ends the current row: columns that are not filled hold «нет».
6. Another algorithm is called like this: `«Имя»(параметр, параметр)`. The column has the same name as its output.

Rules with examples: [parts of an algorithm](https://merkurevsergei.github.io/spec-driven-development/format/algorithm/), [input parameters](https://merkurevsergei.github.io/spec-driven-development/data/input/), [output data](https://merkurevsergei.github.io/spec-driven-development/data/output/), [calls of algorithms and methods](https://merkurevsergei.github.io/spec-driven-development/data/calls/), [sentence structure](https://merkurevsergei.github.io/spec-driven-development/wording/sentence-structure/), [action wording](https://merkurevsergei.github.io/spec-driven-development/wording/action-wording/), [correctness of an example](https://merkurevsergei.github.io/spec-driven-development/examples/correctness/).
