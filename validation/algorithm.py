"""Script "Algorithm": structure, data, calls, conditions and the worked example of an algorithm document.

Pure functions: text in, messages out. Another script, `wording.py`, checks the sentences. The parts of
a document go in a fixed order:

    **Имя** — алгоритм ….
    **Вход:**         table «Параметр | Описание | Обязателен»
    **Выход:**        table «Параметр | Описание»
    **Понятия:**      list `- **Имя** — описание.`, if the algorithm needs its own terms
    **Шаг 1. Имя**    table «Заполняется | Действие | Пример»
    **Результат:**    table «№ | columns»: the worked example after the step

How an algorithm runs. It fills a table; the columns are the input and the names from «Заполняется».
- Columns are filled in order, each one in every row. An action takes values from its own row; values from
  other rows of the same run are taken with the words «каждой строки».
- Actions of a column go from top to bottom: with «Если» when the condition is true, without it always. The value
  of the last executed action stays; if nothing was executed, the value is «нет».
- One action gives one value. To take each of several values, write «Разделить строку»: row 1 becomes 1.1 and 1.2.
- «Завершить алгоритм» ends the current row: columns that are not filled get «нет».
- A call of another algorithm is `«Имя»(параметр, параметр)`; the column takes the output with the same name.
- «Обязателен» is «да», «нет» or «да, если …»: the parameter is passed only when the condition is true.

An object that an algorithm reads («Товар») has its own document: `**Товар** — …` and the table «Поле | Описание |
Обязательно». Rules about its fields live there; the algorithm takes a ready field.

An error means a broken rule. A question is a sign of trouble: a person decides.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from itertools import pairwise

from validation.report import Note, Report
from validation.words import (
    OTHERWISE,
    is_infinitive,
    mentions,
    names_in,
    parses,
    plain,
    same_name,
    some,
    words,
)

CALL = re.compile(r"«([^«»]+)»\(([^()]*)\)")
SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
TERM = re.compile(r"- \*\*([^*]+)\*\* — .+\.")
TITLE = re.compile(r"\A\s*#\s[^\n]*(?:\n|\Z)")
STEP = re.compile(r"\*\*Шаг (\d+)\. (.+?)\*\*")
REQUIRED = re.compile(r"да|нет|да, если (?:(нет|есть) )?[^,;]+")
NUMBER = re.compile(r"\d+(?:\.\d+)*")
ROWS = re.compile(r"строк[аи]? (\d+(?:\.\d+)*)(?:–(\d+(?:\.\d+)*))?")
ASSIGN = re.compile(r"записать (`[^`]+`|«нет»)\.?", re.IGNORECASE)
EQUALS = re.compile(r"если (.+?) — `([^`]+)`", re.IGNORECASE)

LOOKS_FOR = frozenset({"найти", "выбрать"})
NOTHING = re.compile(
    r"\bнет\b|\bне (?:на[йш]|подо[шй]|подход|выбра|определ|существ|оказал)|\bничего\b|\bотсутству|\bпуст"
    r"|\bни од(?:ин|на|ного|ной)\b"
)
BEST = re.compile(
    r"\b(?:сам(?:ый|ая|ое|ую|ого|ой)|ближайш[а-я]+|наи(?:более|менее)|с наи(?:мень|боль)ш[а-я]+"
    r"|с (?:миним|максим)альн[а-я]+)\b"
)
EQUAL = re.compile(r"\bравн(?:ых|ые)\b|\bравенств|\bодинаков(?:ых|ые|ом)\b|\bнескольк")
# «Найти сумму», «найти меньшее из двух» always give a value
CALCULATED = frozenset({"сумма", "разность", "произведение", "частное", "количество", "доля", "среднее"})
ONE_OF = re.compile(r"\b(?:наи)?(?:мень|боль)ш(?:ее|ую|ий) из\b")
# The best of equal values is the same value: «самую раннюю дату»
VALUES = frozenset({"дата", "время", "срок", "цена", "стоимость", "вес", "размер", "значение", "число"})

PARTS = ("**Вход:**", "**Выход:**", "**Понятия:**", "**Результат:**")
PARTS_ORDER = re.compile(r"Вход Выход (?:Понятия )?(?:Шаг Результат )+")
INPUT_HEAD = ["Параметр", "Описание", "Обязателен"]
OUTPUT_HEAD = ["Параметр", "Описание"]
STEP_HEAD = ["Заполняется", "Действие", "Пример"]
FIELDS_HEAD = ["Поле", "Описание", "Обязательно"]
EMPTY = frozenset({"", "—", "-"})


@dataclass
class Action:
    """A cell «Действие»: the condition from «Если» to the comma before the action, and the action itself."""

    text: str
    example: str
    condition: str = ""
    act: str = ""

    def __post_init__(self) -> None:
        self.act = self.text
        if self.text.startswith("Если "):
            commas = [m.end() for m in re.finditer(", ", self.text)]
            cut = next((c for c in commas if _starts_action(self.text[c:])), commas[0] if commas else None)
            if cut:
                self.condition, self.act = self.text[: cut - 2], self.text[cut:]

    @property
    def splits(self) -> bool:
        return self.act.lower().startswith("разделить строку")

    @property
    def finishes(self) -> bool:
        return self.act.lower().startswith("завершить алгоритм")

    @property
    def is_otherwise(self) -> bool:
        return self.condition.lower() == OTHERWISE

    @property
    def writes_no(self) -> bool:
        return "«нет»" in self.act


def _starts_action(text: str) -> bool:
    """An infinitive, «не» with an infinitive, or a call."""
    if text.startswith("«"):
        return bool(CALL.match(text))
    first = words(text)[:2]
    return bool(first) and is_infinitive(first[-1] if first[0] == "не" else first[0])


@dataclass
class Column:
    """A column that a step fills, and the actions that fill it."""

    name: str
    actions: list[Action] = field(default_factory=list)


@dataclass
class Step:
    number: int
    name: str
    columns: list[Column] = field(default_factory=list)
    head: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    numbers: list[str] = field(default_factory=list)


@dataclass
class Algorithm:
    definition: str = ""
    inputs: list[list[str]] = field(default_factory=list)
    outputs: list[list[str]] = field(default_factory=list)
    concepts: list[tuple[str, str]] = field(default_factory=list)  # the name and the whole line of a term
    steps: list[Step] = field(default_factory=list)
    order: list[str] = field(default_factory=list)  # headings of the parts in order
    broken: list[Note] = field(default_factory=list)  # what is missing or out of place

    @property
    def params(self) -> list[str]:
        """Names of input parameters in lower case: a call is compared with them."""
        return [_plain(row[0]).lower() for row in self.inputs]

    @property
    def results(self) -> list[str]:
        return [_plain(row[0]) for row in self.outputs]

    @property
    def columns(self) -> list[Column]:
        return [c for s in self.steps for c in s.columns]

    @property
    def actions(self) -> list[Action]:
        return [a for c in self.columns for a in c.actions]

    def accepts(self, args: list[str]) -> bool:
        """Does a call fit: parameters in the order of the input, required ones present, none against a condition."""
        if args != [p for p in self.params if p in args]:
            return False
        for param, row in zip(self.params, self.inputs, strict=True):
            rule = REQUIRED.fullmatch(row[2])
            needed = (
                True if row[2] == "да" else None
            )  # None: the call does not decide («нет», or the condition is about something else)
            if rule and rule[1]:
                given = any(a != param and mentions(row[2], a) for a in args)
                needed = given if rule[1] == "есть" else not given
            if needed is not None and needed != (param in args):
                return False
        return True


def _plain(cell: str) -> str:
    """A name without bold and quotes: `**Зона**`, `«Служба»` → Зона, Служба."""
    return cell.strip().strip("*").strip("«»").strip()


def _twice(names: list[str]) -> list[str]:
    low = [n.lower() for n in names]
    return [n for n in dict.fromkeys(names) if low.count(n.lower()) > 1]


def table(block: str) -> list[list[str]] | None:
    """Cells of a Markdown table without the `---` row; None if it is not a table. `|` inside code does not split a cell."""
    lines = block.split("\n")
    if len(lines) < 2 or not all(line.startswith("|") for line in lines):
        return None
    rows = []
    for line in lines:
        cells, code = [""], False
        for char in line.strip().removeprefix("|").removesuffix("|"):
            code ^= char == "`"
            if char == "|" and not code:
                cells.append("")
            else:
                cells[-1] += char
        rows.append([c.strip() for c in cells])
    if not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
        return None
    return [rows[0], *rows[2:]]


def without_title(text: str) -> str:
    """The title «# Имя» is the name of the document: not a sentence and not a part of an algorithm."""
    return TITLE.sub("", text)


