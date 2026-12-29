"""Where a rule stands on the site and in known_rules.ini.

A section is a subject of requirements, not a kind of document: two rules about one mistake stand side by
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
        en=(
            "Document format",
            "Requirements for the parts of a document and their notation.",
        ),
        ru=("Формат документа", "Требования к составу и записи документа."),
        groups=[
            Group(
                "document-start",
                block=PARTS,
                en=(
                    "Title and purpose",
                    "Requirements for the title, the file name, and the purpose of the object.",
                ),
                ru=(
                    "Заголовок и назначение",
                    "Требования к заголовку, имени файла и назначению объекта.",
                ),
                rules="title-first title-matches-file purpose-line",
            ),
            Group(
                "sections",
                block=PARTS,
                en=(
                    "Sections",
                    "Requirements for sections, subsections, and their order.",
                ),
                ru=(
                    "Разделы",
                    "Требования к составу и порядку разделов и подразделов.",
                ),
                rules="required-sections known-sections section-order known-subsections",
            ),
            Group(
                "fields",
                block=PARTS,
                en=(
                    "Fields and invariants",
                    "Requirements for writing fields, constraints, and invariants.",
                ),
                ru=(
                    "Реквизиты и инварианты",
                    "Требования к записи реквизитов, ограничений и инвариантов.",
                ),
                rules="links-in-type-column constraint-starts-with-comparison limit-text-in-quotes"
                " invariant-error-text",
            ),
            Group(
                "methods",
                block=PARTS,
                en=(
                    "Methods",
                    "Requirements for the header, the table, and the examples of a method.",
                ),
                ru=("Методы", "Требования к заголовку, таблице и примерам метода."),
                rules="method-header method-has-rules tables-in-items decision-columns action-does-something examples-table",
            ),
            Group(
                "nested-types",
                block=PARTS,
                en=(
                    "Types and enumerations",
                    "Requirements for writing nested types and lists of values.",
                ),
                ru=(
                    "Типы и перечисления",
                    "Требования к записи вложенных типов и списков значений.",
                ),
                rules="nested-type-items list-property-name",
            ),
            Group(
                "technical",
                block=PARTS,
                en=(
                    "Technical part",
                    "Requirements for the properties and the kind of the document.",
                ),
                ru=(
                    "Техническое соответствие",
                    "Требования к свойствам и виду документа.",
                ),
                rules="known-properties known-kind",
            ),
            Group(
                "tables",
                block=COMMON,
                en=(
                    "Headings and tables",
                    "Requirements for heading levels, columns, and rows of tables.",
                ),
                ru=(
                    "Заголовки и таблицы",
                    "Требования к уровням заголовков, колонкам и строкам таблиц.",
                ),
                rules="heading-levels one-table-per-part text-in-tables field-columns full-rows no-empty-cells",
            ),
            Group(
                "expressions",
                block=COMMON,
                en=(
                    "Conditions and signs",
                    "Requirements for writing conditions, names, and dates in a table cell.",
                ),
                ru=(
                    "Условия и обозначения",
                    "Требования к записи условий, имён и дат в ячейке таблицы.",
                ),
                rules="condition-is-yes-or-no no-calls-in-conditions no-not-before-comparison known-notation capital-names date-format",
            ),
            Group(
                "links",
                block=COMMON,
                en=(
                    "Links",
                    "Requirements for the notation and the address of a link.",
                ),
                ru=("Ссылки", "Требования к записи и адресу ссылки."),
                rules="link-file-exists link-heading-exists linked-heading-is-unique no-html-anchors no-links-to-changes",
            ),
            Group(
                "proposed-changes",
                block=COMMON,
                en=(
                    "Proposed changes",
                    "Requirements for describing a change that is not in the code yet.",
                ),
                ru=(
                    "Предлагаемые изменения",
                    "Требования к описанию изменения, которого ещё нет в коде.",
                ),
                rules="no-work-status change-file-place change-names-its-place change-action change-target-exists"
                " moved-rows-are-removed empty-change-is-removed new-version-file",
            ),
        ],
    ),
    Section(
        "wording",
        en=("Wording", "Requirements for sentences with one meaning."),
        ru=("Формулировки", "Требования к однозначности предложений."),
        groups=[
            Group(
                "quantities",
                en=(
                    "Quantities and generalizations",
                    "Requirements for giving the exact amount.",
                ),
                ru=(
                    "Количество и обобщения",
                    "Требования к указанию точного количества.",
                ),
                rules="each-not-all name-after-each exact-amount no-absolutes",
            ),
            Group(
                "measures",
                en=(
                    "Measures, time, and comparisons",
                    "Requirements for giving the limit, the unit, and the time.",
                ),
                ru=(
                    "Величины, сроки и сравнения",
                    "Требования к указанию границы, единицы измерения и срока.",
                ),
                rules="measure-has-limit range-ends unit-is-named percent-of-what exact-time full-comparison",
            ),
            Group(
                "ambiguous-expressions",
                en=(
                    "Ambiguous expressions",
                    "Requirements for precise names and conditions and for complete lists.",
                ),
                ru=(
                    "Неоднозначные выражения",
                    "Требования к точным названиям и условиям, к полным перечням.",
                ),
                rules="no-vague-words no-escape-clauses closed-list no-pronouns exact-reference",
            ),
            Group(
                "sentence-structure",
                en=(
                    "Sentence structure",
                    "Requirements for the form and length of a sentence.",
                ),
                ru=(
                    "Построение предложений",
                    "Требования к форме и длине предложения.",
                ),
                rules="no-questions length-limit",
            ),
            Group(
                "spelling-and-style",
                en=(
                    "Spelling and style",
                    "Requirements for spelling and complete text.",
                ),
                ru=(
                    "Правописание и стиль",
                    "Требования к правописанию и полноте текста.",
                ),
                rules="no-stubs paired-marks typing-slips spelling impersonal no-double-negation no-history"
                " no-repeats",
            ),
        ],
    ),
    Section(
        "model",
        en=(
            "Domain model",
            "Requirements for describing objects, concepts, and links between objects.",
        ),
        ru=(
            "Модель предметной области",
            "Требования к описанию объектов, понятий и связей между объектами.",
        ),
        groups=[
            Group(
                "definitions",
                en=(
                    "Definitions and purpose",
                    "Requirements for the definition of an object, a type, and a term.",
                ),
                ru=(
                    "Определения и назначение",
                    "Требования к определению объекта, типа и термина.",
                ),
                rules="definition-first definition-says-what type-purpose",
            ),
            Group(
                "terms",
                en=(
                    "Terms and abbreviations",
                    "Requirements for the definition and the use of a term and an abbreviation.",
                ),
                ru=(
                    "Термины и сокращения",
                    "Требования к определению и использованию термина и сокращения.",
                ),
                rules="one-definition term-is-used concept-is-used short-forms-explained",
            ),
            Group(
                "unique-names",
                en=(
                    "Unique names",
                    "Requirements for names: one name stands for one thing.",
                ),
                ru=(
                    "Уникальность имён",
                    "Требования к именам: одно имя обозначает один предмет.",
                ),
                rules="object-once one-type-one-document one-type-one-heading no-repeated-names unique-methods"
                " parameter-not-a-field",
            ),
            Group(
                "object-boundaries",
                en=(
                    "Object boundaries",
                    "Requirements for dividing data and methods between objects.",
                ),
                ru=(
                    "Границы объекта",
                    "Требования к распределению данных и методов между объектами.",
                ),
                rules="own-fields-only nested-type-owner invariant-own-fields link-instead-of-copy"
                " choice-belongs-to-object ready-field",
            ),
            Group(
                "external-objects",
                en=(
                    "External objects",
                    "Requirements for describing systems outside the project.",
                ),
                ru=(
                    "Внешние объекты",
                    "Требования к описанию систем за пределами проекта.",
                ),
                rules="external-folder external-has-method external-only-headers external-properties"
                " external-module-folder",
            ),
            Group(
                "types",
                en=("Data types", "Requirements for giving the type of a value."),
                ru=("Типы данных", "Требования к указанию типа значения."),
                rules="known-types sized-number link-target-exists one-list-once",
            ),
            Group(
                "constraints",
                en=(
                    "Constraints and invariants",
                    "Requirements for limits of fields, checks of method parameters and invariants of a new object.",
                ),
                ru=(
                    "Ограничения и инварианты",
                    "Требования к ограничениям реквизитов, проверке параметров метода и инвариантам нового объекта.",
                ),
                rules="constraint-one-field no-limit-on-parameter true-as-time-goes defaults-keep-invariants",
            ),
            Group(
                "code",
                en=(
                    "Link to the code",
                    "Requirements for naming the code that implements the object.",
                ),
                ru=(
                    "Связь с кодом",
                    "Требования к указанию кода, который реализует объект.",
                ),
                rules="module-is-named module-exists code-in-technical-part",
            ),
        ],
    ),
    Section(
        "behavior",
        en=(
            "System behavior",
            "Requirements for describing the actions of the system and their order.",
        ),
        ru=(
            "Поведение системы",
            "Требования к описанию действий системы и порядка действий.",
        ),
        groups=[
            Group(
                "conditions",
                en=(
                    "Choice by conditions",
                    "Requirements for describing the action for every case.",
                ),
                ru=(
                    "Выбор по условиям",
                    "Требования к описанию действия для каждого случая.",
                ),
                rules="last-row-open empty-value-is-covered no-repeated-rows reachable-row",
            ),
            Group(
                "selection",
                en=(
                    "Selection of one value",
                    "Requirements for the action when a search finds nothing, and for the choice between equal values.",
                ),
                ru=(
                    "Выбор одного значения",
                    "Требования к действию, если поиск не дал результата, и к выбору одного из равных значений.",
                ),
                rules="nothing-found-is-covered tie-is-broken",
            ),
            Group(
                "steps",
                en=("Order of steps", "Requirements for the order of the actions."),
                ru=("Порядок шагов", "Требования к порядку действий."),
                rules="steps-in-order",
            ),
            Group(
                "failures",
                en=(
                    "Failures and compensation",
                    (
                        "Requirements for keeping data unchanged when a method refuses,"
                        " and for compensating completed steps after a failure."
                    ),
                ),
                ru=(
                    "Отказы и компенсации",
                    "Требования к сохранению данных при отказе метода и к компенсации выполненных шагов при сбое.",
                ),
                rules="refusal-changes-nothing refusing-call-first step-undoes-its-changes last-step-no-undo"
                " previous-only-in-undo",
            ),
            Group(
                "termination",
                en=(
                    "Recursion and termination",
                    "Requirements for repeated actions to come to an end.",
                ),
                ru=(
                    "Рекурсия и завершение",
                    "Требования к завершению повторяющихся действий.",
                ),
                rules="rule-ends",
            ),
            Group(
                "life-cycle",
                en=(
                    "Object life cycle",
                    "Requirements for the states of an object and the changes between states.",
                ),
                ru=(
                    "Жизненный цикл объекта",
                    "Требования к состояниям объекта и переходам между состояниями.",
                ),
                rules="first-state state-change-names-its-start state-is-reachable last-state-is-named",
            ),
            Group(
                "special-methods",
                en=(
                    "Special methods",
                    "Requirements for methods that the program calls itself.",
                ),
                ru=(
                    "Специальные методы",
                    "Требования к методам, которые вызывает сама программа.",
                ),
                rules="special-names special-no-parameters special-not-called",
            ),
        ],
    ),
    Section(
        "data",
        en=(
            "Data and calls",
            "Requirements for the source and the use of every value.",
        ),
        ru=(
            "Данные и вызовы",
            "Требования к источнику и использованию каждого значения.",
        ),
        groups=[
            Group(
                "input",
                en=("Input parameters", "Requirements for describing the input data."),
                ru=("Входные параметры", "Требования к описанию входных данных."),
                rules="parameter-is-used typed-parameters required-values condition-on-parameter missing-parameter"
                " parameter-order bad-argument-refused",
            ),
            Group(
                "output",
                en=(
                    "Output data",
                    "Requirements for describing the data that an algorithm or a method returns.",
                ),
                ru=(
                    "Выходные данные",
                    "Требования к описанию данных, которые возвращает алгоритм или метод.",
                ),
                rules="answer-is-given answer-needs-type steps-do-not-answer column-is-used",
            ),
            Group(
                "names",
                en=(
                    "Existence of fields and names",
                    "Requirements for defining fields and names.",
                ),
                ru=(
                    "Существование реквизитов и имён",
                    "Требования к определению реквизитов и имён.",
                ),
                rules="names-exist nested-names-exist known-fields linked-field-exists",
            ),
            Group(
                "value-sources",
                en=(
                    "Sources of values",
                    "Requirements for giving the source of a value.",
                ),
                ru=("Источники значений", "Требования к указанию источника значения."),
                rules="value-source how-to-find condition-source no-early-use one-place-per-column",
            ),
            Group(
                "allowed-values",
                en=(
                    "Allowed values",
                    "Requirements for a value to match its type and constraints.",
                ),
                ru=(
                    "Допустимость значений",
                    "Требования к соответствию значения типу и ограничениям.",
                ),
                rules="value-fits-field answer-fits-header list-property-type default-is-allowed"
                " default-from-own-list number-fits-size same-kind-of-values no-division-by-zero",
            ),
            Group(
                "calls",
                en=(
                    "Calls of algorithms and methods",
                    "Requirements for a call to match the description of the method or the algorithm.",
                ),
                ru=(
                    "Вызов алгоритмов и методов",
                    "Требования к соответствию вызова описанию метода или алгоритма.",
                ),
                rules="known-methods argument-count call-output callers-still-work",
            ),
        ],
    ),
    Section(
        "examples",
        en=(
            "Examples in a specification",
            "Requirements for examples to match the rules.",
        ),
        ru=("Примеры в спецификации", "Требования к соответствию примеров правилам."),
        groups=[
            Group(
                "correctness",
                en=(
                    "Correctness of an example",
                    (
                        "Requirements for the result of a step in an algorithm example"
                        " and for the input data in a method example."
                    ),
                ),
                ru=(
                    "Корректность примера",
                    "Требования к результату шага в примере алгоритма и к входным данным в примере метода.",
                ),
                rules="result-follows-conditions example-hits-its-row example-keeps-limits split-is-declared stable-values",
            ),
            Group(
                "completeness",
                en=(
                    "Completeness of an example",
                    "Requirements for a complete example: it shows every value and every action.",
                ),
                ru=(
                    "Полнота примера",
                    "Требования к полноте примера: пример показывает каждое значение и каждое действие.",
                ),
                rules="own-example result-columns result-is-complete row-numbers example-rule-exists example-input",
            ),
        ],
    ),
]
