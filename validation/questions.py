"""Questions about a parsed specification: what its author could forget. Nothing is executed, a person decides."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass

from validation.expressions import OPPOSITE
from validation.names import Scope, linked, type_in
from validation.report import Place
from validation.spec import (
    FUNCTIONS,
    And,
    Assign,
    Attribute,
    Call,
    Compare,
    Do,
    Enumeration,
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
    Row,
    Specification,
    changed_by,
    compare,
    names_in,
    parts_of,
    walk,
)

ON_CREATION = "ПриСоздании"
SPECIAL = {ON_CREATION, "ПередУдалением", "ПриОбновлении", "ПриЗапуске"}
STATE_NAME = re.compile("статус|состояни|стади|этап", re.IGNORECASE)
# «Оплачен, конечное состояние», but not «Получен от конечного покупателя»
FINAL = re.compile(r"\bконечн\w+(?=\s*(?:$|[.,;:()—]|состоян|стади|этап|статус))")
MIRRORED = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}
LIST_SIZE = 3  # two lists of two values, such as «Да» and «Нет», are equal by chance


def ask(objects: Specification, places: dict[str, Place]) -> None:
    """places: the name of an object → its document. A document with something lost is not asked: see the errors."""
    lost = {name for name, place in places.items() if any(note.lost for note in place.report.errors)}
    calls = _Calls(objects)
    for one in objects.values():
        if not one.external and not any(
            name in lost or objects[name].unread for name in linked(one, objects)
        ):
            _Questions(one, calls, places[one.name]).ask()
    _ask_equal_lists(objects, places)


def _ask_equal_lists(objects: Specification, places: dict[str, Place]) -> None:
    """The same values are often a scale: «Низкий, Средний, Высокий». A copy also has the same descriptions or a
    longer name: «Валюта» and «ВалютаОплаты». The states of two objects are alike and still change apart."""
    first: list[tuple[Object, Enumeration]] = []
    for one in objects.values():
        states = {field.type.target for field in one.fields if _is_state(field, one)}
        for new in one.enumerations.values():
            if len(new.values) < LIST_SIZE or new.name in states:
                continue
            for owner, old in first:
                same_about = dict(zip(old.values, old.about)) == dict(zip(new.values, new.about))
                same_words = same_about or old.name in new.name or new.name in old.name
                if set(old.values) == set(new.values) and same_words:
                    text = f"те же значения у «{old.name}» в «{owner.name}»: оставить один список?"
                    places[one.name].at(new.name).question("model_value-list-once", text)
                    break
            first.append((one, new))


@dataclass(frozen=True)
class _Touched:
    """A call that changes another object. fields: where the caller keeps it, empty for a parameter."""

    object: str
    method: str
    fields: frozenset[str]

    def may_be(self, other: _Touched) -> bool:
        apart = self.fields and other.fields and not self.fields & other.fields
        return self.object == other.object and not apart


class _Calls:
    """What the methods do to other objects. Every method is looked at once."""

    def __init__(self, objects: Specification):
        self.objects = objects
        self.types = {name: type_in(one, objects) for name, one in objects.items()}
        self._known: dict[tuple[str, str, str], bool] = {}

    def in_order(
        self,
        one: Object,
        actions: Sequence[Node],
        scope: Scope,
        items: Node | None = None,
        again: bool = True,
    ) -> Iterator[tuple[Node, tuple[Object, Method] | None, set[str]]]:
        """Actions with the method that they call and the names that show its object. The body of a loop goes
        twice: its call can refuse for the second element, when the first one is already changed."""
        for action in actions:
            if isinstance(action, ForEach):
                kind = self.types[one.name](action.items, scope)
                body = [*action.actions] * (2 if again else 1)
                inner = scope | {action.name: kind.item if kind else None}
                yield from self.in_order(one, body, inner, items or action.items, again=False)
                continue
            if isinstance(action, Assign):  # the calls inside go first
                yield from self.in_order(one, _calls_in(action.value), scope, items, again)
            called = self.called(one, action.call, scope) if isinstance(action, Do) else None
            seen = names_in(items)
            if called and isinstance(action, Do):
                own = [row.condition for row in called[1].rows if isinstance(row.answer, Refusal)]
                seen |= names_in(action.call.owner).union(*map(names_in, [] if action.call.owner else own))
            yield action, called, seen

    def called(self, one: Object, call: Call, scope: Scope) -> tuple[Object, Method] | None:
        target: Object | None = one
        if call.owner is not None:
            owner = self.types[one.name](call.owner, scope)
            target = self.objects.get(owner.target or "") if owner else None
        method = target.methods.get(call.method) if target else None
        return (target, method) if target and method else None

    def can_refuse(self, caller: Object, one: Object, method: Method) -> bool:
        """A row with `Ошибка`, a call that can refuse or, in another object, a changed field with a limit or an
        invariant: rules of the own object are checked after the whole method."""
        if one.external:
            return False
        if any(isinstance(row.answer, Refusal) for row in method.rows):
            return True
        limited = {field.name for field in one.fields if field.constraints}
        limited = limited.union(*(names_in(invariant.condition) for invariant in one.invariants))
        nodes = [action for row in method.rows for action in row.actions]
        if one is not caller and limited & changed_by(nodes, one):
            return True
        return self._any_call("refuse", one, method, lambda *called: self.can_refuse(one, *called))

    def changes(self, one: Object, method: Method) -> bool:
        """The method changes an object or calls an external one."""
        nodes = [part for row in method.rows for action in row.actions for part in walk(action)]
        if one.external or any(isinstance(part, Assign) for part in nodes):
            return True
        return self._any_call("change", one, method, self.changes)

    def _any_call(
        self,
        what: str,
        one: Object,
        method: Method,
        test: Callable[[Object, Method], bool],
    ) -> bool:
        key = (what, one.name, method.name)
        if key not in self._known:
            self._known[key] = False  # a method that calls itself adds nothing new
            self._known[key] = any(
                called and test(*called)
                for row in method.rows
                for _, called, _ in self.in_order(one, _done_in(row), _parameters(method))
            )
        return self._known[key]

    def touched(
        self,
        one: Object,
        actions: Sequence[Node],
        scope: Scope,
        seen: frozenset[str] = frozenset(),
    ) -> list[_Touched]:
        """Other objects that the actions change, own methods included."""
        found: list[_Touched] = []
        for _, called, names in self.in_order(one, actions, scope):
            if called and called[0] is not one and self.changes(*called):
                fields = frozenset(name for name in names if one.field(name))
                found.append(_Touched(called[0].name, called[1].name, fields))
            elif called and called[0] is one and called[1].name not in seen:
                for row in called[1].rows:
                    found += self.touched(
                        one,
                        row.actions,
                        _parameters(called[1]),
                        seen | {called[1].name},
                    )
        return found


class _Questions:
    def __init__(self, one: Object, calls: _Calls, place: Place):
        self.object = one
        self.objects = calls.objects
        self.calls = calls
        self.place = place
        self.type_of = calls.types[one.name]
        self._values = {
            Name(value)
            for any_ in self.objects.values()
            for e in any_.enumerations.values()
            for value in e.values
        }
        self._nested = {
            name: invariants
            for any_ in self.objects.values()
            for name, invariants in any_.nested_invariants.items()
        }
        self.optional = {field.name for field in one.fields if field.type.optional}

    def ask(self) -> None:
        for title, fields in (("Реквизиты", self.object.fields), *self.object.nested.items()):
            for field in fields:
                where = self.place.at(f"{title}: {field.name}")
                for constraint in field.constraints:
                    self._stays_true(constraint.condition, where)
        rules = [invariant.condition for invariant in self.object.invariants]
        for invariant in self.object.invariants:
            where = self.place.at(f"Инварианты: {invariant.rule}")
            self._stays_true(invariant.condition, where)
            self._own_fields(invariant, where, {})
            self._empty_values([invariant.condition], [], self.optional, where, {})
        for name, invariants in self.object.nested_invariants.items():
            inside: Scope = {field.name: field.type for field in self.object.nested[name]}
            may_be_empty = {field.name for field in self.object.nested[name] if field.type.optional}
            for invariant in invariants:
                where = self.place.at(name).at(f"Инварианты: {invariant.rule}")
                self._stays_true(invariant.condition, where)
                self._own_fields(invariant, where, inside)
                self._empty_values([invariant.condition], [], may_be_empty, where, inside)
        for method in self.object.methods.values():
            where = self.place.at(method.title)
            if method.unread:
                continue
            optional = self.optional | {one.name for one in method.parameters if one.type.optional}
            conditions = [row.condition for row in method.rows]
            self._empty_values(conditions, rules, optional, where, _parameters(method))
            if method.kind == "шаги":
                self._undone(method, where)
            else:
                self._bad_arguments(method, where)
                self._refusals_are_first(method, where)
        for field in self.object.fields:
            if _is_state(field, self.object):
                _LifeCycle(self.object, field, self.calls, self.place).ask()

    # --- always true
    def _stays_true(self, condition: Node | None, where: Place, denied: bool = False) -> None:
        """`Дата ≤ Сейчас` stays true as time goes, `Дата ≥ Сейчас` breaks by itself."""
        if isinstance(condition, Compare):
            sign = OPPOSITE[condition.sign] if denied else condition.sign
            past, now = condition.left, condition.right
            if sign in "≥>":
                past, now = now, past
            if _has_now(condition) and (sign in "=≠∈∉" or not _has_now(now) or _has_now(past)):
                where.question(
                    "model_constraint-true-as-time-goes",
                    "условие с «Сейчас» нарушится само, когда пройдёт время",
                )
        elif condition is not None:
            for part in parts_of(condition):
                self._stays_true(part, where, denied != isinstance(condition, Not))

    def _own_fields(self, invariant: Invariant, where: Place, scope: Scope) -> None:
        for part in walk(invariant.condition):
            if isinstance(part, Attribute):
                owner = self.type_of(part.owner, scope)
                if owner and owner.target in self.objects:
                    text = f"«{part.name}» — реквизит объекта «{owner.target}»: он меняется без этой проверки"
                    where.question("model_invariant-own-fields", text)

    # --- decisions
    def _empty_values(
        self,
        conditions: Sequence[Node | None],
        rules: Sequence[Node | None],
        optional: set[str],
        where: Place,
        scope: Scope,
    ) -> None:
        """rules: invariants. One of them can say when the field is not empty: «Статус = Новый или Срок ≠ null»."""
        compared = [path for part in _comparisons(conditions, "<>≤≥") for path in _paths(part)]
        covered = {
            path
            for part in _comparisons(conditions, "=≠")
            if Literal(None) in (part.left, part.right)
            for path in _paths(part)
        }
        covered = covered.union(*map(_never_empty, rules))
        for path in dict.fromkeys(compared):
            if path not in covered and self._may_be_empty(path, optional, scope):
                text = f"«{_as_text(path)}» бывает пустым, и сравнение тогда ложно: что делать без него?"
                where.question("behavior_empty-value-is-covered", text)

    def _may_be_empty(self, path: Node, optional: set[str], scope: Scope) -> bool:
        if isinstance(path, Name):
            return path.name in optional
        if not isinstance(path, Attribute):
            return False
        kind, owner = self.type_of(path, scope), self.type_of(path.owner, scope)
        target = (owner.target if owner else None) or ""
        invariants = (
            self.objects[target].invariants if target in self.objects else self._nested.get(target, [])
        )
        rules = [invariant.condition for invariant in invariants]
        return bool(kind and kind.optional) and not any(
            Name(path.name) in _never_empty(rule) for rule in rules
        )

    def _bad_arguments(self, method: Method, where: Place) -> None:
        compared = _comparisons([row.condition for row in method.rows])
        for parameter in method.parameters:
            name = Name(parameter.name)
            if parameter.type.kind != "Число" or any(_allows_negative(part, name) for part in compared):
                continue
            if self._works_with_negative(method, name):
                text = f"параметр «{parameter.name}»: что ответить на отрицательное число?"
                where.question("data_parameter-bad-value-refused", text)

    def _works_with_negative(self, method: Method, name: Name) -> bool:
        """Goes along the rows as for −1: does a row use the value before some row refuses it."""
        for row in method.rows:
            is_true = _for_negative(row.condition, name)
            if is_true is False:
                continue
            if isinstance(row.answer, Refusal):
                if is_true or any(_is_less(part, name) for part in _comparisons([row.condition])):
                    return False
            elif any(self._takes_any(node, name) for node in (*row.actions, row.answer) if node):
                return True
            elif is_true:
                return False
        return False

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
            fields: set[str] = set()
            for action, called, source in self.calls.in_order(
                self.object, _done_in(row), _parameters(method)
            ):
                # «Оплатить(); Отгрузить()»: the first own method prepares what the second one checks
                prepared = called and called[0] is self.object and source & fields
                refuses = called and changed and self.calls.can_refuse(self.object, *called)
                if called and refuses and not prepared and not source & looked:
                    text = (
                        f"«{called[1].name}» может ответить «Ошибка», а сделанное до него останется: "
                        "поставить вызов раньше или отказать строкой выше?"
                    )
                    where.at(row.rule).question("behavior_refusing-call-first", text)
                changed |= isinstance(action, Assign) or bool(called and self.calls.changes(*called))
                fields |= changed_by([action], self.object)
            if isinstance(row.answer, Refusal):
                checked |= names_in(row.condition)

    def _undone(self, method: Method, where: Place) -> None:
        scope = _parameters(method)
        for row in method.rows[:-1]:
            at_row = where.at(row.rule)
            returned = [one for one in row.compensation if not _changes_nothing(one)]
            left = changed_by(row.actions, self.object) - changed_by(returned, self.object)
            for name in (field.name for field in self.object.fields if field.name in left):
                at_row.question(
                    "behavior_step-undoes-its-changes",
                    f"«{name}» меняется, а «Компенсация» его не возвращает",
                )
            for name in dict.fromkeys(self._not_returned(method, row)):
                at_row.question(
                    "behavior_step-undoes-its-changes",
                    f"«{name}» получает в «Компенсации» новое значение: вернуть `Прежнее({name})`?",
                )
            undone = self.calls.touched(self.object, row.compensation, scope)
            asked = set()
            for call in self.calls.touched(self.object, row.actions, scope):
                if (call.object, call.fields) not in asked and not any(map(call.may_be, undone)):
                    asked.add((call.object, call.fields))
                    text = f"«{call.object}.{call.method}» не отменяется: отменить другим вызовом или сделать этот шаг последним?"
                    at_row.question("behavior_step-undoes-its-changes", text)

    def _not_returned(self, method: Method, row: Row) -> list[str]:
        """Fields that the compensation sets to a constant or to the old value of another field. A constant is the
        old value only when a condition says so."""
        rows = method.rows[: method.rows.index(row) + 1]
        known = [_as_comparison(part) for one in rows for part in _required(one.condition)]
        changed = changed_by(row.actions, self.object)
        return [
            action.target.name
            for action in row.compensation
            if isinstance(action, Assign)
            and isinstance(action.target, Name)
            and action.target.name in changed
            and (
                isinstance(action.value, Literal)
                or action.value in self._values
                or (_is_previous(action.value) and action.target not in parts_of(action.value))
            )
            and not any(
                one and one.sign == "=" and {one.left, one.right} == {action.target, action.value}
                for one in known
            )
        ]


def _calls_in(node: Node | None) -> list[Do]:
    return [Do(part) for part in walk(node) if isinstance(part, Call)]


def _done_in(row: Row) -> list[Node]:
    """The actions of the row and the calls in its answer."""
    return [*row.actions, *_calls_in(row.answer)]


def _changes_nothing(action: Node) -> bool:
    return isinstance(action, Assign) and action.target == action.value


def _required(condition: Node | None) -> list[Node]:
    """Parts that are all true when the condition is true."""
    if isinstance(condition, And):
        return [*_required(condition.left), *_required(condition.right)]
    return [condition] if condition else []


def _as_comparison(condition: Node) -> Compare | None:
    """`Активен` is `Активен = Истина`, `не Активен` is `Активен = Ложь`."""
    if isinstance(condition, Compare):
        return condition
    denied = isinstance(condition, Not)
    name = condition.value if isinstance(condition, Not) else condition
    return Compare("=", name, Literal(not denied)) if isinstance(name, Name) else None


def _is_previous(node: Node) -> bool:
    return isinstance(node, Call) and node.owner is None and node.method == "Прежнее"


def _parameters(method: Method) -> Scope:
    return {parameter.name: parameter.type for parameter in method.parameters}


def _has_now(node: Node) -> bool:
    return any(isinstance(part, Now) for part in walk(node))


def _comparisons(conditions: Sequence[Node | None], signs: str = "=≠<>≤≥∈∉") -> list[Compare]:
    parts = (part for condition in conditions for part in walk(condition))
    return [part for part in parts if isinstance(part, Compare) and part.sign in signs]


def _paths(comparison: Compare) -> list[Node]:
    """`Счёт.Остаток < Сумма` → Счёт, Счёт.Остаток, Сумма."""
    paths: list[Node] = []
    for side in (comparison.left, comparison.right):
        whole: list[Node] = []
        while isinstance(side, Attribute):
            whole.append(side)
            side = side.owner
        if isinstance(side, Name):
            paths += [side, *reversed(whole)]
    return paths


def _as_text(path: Node) -> str:
    return f"{_as_text(path.owner)}.{path.name}" if isinstance(path, Attribute) else getattr(path, "name", "")


def _never_empty(condition: Node | None, denied: bool = False) -> set[Node]:
    """What an invariant forbids to be empty, always or in some case: `Статус = Новый или Срок ≠ null`."""
    if isinstance(condition, Compare):
        if condition.sign != ("=" if denied else "≠") or Literal(None) not in (
            condition.left,
            condition.right,
        ):
            return set()
        return {*_paths(condition)}
    parts = parts_of(condition) if condition is not None else []
    return set[Node]().union(*(_never_empty(part, denied != isinstance(condition, Not)) for part in parts))


def _limit(comparison: Compare, name: Name) -> tuple[str, Node] | None:
    """`0 < N` → «>» and 0."""
    if comparison.left == name:
        return comparison.sign, comparison.right
    if comparison.right == name:
        return MIRRORED.get(comparison.sign, comparison.sign), comparison.left
    return None


def _number(node: Node) -> float | None:
    if (
        isinstance(node, Literal)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        return node.value
    return None


def _allows_negative(comparison: Compare, name: Name) -> bool:
    """`N < -50`: the author has thought of negative numbers."""
    limit = _limit(comparison, name)
    number = _number(limit[1]) if limit else None
    return number is not None and number < 0


def _for_negative(condition: Node | None, name: Name) -> bool | None:
    """Is the condition true when the parameter is −1. None: it depends on something else."""
    if condition is None:
        return True
    if isinstance(condition, Not):
        inside = _for_negative(condition.value, name)
        return None if inside is None else not inside
    if isinstance(condition, (And, Or)):
        return _joined(condition, [_for_negative(side, name) for side in (condition.left, condition.right)])
    limit = _limit(condition, name) if isinstance(condition, Compare) else None
    if limit is None:
        return None
    sign, other = limit
    if sign in "∈∉":  # a list of allowed numbers
        return sign == "∉"
    number = _number(other)
    return None if number is None else compare(sign, -1, number)


def _joined(condition: And | Or, sides: Sequence[bool | None]) -> bool | None:
    enough = isinstance(condition, Or)  # one true side is enough for «или», one false side for «и»
    return enough if enough in sides else None if None in sides else not enough


def _is_less(comparison: Compare, parameter: Name) -> bool:
    """`N < Остаток`: a negative number is there too."""
    sign, left = comparison.sign, comparison.left
    return sign in "<≤" and left == parameter or sign in ">≥" and comparison.right == parameter


# ---------------------------------------------------------------- life cycle


def _assigned(field: Field, method: Method) -> dict[int, Node]:
    """Number of a row → the value that the field has after it. A compensation only returns the old state."""
    found = {}
    for index, row in enumerate(method.rows):
        for action in row.actions:
            for part in walk(action):
                if isinstance(part, Assign) and part.target == Name(field.name):
                    found[index] = part.value
    return found


def _is_state(field: Field, one: Object) -> bool:
    """It is named a status, and the methods set it only to values from its list or to a parameter with them."""
    chosen = one.enumerations.get(field.type.target or "")
    if chosen is None or not STATE_NAME.search(field.name):
        return False
    known = {Name(value) for value in chosen.values} | ({Literal(None)} if field.type.optional else set())
    given = [
        value in known or _is_chosen_by_caller(value, field, method)
        for method in one.methods.values()
        for value in _assigned(field, method).values()
    ]
    return bool(given) and all(given)


def _is_chosen_by_caller(value: Node, field: Field, method: Method) -> bool:
    """`Изменить(Этап: Ссылка."Стадия")`: any state follows any other one."""
    return any(value == Name(one.name) and one.type.target == field.type.target for one in method.parameters)


class _LifeCycle:
    """A state is a value of the list or `null`, when the field can be empty."""

    def __init__(self, one: Object, field: Field, calls: _Calls, place: Place):
        self.object = one
        self.field = field
        self.calls = calls
        self.place = place
        self.enumeration = one.enumerations[field.type.target or ""]
        self.states: list[Node] = [Name(value) for value in self.enumeration.values]
        if field.type.optional:
            self.states.append(Literal(None))

    def ask(self) -> None:
        first, is_complete = self._first()
        if not is_complete:
            where = self.place.at(f"Реквизиты: {self.field.name}")
            where.question("behavior_first-state", f"в каком состоянии новый объект «{self.object.name}»?")
        if any(
            _is_chosen_by_caller(value, self.field, method)
            for method in self.object.methods.values()
            for value in _assigned(self.field, method).values()
        ):
            return
        ways: set[tuple[Node, Node]] = set()
        for method in self.object.methods.values():
            for index, value in _assigned(self.field, method).items():
                if method.name == ON_CREATION:
                    continue
                before = [state for state in self.states if self._reaches(method, index, state)]
                ways |= {(state, value) for state in before if state != value}
                if method.name not in SPECIAL and len(before) > 1 and not self._is_checked(method, index):
                    self._ask_start(method, index, before)
        reached, queue = set(first), list(first)
        while queue:
            state = queue.pop()
            new = {after for before, after in ways if before == state} - reached
            reached |= new
            queue += new
        for name, about in zip(self.enumeration.values, self.enumeration.about):
            where = self.place.at(f"{self.enumeration.name}: {name}")
            if is_complete and Name(name) not in reached:
                where.question(
                    "behavior_state-is-reachable",
                    "из начального состояния нет пути в это состояние",
                )
            elif not any(before == Name(name) for before, _ in ways) and not FINAL.search(about.lower()):
                text = "из этого состояния не выйти: если так и нужно, назвать его в описании конечным"
                where.question("behavior_last-state-is-named", text)

    def _first(self) -> tuple[list[Node], bool]:
        """States of a new object: from `ПриСоздании()` and, when it can leave the field alone, the default one.
        False: there can be other states."""
        creation = self.object.methods.get(ON_CREATION)
        rows = _assigned(self.field, creation) if creation else {}
        if creation and creation.kind == "шаги":
            is_set = any(creation.rows[index].condition is None for index in rows)
        else:
            other = [row for index, row in enumerate(creation.rows) if index not in rows] if creation else []
            is_set = bool(rows) and all(isinstance(row.answer, Refusal) for row in other)
        if is_set:
            return [*rows.values()], True
        default = self.field.type.default or (Literal(None) if self.field.type.optional else None)
        return [*rows.values(), *([default] if default else [])], default is not None

    def _is_checked(self, method: Method, index: int) -> bool:
        """A step above sets the state itself or calls an own method that looks at it and can refuse: «Проверить()»."""
        if method.kind != "шаги":
            return False
        above = [action for row in method.rows[:index] for action in row.actions]
        here = [action for action in method.rows[index].actions if not isinstance(action, Assign)]
        if self.field.name in changed_by(above, self.object):
            return True
        done = self.calls.in_order(self.object, [*above, *here], _parameters(method))
        return any(
            called and called[0] is self.object and self._looks_at_state(called[1], set())
            for _, called, _ in done
        )

    def _looks_at_state(self, method: Method, seen: set[str]) -> bool:
        """The method refuses by the state or sets it, itself or in a method that it calls."""
        if method.name in seen:
            return False
        seen.add(method.name)
        looked: set[str] = set()
        for row in method.rows:
            looked |= names_in(row.condition)
            if self.field.name in changed_by(row.actions, self.object):
                return True
            if isinstance(row.answer, Refusal) and self.field.name in looked:
                return True
        return any(
            called and called[0] is self.object and self._looks_at_state(called[1], seen)
            for row in method.rows
            for _, called, _ in self.calls.in_order(self.object, _done_in(row), _parameters(method))
        )

    def _ask_start(self, method: Method, index: int, before: list[Node]) -> None:
        """A list of states is an answer when it really stops the other ones: `Статус = Новый или …` does not."""
        row, above = method.rows[index], method.rows[:index]
        named = self._signs(row.condition) & {"=", "∈"} and any(
            self._holds(row.condition, state) is False for state in self.states
        )
        refused = any(
            isinstance(other.answer, Refusal)
            and self._signs(other.condition) & {"≠", "∉"}
            and any(self._holds(other.condition, state) is True for state in self.states)
            for other in above
        )
        if not (named or refused):
            states = ", ".join(f"«{state.name}»" if isinstance(state, Name) else "null" for state in before)
            where = self.place.at(method.title).at(row.rule)
            text = f"сработает и для {states}: назвать в условии нужные состояния?"
            where.question("behavior_state-change-names-its-start", text)

    def _signs(self, condition: Node | None) -> set[str]:
        return {
            part.sign
            for part in _comparisons([condition])
            if Name(self.field.name) in (part.left, part.right)
        }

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
            return _joined(
                condition, [self._holds(side, state) for side in (condition.left, condition.right)]
            )
        if isinstance(condition, Compare):
            field, other = condition.left, condition.right
            if other == Name(self.field.name):
                field, other = other, field
            if field == Name(self.field.name):
                if condition.sign in "=≠" and other in self.states:
                    return (other == state) == (condition.sign == "=")
                known = isinstance(other, ListOf) and all(item in self.states for item in other.items)
                if condition.sign in "∈∉" and isinstance(other, ListOf) and (known or state in other.items):
                    return (state in other.items) == (condition.sign == "∈")
        return None