def blocks_of(text: str) -> list[str]:
    return [b.strip() for b in re.split(r"\n\s*\n", without_title(text).strip().replace("\u00a0", " "))]


def parse(text: str) -> Algorithm:
    """Split a document into parts; everything out of place goes to `broken`."""
    found = Algorithm()
    first, *rest = blocks_of(text)
    found.definition = first
    part = ""  # the heading that still waits for its table or list
    for block in rest:
        rows = table(block)
        if rows is None:
            step = STEP.fullmatch(block)
            if step or block in PARTS:
                if part:
                    found.broken.append(Note("required-parts", f"под «{part}» ничего нет"))
                part = "Шаг" if step else block.strip("*:")
                found.order.append(part)
                if step:
                    found.steps.append(Step(int(step[1]), step[2]))
            elif part == "Понятия" and all(TERM.fullmatch(line) for line in block.split("\n")):
                found.concepts = [(m[1], m[0]) for m in map(TERM.fullmatch, block.split("\n")) if m]
                part = ""
            else:
                found.broken.append(Note("no-extra-text", f"лишний текст вне таблиц: {block[:60]}"))
            continue
        _read_table(found, part, [_plain(c) for c in rows[0]], rows[1:])
        part = ""
    if part:
        found.broken.append(Note("required-parts", f"под «{part}» ничего нет"))
    return found


