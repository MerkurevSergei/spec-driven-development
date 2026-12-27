"""The language of cells: conditions, actions and answers become trees."""

from __future__ import annotations

import re
from datetime import datetime

from validation.spec import (
    And,
    Arithmetic,
    Assign,
    Attribute,
    Call,
    Compare,
    Do,
    ForEach,
    ListOf,
    Literal,
    Name,
    Node,
    Not,
    Now,
    Or,
    Record,
    Refusal,
    SpecError,
    walk,
)

_TOKEN = re.compile(
    r"""
    (?P<space>\s+)
  | (?P<number>\d+(?:\.\d+)?)
  | (?P<text>«[^»]*»)
  | (?P<sign>:=|≠|≤|≥|∈|∉|[=<>+\-*/()\[\]{},;:.])
  | (?P<name>[A-Za-zА-Яа-яЁё_][A-Za-zА-Яа-яЁё0-9_]*)
""",
    re.VERBOSE,
)
_KEYWORDS = {"не", "и", "или", "Истина", "Ложь", "null", "Сейчас", "Ошибка", "Для", "каждого", "из", "Дата"}
_KINDS = {"name": "имя", "text": "строка", "number": "число"}  # for the messages
_SIMPLE_CALLS = {"Длина"}


def is_empty(cell: str) -> bool:
    return cell.strip() in ("—", "-", "")


def parse_condition(text: str, where: str) -> Node | None:
    """None: there is no condition (—)."""
    return None if is_empty(text) else parse_expression(text, where)


def parse_expression(text: str, where: str) -> Node:
    parser = _Parser(text, where)
    node = parser.expression()
    parser.end()
    return node


def parse_actions(text: str, where: str) -> tuple[Node, ...]:
    return () if is_empty(text) else _Parser(text, where).actions()


def parse_answer(text: str, where: str) -> Node | None:
    """None: the method returns nothing."""
    if is_empty(text):
        return None
    refusal = re.fullmatch(r"Ошибка\s*«([^»]*)»", text.strip())
    return Refusal(refusal.group(1)) if refusal else parse_expression(text.strip(), where)


def parse_compensation(text: str, where: str) -> tuple[Node, ...]:
    """Actions that undo the step. Nothing: there is nothing to undo."""
    if re.match(r"\s*Откат\s*(;|$)", text):
        raise SpecError(
            f"{where}: «Откат» убран — перечислите реквизиты, например «Статус := Прежнее(Статус)»"
        )
    return parse_actions(text, where)


def check_simple(condition: Node | None, where: str) -> None:
    """The rule no-calls-in-conditions: a condition has no calls of methods, no Отбор and no Последние."""
    for node in walk(condition):
        if isinstance(node, Call) and (node.owner is not None or node.method not in _SIMPLE_CALLS):
            raise SpecError(
                f"{where}: в условии вызов «{node.method}»; вызовы допустимы только в действиях и ответах"
            )


def _tokens(text: str, where: str) -> list[tuple[str, str]]:
    tokens, position = [], 0
    while position < len(text):
        match = _TOKEN.match(text, position)
        if not match:
            raise SpecError(f"{where}: непонятный символ «{text[position]}» в «{text}»")
        position = match.end()
        kind = str(match.lastgroup)
        value = match.group()
        if kind == "space":
            continue
        tokens.append((value if kind == "name" and value in _KEYWORDS else kind, value))
    return [*tokens, ("end", "")]


