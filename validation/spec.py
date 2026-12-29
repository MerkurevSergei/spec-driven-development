"""A parsed specification: what the check gives to the picking of cases. Plain data, no Markdown."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


class SpecError(Exception):
    """The specification is written wrong. The text says where and what, id is the name of the broken rule."""

    def __init__(self, text: str, id: str = ""):
        super().__init__(text)
        self.id = id


FUNCTIONS = {  # name → how many arguments
    "Длина": 1,
    "Первый": 1,
    "КромеПервого": 1,
    "Последние": 2,
    "Отбор": 2,
    "Прежнее": 1,
}


# ---------------------------------------------------------------- expressions


@dataclass(frozen=True)
class Node:
    """A part of an expression or an action."""


@dataclass(frozen=True)
class Literal(Node):
    value: int | float | str | bool | datetime | None


@dataclass(frozen=True)
class Now(Node):
    """`Сейчас`."""


@dataclass(frozen=True)
class Name(Node):
    """A field, a parameter, a value of an enumeration or the name from `Для каждого`."""

    name: str


@dataclass(frozen=True)
class Attribute(Node):
    owner: Node
    name: str


@dataclass(frozen=True)
class Not(Node):
    value: Node


@dataclass(frozen=True)
class And(Node):
    left: Node
    right: Node


@dataclass(frozen=True)
class Or(Node):
    left: Node
    right: Node


@dataclass(frozen=True)
class Compare(Node):
    sign: str  # = ≠ < > ≤ ≥ ∈ ∉
    left: Node
    right: Node


@dataclass(frozen=True)
class Arithmetic(Node):
    sign: str  # + - * /
    left: Node
    right: Node


@dataclass(frozen=True)
class ListOf(Node):
    items: tuple[Node, ...]


@dataclass(frozen=True)
class Record(Node):
    fields: dict[str, Node] = field(hash=False)


@dataclass(frozen=True)
class Call(Node):
    owner: Node | None  # None: a method of the object itself or a function of the language
    method: str
    arguments: tuple[Node, ...]


@dataclass(frozen=True)
class Assign(Node):
    target: Name | Attribute
    value: Node


@dataclass(frozen=True)
class Do(Node):
    call: Call


@dataclass(frozen=True)
class ForEach(Node):
    name: str
    items: Node
    actions: tuple[Node, ...]


@dataclass(frozen=True)
class Refusal(Node):
    """The answer `Ошибка «текст»`."""

    text: str


def parts_of(node: Node) -> list[Node]:
    """What stands right inside the node, from left to right."""
    found: list[Node] = []
    for value in vars(node).values():
        inside = value.values() if isinstance(value, dict) else value if isinstance(value, tuple) else [value]
        found += [part for part in inside if isinstance(part, Node)]
    return found


def walk(node: Node | None) -> Iterator[Node]:
    """The node and everything inside it."""
    if node is None:
        return
    yield node
    for part in parts_of(node):
        yield from walk(part)


def names_in(node: Node | None) -> set[str]:
    return {part.name for part in walk(node) if isinstance(part, Name)}


def names_from_outside(node: Node | None) -> set[str]:
    """Without the names of one item: `Э` in «Отбор» and the name from `Для каждого`."""
    if node is None:
        return set()
    if isinstance(node, Name):
        return {node.name}
    own = "Э" if isinstance(node, Call) and node.method == "Отбор" and node.owner is None else ""
    own = node.name if isinstance(node, ForEach) else own
    first, *rest = [names_from_outside(part) for part in parts_of(node)] or [set()]
    return first | (set().union(*rest) - {own})


def compare(sign: str, left: Any, right: Any) -> bool:
    if sign == "=":
        return bool(left == right)
    if sign == "≠":
        return bool(left != right)
    if sign == "∈":
        return left in right
    if sign == "∉":
        return left not in right
    if left is None or right is None:
        return False
    return bool({"<": left < right, ">": left > right, "≤": left <= right, "≥": left >= right}[sign])


def calculate(sign: str, left: Any, right: Any) -> Any:
    if sign == "+":
        return left + (right if isinstance(right, list) or not isinstance(left, list) else [right])
    if any(isinstance(side, (str, list)) for side in (left, right)):  # Python repeats a text: "ab" * 2
        raise TypeError
    if sign == "-":
        return left - right
    return left * right if sign == "*" else left / right


# ---------------------------------------------------------------- objects


@dataclass(frozen=True)
class Type:
    kind: str  # Строка, Число, Булево, Дата, Ссылка, Список
    target: str | None = None  # Ссылка: the name of an object or an enumeration
    item: Type | None = None  # Список: the type of an item
    optional: bool = False
    default: Node | None = None  # the expression after "="


UNKNOWN = Type("")  # the type is written wrong: nothing is said about its values


@dataclass(frozen=True, eq=False)
class Constraint:
    """A condition on one field from the column «Ограничение»."""

    text: str  # with the name of the field: «Возраст ≥ 18»
    condition: Node
    error: str  # its own text or «Возраст: ≥ 18»


@dataclass(frozen=True, eq=False)
class Invariant:
    rule: str
    text: str  # the condition as written
    condition: Node | None
    error: str


@dataclass(frozen=True)
class Field:
    name: str
    type: Type
    constraints: list[Constraint] = field(default_factory=list)


@dataclass(frozen=True)
class Enumeration:
    name: str
    values: list[str]
    about: list[str] = field(default_factory=list)  # descriptions of the values
    properties: list[Field] = field(default_factory=list)  # columns «Баллы: Число(3)»


@dataclass(frozen=True)
class Parameter:
    name: str
    type: Type


@dataclass(frozen=True)
class RowText:
    """Cells as written: people see them in the descriptions of the cases. An empty cell is an empty string."""

    condition: str = ""
    actions: str = ""
    answer: str = ""


@dataclass(frozen=True)
class Row:
    """A row of a decision table or of a table of steps."""

    rule: str
    condition: Node | None
    actions: tuple[Node, ...]
    text: RowText
    answer: Node | None = None  # decision table; None: no answer
    step: int = 0  # table of steps
    compensation: tuple[Node, ...] = ()  # table of steps


@dataclass(frozen=True)
class Example:
    rule: str
    fields: Node | None
    parameters: Node | None


@dataclass
class Method:
    name: str
    title: str  # the header as written
    parameters: list[Parameter]
    answer: Type | None  # None: the method returns nothing
    kind: str = ""  # «решения», «шаги» or nothing for a method of an external object
    rows: list[Row] = field(default_factory=list)
    examples: list[Example] = field(default_factory=list)
    unread: bool = False  # some rows are not here: they are written wrong


@dataclass
class Object:
    name: str
    external: bool = False
    module: str = ""
    fields: list[Field] = field(default_factory=list)
    invariants: list[Invariant] = field(default_factory=list)
    enumerations: dict[str, Enumeration] = field(default_factory=dict)
    nested: dict[str, list[Field]] = field(default_factory=dict)  # nested types with their fields
    nested_invariants: dict[str, list[Invariant]] = field(
        default_factory=dict
    )  # the name of the type → its rules
    methods: dict[str, Method] = field(default_factory=dict)
    unread: bool = False  # some fields, types or methods are not here: they are written wrong

    def field(self, name: str) -> Field | None:
        return next((f for f in self.fields if f.name == name), None)


Specification = dict[str, Object]  # by the name of the object


def actions_of(method: Method) -> Iterator[Node | None]:
    """Everything that a method does: actions, compensations and answers."""
    for row in method.rows:
        yield from (*row.actions, *row.compensation, row.answer)


def changed_by(nodes: Iterable[Node | None], one: Object, seen: set[str] | None = None) -> set[str]:
    """Fields that the actions can change, together with the own methods that they call."""
    seen = set() if seen is None else seen
    changed: set[str] = set()
    for part in (part for node in nodes for part in walk(node)):
        if isinstance(part, Assign):
            target: Node = part.target
            while isinstance(target, Attribute):
                target = target.owner
            changed |= {target.name} if isinstance(target, Name) else set()
        elif isinstance(part, Call) and part.owner is None and part.method in {*one.methods} - seen:
            seen.add(part.method)
            changed |= changed_by(actions_of(one.methods[part.method]), one, seen)
    return changed