def _read_table(found: Algorithm, part: str, head: list[str], rows: list[list[str]]) -> None:
    title = " | ".join(head)
    if any(len(row) != len(head) for row in rows):
        found.broken.append(Note("table-columns", f"в таблице «{title}» число клеток в строках разное"))
    elif part == "Вход" and head == INPUT_HEAD:
        found.inputs = rows
    elif part == "Выход" and head == OUTPUT_HEAD:
        found.outputs = rows
    elif part == "Шаг" and head == STEP_HEAD:
        _read_actions(found, rows)
    elif part == "Результат" and found.steps and head[0] == "№":
        last = found.steps[-1]
        last.head, last.rows, last.numbers = head[1:], [r[1:] for r in rows], [r[0] for r in rows]
    else:
        found.broken.append(Note("table-columns", f"таблица не на месте или с другими колонками: {title}"))


def _read_actions(found: Algorithm, rows: list[list[str]]) -> None:
    columns = found.steps[-1].columns
    for name, text, example in rows:
        if name:
            columns.append(Column(_plain(name)))
        elif not columns:
            found.broken.append(Note("no-empty-cells", "в первой строке шага не указано, что заполняется"))
            return
        columns[-1].actions.append(Action(text, example))


def objects(texts: Collection[str]) -> dict[str, list[str]]:
    """Objects and their fields: `**Товар** — …` with a table of fields under it."""
    found = {}
    for text in texts:
        for before, block in pairwise(blocks_of(text)):
            title, rows = re.match(r"\*\*([^*]+)\*\* — ", before), table(block)
            if title and rows and [_plain(c) for c in rows[0]] == FIELDS_HEAD:
                found[title[1]] = [_plain(row[0]) for row in rows[1:]]
    return found


def check(
    name: str, text: str, algorithms: Mapping[str, str], known: Mapping[str, list[str]] | None = None
) -> Report:
    """Check a document. algorithms: the other algorithms, name → text; known: objects and their fields."""
    found, report = parse(text), Report()
    others = {n.lower(): parse(t) for n, t in algorithms.items()}
    _check_parts(name, found, report)
    _check_names(found, report)
    _check_inputs(found, known or {}, report)
    filled: list[str] = []
    for step in found.steps:
        for i, column in enumerate(step.columns, start=1):
            where = f"{step.number}.{i} {column.name}"
            _check_order(where, column, report)
            _check_choice(where, column, found, report)
            _check_sources(where, column, found, filled, known or {}, report)
            ready = {*found.params, *(c.lower() for c in filled)}
            for action in column.actions:
                _check_call(where, column.name, action, others, ready, report)
                for owner, fields in (known or {}).items():
                    _check_fields(where, column.name, action, owner, fields, found, report)
            filled.append(column.name)
        _check_result(step, filled, found, report)
        _check_values(step, found, report)
    _check_rows(found, report)
    _check_use(found, report)
    calls = {
        n.lower(): {c.lower() for c, _ in CALL.findall(t)} for n, t in {**algorithms, name: text}.items()
    }
    _check_circle(name, calls, report)
    return report


