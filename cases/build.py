"""All the cases of a specification: what each table of a document gives is in site/overview/en/Test generation.md."""

from __future__ import annotations

import copy
from collections.abc import Mapping
from typing import Any

from cases import describe
from cases.interpreter import (
    Instance,
    Interpreter,
    MethodRefused,
    Names,
    NeverEnds,
    RuleBroken,
    StepFailed,
    located,
)
from cases.model import (
    Answer,
    Case,
    ClassCase,
    Created,
    EnumerationCase,
    External,
    ExternalCall,
    FailedStep,
    FieldsCase,
    Group,
    MethodCase,
    Refused,
    Value,
)
from cases.search import Input, Search, arguments_of
from validation.spec import (
    Call,
    Constraint,
    Invariant,
    Method,
    Node,
    Object,
    SpecError,
    Specification,
    actions_of,
    changed_by,
    names_in,
    walk,
)


def build(objects: Specification, silent: Mapping[str, frozenset[str]] | None = None) -> list[Group]:
    """silent: objects that need cases → names of the rules that must not stop this step. None: all, no names."""
    if silent is None:
        silent = dict.fromkeys(objects, frozenset())
    groups = []
    for one in objects.values():
        if one.name in silent and not one.external:
            off = silent[one.name]
            try:
                groups += _groups(one, objects, off)
            except SpecError as error:
                name = f" [{error.id}]" if error.id else ""
                why = " (правило выключено, но без этого места дальше не пойти)" if error.id in off else ""
                raise SpecError(f"{error}{name}{why}", error.id) from None
    _check_names_are_unique(groups)
    return [group for group in groups if group.cases]


def _groups(one: Object, objects: Specification, silent: frozenset[str]) -> list[Group]:
    if "model_defaults-keep-invariants" not in silent:
        _check_defaults(one, objects)
    methods = one.methods.values()
    return [_data(one, objects), *(_MethodCases(one, m, objects, silent).group() for m in methods)]


def _check_defaults(one: Object, objects: Specification) -> None:
    run = Interpreter(objects)
    rule = run.broken_rule(run.create(one.name, {}))
    if isinstance(rule, Invariant):
        raise SpecError(
            f"{one.name}: значения по умолчанию нарушают инвариант «{rule.rule}»; "
            "задайте их после «=» в колонке Тип",
            "model_defaults-keep-invariants",
        )


def _check_names_are_unique(groups: list[Group]) -> None:
    seen = set()
    for case in (case for group in groups for case in group.cases):
        if case.name in seen:
            raise SpecError(f"имя теста test_{case.name} повторяется")
        seen.add(case.name)


# ---------------------------------------------------------------- data of an object


def _data(one: Object, objects: Specification) -> Group:
    instance = Interpreter(objects).create(one.name, {})
    names = ", ".join(field.name for field in one.fields)
    about = f"Реквизиты {names} создаются со значениями по умолчанию и читаются без потерь"
    cases: list[Case] = [FieldsCase(f"{one.name}_Реквизиты", [about], _created(instance), _state(instance))]
    for enumeration in one.enumerations.values():
        about = f"{enumeration.name}: значения {', '.join(enumeration.values)} в этом порядке"
        cases.append(
            EnumerationCase(f"{one.name}_{enumeration.name}", [about], enumeration.name, enumeration.values)
        )
    if one.module:
        about = f"Класс {one.name} есть в модуле {one.module}"
        cases.append(ClassCase(f"{one.name}_Реализация", [about], one.name, one.module))
    return Group(one.name, f"{one.name}: реквизиты, перечисления и реализация", cases)


# ---------------------------------------------------------------- one method


