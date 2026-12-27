"""A case in the words of the specification. These lines are in Russian: the owner of the specification reads them."""

from __future__ import annotations

from collections.abc import Collection
from datetime import datetime

from cases.model import (
    Answer,
    Created,
    External,
    ExternalCall,
    FailedStep,
    Refused,
    Value,
)
from validation.spec import Constraint, Invariant, Row


def outcome(row: Row) -> str:
    """What the row does: «Статус := Закрыта; ответ 1»."""
    answer = row.text.answer
    if answer and not answer.startswith("Ошибка"):
        answer = f"ответ {answer}"
    return "; ".join(part for part in (row.text.actions, answer) if part) or "ничего не меняется"


def rule(broken: Constraint | Invariant) -> str:
    if isinstance(broken, Constraint):
        return f"ограничение «{broken.text}»"
    return f"инвариант «{broken.rule}: {broken.text}»"


class Describer:
    def __init__(self, enumeration_values: Collection[str]):
        self.enumeration_values = enumeration_values  # these texts stand without quotes

    def value(self, value: Value) -> str:
        """As in a cell of the specification."""
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "Истина" if value else "Ложь"
        if isinstance(value, datetime):
            return f"Дата«{value:%Y-%m-%d %H:%M}»"
        if isinstance(value, str):
            return value if value in self.enumeration_values else f"«{value}»"
        if isinstance(value, list):
            return f"[{', '.join(map(self.value, value))}]"
        if isinstance(value, dict):
            return f"{{{', '.join(f'{name}: {self.value(part)}' for name, part in value.items())}}}"
        if isinstance(value, (Created, External)):
            return value.object
        return str(value)

    def input(self, given: dict[str, Value]) -> str:
        values = "; ".join(f"{name} = {self.value(value)}" for name, value in given.items())
        return f"Вход: {values or 'значения по умолчанию'}"

    def expected(
        self,
        result: Answer | Refused | FailedStep | None,
        changes: dict[str, Value],
        calls: list[ExternalCall],
    ) -> str:
        parts = [f"ответ {self.value(result.value)}"] if isinstance(result, Answer) else []
        parts += [f"{name} = {self.value(value)}" for name, value in changes.items()]
        parts += [f"{c.object}.{c.method}({', '.join(map(self.value, c.arguments))})" for c in calls]
        if isinstance(result, Refused):
            nothing = "" if parts else ", ничего не меняется"
            return "; ".join([f"Ожидается: Ошибка «{result.text}»{nothing}", *parts])
        return f"Ожидается: {'; '.join(parts) or 'ничего не меняется'}"