def _check_parts(name: str, found: Algorithm, report: Report) -> None:
    """The parts are present and in order, no empty cells."""
    report.errors += found.broken
    if not re.match(rf"\*\*{re.escape(name)}\*\* — алгоритм\b.*\w", found.definition) or (
        len(SENTENCE_END.findall(found.definition)) != 1 or not found.definition.endswith(".")
    ):
        report.error("definition-shape", f"определение: одно предложение «**{name}** — алгоритм …»")
    if not PARTS_ORDER.fullmatch(" ".join(found.order) + " "):
        report.error(
            "part-order",
            "порядок частей: вход, выход, понятия, шаги; каждая по разу, после каждого шага — результат",
        )
    for title, rows in (("Вход", found.inputs), ("Выход", found.outputs)):
        if not rows:
            report.error("required-parts", f"{title}: нет таблицы параметров")
        elif any(cell in EMPTY for row in rows for cell in row):
            report.error("no-empty-cells", f"{title}: есть пустая клетка")
    if not found.steps:
        report.error("required-parts", "нет ни одного шага")
    if [s.number for s in found.steps] != list(range(1, len(found.steps) + 1)):
        report.error("step-numbers", "шаги нумеруются подряд с 1")
    for repeated in _twice([s.name for s in found.steps]):
        report.error("no-duplicates", f"имя шага «{repeated}» стоит дважды")
    for step in found.steps:
        if not step.columns:
            report.error("required-parts", f"шаг {step.number}: нет таблицы действий")
        for column in step.columns:
            where = f"шаг {step.number}, {column.name}"
            for action in column.actions:
                if action.text in EMPTY:
                    report.error("no-empty-cells", f"{where}: пустое действие")
                elif action.example in EMPTY and not (action.writes_no or action.finishes):
                    report.error("no-empty-cells", f"{where}: нет примера: {action.text}")


def _check_names(found: Algorithm, report: Report) -> None:
    order = [c.name for c in found.columns]
    for name in _twice(order):
        report.error("one-place-per-column", f"«{name}» заполняется в двух местах")
    for title, names in (
        ("Вход", [_plain(row[0]) for row in found.inputs]),
        ("Выход", found.results),
        ("Понятия", [n for n, _ in found.concepts]),
    ):
        for name in _twice(names):
            report.error("no-duplicates", f"{title}: «{name}» стоит дважды")
    for name in sorted({c.lower() for c in order} & set(found.params)):
        report.error("unique-names", f"«{name}» — и вход, и колонка: назвать по-разному")


def _check_inputs(found: Algorithm, known: Mapping[str, list[str]], report: Report) -> None:
    """«Обязателен» is exact; fields listed in the linked document are not repeated."""
    conditions = [a.condition for a in found.actions if a.condition]
    for param, (title, about, required) in zip(found.params, found.inputs, strict=True):
        where = f"Вход, «{_plain(title)}»"
        rule = REQUIRED.fullmatch(required)
        if required not in EMPTY and not rule:
            report.error(
                "required-values", f"{where}: «Обязателен» — «да», «нет» или «да, если …»: {required}"
            )
        elif rule and rule[1] and not any(p != param and mentions(required, p) for p in found.params):
            report.error(
                "condition-on-parameter", f"{where}: в условии нет другого параметра «Входа»: {required}"
            )
        if required == "нет" and not any("нет" in words(c) and mentions(c, param) for c in conditions):
            report.question("missing-parameter", f"{where}: что делать, если параметра нет?")
        linked = any(same_name(q, o) for q in re.findall(r"«([^»]+)»", about) for o in known)
        if linked and re.search(r":\s*\S", about):
            report.question(
                "link-instead-of-copy",
                f"{where}: поля перечисляет документ по ссылке, здесь они не нужны: {about}",
            )
    ranks = [("да", "нет").index(r[2]) * 2 if r[2] in ("да", "нет") else 1 for r in found.inputs]
    if ranks != sorted(ranks):
        report.error("parameter-order", "Вход: сначала параметры «да», затем «да, если …», затем «нет»")


def _check_order(where: str, column: Column, report: Report) -> None:
    """Actions of a column in order: repeats, an action without «Если», the remaining case, jumps."""
    seen: list[str] = []
    for i, action in enumerate(column.actions):
        condition = action.condition.lower()
        if condition and condition in seen:
            note = report.question if mentions(action.condition, column.name) else report.error
            note("no-repeated-condition", f"{where}: повтор условия: {action.condition}")
        seen.append(condition)
        above = [a for a in column.actions[:i] if not a.splits and not (a.condition and a.finishes)]
        if not condition and not action.splits and above:
            report.error(
                "one-default-action", f"{where}: действие без «Если» заменит значения выше: {action.text}"
            )
        act = words(plain(action.act))
        if any(_is(w, "вернуться", "перейти", "повторить") for w in act[:1]) and any(
            _is(w, "шаг", "строка", "действие", "алгоритм") for w in act
        ):
            report.error(
                "no-jumps", f"{where}: перехода к другому шагу нет, порядок задают строки: {action.text}"
            )
    actions = column.actions
    if all(a.condition for a in actions) and not actions[-1].is_otherwise and not _covers(actions):
        report.question("remaining-case", f"{where}: что делать, если ни одно условие не выполнено?")


