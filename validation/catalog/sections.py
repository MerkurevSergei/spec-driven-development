"""Where a rule stands on the site and in known_rules.ini.

A section is a question about a specification, not a kind of document: two rules about one mistake stand side by
side even when one is about an algorithm and the other is about an object. The kind is a mark of the rule: `where`.
"""

from __future__ import annotations

from dataclasses import dataclass

from validation.catalog.model import Words


@dataclass(frozen=True)
class Group:
    """At most 8 rules: a longer list is hard to keep in mind."""

    id: str
    en: Words
    ru: Words
    rules: str  # ids with a space between them
    block: Words | None = None  # the heading above this group and the next ones with the same heading


@dataclass(frozen=True)
class Section:
    id: str
    en: Words
    ru: Words
    groups: list[Group]


# the format: first a document from its first line to the last one, then what is true for every part of it
PARTS = ("Parts of a document", "Части документа")
COMMON = ("Common rules", "Общие правила")

SECTIONS = [
    Section(
        "format",
        en=("Document format", "Does the document follow the format of the standard?"),
        ru=("Формат документа", "Соответствует ли документ формату стандарта?"),
        groups=[
            Group(
                "document-start",
                block=PARTS,
                en=("Beginning of the document", "Are the name and the purpose of the object given?"),
                ru=("Начало документа", "Указаны ли название и назначение объекта?"),
                rules="title-first title-matches-file purpose-line",
            ),
            Group(
                "sections",
                block=PARTS,
                en=("Sections", "Are all sections present and in the right order?"),
                ru=("Разделы", "Соответствуют ли состав и порядок разделов стандарту?"),
                rules="required-sections known-sections section-order known-subsections",
            ),
            Group(
                "fields",
                block=PARTS,
                en=("Fields and invariants", "Are fields and invariants written correctly?"),
                ru=("Реквизиты и инварианты", "Верно ли записаны реквизиты и инварианты?"),
                rules="links-in-type-column constraint-starts-with-comparison limit-text-in-quotes"
                " invariant-error-text",
            ),
            Group(
                "methods",
                block=PARTS,
                en=("Methods", "Are the header, the table, and the examples of a method written correctly?"),
                ru=("Методы", "Верно ли записаны заголовок, таблица и примеры метода?"),
                rules="method-header tables-in-items decision-columns action-does-something examples-table",
            ),
            Group(
                "nested-types",
                block=PARTS,
                en=("Types and enumerations", "Are nested types and lists of values written correctly?"),
                ru=("Типы и перечисления", "Верно ли записаны вложенные типы и списки значений?"),
                rules="nested-type-items list-property-name",
            ),
            Group(
                "technical",
                block=PARTS,
                en=("Technical part", "Are the properties and the kind of the document correct?"),
                ru=("Техническое соответствие", "Верно ли указаны свойства и вид документа?"),
                rules="known-properties known-kind",
            ),
            Group(
                "algorithm",
                block=PARTS,
                en=("Algorithm", "Are all parts of an algorithm present and written correctly?"),
                ru=("Алгоритм", "Соответствуют ли состав и запись частей алгоритма стандарту?"),
                rules="definition-shape required-parts part-order no-extra-text table-columns no-empty-cells"
                " call-shape",
            ),
            Group(
                "tables",
                block=COMMON,
                en=("Headings and tables", "Are the levels of headings, columns, and rows correct?"),
                ru=("Заголовки и таблицы", "Верны ли уровни заголовков, колонки и строки?"),
                rules="heading-levels one-table-per-part text-in-tables field-columns full-rows",
            ),
            Group(
                "expressions",
                block=COMMON,
                en=("Conditions and signs", "Can a script read the cell?"),
                ru=("Условия и обозначения", "Может ли скрипт прочитать ячейку?"),
                rules="condition-is-yes-or-no no-calls-in-conditions no-not-before-comparison known-notation capital-names date-format",
            ),
            Group(
                "links",
                block=COMMON,
                en=("Links", "Does the link lead to an existing place?"),
                ru=("Ссылки", "Ведёт ли ссылка на существующее место?"),
                rules="link-file-exists link-heading-exists linked-heading-is-unique no-html-anchors no-links-to-changes",
            ),
            Group(
                "proposed-changes",
                block=COMMON,
                en=("Proposed changes", "Can the change be moved to the document?"),
                ru=("Предлагаемые изменения", "Можно ли перенести изменение в документ?"),
                rules="no-work-status change-file-place change-names-its-place change-action change-target-exists"
                " moved-rows-are-removed empty-change-is-removed new-version-file",
            ),
        ],
    ),
    Section(
        "wording",
        en=("Wording", "Can a sentence be understood in only one way?"),
        ru=("Формулировки", "Однозначно ли сформулировано предложение?"),
        groups=[
            Group(
                "quantities",
                en=("Quantities and generalizations", "Is the exact amount given?"),
                ru=("Количество и обобщения", "Указано ли точное количество?"),
                rules="each-not-all name-after-each exact-amount no-absolutes",
            ),
            Group(
                "measures",
                en=("Measures, time, and comparisons", "Are the limit, the unit, and the time given?"),
                ru=("Величины, сроки и сравнения", "Указаны ли граница, единица измерения и срок?"),
                rules="measure-has-limit range-ends unit-is-named percent-of-what exact-time full-comparison",
            ),
            Group(
                "ambiguous-expressions",
                en=("Ambiguous expressions", "Can every expression be checked?"),
                ru=("Неоднозначные выражения", "Можно ли проверить каждое выражение?"),
                rules="no-vague-words no-escape-clauses closed-list no-open-choice no-pronouns exact-reference",
            ),
            Group(
                "sentence-structure",
                en=("Sentence structure", "Does a sentence describe one action?"),
                ru=("Построение предложений", "Описывает ли предложение одно действие?"),
                rules="one-sentence one-action-per-row one-condition-per-row single-meaning-condition"
                " no-parentheses length-limit",
            ),
            Group(
                "action-wording",
                en=("Action wording", "Is it clear what to do?"),
                ru=("Формулировка действий", "Указано ли в предложении точное действие?"),
                rules="condition-first verb-first result-verb say-what-to-do no-reasons no-order-words",
            ),
            Group(
                "spelling-and-style",
                en=("Spelling and style", "Is the text complete and correct?"),
                ru=("Правописание и стиль", "Написан ли текст полностью и без ошибок?"),
                rules="no-stubs paired-marks typing-slips spelling impersonal no-double-negation no-history"
                " no-repeats",
            ),
        ],
    ),
    Section(
        "model",
        en=("Domain model", "Which objects and concepts exist, and how are they related?"),
        ru=("Модель предметной области", "Определены ли объекты, понятия и связи между объектами?"),
        groups=[
            Group(
                "definitions",
                en=("Definitions and purpose", "Is every object, type, and term explained?"),
                ru=("Определения и назначение", "Объяснены ли объект, тип и термин?"),
                rules="definition-first definition-says-what type-purpose",
            ),
            Group(
                "terms",
                en=("Terms and abbreviations", "Is every term defined once and used?"),
                ru=(
                    "Термины и сокращения",
                    "Есть ли у термина одно определение и хотя бы одно использование?",
                ),
                rules="one-definition term-is-used known-names concept-is-used short-forms-explained",
            ),
            Group(
                "unique-names",
                en=("Unique names", "Does a name stand for one thing?"),
                ru=("Уникальность имён", "Обозначает ли имя только один предмет?"),
                rules="object-once one-type-one-document one-type-one-heading no-repeated-names unique-methods"
                " parameter-not-a-field unique-names no-duplicates",
            ),
            Group(
                "object-boundaries",
                en=("Object boundaries", "Which data belongs to an object, and who changes it?"),
                ru=("Границы объекта", "Определены ли данные объекта и методы, которые изменяют данные?"),
                rules="own-fields-only nested-type-owner invariant-own-fields link-instead-of-copy"
                " choice-belongs-to-object ready-field",
            ),
            Group(
                "external-objects",
                en=("External objects", "How are systems outside the project described?"),
                ru=("Внешние объекты", "Как описаны системы за пределами проекта?"),
                rules="external-folder external-has-method external-only-headers external-properties"
                " external-module-folder",
            ),
            Group(
                "types",
                en=("Data types", "Is the type of every value given?"),
                ru=("Типы данных", "Указан ли тип каждого значения?"),
                rules="known-types sized-number link-target-exists one-list-once",
            ),
            Group(
                "constraints",
                en=("Constraints and invariants", "Which conditions must hold after every method?"),
                ru=("Ограничения и инварианты", "Какие условия должны выполняться после каждого метода?"),
                rules="constraint-one-field no-limit-on-parameter true-as-time-goes defaults-keep-invariants",
            ),
            Group(
                "code",
                en=("Link to the code", "Which code implements the object?"),
                ru=("Связь с кодом", "Какой код реализует объект?"),
                rules="module-is-named module-exists code-in-technical-part",
            ),
        ],
    ),
    Section(
        "behavior",
        en=("System behavior", "What does the system do in each case, and in which order?"),
        ru=("Поведение системы", "Что делает система в каждом случае и в каком порядке?"),
        groups=[
            Group(
                "conditions",
                en=("Choice by conditions", "Is there an action for every case?"),
                ru=("Выбор по условиям", "Указано ли действие для каждого случая?"),
                rules="remaining-case last-row-open empty-value-is-covered no-repeated-condition no-repeated-rows"
                " one-default-action reachable-row tested-value-exists",
            ),
            Group(
                "selection",
                en=("Selection of one value", "What happens if no value or several values are found?"),
                ru=(
                    "Выбор одного значения",
                    "Указан ли результат, если значение не найдено или найдены два значения?",
                ),
                rules="nothing-found-is-covered tie-is-broken",
            ),
            Group(
                "steps",
                en=("Order of steps", "Is the order of the actions given?"),
                ru=("Порядок шагов", "Задан ли порядок действий?"),
                rules="step-numbers steps-in-order no-jumps",
            ),
            Group(
                "failures",
                en=("Failures and compensation", "Which changes remain after an error?"),
                ru=("Отказы и компенсации", "Какие изменения останутся после ошибки?"),
                rules="refusal-changes-nothing refusing-call-first step-undoes-its-changes last-step-no-undo"
                " previous-only-in-undo",
            ),
            Group(
                "termination",
                en=("Recursion and termination", "Does the run come to an end?"),
                ru=("Рекурсия и завершение", "Завершится ли выполнение?"),
                rules="rule-ends no-self-call",
            ),
            Group(
                "life-cycle",
                en=("Object life cycle", "Which states does an object have, and how do they change?"),
                ru=(
                    "Жизненный цикл объекта",
                    "Определены ли состояния объекта и переходы между состояниями?",
                ),
                rules="first-state state-change-names-its-start state-is-reachable last-state-is-named",
            ),
            Group(
                "special-methods",
                en=("Special methods", "Which methods does the program call itself?"),
                ru=("Специальные методы", "Какие методы программа вызывает сама?"),
                rules="special-names special-no-parameters special-not-called",
            ),
        ],
    ),
    Section(
        "data",
        en=("Data and calls", "Where does each value come from, and where is it used?"),
        ru=("Данные и вызовы", "Указаны ли источник и использование каждого значения?"),
        groups=[
            Group(
                "input",
                en=("Input parameters", "Which data is needed to start?"),
                ru=("Входные параметры", "Определены ли входные данные и требования к входным данным?"),
                rules="input-is-used parameter-is-used typed-parameters required-values condition-on-parameter"
                " missing-parameter parameter-order bad-argument-refused",
            ),
            Group(
                "output",
                en=("Output data", "Which data does the algorithm or method return?"),
                ru=("Выходные данные", "Какие данные возвращает алгоритм или метод?"),
                rules="output-is-filled answer-is-given answer-needs-type steps-do-not-answer column-is-used",
            ),
            Group(
                "names",
                en=("Existence of fields and names", "Is every field and name defined?"),
                ru=("Существование реквизитов и имён", "Определены ли реквизит и имя?"),
                rules="names-exist nested-names-exist known-fields known-field linked-field-exists",
            ),
            Group(
                "value-sources",
                en=("Sources of values", "Is it known where to get the value?"),
                ru=("Источники значений", "Известно ли, откуда взять значение?"),
                rules="value-source how-to-find condition-source no-early-use one-place-per-column",
            ),
            Group(
                "allowed-values",
                en=("Allowed values", "Does the value match its type and constraints?"),
                ru=("Допустимость значений", "Соответствует ли значение типу и ограничениям?"),
                rules="value-fits-field answer-fits-header list-property-type default-is-allowed"
                " default-from-own-list number-fits-size same-kind-of-values no-division-by-zero",
            ),
            Group(
                "calls",
                en=("Calls of algorithms and methods", "Is the call written correctly?"),
                ru=("Вызов алгоритмов и методов", "Соответствует ли вызов описанию метода или алгоритма?"),
                rules="call-not-mention called-exists known-methods call-ready-values call-arguments"
                " argument-count call-output callers-still-work",
            ),
        ],
    ),
    Section(
        "examples",
        en=("Examples in a specification", "Do the examples agree with the rules?"),
        ru=("Примеры в спецификации", "Соответствуют ли примеры правилам?"),
        groups=[
            Group(
                "correctness",
                en=("Correctness of an example", "Do the rules give the shown result?"),
                ru=("Корректность примера", "Дают ли правила указанный результат?"),
                rules="known-values result-follows-conditions example-hits-its-row example-keeps-limits"
                " split-is-declared stable-values",
            ),
            Group(
                "completeness",
                en=("Completeness of an example", "Does the example show all data and actions?"),
                ru=("Полнота примера", "Показаны ли в примере каждое значение и каждое действие?"),
                rules="own-example result-columns result-is-complete row-numbers example-rows-exist"
                " example-rule-exists example-input",
            ),
        ],
    ),
]
