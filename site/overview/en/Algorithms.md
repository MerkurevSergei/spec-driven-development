# Algorithms

The kinds of algorithms, which the author of a specification uses to choose the notation of an algorithm in a method of an object.
<!-- проверено ИИ: 13f5c1561add -->

An algorithm is written as a method of an object. The notation and the typical errors depend on the kind of the algorithm.

## Kinds of algorithms

| Kind | Purpose | Typical error | Notation in a method |
|---|---|---|---|
| Calculation | Compute a value by a formula | Division by zero, a number that does not fit its size | The answer of a method: `Цена * Количество` (price times quantity) |
| [Choice by conditions](https://merkurevsergei.github.io/spec-driven-development/behavior/conditions/) | Choose a result by conditions | A case is not described, and the last row runs for it | A decision table: the first row with a true condition runs |
| Selection of one value | Find one value among several | No value is found, or two are equal | `Первый(Отбор(Позиции, Э.Сумма > 100))` (the first of the selected lines), `null` for an empty list |
| [Steps with compensation](https://merkurevsergei.github.io/spec-driven-development/behavior/failures/) | Run several actions, each of which can fail | After a failure the earlier steps are not undone | A step table |
| [Loop](https://merkurevsergei.github.io/spec-driven-development/behavior/termination/) | Run one action for every element | The loop does not end | `Для каждого Э из Список: …` (for each) or a call of itself in the answer |
| [Object life cycle](https://merkurevsergei.github.io/spec-driven-development/behavior/life-cycle/) | Allow an action depending on the state | A state cannot be reached or left, or an action runs in a wrong state | An enum of states. An event is a method, waiting is a state |

One method can combine several kinds: for example, a row of a decision table holds a formula. A complex calculation goes to a separate method.

A process with more than one participant is written as an object life cycle. Every parallel branch has its own field with a state. Work where a person chooses the next step is described in the same way: the conditions of the methods define the allowed actions.

Not working yet: the script does not check the selection of one value. The author checks the case `null` and the rule for a tie ([#153](https://github.com/MerkurevSergei/spec-driven-development/issues/153)).

Not working yet: the standard has no common diagram of a process and no time limit for waiting ([#149](https://github.com/MerkurevSergei/spec-driven-development/issues/149)).
