"""Search for an input: values of fields and parameters that lead a method to the needed row."""

from __future__ import annotations

import copy
import itertools
from collections.abc import Iterator, Sequence
from datetime import timedelta
from typing import Any

from cases.interpreter import (
    TEST_DATE,
    Interpreter,
    MethodRefused,
    Names,
    NeverEnds,
    RuleBroken,
    around,
    constants_in,
)
from validation.spec import (
    Assign,
    Attribute,
    Call,
    Constraint,
    ForEach,
    Invariant,
    Method,
    Name,
    Node,
    Object,
    Specification,
    Type,
    names_in,
    walk,
)

STATES_LIMIT = 5000

Input = tuple[Names, Names]  # fields that differ in the search and all the parameters


class Search:
    def __init__(self, objects: Specification):
        self.objects = objects

    def for_row(self, one: Object, method: Method, index: int) -> Input | None:
        """The conditions above the row are false and its own is true.

        An input after which every constraint and invariant holds is better: broken rules have their own cases.
        Among such inputs the best one has more visible values (site/overview/en/tests.md)."""
        conditions = [row.condition for row in method.rows]
        best, best_score, spare = None, -1, None
        for found in self.inputs(one, method, conditions):
            if any(self._holds(one, condition, *found) for condition in conditions[:index]):
                continue
            if not self._holds(one, conditions[index], *found):
                continue
            score = self._visible(one, method, found)
            if score <= best_score:
                continue
            if self.breaks(one, method, found) is None:
                best, best_score = found, score
            else:
                spare = spare or found
        return best or spare

    def for_steps(self, one: Object, method: Method, skipped: int | None = None) -> Input | None:
        """Only the step with this index is skipped, or none.

        The best input has a condition that the steps before have changed (+2) and that stands at its limit (+1)."""
        needed = [] if skipped is None else [method.rows[skipped].step]
        rows = [r for i, r in enumerate(method.rows) if r.condition is not None and skipped in (None, i)]
        best, best_score = None, (-1, -1)
        for fields, parameters in self.inputs(one, method, [row.condition for row in method.rows]):
            run = Interpreter(self.objects)
            try:
                run.call(run.create(one.name, fields), method.name, arguments_of(method, parameters))
            except MethodRefused:
                continue
            if run.skipped != needed:
                continue
            points = 0
            for row in rows:
                before = run.before_steps[row.step]
                holds = self._holds(one, row.condition, before, parameters)
                if self._holds(one, row.condition, fields, parameters) != holds:
                    points += 2
                if self._at_the_limit(one, row.condition, before, parameters, holds):
                    points += 1
            score = (points, self._visible(one, method, (fields, parameters)))
            if score > best_score:
                best, best_score = (fields, parameters), score
        return best

    def for_broken_rule(self, one: Object, method: Method, rule: Constraint | Invariant) -> Input | None:
        """After the method the rule would be broken."""
        conditions = [*(row.condition for row in method.rows), rule.condition]
        inputs = self.inputs(one, method, conditions)
        return next((found for found in inputs if self.breaks(one, method, found) is rule), None)

    def inputs(self, one: Object, method: Method, conditions: Sequence[Node | None]) -> Iterator[Input]:
        """Values of everything that the conditions, the actions and the answers read. Constraints and invariants hold."""
        names, constants = _read_by(method), []
        for condition in conditions:
            names |= names_in(condition)
            constants += constants_in(condition)
        # Fields of one invariant change together. With Статус = Закрыта and an empty ДатаЗакрытия the state is wrong.
        waiting = [invariant.condition for invariant in one.invariants]
        while linked := [condition for condition in waiting if names_in(condition) & names]:
            for condition in linked:
                names |= names_in(condition)
                constants += constants_in(condition)
            waiting = [condition for condition in waiting if condition not in linked]

        run = Interpreter(self.objects)
        fields = [field for field in one.fields if field.name in names]
        values = []
        for field in fields:
            where = f"{one.name}.{field.name}"
            values.append([v for v in _candidates(field.type, constants, run, where) if run.allows(field, v)])
        for parameter in method.parameters:
            where = f"{one.name}.{method.name}.{parameter.name}"
            values.append(_candidates(parameter.type, constants, run, where))
        for chosen in itertools.islice(itertools.product(*values), STATES_LIMIT):
            state = {field.name: value for field, value in zip(fields, chosen)}
            if run.broken_rule(run.create(one.name, state)) is None:
                yield state, {p.name: value for p, value in zip(method.parameters, chosen[len(fields) :])}

    def breaks(self, one: Object, method: Method, found: Input) -> Constraint | Invariant | None:
        """The rule that this call would break."""
        fields, parameters = found
        run = Interpreter(self.objects)
        try:
            run.call(run.create(one.name, fields), method.name, arguments_of(method, parameters))
        except RuleBroken as refusal:
            return refusal.rule
        except (MethodRefused, NeverEnds):
            pass
        return None

    def _holds(self, one: Object, condition: Node | None, fields: Names, parameters: Names) -> bool:
        if condition is None:
            return True
        run = Interpreter(self.objects)
        return run.is_true(condition, run.create(one.name, fields), parameters)

    def _at_the_limit(
        self, one: Object, condition: Node | None, fields: Names, parameters: Names, holds: bool
    ) -> bool:
        """A shift of one number by 1 changes the condition."""
        for name in names_in(condition):
            for names in (fields, parameters):
                number = names.get(name)
                if not isinstance(number, (int, float)) or isinstance(number, bool):
                    continue
                for shift in (-1, 1):
                    shifted = {**names, name: number + shift}
                    pair = (shifted, parameters) if names is fields else (fields, shifted)
                    if self._holds(one, condition, *pair) != holds:
                        return True
        return False

    def _visible(self, one: Object, method: Method, found: Input) -> int:
        """How many values are not "empty": they show whether the code has read them."""
        fields, parameters = found
        types = {f.name: f.type for f in one.fields}, {p.name: p.type for p in method.parameters}
        return sum(
            self._is_visible(kinds[name], value)
            for kinds, names in zip(types, (fields, parameters))
            for name, value in names.items()
        )

    def _is_visible(self, kind: Type, value: Any) -> bool:
        if value is None or value is False or value in ([], "", 0, TEST_DATE):
            return False
        if kind.kind != "Ссылка":
            return True
        enumerations = [
            one.enumerations[kind.target] for one in self.objects.values() if kind.target in one.enumerations
        ]
        return bool(enumerations) and value != enumerations[0].values[0]


