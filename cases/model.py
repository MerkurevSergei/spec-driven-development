"""A case: what the picking gives to the writer of tests. Plain data, nothing of the specification itself."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Union


@dataclass(frozen=True)
class External:
    """An external object. A test puts a recorder of calls in its place."""

    object: str


@dataclass(frozen=True)
class Created:
    """An object to create in the test."""

    object: str
    fields: dict[str, Value]


# a value of an enumeration is its name; a dict is a record: the fields of an object after the method
Value = Union[None, bool, int, float, str, datetime, list["Value"], dict[str, "Value"], External, Created]


@dataclass(frozen=True)
class Answer:
    value: Value


@dataclass(frozen=True)
class Refused:
    """The method answers with an error, and its text contains this one."""

    text: str


@dataclass(frozen=True)
class FailedStep:
    """The test breaks this step, and the method lets the failure through."""

    step: int


@dataclass(frozen=True)
class ExternalCall:
    object: str
    method: str
    arguments: tuple[Value, ...]


@dataclass(frozen=True)
class Case:
    """name: unique in the project. about: the case for a person, the first line is the main one."""

    name: str
    about: list[str]


@dataclass(frozen=True)
class FieldsCase(Case):
    """The object is created and read back without losses."""

    object: Created
    after: dict[str, Value]


@dataclass(frozen=True)
class EnumerationCase(Case):
    """The code has the same values in the same order."""

    enumeration: str
    values: list[str]


@dataclass(frozen=True)
class ClassCase(Case):
    """The class is in the module."""

    object: str
    module: str


@dataclass(frozen=True)
class MethodCase(Case):
    """One call of a method: the input, then everything that must be true after it."""

    object: Created
    method: str
    arguments: list[Value]
    now: datetime
    result: Answer | Refused | FailedStep | None  # None: the method returns nothing
    after: dict[str, Value]
    calls: list[ExternalCall]


@dataclass(frozen=True)
class Group:
    """Cases of the data of an object or of one method."""

    name: str
    title: str
    cases: list[Case]
