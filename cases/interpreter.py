"""Execution of a specification: the rows of decisions and steps give the expected result."""

from __future__ import annotations

import copy
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from typing import Any

from validation.spec import (
    And,
    Arithmetic,
    Assign,
    Attribute,
    Call,
    Compare,
    Constraint,
    Do,
    Field,
    ForEach,
    Invariant,
    ListOf,
    Literal,
    Method,
    Name,
    Node,
    Not,
    Now,
    Object,
    Or,
    Record,
    Refusal,
    Row,
    SpecError,
    Specification,
    Type,
    calculate,
    compare,
    walk,
)

STEPS_LIMIT = 10_000
DEPTH_LIMIT = 100
TEST_DATE = datetime(2026, 1, 15, 12, 0)

Names = dict[str, Any]  # values of fields, parameters or local names


class MethodRefused(Exception):
    """The answer `Ошибка «текст»`: the refusal that a user sees."""


class RuleBroken(MethodRefused):
    """After the method a constraint or an invariant is broken: the method refuses, the fields stay as before."""

    def __init__(self, rule: Constraint | Invariant):
        super().__init__(rule.error)
        self.rule = rule


class StepFailed(Exception):
    """The step that a case breaks on purpose."""


class NeverEnds(SpecError):
    pass


class WrongValue(SpecError):
    """An operation does not fit its values. The row where it happened adds its name to the text."""


@contextmanager
def located(where: str) -> Iterator[None]:
    try:
        yield
    except WrongValue as error:
        raise SpecError(f"{where}: {error}", error.id) from None


def _shown(value: Any) -> str:
    if isinstance(value, Instance):
        return value.object.name
    if isinstance(value, bool):
        return "Истина" if value else "Ложь"
    return "null" if value is None else f"«{value}»" if isinstance(value, str) else str(value)


def _apply(sign: str, operation: Callable[..., Any], *values: Any) -> Any:
    try:
        return operation(*values)
    except (TypeError, ZeroDivisionError) as error:
        shown = " и ".join(map(_shown, values))
        zero = isinstance(error, ZeroDivisionError)
        rule = "data_no-division-by-zero" if zero else "data_same-kind-of-values"
        raise WrongValue(f"«{sign}» не применить к {shown}", rule) from None


@dataclass
class Instance:
    """An object of the specification in the memory of the interpreter."""

    object: Object
    values: Names

    def __deepcopy__(self, memo: dict[int, Any]) -> Instance:
        if self.object.external:
            return self  # the outside world has no copy: a sent letter stays sent
        return Instance(self.object, copy.deepcopy(self.values, memo))


