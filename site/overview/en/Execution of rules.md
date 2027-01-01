# Execution of rules

The order in which tables run and constraints are checked, which a developer follows to write code with the same result as the generator.
<!-- проверено ИИ: 3ed58d15bd67 -->

The generator runs the specification and so finds the expected result. The code must give the same result.

## Decision table

1. Rows are checked from top to bottom. The first row with a true condition runs.
2. In this row the actions run from left to right, then the answer is computed.
3. If a called method answers `Ошибка` (error), the row stops and the method answers with the same error. The actions that are done stay done, so a call that can refuse [runs first](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/).
4. After the method, constraints and invariants are checked.

## Step table

1. Steps go by their numbers.
2. The condition of a step is checked right before it, after the actions of the earlier steps. If it is false, the step is skipped.
3. A step that fails counts as not done. The compensations of the completed steps run in reverse order, then the method passes the failure to its caller.

`Прежнее(Реквизит)` (previous) brings a field back. A call of an external object cannot be undone in this way: after a sent letter goes a second one, “The order is canceled”.

Not working yet: if a step answers `Ошибка` instead of failing, the compensations do not run ([#91](https://github.com/MerkurevSergei/spec-driven-development/issues/91)).

## Constraints and invariants

| Moment | Check |
|---|---|
| The object is created, the method has ended | Constraints and invariants must hold |
| The method is still running | A temporary violation is allowed: the sum has left one field and has not reached the other yet |
| The method calls its own method: `Закрыть()` | It is a part of the outer method, there is no separate check |
| The method calls a method of another object | That object checks itself |
| The method has ended and a rule is broken | The method answers `Ошибка «текст»` of this rule. The fields stay as they were |
| An optional field has no value | The constraint of this field is not checked |

A separate row for a check of these rules is needed only in two cases:

- this place needs another error text: the row runs before the rule;
- the method changes another object or calls an external one before the error: this is not undone, so the row with the error stands above. If a decision table has no such row, the step “Cases” finds this: see the rule [“A refusal changes nothing”](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/).

Not working yet: if the method itself answers `Ошибка`, constraints are not checked after it ([#88](https://github.com/MerkurevSergei/spec-driven-development/issues/88)).

## External object

An object calls it through a field: `Почта.Отправить(Адрес, «текст»)` (mail, send). The tests compare the parameters and the common order of all external calls: `Журнал.Записать(…); Почта.Отправить(…)` means first the log, then the letter.

## Execution limit

One rule takes at most 10 000 steps and 100 nested calls. Above the limit, generation stops with the message «правило не завершается» (the rule does not end). The usual reason is an endless loop.