def _check_choice(where: str, column: Column, found: Algorithm, report: Report) -> None:
    """A search can find nothing or several equal things. A call has its own rows for that."""
    later = found.columns[found.columns.index(column) + 1 :]
    texts = " ".join(action.text.lower() for action in column.actions)
    asked = any(_is_nothing(action, column.name) for one in later for action in one.actions)
    for number, action in enumerate(column.actions):
        act = plain(action.act)
        thing = _first_noun(act)
        if CALL.search(action.act) or ONE_OF.search(act):
            continue
        if not asked and LOOKS_FOR & set(words(act)[:1]) and thing not in CALCULATED:
            asked = True  # one question for a column
            above, below = column.actions[:number], column.actions[number + 1 :]
            covered = any(_is_nothing(one) for one in below)
            covered |= any(_is_nothing(one, name) for one in above for name in (column.name, thing) if name)
            if not covered:
                report.question(
                    "nothing-found-is-covered", f"{where}: что записать, если не нашлось? {action.text}"
                )
        best = BEST.search(act)
        if best and _first_noun(act[best.end() :]) not in VALUES and not EQUAL.search(texts):
            report.question("tie-is-broken", f"{where}: какое взять, если подходят два? {action.text}")


def _is_nothing(action: Action, about: str = "") -> bool:
    """The condition says that nothing is found. about: what it has to name."""
    found = NOTHING.search(plain(action.condition))
    return bool(found) and (not about or mentions(action.condition, about))


def _first_noun(text: str) -> str:
    """«наименьшую цену заказа» → «цена»."""
    likely = (parses(word)[0] for word in words(text))
    return next((one.lemma for one in likely if "NOUN" in one.tags), "")


def _is(word: str, *lemmas: str) -> bool:
    return any(p.lemma in lemmas for p in parses(word))


def _covers(actions: list[Action]) -> bool:
    """Two conditions, «есть» and «нет», about the same thing: there is no third case."""
    bare = [" ".join(w for w in words(a.condition) if w not in ("есть", "нет")) for a in actions]
    opposite = [
        (a, b)
        for i, a in enumerate(bare)
        for j, b in enumerate(bare[:i])
        if same_name(a, b)
        and ("нет" in words(actions[i].condition)) != ("нет" in words(actions[j].condition))
    ]
    return bool(opposite)


def _check_sources(
    where: str,
    column: Column,
    found: Algorithm,
    filled: list[str],
    known: Mapping[str, list[str]],
    report: Report,
) -> None:
    """Where a value comes from: the condition and the action say it, and it is already filled."""
    later = [c.name for c in found.columns if c.name not in filled and c.name != column.name]
    sources = [*found.params, *filled, *(n for n, _ in found.concepts)]
    for i, action in enumerate(column.actions):
        for name in dict.fromkeys(names_in(action.text, [*later, *sources, column.name])):
            if name in later:
                report.question(
                    "no-early-use", f"{where}: «{name}» упомянуто раньше, чем заполнено: {action.text}"
                )
        if CALL.search(action.act):
            continue
        own = [column.name] if i else []
        if action.condition and not action.is_otherwise and not _named(action.condition, [*sources, *own]):
            report.question("condition-source", f"{where}: откуда известно условие? {action.condition}")
        if not (action.writes_no or action.finishes) and not _named(action.act, sources):
            report.question("value-source", f"{where}: откуда взять значение? {action.text}")
        rest = " ".join(words(action.act)[1:])
        by = next((n for n in [*found.params, *filled] if same_name(f"{column.name} {n}", rest)), None)
        ready_field = any(same_name(o, by or "") and column.name in fields for o, fields in known.items())
        if by and not ready_field:
            report.question(
                "how-to-find", f"{where}: сказать, как найти значение, а не только записать: {action.text}"
            )


def _named(text: str, names: list[str]) -> bool:
    return "«" in text or "`" in text or bool(names_in(text, names))