class _Parser:
    def __init__(self, text: str, where: str):
        self.text = text
        self.where = where
        self.tokens = _tokens(text, where)
        self.position = 0

    # --- tokens
    @property
    def current(self) -> tuple[str, str]:
        return self.tokens[self.position]

    def at(self, *kinds: str) -> bool:
        kind, value = self.current
        return kind in kinds or (kind == "sign" and value in kinds)

    def take(self, *kinds: str) -> str:
        if kinds and not self.at(*kinds):
            expected = " или ".join(_KINDS.get(kind, kind) for kind in kinds)
            raise SpecError(
                f"{self.where}: ожидалось {expected}, а в «{self.text}» стоит «{self.current[1] or 'конец'}»"
            )
        value = self.current[1]
        self.position += 1
        return value

    def end(self) -> None:
        if not self.at("end"):
            raise SpecError(f"{self.where}: лишнее «{self.current[1]}» в «{self.text}»")

    # --- expressions, from the weakest sign to the strongest
    def expression(self) -> Node:
        left = self.conjunction()
        while self.at("или"):
            self.take()
            left = Or(left, self.conjunction())
        return left

    def conjunction(self) -> Node:
        left = self.negation()
        while self.at("и"):
            self.take()
            left = And(left, self.negation())
        return left

    def negation(self) -> Node:
        """`не` stands before a yes/no value or brackets. A comparison has its own signs `≠` and `∉`."""
        if not self.at("не"):
            return self.comparison()
        self.take()
        in_brackets = self.at("(")
        node = self.negation()
        if isinstance(node, Compare) and not in_brackets:
            raise SpecError(
                f"{self.where}: «не» перед сравнением в «{self.text}» — напишите «≠» или «∉», "
                "например «Статус ≠ Закрыта»"
            )
        return Not(node)

    def comparison(self) -> Node:
        left = self.sum()
        if self.at("=", "≠", "<", ">", "≤", "≥", "∈", "∉"):
            return Compare(self.take(), left, self.sum())
        return left

    def sum(self) -> Node:
        left = self.product()
        while self.at("+", "-"):
            left = Arithmetic(self.take(), left, self.product())
        return left

    def product(self) -> Node:
        left = self.unary()
        while self.at("*", "/"):
            left = Arithmetic(self.take(), left, self.unary())
        return left

    def unary(self) -> Node:
        if self.at("-"):
            return Arithmetic(self.take(), Literal(0), self.unary())
        return self.chain()

    def chain(self) -> Node:
        node = self.primary()
        while self.at("."):
            self.take()
            name = self.take("name")
            node = Call(node, name, self.arguments()) if self.at("(") else Attribute(node, name)
        return node

    def arguments(self) -> tuple[Node, ...]:
        self.take("(")
        return tuple(self.items(")"))

    def items(self, closing: str) -> list[Node]:
        items = []
        while not self.at(closing):
            items.append(self.expression())
            if self.at(","):
                self.take()
        self.take(closing)
        return items

    def primary(self) -> Node:
        kind, value = self.current
        if kind == "number":
            self.take()
            return Literal(float(value) if "." in value else int(value))
        if kind == "text":
            self.take()
            return Literal(value[1:-1])
        if kind in ("Истина", "Ложь"):
            self.take()
            return Literal(kind == "Истина")
        if kind == "null":
            self.take()
            return Literal(None)
        if kind == "Сейчас":
            self.take()
            return Now()
        if kind == "Дата":
            self.take()
            return self.date(self.take("text")[1:-1])
        if self.at("("):
            self.take()
            node = self.expression()
            self.take(")")
            return node
        if self.at("["):
            self.take()
            return ListOf(tuple(self.items("]")))
        if self.at("{"):
            self.take()
            return self.record()
        if kind == "name":
            self.take()
            return Call(None, value, self.arguments()) if self.at("(") else Name(value)
        raise SpecError(f"{self.where}: неожиданное «{value or 'конец'}» в «{self.text}»")

    def date(self, text: str) -> Literal:
        try:
            return Literal(datetime.fromisoformat(text))
        except ValueError:
            raise SpecError(f"{self.where}: дата «{text}» не вида «2026-10-17 15:00»") from None

    def record(self) -> Record:
        fields = {}
        while not self.at("}"):
            name = self.take("name")
            self.take(":")
            fields[name] = self.expression()
            if self.at(","):
                self.take()
        self.take("}")
        return Record(fields)

    # --- actions
    def actions(self) -> tuple[Node, ...]:
        actions = []
        while not self.at("end"):
            actions.append(self.action())
            if self.at(";"):
                self.take()
        return tuple(actions)

    def action(self) -> Node:
        if self.at("Для"):
            self.take()
            self.take("каждого")
            name = self.take("name")
            self.take("из")
            items = self.expression()
            self.take(":")
            return ForEach(name, items, self.actions())
        target = self.chain()
        if self.at(":="):
            self.take()
            if not isinstance(target, (Name, Attribute)):
                raise SpecError(f"{self.where}: слева от := должен быть реквизит, а не «{self.text}»")
            return Assign(target, self.expression())
        if not isinstance(target, Call):
            raise SpecError(f"{self.where}: действие «{self.text}» — не присваивание и не вызов")
        return Do(target)
