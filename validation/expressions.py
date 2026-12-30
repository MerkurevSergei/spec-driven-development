"""The language of cells: conditions, actions and answers become trees."""

from __future__ import annotations

import re
from datetime import datetime

from validation.report import Place
from validation.spec import (
    FUNCTIONS,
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
_DATE = re.compile(r"\b(?:\d{4}-\d{1,2}-\d{1,2}|\d{1,2}\.\d{1,2}\.\d{4})\b")
_KEYWORDS = {
    "не",
    "и",
    "или",
    "Истина",
    "Ложь",
    "null",
    "Сейчас",
    "Ошибка",
    "Для",
    "каждого",
    "из",
    "Дата",
}
_KINDS = {"name": "имя", "text": "строка", "number": "число"}  # for the messages
MAX_DEPTH = 30
_SIMPLE_CALLS = {"Длина"}
OPPOSITE = {
    "=": "≠",
    "≠": "=",
    "<": "≥",
    "≥": "<",
    ">": "≤",
    "≤": ">",
    "∈": "∉",
    "∉": "∈",
}


def is_empty(cell: str) -> bool:
    return cell.strip() in ("—", "–", "-", "")


def parse_condition(text: str, where: Place) -> Node | None:
    """None: there is no condition (—)."""
    return None if is_empty(text) else parse_expression(text, where)


def parse_expression(text: str, where: Place, rest: str = "fmt_expression-known-notation") -> Node:
    """rest: the rule that is broken when something is left after the expression."""
    parser = _Parser(text, where)
    node = parser.expression()
    parser.end(rest)
    return node


def parse_actions(text: str, where: Place) -> tuple[Node, ...]:
    return () if is_empty(text) else _Parser(text, where).actions()


def parse_answer(text: str, where: Place) -> Node | None:
    """None: the method returns nothing."""
    if is_empty(text):
        return None
    refusal = re.fullmatch(r"Ошибка\s*«([^»]*)»", text.strip())
    return Refusal(refusal.group(1)) if refusal else parse_expression(text.strip(), where)


def parse_compensation(text: str, where: Place) -> tuple[Node, ...]:
    """Actions that undo the step. Nothing: there is nothing to undo."""
    if re.match(r"\s*Откат\s*(;|$)", text):
        where.stop(
            "fmt_action-does-something",
            "«Откат» убран — перечислите реквизиты, например «Статус := Прежнее(Статус)»",
        )
    return parse_actions(text, where)


def check_simple(condition: Node | None, where: Place) -> None:
    """The rule fmt_no-calls-in-conditions: a condition has no calls of methods, no Отбор and no Последние."""
    for node in walk(condition):
        if isinstance(node, Call) and (node.owner is not None or node.method not in _SIMPLE_CALLS):
            where.error(
                "fmt_no-calls-in-conditions",
                f"в условии вызов «{node.method}»; из вызовов в условии допустима только «Длина»",
            )


def _tokens(text: str, where: Place) -> list[tuple[str, str]]:
    bare = _DATE.search(re.sub(r"«[^»]*»", " ", text))
    if bare:  # without this check it is a subtraction: 2026 minus 10 minus 17
        where.stop("fmt_date-format", f"дата «{bare[0]}» не вида Дата«2026-10-17 15:00»")
    tokens, position = [], 0
    while position < len(text):
        match = _TOKEN.match(text, position)
        if not match:
            where.stop("fmt_expression-known-notation", f"непонятный символ «{text[position]}» в «{text}»")
        position = match.end()
        kind = str(match.lastgroup)
        value = match.group()
        if kind == "space":
            continue
        if value == "Дата" and not re.match(r"\s*«", text[position:]):
            tokens.append((kind, value))  # a field can have this name
            continue
        tokens.append((value if kind == "name" and value in _KEYWORDS else kind, value))
    return [*tokens, ("end", "")]


class _Parser:
    def __init__(self, text: str, where: Place):
        self.text = text
        self.where = where
        self.tokens = _tokens(text, where)
        self.position = 0
        self.depth = 0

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
            self.where.stop(
                "fmt_expression-known-notation",
                f"ожидалось {expected}, а в «{self.text}» стоит «{self.current[1] or 'конец'}»",
            )
        value = self.current[1]
        self.position += 1
        return value

    def end(self, rest: str) -> None:
        if not self.at("end"):
            self.where.stop(rest, f"лишнее «{self.current[1]}» в «{self.text}»")

    # --- expressions, from the weakest sign to the strongest
    def expression(self) -> Node:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            self.where.stop(
                "fmt_expression-known-notation", f"в выражении больше {MAX_DEPTH} вложенных скобок"
            )
        left = self.conjunction()
        while self.at("или"):
            self.take()
            left = Or(left, self.conjunction())
        self.depth -= 1
        return left

    def conjunction(self) -> Node:
        left = self.negation()
        while self.at("и"):
            self.take()
            left = And(left, self.negation())
        return left

    def negation(self) -> Node:
        """`не` stands before a yes/no value or before «и», «или» in brackets. A comparison has its own signs `≠` and `∉`."""
        if not self.at("не"):
            return self.comparison()
        self.take()
        node = self.negation()
        if isinstance(node, Compare):
            self.where.error(
                "fmt_no-not-before-comparison",
                f"«не» перед сравнением в «{self.text}» — вместо «не» и «{node.sign}» напишите «{OPPOSITE[node.sign]}»",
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
            if isinstance(node, (Literal, Now, ListOf, Record)):
                text = f"у значения перед точкой в «{self.text}» нет реквизитов и методов"
                self.where.stop("fmt_expression-known-notation", text)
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
            self.separator(",", closing)
        self.take(closing)
        return items

    def separator(self, sign: str, closing: str) -> None:
        """Without it «Статус := Закрыта Срок := Сейчас» is read as two actions, and a forgotten sign is not seen."""
        if self.at(sign):
            self.take()
        elif not self.at(closing):
            self.where.stop(
                "fmt_expression-known-notation",
                f"перед «{self.current[1] or 'конец'}» в «{self.text}» нет «{sign}»",
            )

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
        self.where.stop("fmt_expression-known-notation", f"неожиданное «{value or 'конец'}» в «{self.text}»")

    def date(self, text: str) -> Literal:
        try:
            return Literal(datetime.strptime(text, "%Y-%m-%d %H:%M"))
        except ValueError:
            self.where.stop("fmt_date-format", f"дата «{text}» не вида Дата«2026-10-17 15:00»")

    def record(self) -> Record:
        fields: dict[str, Node] = {}
        while not self.at("}"):
            name = self.take("name")
            if name in fields:
                self.where.lost("model_no-repeated-names", f"имя «{name}» повторяется в «{self.text}»")
            self.take(":")
            fields[name] = self.expression()
            self.separator(",", "}")
        self.take("}")
        return Record(fields)

    # --- actions
    def actions(self) -> tuple[Node, ...]:
        actions = []
        while not self.at("end"):
            actions.append(self.action())
            self.separator(";", "end")
        return tuple(actions)

    def action(self) -> Node:
        if self.at("Для"):
            self.take()
            self.take("каждого")
            name = self.take("name")
            if not name[0].isupper():
                self.where.error("fmt_capital-names", f"имя «{name}» — с заглавной буквы")
            self.take("из")
            items = self.expression()
            self.take(":")
            actions = self.actions()
            if not actions:
                self.where.stop("fmt_action-does-something", f"после двоеточия в «{self.text}» нет действия")
            return ForEach(name, items, actions)
        target = self.chain()
        if self.at(":="):
            self.take()
            if not isinstance(target, (Name, Attribute)):
                self.where.stop(
                    "fmt_action-does-something",
                    f"слева от := должен быть реквизит, а не «{self.text}»",
                )
            return Assign(target, self.expression())
        if not isinstance(target, Call):
            self.where.stop(
                "fmt_action-does-something",
                f"действие «{self.text}» — не присваивание и не вызов",
            )
        if target.owner is None and target.method in FUNCTIONS:
            self.where.stop(
                "fmt_action-does-something",
                f"«{target.method}» только возвращает значение, а в «{self.text}» значение не используется",
            )
        return Do(target)