def _check_call(
    where: str,
    column: str,
    action: Action,
    others: Mapping[str, Algorithm],
    ready: Collection[str],
    report: Report,
) -> None:
    """A call: the algorithm exists, parameters and output have its names, the values are already filled."""
    call = CALL.fullmatch(action.act)
    if not call:
        if "»(" in action.text:
            report.error(
                "call-shape",
                f"{where}: вызов — всё действие, без точки: «Алгоритм»(параметр, параметр): {action.text}",
            )
        for quoted in re.findall(r"«([^«»]+)»(?!\()", action.text):
            if any(same_name(quoted, other) for other in others):
                report.error(
                    "call-not-mention", f"{where}: алгоритм вызывают: «{quoted}»(параметр): {action.text}"
                )
        return
    called, params = others.get(call[1].lower()), arguments(call[2])
    if called is None:
        report.error("called-exists", f"{where}: нет алгоритма «{call[1]}»")
        return
    if not called.accepts(params):
        report.error("call-arguments", f"{where}: у «{call[1]}» параметры ({', '.join(called.params)})")
    for param in params:
        if param not in ready:
            report.error("call-ready-values", f"{where}: «{param}» ещё не заполнено")
    if column not in called.results:
        outputs = "», «".join(called.results)
        report.error("call-output", f"{where}: выход «{call[1]}» называется «{outputs}»")


def arguments(text: str) -> list[str]:
    return [a.strip().lower() for a in text.split(",")]


def _fields_of(text: str, owner: str) -> list[str]:
    """What the text takes from an object: «цена товара», «фото из товара», «у товара нет цены и фото»."""
    tokens, found = words(plain(text)), []

    def is_owner(i: int) -> bool:
        return 0 <= i < len(tokens) and same_name(tokens[i], owner)

    for i, word in enumerate(tokens):
        if not some(word, "NOUN") or is_infinitive(word) or is_owner(i):
            continue
        after = i + 2 if tokens[i + 1 : i + 2] == ["из"] else i + 1
        if is_owner(after) and some(tokens[after], "gent"):
            found.append(word)
        else:  # «у товара нет цены и фото»
            start = i - 2 if tokens[i - 1] == "и" and i > 1 else i
            if (
                start > 2
                and tokens[start - 1] in ("есть", "нет")
                and is_owner(start - 2)
                and tokens[start - 3] in ("у", "в")
            ):
                found.append(word)
    return found


def _check_fields(
    where: str,
    column: str,
    action: Action,
    owner: str,
    fields: list[str],
    found: Algorithm,
    report: Report,
) -> None:
    """An algorithm takes a ready field: it is in the document; choices and conversions belong to the object."""
    own = [*found.params, *(c.name for c in found.columns), *(n for n, _ in found.concepts)]

    def named(part: str) -> dict[str, str]:
        return {w: next((f for f in fields if same_name(w, f)), "") for w in _fields_of(part, owner)}

    asked, taken = named(action.condition), named(action.act)
    for word, known in {**asked, **taken}.items():
        if not known and not any(same_name(word, n) for n in own):
            report.error("known-field", f"{where}: у «{owner}» нет поля «{word}»: {action.text}")
    chosen = {f for f in taken.values() if f} - set(asked.values())
    if any(asked.values()) and chosen:
        report.question(
            "choice-belongs-to-object",
            f"{where}: выбор между полями — правило «{owner}»: перенести в его документ? {action.text}",
        )
    # «составить фото» in the column «Фото» fills the column and does not change the field of the object
    given = {f for f in (*asked.values(), *taken.values()) if f and not same_name(f, column)}
    touched = [f for f in given if mentions(action.act, f)]
    verb = words(action.act)[:1]
    if touched and verb not in (["записать"], ["разделить"]) and not CALL.search(action.act):
        report.question(
            "ready-field", f"{where}: поле меняет сам «{owner}»: перенести в его документ? {action.text}"
        )


def _check_result(step: Step, filled: list[str], found: Algorithm, report: Report) -> None:
    """The worked example shows the columns of this step and the earlier ones still needed; no empty cells."""
    where = f"шаг {step.number}, результат"
    if not step.rows:
        report.error("required-parts", f"{where}: нет таблицы")
        return
    after = " ".join(
        a.text for s in found.steps if s.number > step.number for c in s.columns for a in c.actions
    )
    head, own = [_plain(c) for c in step.head], {c.name for c in step.columns}
    inputs = [_plain(row[0]) for row in found.inputs]
    needed = [c for c in filled if c in own or mentions(after, c)]
    if step is found.steps[0]:
        needed = [*inputs, *needed]
    if step is found.steps[-1]:
        needed += [o for o in found.results if o in filled]
    for name in dict.fromkeys(needed):
        if name not in head:
            report.error("result-is-complete", f"{where}: нет колонки «{name}»")
    for name in _twice(head):
        report.error("no-duplicates", f"{where}: колонка «{name}» стоит дважды")
    for name in head:
        if name not in filled and name not in inputs:
            report.error("result-columns", f"{where}: «{name}» не заполняет ни одно действие")
    for number, row in zip(step.numbers, step.rows, strict=True):
        if any(cell in EMPTY for cell in row):
            report.error("no-empty-cells", f"{where}, строка {number}: пустая клетка")


