"""Names of a parsed specification: every name, type and method exists. Nothing is executed."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from typing import Any

from validation.report import Place, Report
from validation.spec import (
    FUNCTIONS,
    UNKNOWN,
    And,
    Arithmetic,
    Assign,
    Attribute,
    Call,
    Compare,
    Do,
    Example,
    Field,
    ForEach,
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
    Specification,
    Type,
    calculate,
    compare,
    names_from_outside,
    names_in,
    parts_of,
    walk,
)

Scope = dict[str, "Type | None"]  # name → its type; None: the type is not known without a run


def check_names(objects: Specification, places: dict[str, Place]) -> None:
    """places: the name of an object → its document."""
    for one in objects.values():
        _Document(one, objects, places[one.name]).check()


def type_in(one: Object, objects: Specification) -> Callable[[Node, Scope], Type | None]:
    """Gives the type of an expression in the document. scope: parameters and names of `Для каждого`."""
    nowhere = Place(Report())  # check_names has already said what is wrong
    document = _Document(one, objects, nowhere)
    return lambda node, scope: document._expression(node, document._fields() | scope, nowhere)


def linked(one: Object, objects: Specification) -> set[str]:
    """Names of the objects that this one uses, step by step, itself included."""
    owners = {name: other.name for other in objects.values() for name in (*other.enumerations, *other.nested)}
    owners |= {name: name for name in objects}
    found, queue = {one.name}, [one]
    while queue:
        for target in _targets(queue.pop()):
            owner = owners.get(target)
            if owner is not None and owner not in found:
                found.add(owner)
                queue.append(objects[owner])
    return found


def _targets(one: Object) -> set[str]:
    """Names of types after `Ссылка` in the document."""
    types: list[Type | None] = [f.type for fields in (one.fields, *one.nested.values()) for f in fields]
    for method in one.methods.values():
        types += [method.answer, *(parameter.type for parameter in method.parameters)]
    found = set()
    while types:
        kind = types.pop()
        if kind is not None:
            types.append(kind.item)
            if kind.target:
                found.add(kind.target)
    return found


class _Document:
    def __init__(self, one: Object, objects: Specification, place: Place):
        self.object = one
        self.objects = objects
        self.place = place
        self.values: Scope = {
            value: Type("Ссылка", target=enumeration.name)
            for other in objects.values()
            for enumeration in other.enumerations.values()
            for value in enumeration.values
        }
        self.nested = {name: fields for other in objects.values() for name, fields in other.nested.items()}
        self.enumerations = {
            name: one for other in objects.values() for name, one in other.enumerations.items()
        }
        self.types = {*objects, *self.nested, *self.enumerations}
        # a type that nobody knows can stand in any document that is not read
        near = linked(one, objects) if _targets(one) <= self.types else set(objects)
        self.complete = not any(objects[name].unread for name in near)

    def check(self) -> None:
        for title, fields in [
            ("Реквизиты", self.object.fields),
            *self.object.nested.items(),
        ]:
            for field in fields:
                where = self.place.at(f"{title}: {field.name}")
                self._type(field.type, where)
                for constraint in field.constraints:
                    self._expression(constraint.condition, {field.name: field.type}, where)
                _check_default(field, where)
        for enumeration in self.object.enumerations.values():
            for one in enumeration.properties:
                self._type(one.type, self.place.at(enumeration.name).at(one.name))
        for invariant in self.object.invariants:
            where = self.place.at(f"Инварианты: {invariant.rule}")
            self._expression(invariant.condition, self._fields(), where)
        for name, invariants in self.object.nested_invariants.items():
            inside = {field.name: _known(field.type) for field in self.object.nested[name]}
            for invariant in invariants:
                self._expression(
                    invariant.condition, inside, self.place.at(name).at(f"Инварианты: {invariant.rule}")
                )
        for method in self.object.methods.values():
            self._method(method, self.place.at(method.title))

    def _missing(self, where: Place, id: str, text: str) -> None:
        """There is no such name. When a part of the specification is not read, the name can be there: say nothing."""
        if self.complete:
            where.lost(id, text)

    def _fields(self) -> Scope:
        return {field.name: _known(field.type) for field in self.object.fields}

    def _type(self, kind: Type | None, where: Place) -> None:
        if kind is None:
            return
        if kind.kind == "Ссылка" and kind.target not in self.types:
            self._missing(
                where,
                "model_type-link-exists",
                f"ссылка на неизвестный тип «{kind.target}»",
            )
        self._type(kind.item, where)
        chosen = self.enumerations.get(kind.target or (kind.item.target if kind.item else None) or "")
        if chosen is None:
            self._expression(kind.default, {}, where)
            return
        self._expression(kind.default, dict.fromkeys(names_in(kind.default)), where)
        for name in sorted(names_in(kind.default) - set(chosen.values)):
            text = f"значения «{name}» нет в перечислении {chosen.name}"
            self._missing(where, "data_default-from-own-list", text)
        for part in walk(kind.default):
            if isinstance(part, Literal) and isinstance(part.value, str):
                text = f"«{part.value}» — текст, а значение перечисления {chosen.name} записывают без кавычек"
                where.lost("data_default-from-own-list", text)
            elif isinstance(part, Literal) and part.value is not None:
                shown = (
                    {True: "Истина", False: "Ложь"}[part.value]
                    if isinstance(part.value, bool)
                    else part.value
                )
                text = f"«{shown}» — не значение перечисления {chosen.name}"
                where.lost("data_default-from-own-list", text)

    # --- methods
    def _method(self, method: Method, where: Place) -> None:
        for parameter in method.parameters:
            self._type(parameter.type, where)
            if self.object.field(parameter.name):
                where.error(
                    "model_parameter-not-a-field",
                    f"имя параметра «{parameter.name}» уже есть у реквизита",
                )
        self._type(method.answer, where)
        if self.object.external:
            return
        scope = self._fields() | {one.name: _known(one.type) for one in method.parameters}
        for number, row in enumerate(method.rows, 1):
            at_row = where.at(row.rule)
            self._expression(row.condition, scope, at_row)
            self._actions(row.actions, scope, at_row)
            self._actions(row.compensation, scope, at_row)
            self._expression(row.answer, scope, at_row)
            if method.kind == "шаги" and row.step != number and not method.unread:
                at_row.error(
                    "behavior_steps-in-order",
                    f"номер шага {row.step}, а по порядку это шаг {number}",
                )
            if method.answer and isinstance(row.answer, Call) and self._answers_nothing(row.answer, scope):
                text = f"«{row.answer.method}» ничего не возвращает, а в заголовке есть тип ответа"
                at_row.error("data_answer-is-given", text)
        _check_answers(method, where)
        for parameter in method.parameters:
            if not method.unread and not any(parameter.name in _names_of(row) for row in method.rows):
                text = f"параметр «{parameter.name}» не используется ни в одной строке"
                where.error("data_parameter-is-used", text)
        for example in method.examples:
            self._example(example, method, where.at(f"Примеры: {example.rule}"))

    def _answers_nothing(self, call: Call, scope: Scope) -> bool:
        """The called method has no answer. A method that only refuses is not such one."""
        owner: Object | None = self.object
        if call.owner is not None:
            kind = self._expression(call.owner, scope, Place(Report()))
            owner = self.objects.get(kind.target or "") if kind else None
        method = owner.methods.get(call.method) if owner else None
        if method is None or method.answer is not None:
            return False
        return not method.rows or not all(isinstance(row.answer, Refusal) for row in method.rows)

    def _example(self, example: Example, method: Method, where: Place) -> None:
        fields = self._record(example.fields, "Реквизиты", where)
        parameters = self._record(example.parameters, "Параметры", where)
        for name in fields or []:
            if self.object.field(name) is None:
                self._missing(where, "data_known-fields", f"реквизита «{name}» нет у объекта")
        expected = [parameter.name for parameter in method.parameters]
        if parameters is not None and set(parameters) != set(expected):
            where.lost(
                "example_all-parameters",
                f"в «Параметры» стоит {', '.join(parameters) or '—'}, "
                f"а у метода {', '.join(expected) or 'параметров нет'}",
            )

    def _record(self, node: Node | None, column: str, where: Place) -> list[str] | None:
        if node is None:
            return []
        if not isinstance(node, Record):
            where.lost("example_all-parameters", f"в «{column}» — {{Имя: значение}} или «—»")
            return None
        self._expression(node, {}, where)
        return list(node.fields)

    # --- actions
    def _actions(self, actions: tuple[Node, ...], scope: Scope, where: Place) -> None:
        for action in actions:
            if isinstance(action, Assign):
                self._expression(action.value, scope, where)
                if isinstance(action.target, Attribute):
                    self._expression(action.target, scope, where)
                elif self.object.field(action.target.name) is None:
                    self._missing(
                        where,
                        "data_known-fields",
                        f"присваивание в неизвестный реквизит «{action.target.name}»",
                    )
            elif isinstance(action, Do):
                self._expression(action.call, scope, where)
            elif isinstance(action, ForEach):
                items = self._expression(action.items, scope, where)
                self._actions(
                    action.actions,
                    scope | {action.name: items.item if items else None},
                    where,
                )

    # --- expressions
    def _expression(self, node: Node | None, scope: Scope, where: Place) -> Type | None:
        """Check everything inside and give the type, if it is known without a run."""
        if node is None or isinstance(node, (Literal, Refusal)):
            return None
        if isinstance(node, Name):
            if node.name not in scope and node.name not in self.values:
                self._missing(where, "data_names-exist", f"неизвестное имя «{node.name}»")
                return None
            return scope[node.name] if node.name in scope else self.values[node.name]
        if isinstance(node, Attribute):
            return self._attribute(node, scope, where)
        if isinstance(node, Call):
            return self._call(node, scope, where)
        parts = [self._expression(part, scope, where) for part in parts_of(node)]
        if isinstance(node, (And, Or, Not)):
            for part, kind in zip(parts_of(node), parts):
                is_value = isinstance(part, (Now, Arithmetic, ListOf, Record)) or (
                    isinstance(part, Literal) and not isinstance(part.value, bool)
                )
                if is_value or (kind and kind is not UNKNOWN and kind.kind != "Булево"):
                    sign = "не" if isinstance(node, Not) else "и" if isinstance(node, And) else "или"
                    text = f"«{sign}» принимает только условия и значения типа «Булево»"
                    where.lost("data_same-kind-of-values", text)
                    break
        if isinstance(node, ListOf):  # «[Банк, Касса]»: a list of objects of one type
            kinds = {(kind.kind, kind.target) if kind else None for kind in parts}
            first = parts[0] if len(kinds) == 1 else None
            return Type("Список", item=Type(first.kind, first.target, first.item)) if first else None
        if not isinstance(node, Arithmetic):
            return None
        if parts[0] is not None and parts[0].kind == "Список":
            return parts[0]
        if any(
            (kind and kind.kind == "Булево")
            or isinstance(part, (And, Or, Not, Compare))
            or (isinstance(part, Literal) and isinstance(part.value, bool))
            for part, kind in zip(parts_of(node), parts)
        ):
            text = f"«{node.sign}» не принимает значения типа «Булево»"
            where.lost("data_same-kind-of-values", text)
        return None

    def _attribute(self, node: Attribute, scope: Scope, where: Place) -> Type | None:
        owner = self._expression(node.owner, scope, where)
        if owner is None or owner.target in self.enumerations:
            return None
        fields = self._fields_of(owner)
        if fields is None:
            text = f"«{node.name}» спрашивают у значения без реквизитов"
            self._missing(where, "data_linked-field-exists", text)
            return None
        found = next((field for field in fields if field.name == node.name), None)
        if found is None:
            self._missing(
                where,
                "data_linked-field-exists",
                f"у «{owner.target}» нет реквизита «{node.name}»",
            )
            return None
        return _known(found.type)

    def _fields_of(self, kind: Type) -> list[Field] | None:
        if kind.target in self.objects:
            return self.objects[kind.target].fields
        return self.nested.get(kind.target or "")

    def _call(self, node: Call, scope: Scope, where: Place) -> Type | None:
        if node.owner is None and node.method in FUNCTIONS:
            fits = _check_count(node, FUNCTIONS[node.method], where)
            return self._function(node, scope, where) if fits else None
        owner = self.object
        if node.owner is not None:
            kind = self._expression(node.owner, scope, where)
            if kind is None:
                for argument in node.arguments:
                    self._expression(argument, scope, where)
                return None
            if kind.target and kind.target not in self.types:
                return None  # «model_type-link-exists» says it about the type
            if kind.target not in self.objects:
                text = f"вызов «{node.method}» у значения, которое не объект"
                self._missing(where, "data_called-method-exists", text)
                return None
            owner = self.objects[kind.target]
        for argument in node.arguments:
            self._expression(argument, scope, where)
        if node.method not in owner.methods:
            self._missing(
                where,
                "data_called-method-exists",
                f"у объекта {owner.name} нет метода «{node.method}»",
            )
            return None
        method = owner.methods[node.method]
        _check_count(node, len(method.parameters), where)
        return _known(method.answer)

    def _function(self, node: Call, scope: Scope, where: Place) -> Type | None:
        if node.method == "Прежнее":
            name = node.arguments[0]
            if not isinstance(name, Name) or self.object.field(name.name) is None:
                self._missing(where, "data_known-fields", "в «Прежнее(…)» — имя реквизита объекта")
                return None
        items = self._expression(node.arguments[0], scope, where)
        inside = {"Э": items.item if items else None} if node.method == "Отбор" else {}
        for argument in node.arguments[1:]:
            self._expression(argument, scope | inside, where)
        if node.method == "Длина":
            return Type("Число")
        return items.item if items and node.method == "Первый" else items


def _known(kind: Type | None) -> Type | None:
    return None if kind is UNKNOWN else kind


def _check_count(node: Call, expected: int, where: Place) -> bool:
    fits = len(node.arguments) == expected
    if not fits:
        text = f"у «{node.method}» параметров {expected}, а в вызове {len(node.arguments)}"
        where.lost("data_call-argument-count", text)
    return fits


def _names_of(row: Row) -> set[str]:
    nodes = (row.condition, *row.actions, *row.compensation, row.answer)
    return set().union(*map(names_from_outside, nodes))


def _check_answers(method: Method, where: Place) -> None:
    """A method answers in every row or in none. A refusal is allowed everywhere."""
    if method.kind == "шаги" and method.answer:
        where.error(
            "data_steps-do-not-answer",
            "в заголовке есть тип ответа, а у таблицы шагов нет колонки «Ответ»",
        )
        return
    for row in method.rows:
        if isinstance(row.answer, Refusal):
            continue
        if method.answer and row.answer is None:
            where.at(row.rule).error(
                "data_answer-is-given", "в заголовке есть тип ответа, а в строке ответа нет"
            )
        if not method.answer and row.answer is not None:
            where.at(row.rule).error(
                "data_answer-needs-type", "в строке есть ответ, а в заголовке нет его типа"
            )


# ---------------------------------------------------------------- default values


class _NotConstant(Exception):
    pass


def _check_default(field: Field, where: Place) -> None:
    """A default value that is written in the column «Тип» keeps the constraints of its row."""
    if field.type.default is None:
        return
    about = "в значении по умолчанию"
    try:
        value = _constant(field.type.default, {})
        if value is None:
            return  # a constraint is checked when there is a value
        for constraint in field.constraints:
            about = f"в ограничении «{constraint.text}»"
            if _is_broken(constraint.condition, {field.name: value}):
                shown = float(value) if isinstance(value, Fraction) else value
                shown = {True: "Истина", False: "Ложь"}[value] if isinstance(value, bool) else shown
                text = f"значение по умолчанию {shown} нарушает ограничение «{constraint.text}»"
                where.lost("data_default-is-allowed", f"{text}; задайте другое после «=»")
                return
    except _NotConstant:
        return
    except TypeError:
        where.lost("data_same-kind-of-values", f"{about} операция над значениями разных типов")
    except ZeroDivisionError:
        where.lost("data_no-division-by-zero", f"{about} деление на ноль")


def _is_broken(condition: Node, known: dict[str, Any]) -> bool:
    try:
        return not _constant(condition, known)
    except _NotConstant:  # «≤ Сейчас» depends on the day
        return False


def _constant(node: Node, known: dict[str, Any]) -> Any:
    """The value of an expression without calls of methods and other fields."""
    if isinstance(node, Literal):  # 0.1 + 0.2 is 0.3 here
        return Fraction(str(node.value)) if isinstance(node.value, float) else node.value
    if isinstance(node, Name):
        return known.get(node.name, node.name)  # a value of an enumeration is its name
    if isinstance(node, ListOf):
        return [_constant(item, known) for item in node.items]
    if isinstance(node, Not):
        return not _constant(node.value, known)
    if isinstance(node, (And, Or)):
        left, right = _constant(node.left, known), _constant(node.right, known)
        return left and right if isinstance(node, And) else left or right
    if isinstance(node, Call) and node.method == "Длина" and len(node.arguments) == 1:
        return len(_constant(node.arguments[0], known))
    if isinstance(node, (Compare, Arithmetic)):
        left, right = _constant(node.left, known), _constant(node.right, known)
        if known and left is None:
            raise _NotConstant
        if node.sign == "/" and type(left) is int:  # 1 / 10 is 0.1 here
            left = Fraction(left)
        return (
            compare(node.sign, left, right)
            if isinstance(node, Compare)
            else calculate(node.sign, left, right)
        )
    raise _NotConstant