def arguments_of(method: Method, parameters: Names) -> list[Any]:
    """Copies: a run can change an object that it gets as a parameter."""
    return [copy.deepcopy(parameters[parameter.name]) for parameter in method.parameters]


def changed_by(one: Object, method: Method, seen: set[str] | None = None) -> set[str]:
    """Fields that the method can change, together with the own methods that it calls."""
    seen = set() if seen is None else seen
    seen.add(method.name)
    changed: set[str] = set()
    for node in _nodes(method):
        for part in walk(node):
            if isinstance(part, Assign):
                target: Node = part.target
                while isinstance(target, Attribute):
                    target = target.owner
                changed |= {target.name} if isinstance(target, Name) else set()
            elif isinstance(part, Call) and part.owner is None and part.method in {*one.methods} - seen:
                changed |= changed_by(one, one.methods[part.method], seen)
    return changed


def _nodes(method: Method) -> Iterator[Node | None]:
    for row in method.rows:
        yield from (*row.actions, *row.compensation, row.answer)


def _read_by(method: Method) -> set[str]:
    """Names that the actions, the compensations and the answers read. A field that is only assigned is not read."""
    return set().union(*map(_read_in, _nodes(method)))


def _read_in(node: Node | None) -> set[str]:
    if isinstance(node, Assign):
        owner = node.target.owner if isinstance(node.target, Attribute) else None
        return names_in(owner) | names_in(node.value)
    if isinstance(node, ForEach):
        return names_in(node.items).union(*map(_read_in, node.actions))
    return names_in(node)


def _candidates(kind: Type, constants: list[Any], run: Interpreter, where: str) -> list[Any]:
    default = run.default(kind, where)
    values = [default]
    if kind.kind == "Булево":
        values += [False, True]
    elif kind.kind == "Число":
        values += sorted({0, 1} | around(constants))
    elif kind.kind == "Строка":
        values += [constant for constant in constants if isinstance(constant, str)]
    elif kind.kind == "Дата":
        values += [TEST_DATE, TEST_DATE - timedelta(days=1)]
    elif kind.kind == "Список" and kind.item:
        values += [[], [run.default(kind.item, where)]]
    elif kind.kind == "Ссылка":
        for one in run.objects.values():
            if kind.target in one.enumerations:
                values += one.enumerations[kind.target].values
    if kind.optional:
        values.append(None)
    unique: list[Any] = []
    for value in values:
        if value not in unique:
            unique.append(value)
    return unique
