# How a rule runs

The generator runs the specification itself, and so it knows what result to expect from the code. The code must behave in the same way.

## Decision table

1. Rows are checked from top to bottom. The first row with a true condition works.
2. In this row the actions run from left to right, then the answer is computed.
3. If a called method answers `Ошибка` (error), the row stops and the method answers with the same error. The actions that are done stay done, so a call that can refuse [goes first](https://merkurevsergei.github.io/spec-driven-development/behavior/failure-and-undo/).
4. After the method, limits and invariants are checked.

## Step table

1. Steps go by their numbers.
2. The condition of a step is checked right before it, after the actions of the earlier steps. If it is false, the step is skipped.
3. A step that fails counts as not done. The done steps are undone in reverse order, then the method passes the failure on.

`Прежнее(Реквизит)` (previous) brings a field back. A call of an external object is not undone by itself: a letter that is sent needs another letter, “The order is canceled”.

Not working yet: if a step answers `Ошибка` instead of failing, the earlier steps are not undone ([#91](https://github.com/MerkurevSergei/spec-driven-development/issues/91)).

## Limits and invariants

| When | What happens |
|---|---|
| The object is created, the method has ended | Limits and invariants hold |
| The method is still running | They can be broken for a moment: the sum has left one field and has not reached the other yet |
| The method calls its own method: `Закрыть()` | It is a part of the outer method, there is no separate check |
| The method calls a method of another object | That object checks itself |
| The method has ended and a rule is broken | The method answers `Ошибка «текст»` of this rule. The fields stay as they were |

There is no need to write a row “if this breaks, answer with an error”. It is needed in two cases:

- this place needs its own error text: the row works first;
- the method changes another object or calls an external one before the error: this is not undone, so the row with the error stands above. In a decision table the step “Cases” finds a forgotten row: see the rule [“A refusal changes nothing”](https://merkurevsergei.github.io/spec-driven-development/behavior/failure-and-undo/).

Not working yet: if the method itself answers `Ошибка`, limits are not checked after it ([#88](https://github.com/MerkurevSergei/spec-driven-development/issues/88)).

## External object

An object calls it through a field: `Почта.Отправить(Адрес, «текст»)` (mail, send). Both the parameters and the order of all external calls matter: `Журнал.Записать(…); Почта.Отправить(…)` means first the log, then the letter.

## The limit of a run

The number of steps and nested calls is limited. Above the limit, generation stops: «правило не завершается» (the rule never ends). This catches endless repetition. Any algorithm that ends can be written.
