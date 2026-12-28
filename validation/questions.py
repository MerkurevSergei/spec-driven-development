"""Questions about a parsed specification: what its author could forget. Nothing is executed, a person decides."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence

from validation.names import FUNCTIONS, Scope, linked, type_in
from validation.report import Place, Report
from validation.spec import (
    And,
    Assign,
    Attribute,
    Call,
    Compare,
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
    Refusal,
    Specification,
    changed_by,
    names_in,
    parts_of,
    walk,
)

ON_CREATION = "ПриСоздании"
SPECIAL = {ON_CREATION, "ПередУдалением", "ПриОбновлении", "ПриЗапуске"}
STATE_NAME = re.compile("статус|состояни|стади|этап", re.IGNORECASE)
LIST_SIZE = 3  # two lists of two values, such as «Да» and «Нет», are equal by chance


def ask(objects: Specification, places: dict[str, Place]) -> None:
    """places: the name of an object → its document. A document with something lost is not asked: see the errors."""
    lost = {name for name, place in places.items() if any(note.lost for note in place.report.errors)}
    for one in objects.values():
        if not one.external and not any(
            name in lost or objects[name].unread for name in linked(one, objects)
        ):
            _Questions(one, objects, places[one.name]).ask()
    _ask_equal_lists(objects, places)


def _ask_equal_lists(objects: Specification, places: dict[str, Place]) -> None:
    """The states of two objects can have the same names and still change apart."""
    first: dict[frozenset[str], str] = {}
    for one in objects.values():
        states = {field.type.target for field in one.fields if field.type.target and _is_state(field, one)}
        for enumeration in one.enumerations.values():
            values = frozenset(enumeration.values)
            if len(values) < LIST_SIZE or enumeration.name in states:
                continue
            if values in first:
                text = f"те же значения, что у «{first[values]}»: оставить один список и ссылаться на него?"
                places[one.name].at(enumeration.name).question("one-list-once", text)
            first.setdefault(values, enumeration.name)


class _Questions:
    def __init__(self, one: Object, objects: Specification, place: Place):
        self.object = one
        self.objects = objects
        self.place = place
        self.type_of = type_in(one, objects)
        self.optional = {field.name for field in one.fields if field.type.optional}

    def ask(self) -> None:
        for field in self.object.fields:
            where = self.place.at(f"Реквизиты: {field.name}")
            for constraint in field.constraints:
                self._stays_true(constraint.condition, where)
        for invariant in self.object.invariants:
            where = self.place.at(f"Инварианты: {invariant.rule}")
            self._stays_true(invariant.condition, where)
            self._own_fields(invariant, where)
            self._empty_values([invariant.condition], self.optional, where)
        for method in self.object.methods.values():
            where = self.place.at(method.title)
            if method.unread:
                continue
            optional = self.optional | {one.name for one in method.parameters if one.type.optional}
            self._empty_values([row.condition for row in method.rows], optional, where)
            self._bad_arguments(method, where)
            if method.kind == "шаги":
                self._undone(method, where)
            else:
                self._refusals_are_first(method, where)
        for field in self.object.fields:
            if _is_state(field, self.object):
                _LifeCycle(self.object, field, self.place).ask()

    # --- always true
    def _stays_true(self, condition: Node | None, where: Place) -> None:
        """`Дата ≤ Сейчас` stays true as time goes, `Дата ≥ Сейчас` breaks by itself."""
        for part in walk(condition):
            if isinstance(part, Compare) and _has_now(part):
                past, now = (part.left, part.right) if part.sign in "<≤" else (part.right, part.left)
                if part.sign in "=≠∈∉" or not _has_now(now) or _has_now(past):
                    where.question(
                        "invariant-own-fields", "условие с «Сейчас» нарушится само, когда пройдёт время"
                    )

    def _own_fields(self, invariant: Invariant, where: Place) -> None:
        for part in walk(invariant.condition):
            if isinstance(part, Attribute):
                owner = self.type_of(part.owner, {})
                if owner and owner.target in self.objects:
                    text = f"«{part.name}» — реквизит объекта «{owner.target}»: он меняется без этой проверки"
                    where.question("invariant-own-fields", text)

    # --- decisions
    def _empty_values(self, conditions: Sequence[Node | None], optional: set[str], where: Place) -> None:
        compared, covered = [], set()
        for part in (part for condition in conditions for part in walk(condition)):
            if isinstance(part, Compare):
                sides = [part.left, part.right]
                names = [side.name for side in sides if isinstance(side, Name) and side.name in optional]
                if part.sign in "<>≤≥":
                    compared += names
                elif Literal(None) in sides:
                    covered.update(names)
        for name in dict.fromkeys(compared):
            if name not in covered:
                text = f"«{name}» бывает пустым, и сравнение тогда ложно: что делать без него?"
                where.question("empty-value-is-covered", text)

    def _bad_arguments(self, method: Method, where: Place) -> None:
        tested = set().union(*(names_in(row.condition) for row in method.rows))
        for parameter in method.parameters:
            if parameter.type.kind != "Число" or parameter.name in tested:
                continue
            nodes = [node for row in method.rows for node in row.actions]
            if any(self._takes_any(node, Name(parameter.name)) for node in nodes):
                text = f"параметр «{parameter.name}»: что ответить на ноль и отрицательное число?"
                where.question("bad-argument-refused", text)

    def _takes_any(self, node: Node, parameter: Name) -> bool:
        """The value is used as it comes. A field with a limit and a method that gets it check it themselves."""
        if node == parameter:
            return True
        if isinstance(node, Assign) and node.value == parameter and isinstance(node.target, Name):
            field = self.object.field(node.target.name)
            return not (field and field.constraints)
        parts = parts_of(node)
        if isinstance(node, Call) and node.method not in FUNCTIONS and not self._is_outside(node):
            parts = [part for part in parts if part != parameter]
        return any(self._takes_any(part, parameter) for part in parts)

    def _is_outside(self, call: Call) -> bool:
        owner = call.owner and self.type_of(call.owner, {})
        return bool(owner and owner.target in self.objects and self.objects[owner.target].external)

    # --- failure and undo
    def _refusals_are_first(self, method: Method, where: Place) -> None:
        checked: set[str] = set()  # what the conditions above, one of which can refuse, have looked at
        for row in method.rows:
            looked = checked | names_in(row.condition)
            changed = False
            for action, called, source in self._in_order(row.actions, _parameters(method)):
                if (
                    called
                    and changed
                    and _can_refuse(self.object, *called, self.objects)
                    and not source & looked
                ):
                    text = (
                        f"«{called[1].name}» может ответить «Ошибка», а сделанное до него останется: первым?"
                    )
                    where.at(row.rule).question("refusing-call-first", text)
                changed |= isinstance(action, Assign) or bool(called and _changes(*called, self.objects))
            if isinstance(row.answer, Refusal):
                checked |= names_in(row.condition)

    def _in_order(
        self, actions: Sequence[Node], scope: Scope, source: frozenset[str] = frozenset()
    ) -> Iterator[tuple[Node, tuple[Object, Method] | None, set[str]]]:
        """Actions with the method that they call and the names that show its object. A loop goes twice."""
        for action in actions:
            if isinstance(action, ForEach):
                items = self.type_of(action.items, scope)
                inner = scope | {action.name: items.item if items else None}
                names = source | names_in(action.items)
                yield from self._in_order([*action.actions, *action.actions], inner, names)
                continue
            called = self._called(action.call, scope) if isinstance(action, Do) else None
            seen = set(source)
            if called and isinstance(action, Do):
                own = [row.condition for row in called[1].rows if isinstance(row.answer, Refusal)]
                seen |= names_in(action.call.owner).union(*map(names_in, [] if action.call.owner else own))
            yield action, called, seen

    def _called(self, call: Call, scope: Scope) -> tuple[Object, Method] | None:
        one: Object | None = self.object
        if call.owner is not None:
            owner = self.type_of(call.owner, scope)
            one = self.objects.get(owner.target or "") if owner else None
        method = one.methods.get(call.method) if one else None
        return (one, method) if one and method else None

    def _undone(self, method: Method, where: Place) -> None:
        for row in method.rows[:-1]:
            left = changed_by(row.actions, self.object) - changed_by(row.compensation, self.object)
            own = [field.name for field in self.object.fields if field.name in left]
            at_row = where.at(row.rule)
            calls = [
                f"{called[0].name}.{called[1].name}"
                for action, called, _ in self._in_order(row.actions, _parameters(method))
                if called and called[0] is not self.object and _changes(*called, self.objects)
            ]
            if calls and not any(isinstance(p, Call) and p.owner for n in row.compensation for p in walk(n)):
                text = f"«{calls[0]}» не отменяется: отменить другим вызовом или сделать этот шаг последним?"
                at_row.question("step-undoes-its-changes", text)
            for name in own:
                at_row.question(
                    "step-undoes-its-changes", f"«{name}» меняется, а «Компенсация» его не возвращает"
                )


def _parameters(method: Method) -> Scope:
    return {parameter.name: parameter.type for parameter in method.parameters}


def _has_now(node: Node) -> bool:
    return any(isinstance(part, Now) for part in walk(node))


def _can_refuse(
    caller: Object, one: Object, method: Method, objects: Specification, seen: frozenset[str] = frozenset()
) -> bool:
    """A row with `Ошибка`, a call that can refuse or, in another object, a changed field with a limit or an
    invariant: rules of the own object are checked after the whole method."""
    key = f"{one.name}.{method.name}"
    if one.external or key in seen:
        return False
    if any(isinstance(row.answer, Refusal) for row in method.rows):
        return True
    limited = {field.name for field in one.fields if field.constraints}
    limited = limited.union(*(names_in(invariant.condition) for invariant in one.invariants))
    if one is not caller and limited & changed_by(
        (action for row in method.rows for action in row.actions), one
    ):
        return True
    return any(_can_refuse(one, *called, objects, seen | {key}) for called in _calls(one, method, objects))


def _changes(one: Object, method: Method, objects: Specification, seen: frozenset[str] = frozenset()) -> bool:
    """The method changes an object or calls an external one."""
    key = f"{one.name}.{method.name}"
    if one.external:
        return True
    if key in seen:
        return False
    if any(
        isinstance(part, Assign) for row in method.rows for action in row.actions for part in walk(action)
    ):
        return True
    return any(_changes(*called, objects, seen | {key}) for called in _calls(one, method, objects))


def _calls(one: Object, method: Method, objects: Specification) -> Iterator[tuple[Object, Method]]:
    questions = _Questions(one, objects, Place(Report()))
    for row in method.rows:
        for _, called, _ in questions._in_order(row.actions, _parameters(method)):
            if called:
                yield called


# ---------------------------------------------------------------- life cycle


def _assigned(field: Field, method: Method) -> Iterator[tuple[int, Node]]:
    """Numbers of the rows that set the field and the values. A compensation returns the old state."""
    for index, row in enumerate(method.rows):
        for action in row.actions:
            for part in walk(action):
                if isinstance(part, Assign) and part.target == Name(field.name):
                    yield index, part.value


def _is_state(field: Field, one: Object) -> bool:
    """The methods set it to values from its list, and it is named a status or some condition reads it."""
    chosen = one.enumerations.get(field.type.target or "")
    if chosen is None:
        return False
    values = [value for method in one.methods.values() for _, value in _assigned(field, method)]
    if not values or not all(isinstance(value, Name) and value.name in chosen.values for value in values):
        return False
    conditions = [row.condition for method in one.methods.values() for row in method.rows]
    return bool(STATE_NAME.search(field.name)) or any(field.name in names_in(c) for c in conditions)


class _LifeCycle:
    """A state is a value of the list or `null`, when the field can be empty."""

    def __init__(self, one: Object, field: Field, place: Place):
        self.object = one
        self.field = field
        self.place = place
        self.enumeration = one.enumerations[field.type.target or ""]
        self.states: list[Node] = [Name(value) for value in self.enumeration.values]
        if field.type.optional:
            self.states.append(Literal(None))

    def ask(self) -> None:
        first = self._first()
        if not first:
            where = self.place.at(f"Реквизиты: {self.field.name}")
            where.question("first-state", f"в каком состоянии новый объект «{self.object.name}»?")
        ways: set[tuple[Node, Node]] = set()
        for method in self.object.methods.values():
            for index, value in _assigned(self.field, method) if method.name != ON_CREATION else ():
                before = [state for state in self.states if self._reaches(method, index, state)]
                ways |= {(state, value) for state in before if state != value}
                if method.name not in SPECIAL and method.kind == "решения" and len(before) > 1:
                    self._ask_start(method, index, before)
        reached, queue = set(first), list(first)
        while queue:
            state = queue.pop()
            new = {after for before, after in ways if before == state} - reached
            reached |= new
            queue += new
        for name, about in zip(self.enumeration.values, self.enumeration.about):
            where = self.place.at(f"{self.enumeration.name}: {name}")
            if first and Name(name) not in reached:
                where.question("state-is-reachable", "ни одна строка не переводит объект в это состояние")
            elif not any(before == Name(name) for before, _ in ways) and "конечн" not in about.lower():
                text = "из этого состояния не выйти: если так и нужно, назвать его в описании конечным"
                where.question("last-state-is-named", text)

    def _first(self) -> list[Node]:
        """States of a new object: from `ПриСоздании()` and, when it can leave the field alone, the default one."""
        creation = self.object.methods.get(ON_CREATION)
        rows = dict(_assigned(self.field, creation)) if creation else {}
        if creation and len(rows) == len(creation.rows):
            return [*rows.values()]
        default = self.field.type.default or (Literal(None) if self.field.type.optional else None)
        return [*rows.values(), *([default] if default else [])]

    def _ask_start(self, method: Method, index: int, before: list[Node]) -> None:
        row = method.rows[index]
        named = self._signs(row.condition) & {"=", "∈"}
        refused = any(
            isinstance(above.answer, Refusal) and self._signs(above.condition) & {"≠", "∉"}
            for above in method.rows[:index]
        )
        if not (named or refused):
            states = ", ".join(f"«{state.name}»" if isinstance(state, Name) else "null" for state in before)
            where = self.place.at(method.title).at(row.rule)
            where.question("state-change-names-its-start", f"подходит {states}: назвать нужные в условии?")

    def _signs(self, condition: Node | None) -> set[str]:
        compared = (part for part in walk(condition) if isinstance(part, Compare))
        return {part.sign for part in compared if Name(self.field.name) in (part.left, part.right)}

    def _reaches(self, method: Method, index: int, state: Node) -> bool:
        """Can the row work for an object in this state. A step does not end the method, a row of decisions does."""
        above = method.rows[:index] if method.kind == "решения" else []
        if any(self._holds(row.condition, state) is True for row in above):
            return False
        return self._holds(method.rows[index].condition, state) is not False

    def _holds(self, condition: Node | None, state: Node) -> bool | None:
        """Is the condition true for an object in this state. None: it depends on something else."""
        if condition is None:
            return True
        if isinstance(condition, Not):
            inside = self._holds(condition.value, state)
            return None if inside is None else not inside
        if isinstance(condition, (And, Or)):
            sides = {self._holds(side, state) for side in (condition.left, condition.right)}
            enough = isinstance(condition, Or)  # one true side is enough for «или», one false side for «и»
            return enough if enough in sides else None if None in sides else not enough
        if isinstance(condition, Compare):
            field, other = condition.left, condition.right
            if other == Name(self.field.name):
                field, other = other, field
            if field == Name(self.field.name):
                if condition.sign in "=≠" and other in self.states:
                    return (other == state) == (condition.sign == "=")
                if condition.sign in "∈∉" and isinstance(other, ListOf):
                    return (state in other.items) == (condition.sign == "∈")
        return None