class Interpreter:
    """One run of a method. Its traces are read after the run: journal, skipped, before_steps."""

    def __init__(self, objects: Specification, failing: tuple[str, str, int] | None = None):
        self.objects = objects
        self.failing = failing  # the step to break: object, method, step
        self.now = TEST_DATE
        self.journal: list[tuple[str, str, tuple[Any, ...]]] = []  # calls of all external objects in order
        self.skipped: list[int] = []  # steps of the called method that its conditions skipped
        self.before_steps: dict[int, Names] = {}  # fields before every step of the called method
        self.steps = 0
        self.depth = 0
        self.previous: Names | None = None  # fields before the step that is being undone
        self.running: list[
            int
        ] = []  # instances whose methods are running: rules are checked by the outer one
        self.enumeration_values = {
            value for one in objects.values() for e in one.enumerations.values() for value in e.values
        }

    # --- objects and default values
    def create(self, name: str, values: Names, depth: int = 0) -> Instance:
        """The instance has its own copy of the values: a run can change a linked object."""
        one = self.objects[name]
        values = copy.deepcopy(values)
        fields = {
            field.name: values[field.name]
            if field.name in values
            else self._allowed_value(field, f"{name}.{field.name}", depth)
            for field in one.fields
        }
        for unknown in values:
            if unknown not in fields:
                raise SpecError(f"{name}: нет реквизита «{unknown}»", "data_names-exist")
        return Instance(one, fields)

    def default(self, kind: Type, where: str, depth: int = 0) -> Any:
        if kind.default is not None:
            return self.evaluate(kind.default, None, {}, {})
        if kind.optional:
            return None
        if kind.kind == "Строка":
            return where.rsplit(".", 1)[-1]
        if kind.kind == "Число":
            return 0
        if kind.kind == "Булево":
            return False
        if kind.kind == "Дата":
            return TEST_DATE
        if kind.kind == "Список":
            return []
        for one in self.objects.values():
            if kind.target in one.enumerations:
                return one.enumerations[kind.target].values[0]
        if kind.target not in self.objects:
            raise SpecError(f"{where}: ссылка на неизвестный тип «{kind.target}»", "model_type-link-exists")
        if depth > 3:
            raise SpecError(f"{where}: слишком глубокая цепочка ссылок")
        return self.create(kind.target, {}, depth + 1)

    def _allowed_value(self, field: Field, where: str, depth: int) -> Any:
        """The default value or, if it breaks a constraint, the number closest to zero that does not."""
        value = self.default(field.type, where, depth)
        if self.allows(field, value):
            return value
        if field.type.default is None and field.type.kind == "Число":
            numbers = around(constant for c in field.constraints for constant in constants_in(c.condition))
            for number in sorted({0} | numbers, key=lambda n: (abs(n), n)):
                if self.allows(field, number):
                    return number
        raise SpecError(
            f"{where}: значение по умолчанию {value!r} нарушает ограничение; "
            "задайте другое после «=» в колонке Тип",
            "data_default-is-allowed",
        )

    # --- constraints and invariants
    def allows(self, field: Field, value: Any) -> bool:
        return all(self._holds(constraint, field, value) for constraint in field.constraints)

    def _holds(self, constraint: Constraint, field: Field, value: Any) -> bool:
        if value is None:
            return True  # an empty optional field has nothing to constrain
        return bool(self.evaluate(constraint.condition, None, {field.name: value}, {}))

    def broken_rule(self, instance: Instance) -> Constraint | Invariant | None:
        """The first broken rule: constraints in the order of the fields, then invariants."""
        for field in instance.object.fields:
            for constraint in field.constraints:
                if not self._holds(constraint, field, instance.values[field.name]):
                    return constraint
        for invariant in instance.object.invariants:
            if not self.is_true(invariant.condition, instance, {}):
                return invariant
        return None

    # --- expressions
    def is_true(self, condition: Node | None, instance: Instance, parameters: Names) -> bool:
        return condition is None or bool(self.evaluate(condition, instance, parameters, {}))

    def _count_step(self) -> None:
        self.steps += 1
        if self.steps > STEPS_LIMIT:
            raise NeverEnds(f"правило не завершается за {STEPS_LIMIT} шагов", "behavior_rule-ends")

    def evaluate(self, node: Node, instance: Instance | None, parameters: Names, local: Names) -> Any:
        def value(part: Node) -> Any:
            return self.evaluate(part, instance, parameters, local)

        self._count_step()
        if isinstance(node, Literal):
            return node.value
        if isinstance(node, Now):
            return self.now
        if isinstance(node, Name):
            return self._name(node.name, instance, parameters, local)
        if isinstance(node, Attribute):
            return self._attribute(value(node.owner), node.name)
        if isinstance(node, Not):
            return not value(node.value)
        if isinstance(node, And):
            return bool(value(node.left)) and bool(value(node.right))
        if isinstance(node, Or):
            return bool(value(node.left)) or bool(value(node.right))
        if isinstance(node, Compare):
            return _apply(node.sign, partial(compare, node.sign), value(node.left), value(node.right))
        if isinstance(node, Arithmetic):
            return _apply(node.sign, partial(calculate, node.sign), value(node.left), value(node.right))
        if isinstance(node, ListOf):
            return [value(item) for item in node.items]
        if isinstance(node, Record):
            return {name: value(part) for name, part in node.fields.items()}
        if isinstance(node, Call):
            return self._call(node, instance, parameters, local)
        raise TypeError(node)

    def _name(self, name: str, instance: Instance | None, parameters: Names, local: Names) -> Any:
        for names in (local, parameters, instance.values if instance else {}):
            if name in names:
                return names[name]
        if name in self.enumeration_values:
            return name
        raise SpecError(f"неизвестное имя «{name}»", "data_names-exist")

    def _attribute(self, owner: Any, name: str) -> Any:
        if owner is None:
            return None
        if isinstance(owner, Instance):
            if name not in owner.values:
                text = f"у объекта {owner.object.name} нет реквизита «{name}»"
                raise SpecError(text, "data_linked-field-exists")
            return owner.values[name]
        if isinstance(owner, dict):
            return owner.get(name)
        raise SpecError(f"у значения {owner!r} нет реквизита «{name}»", "data_linked-field-exists")

    def _call(self, node: Call, instance: Instance | None, parameters: Names, local: Names) -> Any:
        def value(part: Node, **more: Any) -> Any:
            return self.evaluate(part, instance, parameters, {**local, **more})

        if node.owner is not None:
            owner = value(node.owner)
            arguments = [value(argument) for argument in node.arguments]
            if not isinstance(owner, Instance):
                raise SpecError(f"вызов «{node.method}» у значения, которое не объект", "data_called-method-exists")
            return self.call(owner, node.method, arguments)
        if node.method == "Прежнее":
            return self._previous_value(node.arguments)
        if node.method == "Отбор":
            items = value(node.arguments[0])
            return [item for item in items if value(node.arguments[1], Э=item)]
        arguments = [value(argument) for argument in node.arguments]
        if node.method == "Длина":
            return _apply("Длина", len, arguments[0])
        if node.method == "Первый":
            return arguments[0][0] if arguments[0] else None
        if node.method == "КромеПервого":
            return arguments[0][1:]
        if node.method == "Последние":
            return arguments[0][-arguments[1] :] if arguments[1] else []
        if instance is None:
            raise SpecError(f"вызов «{node.method}» вне объекта", "data_called-method-exists")
        return self.call(instance, node.method, arguments)

    def _previous_value(self, arguments: tuple[Node, ...]) -> Any:
        if self.previous is None:
            raise SpecError("«Прежнее(…)» бывает только в компенсации шага", "behavior_previous-only-in-undo")
        name = arguments[0] if len(arguments) == 1 else None
        if not isinstance(name, Name) or name.name not in self.previous:
            raise SpecError("в «Прежнее(…)» — имя реквизита объекта", "behavior_previous-only-in-undo")
        return copy.deepcopy(self.previous[name.name])

    # --- methods
    def call(self, instance: Instance, name: str, arguments: list[Any]) -> Any:
        one = instance.object
        if name not in one.methods:
            raise SpecError(f"у объекта {one.name} нет метода «{name}»", "data_called-method-exists")
        method = one.methods[name]
        where = f"{one.name}.{name}"
        if len(arguments) != len(method.parameters):
            raise SpecError(f"{where}: ожидается {len(method.parameters)} параметров", "data_call-argument-count")
        if one.external:
            self.journal.append((one.name, name, tuple(arguments)))
            return None
        parameters = {p.name: argument for p, argument in zip(method.parameters, arguments)}
        self.depth += 1
        if self.depth > DEPTH_LIMIT:
            text = f"вложенность вызовов больше {DEPTH_LIMIT}, правило не завершается"
            raise NeverEnds(f"{where}: {text}", "behavior_rule-ends")
        previous, self.previous = self.previous, None  # a nested method has its own "before the step"
        outer = id(instance) not in self.running  # a call of an own method is a part of the outer one
        before = {key: _same_objects(value) for key, value in instance.values.items()}
        self.running.append(id(instance))
        try:
            run = self._decide if method.kind == "решения" else self._run_steps
            answer = run(method, instance, parameters, where)
        finally:
            self.running.pop()
            self.depth -= 1
            self.previous = previous
        if outer:
            rule = self.broken_rule(instance)
            if rule is not None:
                instance.values = before  # the actions of the method are not applied
                raise RuleBroken(rule)
        return answer

    def _decide(self, method: Method, instance: Instance, parameters: Names, where: str) -> Any:
        for row in method.rows:
            with located(f"{where}: {row.rule}"):
                if not self.is_true(row.condition, instance, parameters):
                    continue
                self.execute(row.actions, instance, parameters, {})
                if isinstance(row.answer, Refusal):
                    raise MethodRefused(row.answer.text)
                return None if row.answer is None else self.evaluate(row.answer, instance, parameters, {})
        raise SpecError(f"{where}: ни одна строка не подошла", "behavior_last-row-open")

    def _run_steps(self, method: Method, instance: Instance, parameters: Names, where: str) -> None:
        done: list[tuple[Row, Names]] = []  # rows with the fields before them
        called = self.depth == 1
        for row in method.rows:
            if called:
                self.before_steps[row.step] = copy.deepcopy(instance.values)
            with located(f"{where}: {row.rule}"):
                # the condition is checked right before its step
                if not self.is_true(row.condition, instance, parameters):
                    if called:
                        self.skipped.append(row.step)
                    continue
                if self.failing == (instance.object.name, method.name, row.step):
                    for past, before in reversed(done):
                        self._undo(past.compensation, before, instance, parameters, f"{where}: {past.rule}")
                    raise StepFailed(f"{where}: шаг {row.step}")
                done.append((row, copy.deepcopy(instance.values)))
                self.execute(row.actions, instance, parameters, {})

    def _undo(
        self, actions: tuple[Node, ...], before: Names, instance: Instance, parameters: Names, where: str
    ) -> None:
        self.previous = before
        try:
            self.execute(actions, instance, parameters, {})
        except SpecError as error:
            raise type(error)(f"{where}: компенсация шага: {error}", error.id) from None
        finally:
            self.previous = None

    def execute(self, actions: tuple[Node, ...], instance: Instance, parameters: Names, local: Names) -> None:
        for action in actions:
            self._count_step()
            if isinstance(action, Assign):
                self._assign(action, instance, parameters, local)
            elif isinstance(action, Do):
                self._call(action.call, instance, parameters, local)
            elif isinstance(action, ForEach):
                for item in list(self.evaluate(action.items, instance, parameters, local)):
                    self.execute(action.actions, instance, parameters, {**local, action.name: item})

    def _assign(self, action: Assign, instance: Instance, parameters: Names, local: Names) -> None:
        value = self.evaluate(action.value, instance, parameters, local)
        name = action.target.name
        if isinstance(action.target, Name):
            if name not in instance.values:
                raise SpecError(f"присваивание в неизвестный реквизит «{name}»", "data_known-fields")
            instance.values[name] = value
            return
        owner = self.evaluate(action.target.owner, instance, parameters, local)
        if isinstance(owner, Instance):
            owner.values[name] = value
        elif isinstance(owner, dict):
            owner[name] = value
        else:
            text = f"присваивание в «{name}» у значения, которое не объект"
            raise SpecError(text, "data_known-fields")


def _same_objects(value: Any) -> Any:
    """A copy of lists and records that still names the same objects: a refusal does not undo what they did."""
    if isinstance(value, list):
        return [_same_objects(item) for item in value]
    if isinstance(value, dict):
        return {name: _same_objects(part) for name, part in value.items()}
    return value


def constants_in(node: Node | None) -> list[Any]:
    """Numbers, texts and other values written in an expression."""
    return [part.value for part in walk(node) if isinstance(part, Literal)]


def around(constants: Any) -> set[float]:
    """Every number with its neighbours: a mistake in a comparison shows next to the limit."""
    numbers = {c for c in constants if isinstance(c, (int, float)) and not isinstance(c, bool)}
    return {number + shift for number in numbers for shift in (-1, 0, 1)}
