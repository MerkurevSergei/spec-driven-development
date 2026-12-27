"""Documents of objects become a parsed specification, or an error says where a document is written wrong."""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path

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
from validation.names import check_names
from validation.spec import (
    Call,
    Constraint,
    Enumeration,
    Example,
    Field,
    Invariant,
    Method,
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

OBJECT, EXTERNAL_OBJECT = "Объект", "Внешний объект"
KINDS = [OBJECT, EXTERNAL_OBJECT]
PROPERTIES = ["Вид", "Модуль", "Хранение"]
EXTERNAL_PROPERTIES = ["Вид", "Модуль"]

DATA, METHODS, TYPES = "Реквизиты и инварианты", "Методы", "Типы и перечисления"
TECHNICAL = "Техническое соответствие"
ORDER = [DATA, METHODS, TYPES, TECHNICAL]
REQUIRED = [DATA, TECHNICAL]
WITH_SUBSECTIONS = [DATA, METHODS, TYPES]
EXTERNAL_ORDER = [METHODS, TYPES, TECHNICAL]
EXTERNAL_REQUIRED = [METHODS, TECHNICAL]
FIELDS, INVARIANTS = "Реквизиты", "Инварианты"  # subsections of the data and items of a nested type
DECISIONS, STEPS, EXAMPLES = "Решения", "Шаги", "Примеры"  # items of a method

PROPERTY_COLUMNS = ["Свойство", "Значение"]
FIELD_COLUMNS = ["Имя", "Описание", "Тип", "Ограничение"]
INVARIANT_COLUMNS = ["Правило", "Условие", "Ошибка"]
DECISION_COLUMNS = ["Правило", "Условие", "Действия", "Ответ"]
STEP_COLUMNS = ["Правило", "Шаг", "Условие", "Действия", "Компенсация"]
EXAMPLE_COLUMNS = ["Правило", "Реквизиты", "Параметры"]

_COMPARISONS = ("=", "≠", "<", ">", "≤", "≥", "∈", "∉")


# ---------------------------------------------------------------- the folder


def read_folder(folder: Path) -> Specification:
    objects: Specification = {}
    files: dict[str, str] = {}
    for path in sorted(folder.rglob("*.md")):
        parts = path.relative_to(folder).parts
        file = "/".join(parts)
        if PROPOSED in parts[:-1]:
            continue
        found = read_document(path.read_text(encoding="utf-8"), file)
        if found.name != path.stem:
            raise SpecError(f"{file}: заголовок «{found.name}» не совпадает с именем файла")
        in_integrations = parts[0] == INTEGRATIONS and len(parts) > 1
        if found.external and not in_integrations:
            raise SpecError(f"{file}: документ внешнего объекта лежит в папке «{INTEGRATIONS}/»")
        if in_integrations and not found.external:
            raise SpecError(
                f"{file}: в папке «{INTEGRATIONS}/» только документы внешних объектов — "
                f"со строкой «Вид | {EXTERNAL_OBJECT}»"
            )
        if found.name in objects:
            raise SpecError(f"объект «{found.name}» описан дважды: {files[found.name]} и {file}")
        objects[found.name] = found
        files[found.name] = file
    _check_types_are_unique(objects)
    check_names(objects, files)
    for one in objects.values():
        for method in one.methods.values():
            if not one.external and not method.kind:
                raise SpecError(f"{one.name}: у метода {method.name} нет таблицы решений или шагов")
    return objects


def _check_types_are_unique(objects: Specification) -> None:
    defined: dict[str, str] = {}
    for one in objects.values():
        for name in (*one.enumerations, *one.nested):
            if name in defined or name in objects:
                raise SpecError(f"{one.name}: тип «{name}» уже определён в {defined.get(name, name)}")
            defined[name] = one.name


# ---------------------------------------------------------------- the document


def read_document(text: str, file: str) -> Object:
    """file: the path in the messages, from the folder of the specification."""
    title, sections = read_sections(text, file)
    found = Object(_name(title, file))
    technical = next((s for s in sections if s.level == 2 and s.title == TECHNICAL), None)
    if technical is not None:
        where = f"{file}: {TECHNICAL}"
        _check_one_table(technical, where)
        properties = _properties(technical.tables, where)
        found.external = properties["Вид"] == EXTERNAL_OBJECT
        found.module = properties["Модуль"].strip("`")
        if found.external:
            _read_external(found, sections, properties, file)
            return found
    _read_object(found, sections, file)
    return found


def _read_object(found: Object, sections: list[Section], file: str) -> None:
    current = None
    passed: list[str] = []
    for section in sections:
        where = f"{file}: {section.title}"
        if section.level == 4:
            continue  # the subsection reads its items
        if section.level == 2:
            current = section.title
            if current == FIELDS:
                raise SpecError(
                    f"{where}: раздел «{FIELDS}» теперь «{DATA}» с подразделами «{FIELDS}» и «{INVARIANTS}»"
                )
            _check_order(current, passed, ORDER, where)
            if current in WITH_SUBSECTIONS and section.tables:
                raise SpecError(f"{where}: до первого подраздела — только комментарий")
            _check_one_table(section, where)
        elif current is None:
            raise SpecError(f"{where}: подраздел до первого раздела")
        elif current == DATA:
            _read_data(found, section, where)
        elif current == TYPES:
            _check_purpose(section, where)
            _check_one_table(section, where)
            if section.items:
                found.nested[_name(section.title, where)] = _nested_type(section, where)
            else:
                found.enumerations[section.title] = _enumeration(section, where)
        elif current == METHODS:
            _add_method(found, _method(section, where), where)
        else:
            raise SpecError(f"{where}: у раздела «{current}» подразделов нет")
    for required in REQUIRED:
        if required not in passed:
            hint = f"; у внешнего объекта — строка «Вид | {EXTERNAL_OBJECT}» в «Техническом соответствии»"
            raise SpecError(f"{file}: нет раздела «{required}»{hint if required == DATA else ''}")
    if not any(s.level == 3 and s.title == FIELDS for s in sections):
        raise SpecError(f"{file}: {DATA}: нет подраздела «{FIELDS}»")


def _read_external(found: Object, sections: list[Section], properties: dict[str, str], file: str) -> None:
    """An external object has headers of methods, enumerations and the technical part."""
    for name in properties:
        if name not in EXTERNAL_PROPERTIES:
            raise SpecError(
                f"{file}: {TECHNICAL}: у внешнего объекта свойства «{name}» нет: "
                f"бывают {', '.join(EXTERNAL_PROPERTIES)}"
            )
    current = None
    passed: list[str] = []
    for section in sections:
        where = f"{file}: {section.title}"
        if section.level == 4:
            raise SpecError(f"{where}: в документе внешнего объекта пунктов нет")
        if section.level == 2:
            current = section.title
            if current in (DATA, FIELDS):
                raise SpecError(f"{where}: у внешнего объекта раздела «{current}» нет")
            _check_order(current, passed, EXTERNAL_ORDER, where)
            if current != TECHNICAL and section.tables:
                raise SpecError(f"{where}: до первого подраздела — только комментарий")
        elif current == TECHNICAL or current is None:
            raise SpecError(f"{where}: у раздела «{current or 'документ'}» подразделов нет")
        elif current == METHODS:
            if section.tables or section.items:
                raise SpecError(f"{where}: у метода внешнего объекта только заголовок, таблиц нет")
            _add_method(found, _method_header(section.title, where), where)
        else:
            if section.items:
                raise SpecError(f"{where}: у внешнего объекта вложенных типов нет, только перечисления")
            _check_purpose(section, where)
            _check_one_table(section, where)
            found.enumerations[section.title] = _enumeration(section, where)
    for required in EXTERNAL_REQUIRED:
        if required not in passed:
            raise SpecError(f"{file}: нет раздела «{required}»")
    if not found.methods:
        raise SpecError(f"{file}: Методы: у внешнего объекта есть хотя бы один метод")


def _check_order(title: str, passed: list[str], order: list[str], where: str) -> None:
    if title not in order:
        raise SpecError(f"{where}: неизвестный раздел")
    if passed and order.index(title) <= order.index(passed[-1]):
        raise SpecError(f"{where}: разделы идут в порядке {', '.join(order)}")
    passed.append(title)


def _check_one_table(section: Section, where: str) -> None:
    if section.items and section.tables:
        raise SpecError(
            f"{where}: в элементе документа одна таблица или вложенные элементы, а здесь и то и другое"
        )
    if len(section.tables) > 1:
        raise SpecError(f"{where}: в элементе документа одна таблица, а здесь {len(section.tables)}")


def _name(name: str, where: str) -> str:
    if not re.fullmatch(r"[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё0-9]*", name):
        raise SpecError(f"{where}: имя «{name}» — с заглавной буквы, только буквы и цифры")
    return name


def _unique(names: list[str], what: str, where: str) -> set[str]:
    for name in names:
        if names.count(name) > 1:
            raise SpecError(f"{where}: {what} «{name}» повторяется")
    return set(names)


def _properties(tables: list[Table], where: str) -> dict[str, str]:
    if not tables:
        raise SpecError(f"{where}: нет таблицы {' | '.join(PROPERTY_COLUMNS)}")
    if header(tables[0]) != PROPERTY_COLUMNS:
        raise SpecError(f"{where}: таблица с колонками {header(tables[0])} здесь не ожидается")
    properties: dict[str, str] = {}
    for row in tables[0][1:]:
        name, value = row
        if name == "Внешний":
            raise SpecError(
                f"{where}: свойства «Внешний» больше нет: вместо «Внешний | Да» — «Вид | {EXTERNAL_OBJECT}»"
            )
        if name not in PROPERTIES:
            raise SpecError(f"{where}: свойство «{name}» неизвестно: бывают {', '.join(PROPERTIES)}")
        if name in properties:
            raise SpecError(f"{where}: свойство «{name}» указано дважды")
        properties[name] = value
    if "Вид" not in properties:
        raise SpecError(f"{where}: нет свойства «Вид»: бывают {', '.join(KINDS)}")
    if properties["Вид"] not in KINDS:
        raise SpecError(f"{where}: вид «{properties['Вид']}» неизвестен: бывают {', '.join(KINDS)}")
    if "Модуль" not in properties:
        raise SpecError(f"{where}: нет свойства «Модуль»")
    return properties


# ---------------------------------------------------------------- fields and invariants


def _read_data(found: Object, section: Section, where: str) -> None:
    if section.items:
        raise SpecError(f"{where}: у подраздела «{section.title}» пунктов нет")
    if section.title == FIELDS and any(header(table) == INVARIANT_COLUMNS for table in section.tables):
        raise SpecError(f"{where}: таблица инвариантов — в подразделе «{INVARIANTS}»")
    _check_one_table(section, where)
    if section.title == FIELDS and not found.fields:
        found.fields = _fields(section.tables, where)
    elif section.title == INVARIANTS and found.fields and not found.invariants:
        found.invariants = _invariants(section.tables, where)
        if not found.invariants:
            raise SpecError(f"{where}: нет таблицы {' | '.join(INVARIANT_COLUMNS)}")
    else:
        raise SpecError(f"{where}: подразделы раздела «{DATA}» — «{FIELDS}», затем «{INVARIANTS}»")


def _fields(tables: list[Table], where: str) -> list[Field]:
    columns = header(tables[0]) if tables else []
    if columns == FIELD_COLUMNS[:3]:
        raise SpecError(
            f"{where}: в таблице реквизитов четыре колонки: {' | '.join(FIELD_COLUMNS)}; "
            "«—» в «Ограничение», если ограничений нет"
        )
    if columns != FIELD_COLUMNS:
        raise SpecError(f"{where}: нет таблицы {' | '.join(FIELD_COLUMNS)}")
    rows = tables[0][1:]
    names = _unique([row[0] for row in rows], "реквизит", where)
    return [
        Field(
            _name(row[0], where),
            _type(row[2], f"{where}: {row[0]}"),
            _constraints(row[0], row[3], names, f"{where}: {row[0]}"),
        )
        for row in rows
    ]


def _constraints(field: str, cell: str, fields: set[str], where: str) -> list[Constraint]:
    """`≥ 18 «Только для взрослых»; ≤ 120`: the name of the field is not written."""
    return [] if is_empty(cell) else [_constraint(field, p, fields, cell, where) for p in _parts(cell)]


def _constraint(field: str, part: str, fields: set[str], cell: str, where: str) -> Constraint:
    if not part:
        raise SpecError(f"{where}: пустое ограничение в «{cell}»")
    text, error = part, None
    quoted = re.fullmatch(r"(.*?)\s*«([^«»]*)»", part)
    if quoted:
        before = quoted.group(1).strip()
        if before not in _COMPARISONS and not before.endswith((*_COMPARISONS, "[", ",")):
            text, error = before, quoted.group(2)
    if text.startswith(_COMPARISONS):
        full = f"{field} {text}"
    elif re.match(r"Длина\s*[=≠<>≤≥]", text):
        full = f"Длина({field}) {text.removeprefix('Длина').strip()}"
    else:
        raise SpecError(
            f"{where}: ограничение «{part}» начинается со сравнения («≥ 0», «∈ [А, Б]») "
            "или с «Длина»; имя реквизита не пишется"
        )
    where = f"{where}: ограничение «{text}»"
    condition = parse_expression(full, where)
    check_simple(condition, where)
    others = (names_in(condition) & fields) - {field}
    if others:
        raise SpecError(
            f"{where}: упомянут реквизит {', '.join(sorted(others))}; "
            f"условие на несколько реквизитов — строка таблицы {' | '.join(INVARIANT_COLUMNS)}"
        )
    return Constraint(full, condition, f"{field}: {text}" if error is None else error)


def _parts(cell: str) -> list[str]:
    """Parts between «;». A semicolon inside «text» does not count."""
    return [part.strip() for part in re.split(r";(?![^«]*»)", cell)]


def _invariants(tables: list[Table], where: str) -> list[Invariant]:
    columns = header(tables[0]) if tables else []
    if columns == INVARIANT_COLUMNS[:2]:
        raise SpecError(
            f"{where}: в таблице инвариантов три колонки: {' | '.join(INVARIANT_COLUMNS)}; "
            "«—» в «Ошибка» — текст по умолчанию, имя правила"
        )
    if columns != INVARIANT_COLUMNS:
        return []
    _unique([row[0] for row in tables[0][1:]], "правило", where)
    return [_invariant(row, where) for row in tables[0][1:]]


def _invariant(row: list[str], where: str) -> Invariant:
    rule = _name(row[0], where)
    error = rule
    if not is_empty(row[2]):
        quoted = re.fullmatch(r"«([^«»]*)»", row[2])
        if not quoted:
            raise SpecError(f"{where}: {rule}: в колонке Ошибка — текст в «» или «—»")
        error = quoted.group(1)
    condition = parse_condition(row[1], f"{where}: инвариант «{rule}»")
    check_simple(condition, f"{where}: инвариант «{rule}»")
    return Invariant(rule, row[1], condition, error)


# ---------------------------------------------------------------- types


def _type(text: str, where: str) -> Type:
    text, equals, default = (part.strip() for part in without_links(text).partition("="))
    optional = text.endswith("?")
    kind = _type_without_default(text.removesuffix("?").strip(), where)
    return Type(
        kind.kind, kind.target, kind.item, optional, parse_expression(default, where) if equals else None
    )


def _type_without_default(text: str, where: str) -> Type:
    if text in ("Булево", "Дата"):
        return Type(text)
    if re.fullmatch(r"Строка(\(\d+\))?", text):
        return Type("Строка")
    if re.fullmatch(r"Число\(.*,\s*Неотрицательное\)", text):
        raise SpecError(
            f"{where}: «Неотрицательное» убрано из типа — у реквизита ограничение «≥ 0» "
            "в колонке Ограничение, у параметра — строка метода с ошибкой"
        )
    if re.fullmatch(r"Число\(\d+(,\s*\d+)?\)", text):
        return Type("Число")
    link = re.fullmatch(r'Ссылка\."([^"]+)"', text)
    if link:
        return Type("Ссылка", target=link.group(1))
    items = re.fullmatch(r"Список\.(.+)", text)
    if items:
        return Type("Список", item=_type_without_default(items.group(1), where))
    raise SpecError(f"{where}: неизвестный тип «{text}»")


def _check_purpose(section: Section, where: str) -> None:
    if not section.has_purpose:
        raise SpecError(f"{where}: после заголовка типа ожидается комментарий о назначении (строка «\\# …»)")


def _enumeration(section: Section, where: str) -> Enumeration:
    columns = header(section.tables[0]) if section.tables else []
    if columns == FIELD_COLUMNS:
        raise SpecError(f"{where}: у вложенного типа реквизиты — в пункте «{FIELDS}»")
    if columns[:2] != FIELD_COLUMNS[:2]:
        raise SpecError(f"{where}: нет таблицы перечисления")
    _unique([row[0] for row in section.tables[0][1:]], "значение", where)
    return Enumeration(_name(section.title, where), [_name(row[0], where) for row in section.tables[0][1:]])


def _nested_type(section: Section, where: str) -> list[Field]:
    if [item.title for item in section.items] not in ([FIELDS], [FIELDS, INVARIANTS]):
        raise SpecError(
            f"{where}: пункты вложенного типа — «{FIELDS}», затем при необходимости «{INVARIANTS}»"
        )
    for item in section.items:
        _check_one_table(item, f"{where}: {item.title}")
        if item.title == INVARIANTS:
            _invariants(item.tables, f"{where}: {item.title}")
    return _fields(section.items[0].tables, f"{where}: {FIELDS}")


# ---------------------------------------------------------------- methods


def _add_method(found: Object, method: Method, where: str) -> None:
    if method.name in found.methods:
        raise SpecError(f"{where}: метод «{method.name}» описан дважды")
    found.methods[method.name] = method


def _method_header(title: str, where: str) -> Method:
    """`Имя(Параметр: Тип): Тип`."""
    name = re.match(r"([^\s(]+)\(", title)
    end = _closing_bracket(title)
    if not name or end is None:
        raise SpecError(f"{where}: заголовок метода «{title}» не вида Имя(Параметр: Тип): Тип")
    parameters = []
    for part in _split_parameters(title[name.end() : end]):
        parameter, colon, kind = (p.strip() for p in part.partition(":"))
        if not colon:
            raise SpecError(f"{where}: у параметра «{part}» метода {name.group(1)} нет типа")
        parameters.append(Parameter(parameter, _type(kind, where)))
    after = title[end + 1 :].strip()
    if after and not after.startswith(":"):
        raise SpecError(f"{where}: после скобок метода {name.group(1)} ожидается «: Тип»")
    answer = _type(after[1:], where) if after else None
    _unique([_name(one.name, where) for one in parameters], "параметр", where)
    return Method(_name(name.group(1), where), title, parameters, answer)


def _closing_bracket(text: str) -> int | None:
    depth = 0
    for position, symbol in enumerate(text):
        depth += (symbol == "(") - (symbol == ")")
        if symbol == ")" and depth == 0:
            return position
    return None


def _split_parameters(text: str) -> list[str]:
    """Parts between commas. A comma inside brackets, `Число(5, 2)`, does not count."""
    return [part.strip() for part in re.split(r",(?![^(]*\))", text)] if text.strip() else []


def _method(section: Section, where: str) -> Method:
    method = _method_header(section.title, where)
    for table in _method_tables(section, where):
        columns, rows = header(table), table[1:]
        if columns != EXAMPLE_COLUMNS:
            _unique([row[0] for row in rows], "правило", where)
        if columns == DECISION_COLUMNS:
            method.kind = "решения"
            method.rows = [_decision(row, where) for row in rows]
            if rows and rows[-1][1] != "—":
                raise SpecError(f"{where}: последняя строка таблицы решений должна быть без условия")
        elif columns == STEP_COLUMNS:
            method.kind = "шаги"
            method.rows = [_step(row, where) for row in rows]
            if rows and not is_empty(rows[-1][4]):
                raise SpecError(
                    f"{where}: строка «{rows[-1][0]}»: у последнего шага компенсации нет — "
                    "после него падать нечему"
                )
        elif "Эффект" in columns or "Итог" in columns:
            raise SpecError(f"{where}: колонки «Эффект» и «Итог» переименованы в «Действия» и «Ответ»")
        elif columns == [*STEP_COLUMNS[:4], "При сбое"]:
            raise SpecError(
                f"{where}: колонка «При сбое» теперь «Компенсация» — "
                "как отменить этот шаг, если упадёт один из следующих"
            )
        elif columns == EXAMPLE_COLUMNS:
            method.examples = [_example(row, method.rows, f"{where}: {EXAMPLES}") for row in rows]
        else:
            raise SpecError(f"{where}: таблица с колонками {columns} здесь не ожидается")
    return method


def _method_tables(section: Section, where: str) -> list[Table]:
    """One table stands right in the subsection, two tables have an item each."""
    if len(section.tables) > 1:
        raise SpecError(
            f"{where}: две таблицы — каждая в свой пункт: «#### {DECISIONS}» или «#### {STEPS}», "
            f"затем «#### {EXAMPLES}»"
        )
    _check_one_table(section, where)
    if not section.items:
        return section.tables
    titles = [item.title for item in section.items]
    if titles not in ([DECISIONS, EXAMPLES], [STEPS, EXAMPLES]):
        raise SpecError(
            f"{where}: пункты метода — «{DECISIONS}» или «{STEPS}», затем «{EXAMPLES}»; "
            "одна таблица пишется прямо в подразделе"
        )
    for item in section.items:
        if not item.tables:
            raise SpecError(f"{where}: {item.title}: в пункте нет таблицы")
        _check_one_table(item, f"{where}: {item.title}")
    expected = DECISION_COLUMNS if titles[0] == DECISIONS else STEP_COLUMNS
    if header(section.items[0].tables[0]) != expected:
        raise SpecError(f"{where}: {titles[0]}: шапка таблицы — {' | '.join(expected)}")
    return [item.tables[0] for item in section.items]


def _decision(cells: list[str], where: str) -> Row:
    rule = _name(cells[0], where)
    where = f"{where}: {rule}"
    condition, actions = parse_condition(cells[1], where), parse_actions(cells[2], where)
    answer = parse_answer(cells[3], where)
    _check_no_previous([condition, *actions, answer], where)
    check_simple(condition, where)
    return Row(rule, condition, actions, _text(*cells[1:4]), answer=answer)


def _step(cells: list[str], where: str) -> Row:
    rule = _name(cells[0], where)
    where = f"{where}: {rule}"
    condition, actions = parse_condition(cells[2], where), parse_actions(cells[3], where)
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


def _step_number(cell: str, where: str) -> int:
    if not cell.isdecimal():
        raise SpecError(f"{where}: в колонке «Шаг» — номер, а не «{cell}»")
    return int(cell)


def _text(*cells: str) -> RowText:
    return RowText(*("" if is_empty(cell) else cell for cell in cells))


def _check_no_previous(nodes: Sequence[Node | None], where: str) -> None:
    parts = (part for node in nodes for part in walk(node))
    if any(isinstance(part, Call) and part.owner is None and part.method == "Прежнее" for part in parts):
        raise SpecError(f"{where}: «Прежнее(…)» бывает только в колонке Компенсация")


def _example(cells: list[str], rows: list[Row], where: str) -> Example:
    if not any(row.rule == cells[0] for row in rows):
        raise SpecError(f"{where}: правила «{cells[0]}» нет в методе")
    return Example(cells[0], parse_condition(cells[1], where), parse_condition(cells[2], where))