class _MethodCases:
    def __init__(self, one: Object, method: Method, objects: Specification, silent: frozenset[str]):
        self.silent = silent
        self.object = one
        self.method = method
        self.objects = objects
        self.search = Search(objects)
        self.describer = describe.Describer(Interpreter(objects).enumeration_values)
        self.where = f"{one.name}.{method.name}"
        self.name = f"{one.name}_{method.name}"
        self.cases: list[Case] = []
        # A row that answers an error says itself what stays. A rule or a called method refuses when the actions
        # before it are already done. Steps are not here: they have «Компенсация».
        self.can_leave = (
            method.kind == "решения"
            and "behavior_refusal-changes-nothing" not in silent
            and any(isinstance(part, Call) for node in actions_of(method) for part in walk(node))
        )

    def group(self) -> Group:
        with located(self.where):
            if self.method.kind == "решения":
                self._decisions()
                if self.can_leave:
                    self._check_refusals()
            else:
                self._steps()
            self._examples()
            self._broken_rules()
        parameters = ", ".join(parameter.name for parameter in self.method.parameters)
        return Group(self.name, f"{self.where}({parameters})", self.cases)

    def _not_reached(self, rule: str, text: str) -> None:
        """No input gives this row. An example can show the row instead, or the rule is off and it has no case."""
        shown = any(example.rule == rule for example in self.method.examples)
        if not shown and "behavior_reachable-row" not in self.silent:
            raise SpecError(f"{self.where}: {text}", "behavior_reachable-row")

    def _decisions(self) -> None:
        for index, row in enumerate(self.method.rows):
            found = self.search.for_row(self.object, self.method, index)
            if found:
                when = f"если {row.text.condition}" if row.condition else "иначе" if index else "всегда"
                self._add(row.rule, f"{row.rule}: {when} → {describe.outcome(row)}", found)
            else:
                text = f"для строки «{row.rule}» не подобрать состояние; добавьте таблицу Примеры"
                self._not_reached(row.rule, text)

    def _check_refusals(self) -> None:
        changed = changed_by(actions_of(self.method), self.object)
        rules = [r.condition for _, r in _rules(self.object) if names_in(r.condition) & changed]
        conditions = [*(row.condition for row in self.method.rows), *rules]
        for found in self.search.inputs(self.object, self.method, conditions):
            self._check_refusal(found)

    def _check_refusal(self, found: Input) -> None:
        fields, parameters = found
        run = _Watched(self.objects)
        instance, arguments = run.create(self.object.name, fields), arguments_of(self.method, parameters)
        run.watch([instance, *arguments])
        try:
            run.call(instance, self.method.name, arguments)
        except NeverEnds:
            pass
        except MethodRefused as refusal:
            left = run.left(instance, isinstance(refusal, RuleBroken))
            if left:
                why = describe.rule(refusal.rule) if isinstance(refusal, RuleBroken) else f"«{refusal}»"
                raise SpecError(
                    f"{self.where}: метод отказывает, {why}, а сделанное остаётся: {', '.join(left)}. "
                    f"{self._shown_input(found)}. Поставьте выше строку с ответом «Ошибка»; если это "
                    "должно остаться, назовите действия в ней",
                    "behavior_refusal-changes-nothing",
                ) from None

    def _shown_input(self, found: Input) -> str:
        """Parameters and the fields that differ from the default values."""
        fields, parameters = found
        run = Interpreter(self.objects)
        special = {
            name: _value(value)
            for name, value in fields.items()
            if value != run.default(_field_type(self.object, name), f"{self.object.name}.{name}")
        }
        return self.describer.input({**special, **{name: _value(v) for name, v in parameters.items()}})

    def _steps(self) -> None:
        rows = self.method.rows
        everything = self.search.for_steps(self.object, self.method)
        if everything is None:
            text = "не подобрать состояние, где все шаги выполняются"
            raise SpecError(f"{self.where}: {text}", "behavior_reachable-row")
        order = ", ".join(f"{row.step} {row.rule}" for row in rows)
        self._add("ВсеШаги", f"Все шаги по порядку: {order}", everything)
        for index, row in enumerate(rows):
            step = f"{row.step} {row.rule}"
            if row.condition is not None:
                found = self.search.for_steps(self.object, self.method, skipped=index)
                if found:
                    about = f"Шаг {step} пропускается: условие «{row.text.condition}» ложно перед шагом"
                    self._add(f"Без{row.rule}", about, found)
                else:
                    self._not_reached(
                        row.rule,
                        f"шаг {step}: не подобрать вход, где условие «{row.text.condition}» "
                        "перед шагом ложно; уберите условие или добавьте таблицу Примеры",
                    )
            undone = ", ".join(f"{r.step} {r.rule}" for r in reversed(rows[:index]) if r.compensation)
            if undone:
                about = f"Сбой на шаге {step} → компенсация шагов {undone}"
                self._add(f"СбойНаШаге{row.step}", about, everything, failing=row.step)

    def _examples(self) -> None:
        run = Interpreter(self.objects)

        def values(record: Node | None) -> Names:
            return dict(run.evaluate(record, None, {}, {})) if record else {}

        for number, example in enumerate(self.method.examples, 1):
            fields, parameters = values(example.fields), values(example.parameters)
            broken = run.broken_rule(run.create(self.object.name, fields))
            if broken is not None:
                raise SpecError(
                    f"{self.where}: Примеры: пример {number} к правилу «{example.rule}» "
                    f"нарушает {describe.rule(broken)}",
                    "example_keeps-limits",
                )
            row = next(row for row in self.method.rows if row.rule == example.rule)
            about = f"Пример {number} к правилу {example.rule} → {describe.outcome(row)}"
            self._add(f"{example.rule}_пример{number}", about, (fields, parameters))

    def _broken_rules(self) -> None:
        """For every rule about a field that the method changes: an input after which the rule would be broken."""
        changed = changed_by(actions_of(self.method), self.object)
        for name, rule in _rules(self.object):
            if names_in(rule.condition) & changed:
                found = self.search.for_broken_rule(self.object, self.method, rule)
                if found:
                    about = f"{name}: после метода не держится {describe.rule(rule)} → Ошибка «{rule.error}»"
                    self._add(name, about, found)

    def _add(self, name: str, about: str, found: Input, failing: int | None = None) -> None:
        """Run the method on the input and write down what the specification gives."""
        if self.can_leave:
            self._check_refusal(found)
        fields, parameters = found
        step = None if failing is None else (self.object.name, self.method.name, failing)
        run = Interpreter(self.objects, failing=step)
        instance = run.create(self.object.name, fields)
        before, created = _state(instance), _created(instance)
        given = {p.name: _value(parameters[p.name]) for p in self.method.parameters}
        result: Answer | Refused | FailedStep | None = None
        try:
            answer = run.call(instance, self.method.name, arguments_of(self.method, parameters))
            if self.method.answer is not None:
                result = Answer(_value(answer))
        except MethodRefused as refusal:
            result = Refused(str(refusal))
        except StepFailed:
            result = FailedStep(failing or 0)
        after = _state(instance)
        calls = [ExternalCall(one, method, tuple(map(_value, a))) for one, method, a in run.journal]
        changes = {name: value for name, value in after.items() if value != before[name]}
        self.cases.append(
            MethodCase(
                f"{self.name}_{name}",
                [
                    about,
                    self._shown_input(found),
                    self.describer.expected(result, changes, calls),
                ],
                created,
                self.method.name,
                list(given.values()),
                run.now,
                result,
                after,
                calls,
            )
        )


