"""Documents of objects become a parsed specification, and a report says where they are written wrong.

A part that can not be read is left out, and the reading goes on: the author sees all the mistakes at once.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from validation import javascript
from validation.expressions import (
    check_simple,
    is_empty,
    parse_actions,
    parse_answer,
    parse_compensation,
    parse_condition,
    parse_expression,
)
from validation.markdown import Section, Table, header, read_sections, without_links
from validation.names import check_names, linked
from validation.questions import ask
from validation.report import Place, Report, Unread
from validation.spec import (
    UNKNOWN,
    Call,
    Constraint,
    Enumeration,
    Example,
    Field,
    Invariant,
    Method,
    Name,
    Node,
    Object,
    Parameter,
    Row,
    RowText,
    SpecError,
    Specification,
    Type,
    names_in,
    walk,
)

PROPOSED = "предлагаемые-изменения"  # documents of changes that are not in force yet
INTEGRATIONS = "Интеграции"  # the only folder of external objects

ENTITY, EXTERNAL_OBJECT = "Сущность", "Внешний объект"
KINDS = [ENTITY, EXTERNAL_OBJECT]
PROPERTIES = ["Вид", "Модуль", "Хранение"]
EXTERNAL_PROPERTIES = ["Вид", "Модуль"]

DATA, METHODS, TYPES = "Реквизиты и инварианты", "Методы", "Типы и перечисления"
TECHNICAL = "Техническое соответствие"
ORDER = [DATA, METHODS, TYPES, TECHNICAL]
REQUIRED = [DATA, TECHNICAL]
WITH_SUBSECTIONS = [DATA, METHODS, TYPES]
EXTERNAL_ORDER = [METHODS, TYPES, TECHNICAL]
EXTERNAL_REQUIRED = [METHODS, TECHNICAL]
FIELDS, INVARIANTS = (
    "Реквизиты",
    "Инварианты",
)  # subsections of the data and items of a nested type
DECISIONS, STEPS, EXAMPLES = "Решения", "Шаги", "Примеры"  # items of a method

PROPERTY_COLUMNS = ["Свойство", "Значение"]
FIELD_COLUMNS = ["Имя", "Описание", "Тип", "Ограничение"]
INVARIANT_COLUMNS = ["Правило", "Условие", "Ошибка"]
DECISION_COLUMNS = ["Правило", "Условие", "Действия", "Ответ"]
STEP_COLUMNS = ["Правило", "Шаг", "Условие", "Действия", "Компенсация"]
EXAMPLE_COLUMNS = ["Правило", "Реквизиты", "Параметры"]

T = TypeVar("T")

_COMPARISONS = ("=", "≠", "<", ">", "≤", "≥", "∈", "∉")


# ---------------------------------------------------------------- the folder


@dataclass(frozen=True)
class Parsed:
    objects: Specification
    files: dict[str, str]  # name of an object → its document
    reports: dict[str, Report]  # document → what is wrong in it


def read(texts: dict[str, str]) -> Parsed:
    """texts: path of a document in the folder of the specification → its text."""
    objects: Specification = {}
    files: dict[str, str] = {}
    places = {file: Place(Report()) for file in texts}
    for file, text in texts.items():
        found, place = read_document(text, file, places[file]), places[file]
        said = javascript.report(text, file)
        for note in said.errors:
            place.error(note.id, note.text)
        for rule, count in said.looked.items():
            place.report.looks(count, rule)
        _check_folder(found, file, place)
        if found.name in objects:
            place.lost(
                "model_object-described-once",
                f"объект «{found.name}» описан дважды: {files[found.name]} и {file}",
            )
            continue
        objects[found.name] = found
        files[found.name] = file
    by_name = {name: places[file] for name, file in files.items()}
    _check_types_are_unique(objects, by_name)
    check_names(objects, by_name)
    ask(objects, by_name)
    return Parsed(objects, files, {file: place.report for file, place in places.items()})


def accept(parsed: Parsed, silent: Mapping[str, frozenset[str]]) -> Specification:
    """The specification for the next steps, or an error with every remark that stops them.

    silent: documents of the step → rules that say nothing. A document that they use stops the step only when it
    can not be read, the rest of the folder does not matter.
    """
    used = {
        parsed.files[name]
        for one, file in parsed.files.items()
        if file in silent
        for name in linked(parsed.objects[one], parsed.objects)
    }
    stops = []
    for file, report in parsed.reports.items():
        for note in report.errors:
            if file in silent and note.id not in silent[file]:
                stops.append(f"{file}: {note}")
            elif note.lost and file in silent:
                stops.append(f"{file}: {note} (правило выключено, но без этого места дальше не пойти)")
            elif note.lost and file in used:
                stops.append(f"{file}: {note} (на этот документ ссылаются, без этого места дальше не пойти)")
    if stops:
        raise SpecError("\n".join(stops))
    return parsed.objects


def _check_folder(found: Object, file: str, place: Place) -> None:
    parts = file.split("/")
    in_integrations = parts[0] == INTEGRATIONS and len(parts) > 1
    if found.external and not in_integrations:
        place.error(
            "model_external-folder",
            f"документ внешнего объекта лежит в папке «{INTEGRATIONS}/»",
        )
    if in_integrations and not found.external:
        place.error(
            "model_external-folder",
            f"в папке «{INTEGRATIONS}/» только документы внешних объектов — "
            f"со строкой «Вид | {EXTERNAL_OBJECT}»",
        )


def _check_types_are_unique(objects: Specification, places: dict[str, Place]) -> None:
    defined: dict[str, str] = {}
    for one in objects.values():
        for name in (*one.enumerations, *one.nested):
            if name in defined or name in objects:
                text = f"тип «{name}» уже определён в {defined.get(name, name)}"
                places[one.name].lost("model_type-one-document", text)
                one.enumerations.pop(name, None)  # everybody uses the first one
                one.nested.pop(name, None)
                one.nested_invariants.pop(name, None)
                one.unread = True
            defined.setdefault(name, one.name)


# ---------------------------------------------------------------- the document


def read_document(text: str, file: str, place: Place) -> Object:
    title, sections = read_sections(text, place)
    found = Object(_name(title, place) if title is not None else Path(file).stem)
    known = {*ORDER, *EXTERNAL_ORDER}
    if not any(section.level == 2 and section.title in known for section in sections):
        place.lost("fmt_required-sections", f"нет разделов {', '.join(ORDER)}")
        found.unread = True
        return found
    technical = next((s for s in sections if s.level == 2 and s.title == TECHNICAL), None)
    properties: dict[str, str] = {}
    if technical is not None:
        with suppress(Unread):
            _check_one_table(technical, place.at(TECHNICAL))
            properties = _properties(technical.tables, place.at(TECHNICAL))
        found.external = properties.get("Вид") == EXTERNAL_OBJECT
        found.module = properties.get("Модуль", "").strip("`")
    if found.external:
        _read_external(found, sections, properties, place)
    else:
        _read_object(found, sections, place)
    return found


@contextmanager
def _a_part_of(found: Object, section: Section) -> Iterator[None]:
    """The object is read further without a part that can not be read, and it knows that the part is missing."""
    found.unread |= section.unread or any(item.unread for item in section.items)
    try:
        yield
    except Unread:
        found.unread = True


def _read_object(found: Object, sections: list[Section], place: Place) -> None:
    current, has_fields = None, False
    passed: list[str] = []
    for section in sections:
        where = place.at(section.title)
        if section.level == 4:
            continue  # the subsection reads its items
        with _a_part_of(found, section):
            if section.level == 2:
                current = section.title
                if current == FIELDS:
                    where.stop(
                        "fmt_known-sections",
                        f"раздел «{FIELDS}» теперь «{DATA}» с подразделами «{FIELDS}» и «{INVARIANTS}»",
                    )
                _check_order(current, passed, ORDER, where)
                if current in WITH_SUBSECTIONS and section.tables:
                    where.stop(
                        "fmt_one-table-per-part",
                        "до первого подраздела — только описание",
                    )
                if current in ORDER and current != TECHNICAL:
                    _check_one_table(section, where)
            elif current is None:
                where.stop("fmt_known-subsections", "подраздел до первого раздела")
            elif current == DATA:
                has_fields |= section.title == FIELDS
                _read_data(found, section, where)
            elif current == TYPES:
                _check_description(section, where)
                if section.items and section.tables:
                    where.stop(
                        "fmt_nested-type-has-fields",
                        f"у вложенного типа реквизиты — в пункте «{FIELDS}»",
                    )
                _check_one_table(section, where)
                if section.items:
                    _nested_type(found, _name(section.title, where), section, where)
                else:
                    found.enumerations[section.title] = _enumeration(section, where)
            elif current == METHODS:
                _ask_description(section, where)
                _add_method(found, _method(section, where), where)
            elif current == TECHNICAL:
                where.stop("fmt_known-subsections", f"у раздела «{current}» подразделов нет")
    for required in REQUIRED:
        if required not in passed:
            hint = f"; у внешнего объекта — строка «Вид | {EXTERNAL_OBJECT}» в «Техническом соответствии»"
            if required == DATA:
                place.lost("fmt_required-sections", f"нет раздела «{required}»{hint}")
                found.unread = True
            else:
                place.error("fmt_required-sections", f"нет раздела «{required}»")
    _check_not_bare(sections, place)
    if DATA in passed and not has_fields:
        place.at(DATA).lost("fmt_data-subsections", f"нет подраздела «{FIELDS}»")
        found.unread = True


def _read_external(found: Object, sections: list[Section], properties: dict[str, str], place: Place) -> None:
    """An external object has headers of methods, enumerations and the technical part."""
    for name in properties:
        if name in PROPERTIES and name not in EXTERNAL_PROPERTIES:
            place.at(TECHNICAL).error(
                "model_external-no-storage",
                f"у внешнего объекта свойства «{name}» нет: бывают {', '.join(EXTERNAL_PROPERTIES)}",
            )
    current = None
    passed: list[str] = []
    for section in sections:
        where = place.at(section.title)
        if section.level == 4:
            if current != TYPES:  # a type with items has its own error
                where.error("model_external-no-tables", "в документе внешнего объекта пунктов нет")
            continue
        with _a_part_of(found, section):
            if section.level == 2:
                current = section.title
                if current in (DATA, FIELDS):
                    where.error("fmt_known-sections", f"у внешнего объекта раздела «{current}» нет")
                    continue
                _check_order(current, passed, EXTERNAL_ORDER, where)
                if current in (METHODS, TYPES) and section.tables:
                    where.stop(
                        "fmt_one-table-per-part",
                        "до первого подраздела — только описание",
                    )
            elif current == TECHNICAL or current is None:
                where.stop(
                    "fmt_known-subsections",
                    f"у раздела «{current or 'документ'}» подразделов нет",
                )
            elif current == METHODS:
                if section.tables:
                    text = "у метода внешнего объекта таблиц нет, только описание"
                    where.error("model_external-no-tables", text)
                _ask_description(section, where)
                _add_method(found, _method_header(section.title, where), where)
            elif current == TYPES:
                if section.items:
                    text = "у внешнего объекта вложенных типов нет, только перечисления"
                    where.stop("fmt_known-subsections", text)
                _check_description(section, where)
                _check_one_table(section, where)
                found.enumerations[section.title] = _enumeration(section, where)
    for required in EXTERNAL_REQUIRED:
        if required not in passed:
            place.error("fmt_required-sections", f"нет раздела «{required}»")
    _check_not_bare(sections, place, [TYPES])  # methods have a rule of their own
    if METHODS in passed and not found.methods and not found.unread:
        place.at(METHODS).error("model_external-has-method", "у внешнего объекта есть хотя бы один метод")


def _check_not_bare(sections: list[Section], place: Place, titles: Sequence[str] = (METHODS, TYPES)) -> None:
    for section, after in zip(sections, [*sections[1:], Section(2, "")], strict=True):
        if section.level == after.level == 2 and section.title in titles:
            place.at(section.title).error("fmt_one-table-per-part", "в разделе нет ни одного подраздела")


def _check_order(title: str, passed: list[str], order: list[str], where: Place) -> None:
    if title not in order:
        where.error("fmt_known-sections", "неизвестный раздел")
        return
    if passed and order.index(title) <= order.index(passed[-1]):
        where.error("fmt_section-order", f"разделы идут в порядке {', '.join(order)}")
    passed.append(title)


def _check_one_table(section: Section, where: Place) -> None:
    if section.items and section.tables:
        where.stop(
            "fmt_method-items",
            "в элементе документа одна таблица или вложенные элементы, а здесь и то и другое",
        )
    if len(section.tables) > 1:
        where.lost(
            "fmt_one-table-per-part",
            f"в элементе документа одна таблица, а здесь {len(section.tables)}",
        )


def _name(name: str, where: Place) -> str:
    if not re.fullmatch(r"[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё0-9]*", name):
        # an expression can read a name with a small letter, but not a name with a space
        readable = re.fullmatch(r"[A-Za-zА-Яа-яЁё_][A-Za-zА-Яа-яЁё0-9_]*", name)
        say = where.error if readable else where.lost
        say("fmt_capital-names", f"имя «{name}» — с заглавной буквы, только буквы и цифры")
    return name


def _unique(names: list[str], what: str, where: Place) -> set[str]:
    for name in dict.fromkeys(names):
        if names.count(name) > 1:
            where.lost("model_no-repeated-names", f"{what} «{name}» повторяется")
    return set(names)


def _readable(rows: list[list[str]], read_row: Callable[[list[str]], T]) -> list[T]:
    """Rows without those that can not be read: the report has them already."""
    found = []
    for row in rows:
        with suppress(Unread):
            found.append(read_row(row))
    return found


def _properties(tables: list[Table], where: Place) -> dict[str, str]:
    if not tables:
        where.stop("fmt_known-properties", f"нет таблицы {' | '.join(PROPERTY_COLUMNS)}")
    if header(tables[0]) != PROPERTY_COLUMNS:
        where.stop(
            "fmt_known-properties",
            f"таблица с колонками {header(tables[0])} здесь не ожидается",
        )
    properties: dict[str, str] = {}
    for row in tables[0][1:]:
        name, value = row
        if name == "Внешний":
            where.stop(
                "fmt_known-properties",
                f"свойства «Внешний» больше нет: вместо «Внешний | Да» — «Вид | {EXTERNAL_OBJECT}»",
            )
        if name not in PROPERTIES:
            text = f"свойство «{name}» неизвестно: бывают {', '.join(PROPERTIES)}"
            where.error("fmt_known-properties", text)
        if name in properties:
            where.lost("model_no-repeated-names", f"свойство «{name}» указано дважды")
        properties[name] = value
    if "Вид" not in properties:
        where.error("fmt_known-document-kind", f"нет свойства «Вид»: бывают {', '.join(KINDS)}")
    elif properties["Вид"] == "Объект":
        text = f"вида «Объект» больше нет: вместо «Вид | Объект» — «Вид | {ENTITY}»"
        where.error("fmt_known-document-kind", text)
    elif properties["Вид"] not in KINDS:
        where.error(
            "fmt_known-document-kind",
            f"вид «{properties['Вид']}» неизвестен: бывают {', '.join(KINDS)}",
        )
    if "Модуль" not in properties:
        where.error("model_module-is-named", "нет свойства «Модуль»")
    elif is_empty(properties["Модуль"]):
        where.error("model_module-is-named", "в свойстве «Модуль» не указан файл")
    return properties


# ---------------------------------------------------------------- fields and invariants


def _read_data(found: Object, section: Section, where: Place) -> None:
    if section.items:
        where.stop("fmt_data-subsections", f"у подраздела «{section.title}» пунктов нет")
    if section.title == FIELDS and any(header(table) == INVARIANT_COLUMNS for table in section.tables):
        where.stop("fmt_data-subsections", f"таблица инвариантов — в подразделе «{INVARIANTS}»")
    _check_one_table(section, where)
    if section.title == FIELDS and not found.fields:
        found.fields = _fields(section.tables, where)
    elif section.title == INVARIANTS and (found.fields or found.unread) and not found.invariants:
        found.invariants = _invariants(section.tables, where)
        if not section.tables[0][1:] and not section.unread:
            where.error("fmt_field-table-columns", "в таблице инвариантов нет строк")
    else:
        text = f"подразделы раздела «{DATA}» — «{FIELDS}», затем «{INVARIANTS}»"
        where.stop("fmt_data-subsections", text)


def _fields(tables: list[Table], where: Place) -> list[Field]:
    columns = header(tables[0]) if tables else []
    if columns == FIELD_COLUMNS[:3]:
        where.stop(
            "fmt_field-table-columns",
            f"в таблице реквизитов четыре колонки: {' | '.join(FIELD_COLUMNS)}; "
            "«—» в «Ограничение», если ограничений нет",
        )
    if columns != FIELD_COLUMNS:
        where.stop("fmt_field-table-columns", f"нет таблицы {' | '.join(FIELD_COLUMNS)}")
    rows = tables[0][1:]
    names = _unique([row[0] for row in rows], "реквизит", where)
    return [
        Field(
            _name(row[0], where),
            _type(row[2], where.at(row[0])),
            _constraints(row[0], row[3], names, where.at(row[0])),
        )
        for row in rows
    ]


def _constraints(field: str, cell: str, fields: set[str], where: Place) -> list[Constraint]:
    """`≥ 18 «Только для взрослых»; ≤ 120`: the name of the field is not written."""
    found = []
    for part in [] if is_empty(cell) else _parts(cell):
        with suppress(Unread):
            found.append(_constraint(field, part, fields, cell, where))
    return found


def _constraint(field: str, part: str, fields: set[str], cell: str, where: Place) -> Constraint:
    if not part:
        where.stop("fmt_constraint-starts-with-comparison", f"пустое ограничение в «{cell}»")
    text, error = part, None
    quoted = re.fullmatch(r"(.*?)\s*«([^«»]*)»", part)
    if quoted:
        before = quoted.group(1).strip()
        is_value = before.endswith((*_COMPARISONS, "[", ",", "+")) or re.search(r"\bДата$", before)
        if not is_value:  # «≥ Дата«2026-10-17 15:00»»: the text belongs to the condition
            text, error = before, quoted.group(2)
    if text.startswith(_COMPARISONS):
        full = f"{field} {text}"
    elif re.match(r"Длина\s*[=≠<>≤≥∈∉]", text):
        full = f"Длина({field}) {text.removeprefix('Длина').strip()}"
    else:
        where.stop(
            "fmt_constraint-starts-with-comparison",
            f"ограничение «{part}» начинается со сравнения («≥ 0», «∈ [А, Б]») "
            "или с «Длина»; имя реквизита не пишется",
        )
    where = where.at(f"ограничение «{text}»")
    condition = parse_expression(full, where, rest="fmt_constraint-error-in-quotes")
    check_simple(condition, where)
    if sum(part == Name(field) for part in walk(condition)) > 1:
        where.stop("fmt_constraint-starts-with-comparison", f"имя реквизита «{field}» не пишется")
    others = (names_in(condition) & fields) - {field}
    if others:
        where.stop(
            "model_constraint-one-field",
            f"упомянут реквизит {', '.join(sorted(others))}; "
            f"условие на несколько реквизитов — строка таблицы {' | '.join(INVARIANT_COLUMNS)}",
        )
    return Constraint(full, condition, f"{field}: {text}" if error is None else error)


def _parts(cell: str) -> list[str]:
    """Parts between «;». A semicolon inside «text» does not count."""
    return [part.strip() for part in re.split(r";(?![^«]*»)", cell)]


def _invariants(tables: list[Table], where: Place) -> list[Invariant]:
    columns = header(tables[0]) if tables else []
    if columns == INVARIANT_COLUMNS[:2]:
        where.stop(
            "fmt_field-table-columns",
            f"в таблице инвариантов три колонки: {' | '.join(INVARIANT_COLUMNS)}; "
            "«—» в «Ошибка» — текст по умолчанию, имя правила",
        )
    if columns != INVARIANT_COLUMNS:
        where.stop("fmt_field-table-columns", f"нет таблицы {' | '.join(INVARIANT_COLUMNS)}")
    _unique([row[0] for row in tables[0][1:]], "правило", where)
    return _readable(tables[0][1:], lambda row: _invariant(row, where))


def _invariant(row: list[str], where: Place) -> Invariant:
    rule = _name(row[0], where)
    error = rule
    if not is_empty(row[2]):
        quoted = re.fullmatch(r"«([^«»]*)»", row[2])
        if not quoted:
            where.at(rule).error("fmt_invariant-error-text", "в колонке Ошибка — текст в «» или «—»")
        error = quoted.group(1) if quoted else row[2]
    where = where.at(f"инвариант «{rule}»")
    condition = parse_condition(row[1], where)
    check_simple(condition, where)
    return Invariant(rule, row[1], condition, error)


# ---------------------------------------------------------------- types


def _type(text: str, where: Place) -> Type:
    """A type that is written wrong is UNKNOWN: the field is there, and other places can name it."""
    text, equals, default = (part.strip() for part in without_links(text).partition("="))
    optional = text.endswith("?")
    try:
        kind = _type_without_default(text.removesuffix("?").strip(), where)
        value = parse_expression(default, where) if equals else None
        _check_no_previous([value], where)
    except Unread:
        return UNKNOWN
    return Type(kind.kind, kind.target, kind.item, optional, value)


def _type_without_default(text: str, where: Place) -> Type:
    if text in ("Булево", "Дата"):
        return Type(text)
    if re.fullmatch(r"Строка(\(\d+\))?", text):
        return Type("Строка")
    if re.fullmatch(r"Число\(.*,\s*Неотрицательное\)", text):
        where.stop(
            "model_known-types",
            "«Неотрицательное» убрано из типа — у реквизита ограничение «≥ 0» "
            "в колонке Ограничение, у параметра — строка метода с ошибкой",
        )
    if text == "Число":
        where.error(
            "model_number-has-size",
            "у числа нет размера: «Число(5)» — пять цифр, «Число(5,2)» — две дробные",
        )
        return Type("Число")
    if re.fullmatch(r"Число\(\d+(,\s*\d+)?\)", text):
        return Type("Число")
    link = re.fullmatch(r'Ссылка\."([^"]+)"', text)
    if link:
        return Type("Ссылка", target=link.group(1))
    items = re.fullmatch(r"Список\.(.+)", text)
    if items:
        return Type("Список", item=_type_without_default(items.group(1), where))
    where.stop("model_known-types", f"неизвестный тип «{text}»")


def _ask_description(section: Section, where: Place) -> None:
    if not section.has_note:
        where.question("fmt_method-description", "что делает метод? Записать описание абзацем под заголовком")


def _check_description(section: Section, where: Place) -> None:
    if not section.has_note:
        where.error("fmt_type-description", "под заголовком типа нет абзаца с описанием типа")


def _enumeration(section: Section, where: Place) -> Enumeration:
    columns = header(section.tables[0]) if section.tables else []
    if columns == FIELD_COLUMNS:
        where.stop("fmt_nested-type-has-fields", f"у вложенного типа реквизиты — в пункте «{FIELDS}»")
    if columns[:2] != FIELD_COLUMNS[:2]:
        where.stop("fmt_enum-table-columns", f"нет таблицы перечисления {' | '.join(FIELD_COLUMNS[:2])}")
    _unique([row[0] for row in section.tables[0][1:]], "значение", where)
    rows = section.tables[0][1:]
    _unique([column.partition(":")[0].strip() for column in columns[2:] if column], "свойство", where)
    return Enumeration(
        _name(section.title, where),
        [_name(row[0], where) for row in rows],
        [row[1] for row in rows],
        [_property(column, where) for column in columns[2:] if column],
    )


def _property(column: str, where: Place) -> Field:
    """A column of an enumeration after «Имя» and «Описание»: «Баллы: Число(3)»."""
    name, colon, kind = (part.strip() for part in column.partition(":"))
    if not colon:
        where.error(
            "fmt_enum-table-columns",
            f"колонка свойства «{column}» — это имя и тип, например «Баллы: Число(3)»",
        )
    return Field(_name(name, where), _type(kind, where.at(name)) if colon else UNKNOWN)


def _nested_type(found: Object, name: str, section: Section, where: Place) -> None:
    if [item.title for item in section.items] not in ([FIELDS], [FIELDS, INVARIANTS]):
        where.stop(
            "fmt_nested-type-has-fields",
            f"пункты вложенного типа — «{FIELDS}», затем при необходимости «{INVARIANTS}»",
        )
    for item in section.items:
        _check_one_table(item, where.at(item.title))
    found.nested[name] = _fields(section.items[0].tables, where.at(FIELDS))
    for item in section.items[1:]:
        found.nested_invariants[name] = _invariants(item.tables, where.at(item.title))


# ---------------------------------------------------------------- methods


def _add_method(found: Object, method: Method, where: Place) -> None:
    if method.name in found.methods:
        where.stop("model_method-names-unique", f"метод «{method.name}» описан дважды")
    found.methods[method.name] = method


def _method_header(title: str, where: Place) -> Method:
    """`Имя(Параметр: Тип): Тип`."""
    name = re.match(r"([^\s(]+)\(", title)
    end = _closing_bracket(title)
    if not name or end is None:
        where.stop(
            "fmt_method-header-brackets",
            f"заголовок метода «{title}» не вида Имя(Параметр: Тип): Тип",
        )
    parameters = []
    for part in _split_parameters(title[name.end() : end]):
        parameter, colon, kind = (p.strip() for p in part.partition(":"))
        if not colon:
            where.lost(
                "data_parameter-has-type",
                f"у параметра «{part}» метода {name.group(1)} нет типа",
            )
        kind, limit = _without_limit(kind)
        if limit:
            where.lost(
                "model_no-limit-on-parameter",
                f"у параметра «{parameter}» ограничение «{limit}»: "
                "плохое значение отсекает строка метода с ответом «Ошибка»",
            )
        parameters.append(Parameter(parameter, _type(kind, where) if colon else UNKNOWN))
    after = title[end + 1 :].strip()
    if after and not after.startswith(":"):
        where.stop("fmt_method-header-brackets", f"после скобок метода {name.group(1)} ожидается «: Тип»")
    answer = _type(after[1:], where) if after else None
    _unique([_name(one.name, where) for one in parameters], "параметр", where)
    return Method(_name(name.group(1), where), title, parameters, answer)


def _without_limit(kind: str) -> tuple[str, str]:
    """`Число(3) ≥ 0` → the type and the constraint that a parameter can not have."""
    outside = _without_quotes(kind)  # «Строка = «>»» has no constraint
    found = re.search(r"\s*(?:Длина\s*)?[≠<>≤≥∈∉]", outside)
    return (kind[: found.start()], kind[found.start() :].strip()) if found else (kind, "")


def _without_quotes(text: str) -> str:
    """Signs inside «text» mean nothing; other signs keep their places."""
    return re.sub(r"«[^»]*»", lambda quoted: "«" * len(quoted[0]), text)


def _closing_bracket(text: str) -> int | None:
    depth = 0
    for position, symbol in enumerate(_without_quotes(text)):
        depth += (symbol == "(") - (symbol == ")")
        if symbol == ")" and depth == 0:
            return position
    return None


def _split_parameters(text: str) -> list[str]:
    """Parts between commas. A comma inside brackets, `Число(5, 2)` or `[1, 5]`, and inside «text» does not count."""
    commas = [found.start() for found in re.finditer(r",(?![^(]*\))(?![^\[]*\])", _without_quotes(text))]
    ends = [*commas, len(text)]
    return (
        [text[a:b].strip() for a, b in zip([0, *(c + 1 for c in commas)], ends, strict=True)]
        if text.strip()
        else []
    )


def _method(section: Section, where: Place) -> Method:
    method = _method_header(section.title, where)
    method.unread = section.unread or any(item.unread for item in section.items)
    try:
        _read_rows(method, section, where)
    except Unread:
        method.unread = True
    return method


def _read_rows(method: Method, section: Section, where: Place) -> None:
    found = 0
    for table in _method_tables(section, where):
        columns, rows = header(table), table[1:]
        if columns != EXAMPLE_COLUMNS:
            _unique([row[0] for row in rows], "правило", where)
        if columns == DECISION_COLUMNS:
            method.kind, found = "решения", len(rows)
            method.rows = _readable(rows, lambda row: _decision(row, where))
            method.unread |= len(method.rows) < len(rows)
            if rows and not is_empty(rows[-1][1]):
                where.error(
                    "behavior_last-row-open",
                    "последняя строка таблицы решений должна быть без условия",
                )
        elif columns == STEP_COLUMNS:
            method.kind, found = "шаги", len(rows)
            method.rows = _readable(rows, lambda row: _step(row, where))
            method.unread |= len(method.rows) < len(rows)
            if rows and not is_empty(rows[-1][4]):
                where.error(
                    "behavior_last-step-no-undo",
                    f"строка «{rows[-1][0]}»: у последнего шага компенсации нет — после него падать нечему",
                )
        elif "Эффект" in columns or "Итог" in columns:
            text = "колонки «Эффект» и «Итог» переименованы в «Действия» и «Ответ»"
            where.stop("fmt_method-table-columns", text)
        elif columns == [*STEP_COLUMNS[:4], "При сбое"]:
            where.stop(
                "fmt_method-table-columns",
                "колонка «При сбое» теперь «Компенсация» — "
                "как отменить этот шаг, если упадёт один из следующих",
            )
        elif columns == EXAMPLE_COLUMNS:
            method.examples = _readable(rows, lambda row: _example(row, method, where.at(EXAMPLES)))
        else:
            where.stop("fmt_method-table-columns", f"таблица с колонками {columns} здесь не ожидается")
    if not method.kind:
        where.lost("fmt_method-has-rules", f"у метода {method.name} нет таблицы решений или шагов")
    elif not found:
        where.error("fmt_method-has-rules", f"в таблице метода {method.name} нет ни одного правила")


def _method_tables(section: Section, where: Place) -> list[Table]:
    """One table stands right in the subsection, two tables have an item each."""
    if len(section.tables) > 1:
        where.stop(
            "fmt_method-items",
            f"две таблицы — каждая в свой пункт: «#### {DECISIONS}» или «#### {STEPS}», "
            f"затем «#### {EXAMPLES}»",
        )
    _check_one_table(section, where)
    if not section.items:
        return section.tables
    titles = [item.title for item in section.items]
    if titles not in ([DECISIONS, EXAMPLES], [STEPS, EXAMPLES]):
        where.stop(
            "fmt_method-items",
            f"пункты метода — «{DECISIONS}» или «{STEPS}», затем «{EXAMPLES}»; "
            "одна таблица пишется прямо в подразделе",
        )
    for item in section.items:
        if not item.tables:
            where.at(item.title).stop("fmt_method-items", "в пункте нет таблицы")
        _check_one_table(item, where.at(item.title))
    expected = DECISION_COLUMNS if titles[0] == DECISIONS else STEP_COLUMNS
    if header(section.items[0].tables[0]) != expected:
        where.at(titles[0]).stop("fmt_method-table-columns", f"шапка таблицы — {' | '.join(expected)}")
    if header(section.items[1].tables[0]) != EXAMPLE_COLUMNS:
        where.at(EXAMPLES).stop("fmt_method-examples-only", f"шапка таблицы — {' | '.join(EXAMPLE_COLUMNS)}")
    return [item.tables[0] for item in section.items]


def _decision(cells: list[str], where: Place) -> Row:
    rule = _name(cells[0], where)
    where = where.at(rule)
    condition, actions = (
        parse_condition(cells[1], where),
        parse_actions(cells[2], where),
    )
    answer = parse_answer(cells[3], where)
    _check_no_previous([condition, *actions, answer], where)
    check_simple(condition, where)
    return Row(rule, condition, actions, _text(*cells[1:4]), answer=answer)


def _step(cells: list[str], where: Place) -> Row:
    rule = _name(cells[0], where)
    where = where.at(rule)
    condition, actions = (
        parse_condition(cells[2], where),
        parse_actions(cells[3], where),
    )
    _check_no_previous([condition, *actions], where)
    check_simple(condition, where)
    compensation = parse_compensation(cells[4], where)
    return Row(
        rule,
        condition,
        actions,
        _text(*cells[2:4]),
        step=_step_number(cells[1], where),
        compensation=compensation,
    )


def _step_number(cell: str, where: Place) -> int:
    if not cell.isdecimal():
        where.stop("behavior_steps-in-order", f"в колонке «Шаг» — номер, а не «{cell}»")
    return int(cell)


def _text(*cells: str) -> RowText:
    return RowText(*("" if is_empty(cell) else cell for cell in cells))


def _check_no_previous(nodes: Sequence[Node | None], where: Place) -> None:
    parts = (part for node in nodes for part in walk(node))
    if any(isinstance(part, Call) and part.owner is None and part.method == "Прежнее" for part in parts):
        where.lost("behavior_previous-only-in-undo", "«Прежнее(…)» бывает только в колонке Компенсация")


def _example(cells: list[str], method: Method, where: Place) -> Example:
    if not method.unread and not any(row.rule == cells[0] for row in method.rows):
        where.stop("example_rule-exists", f"правила «{cells[0]}» нет в методе")
    return Example(cells[0], parse_condition(cells[1], where), parse_condition(cells[2], where))
