"""Cases become a file of Python tests. The tests call the harness of the project: tests/тест_обвязка.py."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from datetime import datetime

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

HEAD = """\
# Сгенерировано по спецификации: не править руками, перегенерировать.
import unittest
from datetime import datetime

from tests import тест_обвязка
"""


def write(groups: Iterable[Group]) -> str:
    return HEAD + "".join(map(_group, groups))


def _group(group: Group) -> str:
    lines = ["", "", f"class Тест_{group.name}(unittest.TestCase):", *_indented(_docstring([group.title]))]
    for case in group.cases:
        lines += ["", f"    def test_{case.name}(self):"]
        lines += _indented(_indented([*_docstring(case.about), *_body(case)]))
    return "\n".join(lines) + "\n"


def _indented(lines: Iterable[str]) -> list[str]:
    return ["    " + line for line in lines]


def _docstring(lines: list[str]) -> list[str]:
    """`unittest -v` prints the first line next to the name of the test."""
    first, *rest = (line.replace("\\", "\\\\").replace('"""', "'''") for line in lines)
    return [f'"""{first}', *rest, '"""'] if rest else [f'"""{first}"""']


def _body(case: Case) -> list[str]:
    if isinstance(case, EnumerationCase):
        values = f"тест_обвязка.значения_перечисления({case.enumeration!r})"
        return [f"self.assertEqual({values}, {case.values!r})"]
    if isinstance(case, ClassCase):
        missing = f"в модуле {case.module} нет класса {case.object}"
        return [f"self.assertIsNotNone(тест_обвязка.класс({case.object!r}), {missing!r})"]
    if isinstance(case, FieldsCase):
        return [*_recorders([case.object]), f"объект = {_code(case.object)}", _reads(case.after)]
    if isinstance(case, MethodCase):
        return _method_body(case)
    raise TypeError(case)


def _method_body(case: MethodCase) -> list[str]:
    recorders = _recorders([case.object, *case.arguments])
    calls = f"[{', '.join(map(_call, case.calls))}]"
    return [
        *recorders,
        f"объект = {_code(case.object)}",
        f"тест_обвязка.сейчас({_code(case.now)})",
        *_run(case, f"объект.{case.method}({', '.join(map(_code, case.arguments))})"),
        _reads(case.after),
        *([f"self.assertEqual(вызовы, {calls})"] if recorders else []),
    ]


def _run(case: MethodCase, call: str) -> list[str]:
    if isinstance(case.result, Answer):
        return [f"self.assertEqual({call}, {_code(case.result.value)})"]
    if isinstance(case.result, Refused):
        return [
            "with self.assertRaises(Exception) as ошибка:",
            f"    {call}",
            f"self.assertIn({case.result.text!r}, str(ошибка.exception))",
        ]
    if isinstance(case.result, FailedStep):
        step = f"{case.object.object!r}, {case.method!r}, {case.result.step}"
        return [
            f"with тест_обвязка.сбой_на_шаге({step}):",
            "    with self.assertRaises(тест_обвязка.Сбой):",
            f"        {call}",
        ]
    return [call]


def _reads(state: dict[str, Value]) -> str:
    return f"self.assertEqual(тест_обвязка.прочитать(объект), {_code(state)})"


def _recorders(values: Iterable[Value]) -> list[str]:
    """One list of calls for all the external objects of the test and a recorder for each of them."""
    names = dict.fromkeys(name for value in values for name in _externals(value))
    lines = [f"{_variable(name)} = тест_обвязка.внешний({name!r}, вызовы)" for name in names]
    return ["вызовы = []", *lines] if lines else []


def _externals(value: Value) -> Iterator[str]:
    if isinstance(value, External):
        yield value.object
    elif isinstance(value, Created):
        yield from _externals(value.fields)
    elif isinstance(value, (list, dict)):
        for part in value.values() if isinstance(value, dict) else value:
            yield from _externals(part)


def _variable(external: str) -> str:
    return f"внешний_{external.lower()}"


def _call(call: ExternalCall) -> str:
    arguments = "".join(f"{_code(argument)}, " for argument in call.arguments)
    arguments = arguments.removesuffix(" ") if len(call.arguments) == 1 else arguments.removesuffix(", ")
    return f"({call.object!r}, {call.method!r}, ({arguments}))"


def _code(value: Value) -> str:
    """The value as Python code."""
    if isinstance(value, datetime):
        return f"datetime({value.year}, {value.month}, {value.day}, {value.hour}, {value.minute})"
    if isinstance(value, list):
        return f"[{', '.join(map(_code, value))}]"
    if isinstance(value, dict):
        return f"{{{', '.join(f'{name!r}: {_code(part)}' for name, part in value.items())}}}"
    if isinstance(value, External):
        return _variable(value.object)
    if isinstance(value, Created):
        return f"тест_обвязка.создать({value.object!r}, {_code(value.fields)})"
    return repr(value)