class _Watched(Interpreter):
    """Remembers what was done when the method called another one: that one can refuse."""

    def watch(self, values: list[Any]) -> None:
        self.watched: dict[int, Instance] = {}
        self._find(values)
        self.before = self._now()
        self.at_call: tuple[dict[tuple[int, str], Any], int] | None = None  # fields, number of external calls

    def left(self, own: Instance, rule_broken: bool) -> list[str]:
        """What stays after a refusal: changed fields and external calls."""
        if self.at_call is None and not rule_broken:
            return []  # the row answers the error itself
        after, calls = self.at_call or (self._now(), len(self.journal))
        changed = [
            name if self.watched[number] is own else f"{self.watched[number].object.name}.{name}"
            for (number, name), value in after.items()
            if value != self.before[number, name]
        ]
        return list(dict.fromkeys(changed + [f"{one}.{method}" for one, method, _ in self.journal[:calls]]))

    def call(self, instance: Instance, name: str, arguments: list[Any]) -> Any:
        if self.depth != 1:
            return super().call(instance, name, arguments)
        self.at_call = (self._now(), len(self.journal))
        answer = super().call(instance, name, arguments)
        self.at_call = None
        return answer

    def _find(self, value: Any) -> None:
        if isinstance(value, Instance) and not value.object.external and id(value) not in self.watched:
            self.watched[id(value)] = value
            self._find([*value.values.values()])
        for item in value if isinstance(value, list) else []:
            self._find(item)

    def _now(self) -> dict[tuple[int, str], Any]:
        return {
            (number, name): _named(value)
            for number, instance in self.watched.items()
            for name, value in instance.values.items()
        }


def _named(value: Any) -> Any:
    """A linked object is compared by itself: its fields are looked at separately."""
    if isinstance(value, Instance):
        return id(value)
    return [_named(item) for item in value] if isinstance(value, list) else copy.copy(value)


def _field_type(one: Object, name: str) -> Any:
    field = one.field(name)
    assert field is not None
    return field.type


def _rules(one: Object) -> list[tuple[str, Constraint | Invariant]]:
    """Constraints and invariants of the object with the names of their cases."""
    rules: list[tuple[str, Constraint | Invariant]] = []
    for field in one.fields:
        for number, constraint in enumerate(field.constraints, 1):
            suffix = str(number) if len(field.constraints) > 1 else ""
            rules.append((f"Нарушение{field.name}{suffix}", constraint))
    return rules + [(f"Нарушение{invariant.rule}", invariant) for invariant in one.invariants]


# ---------------------------------------------------------------- values without the specification


def _value(value: Any) -> Value:
    if isinstance(value, Instance):
        return External(value.object.name) if value.object.external else _created(value)
    if isinstance(value, list):
        return [_value(item) for item in value]
    if isinstance(value, dict):
        return {name: _value(part) for name, part in value.items()}
    return value  # type: ignore[no-any-return]


def _created(instance: Instance) -> Created:
    return Created(instance.object.name, {name: _value(value) for name, value in instance.values.items()})


def _state(instance: Instance) -> dict[str, Value]:
    """Fields as a test reads them: nested objects are records, external objects are not there."""

    def read(value: Any) -> Value:
        if isinstance(value, Instance):
            return _state(value)
        return [read(item) for item in value] if isinstance(value, list) else _value(value)

    return {
        name: read(value)
        for name, value in instance.values.items()
        if not (isinstance(value, Instance) and value.object.external)
    }