def _check_values(step: Step, found: Algorithm, report: Report) -> None:
    """If actions write fixed values, «Результат» shows the value that follows from the conditions."""
    head = [_plain(c) for c in step.head]
    finishes = any(a.finishes for a in found.actions)
    for column in step.columns:
        cells = [row[head.index(column.name)] for row in step.rows] if column.name in head else []
        writes = [a for a in column.actions if not a.finishes]
        fixed = [ASSIGN.fullmatch(a.act) for a in writes]
        allowed = {m[1].strip("`«»") for m in fixed if m}
        open_end = finishes or all(a.condition for a in writes)
        for number, cell in zip(step.numbers, cells, strict=False):
            value, where = cell.strip("`"), f"шаг {step.number}, результат, строка {number}"
            if value.lower() == "нет" and not open_end and "нет" not in allowed:
                if not any(CALL.search(a.act) for a in writes):
                    report.error(
                        "known-values", f"{where}: в «{column.name}» «нет», а такого значения не бывает"
                    )
            elif all(fixed) and value not in allowed | {"нет"}:
                report.error(
                    "known-values", f"{where}: в «{column.name}» значение, которого нет в действиях: {cell}"
                )
        if all(fixed):
            _check_conditions_met(step, column, writes, head, cells, report)
    for column in step.columns:
        for action in column.actions:
            tested = EQUALS.fullmatch(action.condition)
            source = next((c for c in found.columns if tested and same_name(tested[1], c.name)), None)
            fixed = [ASSIGN.fullmatch(a.act) for a in source.actions if not a.finishes] if source else []
            if tested and fixed and all(fixed) and tested[2] not in {m[1].strip("`") for m in fixed if m}:
                report.error(
                    "tested-value-exists",
                    f"шаг {step.number}, {column.name}: такого значения нет: {action.text}",
                )


def _check_conditions_met(
    step: Step, column: Column, writes: list[Action], head: list[str], cells: list[str], report: Report
) -> None:
    """«Если X — `a`, записать `b`»: a row where X is `a` holds `b`."""
    rules = []
    for action in writes:
        tested = EQUALS.fullmatch(action.condition)
        source = next((c for c in head if tested and same_name(tested[1], c)), None)
        if not action.is_otherwise and not (tested and source):
            return
        rules.append((source, tested[2] if tested else None, action.act))
    for number, row, cell in zip(step.numbers, step.rows, cells, strict=False):
        expected, met = "нет", False
        for source, value, act in rules:
            fits = not met if source is None else row[head.index(source)].strip("`") == value
            written = ASSIGN.fullmatch(act)
            if fits and written:
                expected, met = written[1].strip("`«»"), True
        if cell.strip("`") != expected:
            report.error(
                "result-follows-conditions",
                f"шаг {step.number}, результат, строка {number}: в «{column.name}» по условиям `{expected}`,"
                f" а стоит {cell}",
            )


def _inside(number: str, whole: str) -> bool:
    return number == whole or number.startswith(whole + ".")


