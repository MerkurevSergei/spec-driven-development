"""Where a rule stands on the site and in known_rules.ini.

A section is a subject of requirements, not a kind of document: two rules about one mistake stand side by
side even when one is about a text and the other is about an object. The kind is a mark of the rule: `where`.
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
COMMON = ("Rules for every part", "Правила для каждой части документа")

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
                    "Title and description of a document",
                    "Requirements for the title of the document, the file name, and the description.",
                ),
                ru=(
                    "Заголовок и описание документа",
                    "Требования к заголовку документа, имени файла и описанию.",
                ),
                rules="fmt_document-starts-with-title fmt_document-title-matches-file fmt_document-description fmt_document-description-states-purpose",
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
                rules="fmt_data-subsections fmt_field-table-columns fmt_field-links-in-type-column fmt_constraint-starts-with-comparison"
                " fmt_constraint-error-in-quotes fmt_invariant-error-text",
            ),
            Group(
                "methods",
                block=PARTS,
                en=(
                    "Methods",
                    "Requirements for the header, the table, and the examples of a method.",
                ),
                ru=("Методы", "Требования к заголовку, таблице и примерам метода."),
                rules="fmt_method-header-brackets fmt_method-description fmt_method-has-rules fmt_method-items fmt_method-table-columns fmt_action-does-something fmt_method-examples-only",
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
                rules="fmt_type-description fmt_nested-type-has-fields fmt_enum-table-columns fmt_enum-property-name",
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
                rules="fmt_known-properties fmt_known-document-kind",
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
                rules="fmt_required-sections fmt_known-sections fmt_section-order fmt_known-subsections",
            ),
            Group(
                "headings",
                block=COMMON,
                en=(
                    "Headings, descriptions, and empty lines",
                    "Requirements for heading levels, the description under a heading, and empty lines.",
                ),
                ru=(
                    "Заголовки, описания и пустые строки",
                    "Требования к уровням заголовков, описанию под заголовком и пустым строкам.",
                ),
                rules="fmt_heading-levels fmt_section-description fmt_description-fits-heading fmt_description-without-heading fmt_text-in-tables fmt_no-repeated-empty-lines",
            ),
            Group(
                "tables",
                block=COMMON,
                en=(
                    "Tables",
                    "Requirements for the number of tables, their columns, and rows.",
                ),
                ru=(
                    "Таблицы",
                    "Требования к числу таблиц, колонкам и строкам.",
                ),
                rules="fmt_one-table-per-part fmt_table-full-rows fmt_table-no-empty-cells",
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
                rules="fmt_condition-is-yes-or-no fmt_no-calls-in-conditions fmt_no-not-before-comparison fmt_expression-known-notation fmt_capital-names fmt_date-format",
            ),
            Group(
                "links",
                block=COMMON,
                en=(
                    "Links",
                    "Requirements for the notation and the address of a link.",
                ),
                ru=("Ссылки", "Требования к записи и адресу ссылки."),
                rules="fmt_link-file-exists fmt_link-heading-exists fmt_linked-heading-is-unique fmt_no-html-anchors fmt_no-links-to-changes",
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
                rules="fmt_no-work-status fmt_change-in-own-folder fmt_change-names-its-place fmt_change-action fmt_change-target-exists"
                " fmt_change-moved-rows-removed fmt_change-done-removed fmt_change-new-version-folder",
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
                rules="text_each-not-all text_name-after-each text_exact-amount text_no-absolutes",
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
                rules="text_measure-has-limit text_range-ends text_unit-is-named text_percent-of-what text_exact-time text_full-comparison",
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
                rules="text_no-vague-words text_no-escape-clauses text_closed-list text_no-pronouns text_exact-reference",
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
                rules="text_no-questions text_sentence-length",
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
                rules="text_no-stubs text_paired-marks text_typing-slips text_spelling text_impersonal text_no-double-negation text_no-history"
                " text_no-repeats",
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
                "terms",
                en=(
                    "Terms and abbreviations",
                    "Requirements for the definition and the use of a term and an abbreviation.",
                ),
                ru=(
                    "Термины и сокращения",
                    "Требования к определению и использованию термина и сокращения.",
                ),
                rules="model_definition-says-what model_term-defined-once model_term-is-used model_short-forms-explained",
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
                rules="model_object-described-once model_type-one-document model_type-one-heading model_no-repeated-names model_method-names-unique"
                " model_parameter-not-a-field",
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
                rules="model_method-changes-own-object model_nested-type-owner model_invariant-own-fields",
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
                rules="model_external-folder model_external-has-method model_external-no-tables model_external-no-storage"
                " model_external-module-folder",
            ),
            Group(
                "types",
                en=("Data types", "Requirements for giving the type of a value."),
                ru=("Типы данных", "Требования к указанию типа значения."),
                rules="model_known-types model_number-has-size model_type-link-exists model_value-list-once",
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
                rules="model_constraint-one-field model_no-limit-on-parameter model_constraint-true-as-time-goes model_defaults-keep-invariants",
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
                rules="model_module-is-named model_module-exists model_code-in-technical-part",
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
                rules="behavior_last-row-open behavior_empty-value-is-covered behavior_no-repeated-rows behavior_reachable-row",
            ),
            Group(
                "steps",
                en=("Order of steps", "Requirements for the order of the actions."),
                ru=("Порядок шагов", "Требования к порядку действий."),
                rules="behavior_steps-in-order",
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
                rules="behavior_refusal-changes-nothing behavior_refusing-call-first behavior_step-undoes-its-changes behavior_last-step-no-undo"
                " behavior_previous-only-in-undo",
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
                rules="behavior_rule-ends",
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
                rules="behavior_first-state behavior_state-change-names-its-start behavior_state-is-reachable behavior_last-state-is-named",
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
                rules="behavior_special-method-known-name behavior_special-method-no-parameters behavior_special-method-not-called",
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
                rules="data_parameter-is-used data_parameter-has-type data_parameter-bad-value-refused",
            ),
            Group(
                "output",
                en=(
                    "Output data",
                    "Requirements for describing the data that a method returns.",
                ),
                ru=(
                    "Выходные данные",
                    "Требования к описанию данных, которые возвращает метод.",
                ),
                rules="data_answer-is-given data_answer-needs-type data_steps-do-not-answer",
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
                rules="data_names-exist data_known-fields data_linked-field-exists",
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
                rules="data_value-fits-field data_answer-fits-header data_property-value-fits-type data_default-is-allowed"
                " data_default-from-own-list data_number-fits-size data_same-kind-of-values data_no-division-by-zero",
            ),
            Group(
                "calls",
                en=(
                    "Calls of methods",
                    "Requirements for a call to match the description of the method.",
                ),
                ru=(
                    "Вызов методов",
                    "Требования к соответствию вызова описанию метода.",
                ),
                rules="data_called-method-exists data_call-argument-count",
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
                    "Requirements for the input data in a method example.",
                ),
                ru=(
                    "Корректность примера",
                    "Требования к входным данным в примере метода.",
                ),
                rules="example_hits-its-row example_keeps-limits",
            ),
            Group(
                "completeness",
                en=(
                    "Completeness of an example",
                    "Requirements for a complete example: it names an existing rule and gives every input value.",
                ),
                ru=(
                    "Полнота примера",
                    "Требования к полноте примера: пример называет существующее правило и задаёт каждое входное значение.",
                ),
                rules="example_rule-exists example_all-parameters",
            ),
        ],
    ),
]