def _check_rows(found: Algorithm, report: Report) -> None:
    """Row numbers: runs are 1, 2, their parts 1.1 and 1.2; earlier values stay the same in a new step."""
    shown: dict[tuple[str, str], str] = {}
    previous: list[str] = []
    inputs = {_plain(row[0]) for row in found.inputs}
    for step in found.steps:
        where, numbers = f"шаг {step.number}, результат", step.numbers
        if not numbers:
            continue
        if not _numbered(numbers):
            report.error("row-numbers", f"{where}: строки — 1, 2, 3 по запускам, части строки 1 — 1.1 и 1.2")
        before = previous or list(dict.fromkeys(n.split(".")[0] for n in numbers))
        lost = [n for n in before if not any(_inside(m, n) for m in numbers)]
        extra = [n for n in numbers if not any(_inside(n, m) for m in before)]
        for number in lost:
            report.error("row-numbers", f"{where}: нет строки {number} из прошлого шага")
        for number in extra:
            report.error("row-numbers", f"{where}: строки {number} не было в прошлом шаге")
        actions = [a for c in step.columns for a in c.actions]
        if set(numbers) - set(before) and not any(a.splits or CALL.search(a.act) for a in actions):
            report.error(
                "split-is-declared",
                f"{where}: строка разделена, а действия «Разделить строку» в шаге нет",
            )
        for action in actions:
            for number in (n for pair in ROWS.findall(action.example) for n in pair if n):
                if not any(_inside(n, number) for n in numbers):
                    report.error(
                        "example-rows-exist", f"шаг {step.number}: нет строки {number}: {action.example}"
                    )
        own = {c.name for c in step.columns}
        for i, name in enumerate(_plain(c) for c in step.head):
            for number, row in zip(numbers, step.rows, strict=True):
                if name not in own:
                    earlier = number
                    while earlier and (name, earlier) not in shown:
                        earlier = earlier.rpartition(".")[0]
                    if earlier and shown[name, earlier] != row[i]:
                        report.error(
                            "stable-values",
                            f"{where}, строка {number}: в «{name}» раньше стояло {shown[name, earlier]}",
                        )
                if name in inputs:  # parts of one run share the input
                    number = number.split(".")[0]
                shown[name, number] = row[i]
        previous = numbers


def _numbered(numbers: Iterable[str]) -> bool:
    """Numbers go in a row on every level; a row that has parts is not in the table itself."""
    last: list[int] = []
    for number in numbers:
        if not NUMBER.fullmatch(number):
            return False
        parts = [int(p) for p in number.split(".")]
        same = next((i for i, (a, b) in enumerate(zip(last, parts, strict=False)) if a != b), None)
        if same is None:
            if last or parts != [1] * len(parts):
                return False
        elif parts[same] != last[same] + 1 or any(p != 1 for p in parts[same + 1 :]):
            return False
        last = parts
    return True


def _check_use(found: Algorithm, report: Report) -> None:
    """The input is used, the output is filled, every column and every term is needed."""
    order = [c.name for c in found.columns]
    for name in found.results:
        if name not in order:
            report.error("output-is-filled", f"Выход: «{name}» не заполняет ни одно действие")
    names = [*found.params, *order, *(n for n, _ in found.concepts)]
    used = names_in(" . ".join(a.text for a in found.actions), names)
    for param, row in zip(found.params, found.inputs, strict=True):
        if param not in used:
            report.error("input-is-used", f"Вход: «{_plain(row[0])}» не используется")
    for step in found.steps:
        for i, column in enumerate(step.columns):
            later = [*step.columns[i + 1 :], *(c for s in found.steps[step.number :] for c in s.columns)]
            text = " . ".join(a.text for c in later for a in c.actions)
            if column.name not in found.results and column.name not in names_in(text, names):
                report.question(
                    "column-is-used", f"{step.number}.{i + 1} {column.name}: колонка дальше не нужна?"
                )
    for name, _ in found.concepts:
        others = " . ".join(line for n, line in found.concepts if n != name)
        if name not in used and not mentions(others, name):
            report.question(
                "concept-is-used", f"понятие «{name}» не названо ни в действиях, ни в других понятиях"
            )


def _check_circle(name: str, calls: Mapping[str, set[str]], report: Report) -> None:
    reached, queue = set[str](), set(calls[name.lower()])
    while queue:
        called = queue.pop()
        if called not in reached:
            reached.add(called)
            queue |= calls.get(called, set())
    if name.lower() in reached:
        report.error("no-self-call", "алгоритм вызывает сам себя, прямо или через другие алгоритмы")


def broken_calls(
    before: tuple[str, str], after: tuple[str, str] | None, algorithms: Mapping[str, str]
) -> list[Note]:
    """Calls in other algorithms that were right and are broken by an edit. before and after: the name and the text
    of the edited document; after = None: it is no longer an algorithm and cannot be called."""
    found = []
    for caller, text in algorithms.items():
        for column in parse(text).columns:
            for action in column.actions:
                call = CALL.fullmatch(action.act)
                if call and _callable(call, column.name, before) and not _callable(call, column.name, after):
                    found.append(
                        Note(
                            "callers-still-work",
                            f"алгоритм «{caller}» вызывает этот с ({call[2]}): поправить вызов?",
                        )
                    )
    return found


def _callable(call: re.Match[str], column: str, article: tuple[str, str] | None) -> bool:
    if not article or call[1].lower() != article[0].lower():
        return False
    called = parse(article[1])
    return called.accepts(arguments(call[2])) and column in called.results
