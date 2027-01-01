"""Where a rule stands on the site and in known_rules.ini.

A section is a subject of requirements, not a kind of document: two rules about one mistake stand side by
side even when one is about a text and the other is about an object. The kind is a mark of the rule: `where`.
"""

from __future__ import annotations

from dataclasses import dataclass

Said = tuple[str, ...]  # title, purpose and the mark of an AI agent that has read them, see own.py


@dataclass(frozen=True)
class Block:
    en: Said
    ru: Said


@dataclass(frozen=True)
class Group:
    """At most 8 rules: a longer list is hard to keep in mind."""

    id: str
    en: Said
    ru: Said
    rules: str  # ids with a space between them
    block: Block | None = None  # the heading above this group and the next ones with the same heading


@dataclass(frozen=True)
class Section:
    id: str
    en: Said
    ru: Said
    groups: list[Group]


# the format: first a document from its first line to the last one, then what is true for every part of it
PARTS = Block(
    en=(
        "Parts of a document",
        "Requirements for the separate parts of a document and for the order of the parts.",
        "8b5472fa4f65",
    ),
    ru=(
        "Части документа",
        "Требования к составу и записи отдельных частей документа и к порядку частей.",
        "19e5b18e935f",
    ),
)
COMMON = Block(
    en=(
        "Rules for every part",
        "Requirements that are the same for every part of a document: for headings, tables, expressions, links, and proposed changes.",
        "0a2208e3bf27",
    ),
    ru=(
        "Правила для каждой части документа",
        "Требования к заголовкам, таблицам, выражениям, ссылкам и предлагаемым изменениям, одинаковые для каждой части документа.",
        "2f38c4f3a1ff",
    ),
)

SECTIONS = [
    Section(
        "format",
        en=(
            "Document format",
            "Requirements for the parts of a document and their notation, by which the scripts read a specification and create tests.",
            "e875267715ea",
        ),
        ru=(
            "Формат документа",
            "Требования к составу и записи документа, по которым скрипты читают спецификацию и создают тесты.",
            "3adfce5a153b",
        ),
        groups=[
            Group(
                "document-start",
                block=PARTS,
                en=(
                    "Title and description of a document",
                    "Requirements for the title of a document, the file name, and the description, which tell the reader what the document is about.",
                    "f701a018b940",
                ),
                ru=(
                    "Заголовок и описание документа",
                    "Требования к заголовку документа, имени файла и описанию, по которым читатель узнаёт предмет документа.",
                    "d302f7076e93",
                ),
                rules="fmt_document-starts-with-title fmt_document-title-matches-file fmt_document-description fmt_document-description-states-purpose",
            ),
            Group(
                "fields",
                block=PARTS,
                en=(
                    "Fields and invariants",
                    "Requirements for writing fields, constraints, and invariants, by which a script checks the values and the errors of an object.",
                    "6ae12fc053ef",
                ),
                ru=(
                    "Реквизиты и инварианты",
                    "Требования к записи реквизитов, ограничений и инвариантов, по которым скрипт проверяет значения и ошибки объекта.",
                    "511cd0ec839f",
                ),
                rules="fmt_data-subsections fmt_field-table-columns fmt_field-links-in-type-column fmt_constraint-starts-with-comparison"
                " fmt_constraint-error-in-quotes fmt_invariant-error-text",
            ),
            Group(
                "methods",
                block=PARTS,
                en=(
                    "Methods",
                    "Requirements for the header, the table, and the examples of a method, from which the generator creates tests.",
                    "19b6a35ac2c9",
                ),
                ru=(
                    "Методы",
                    "Требования к заголовку, таблице и примерам метода, по которым генератор создаёт тесты.",
                    "d2a58bef8955",
                ),
                rules="fmt_method-header-brackets fmt_method-description fmt_method-has-rules fmt_method-items fmt_method-table-columns fmt_action-does-something fmt_method-examples-only",
            ),
            Group(
                "nested-types",
                block=PARTS,
                en=(
                    "Types and enumerations",
                    "Requirements for writing nested types and enumerations, by which a script finds the allowed values of a field.",
                    "2af2e04af93d",
                ),
                ru=(
                    "Типы и перечисления",
                    "Требования к записи вложенных типов и перечислений, по которым скрипт определяет допустимые значения реквизита.",
                    "30db27bb2aba",
                ),
                rules="fmt_type-description fmt_nested-type-has-fields fmt_enum-table-columns fmt_enum-property-name",
            ),
            Group(
                "technical",
                block=PARTS,
                en=(
                    "Technical part",
                    "Requirements for the properties and the kind of a document, which connect the specification with the code.",
                    "a052da4221e0",
                ),
                ru=(
                    "Техническое соответствие",
                    "Требования к свойствам и виду документа, которые связывают спецификацию с кодом.",
                    "6f6786cbc8e2",
                ),
                rules="fmt_known-properties fmt_known-document-kind",
            ),
            Group(
                "sections",
                block=PARTS,
                en=(
                    "Sections",
                    "Requirements for the sections and their order, by which the reader and the script find a part of the document.",
                    "c58ddbc60296",
                ),
                ru=(
                    "Разделы",
                    "Требования к составу и порядку разделов, по которым читатель и скрипт находят каждую часть документа.",
                    "cb5aa886f26c",
                ),
                rules="fmt_required-sections fmt_known-sections fmt_section-order fmt_known-subsections",
            ),
            Group(
                "headings",
                block=COMMON,
                en=(
                    "Headings, descriptions, and empty lines",
                    "Requirements for headings, descriptions, and empty lines, by which the reader sees what each part of a document contains.",
                    "f19daea36828",
                ),
                ru=(
                    "Заголовки, описания и пустые строки",
                    "Требования к заголовкам, описаниям и пустым строкам, по которым читатель определяет содержание каждой части документа.",
                    "a649930feb19",
                ),
                rules="fmt_heading-levels fmt_section-description fmt_description-fits-heading fmt_description-without-heading fmt_text-in-tables fmt_no-repeated-empty-lines",
            ),
            Group(
                "tables",
                block=COMMON,
                en=(
                    "Tables",
                    "Requirements for the number of tables and for filling the rows, which separate a forgotten cell from a value that does not exist.",
                    "2c8136163aba",
                ),
                ru=(
                    "Таблицы",
                    "Требования к числу таблиц и заполнению строк, которые позволяют отличить пропуск ячейки от отсутствия значения.",
                    "e8a2c8644247",
                ),
                rules="fmt_one-table-per-part fmt_table-full-rows fmt_table-no-empty-cells",
            ),
            Group(
                "expressions",
                block=COMMON,
                en=(
                    "Conditions and signs",
                    "Requirements for writing conditions, names, and dates, by which a script evaluates an expression in a table cell.",
                    "286bdee323a3",
                ),
                ru=(
                    "Условия и обозначения",
                    "Требования к записи условий, имён и дат, по которым скрипт вычисляет выражение в ячейке таблицы.",
                    "c948242525dc",
                ),
                rules="fmt_condition-is-yes-or-no fmt_no-calls-in-conditions fmt_no-not-before-comparison fmt_expression-known-notation fmt_capital-names fmt_date-format",
            ),
            Group(
                "links",
                block=COMMON,
                en=(
                    "Links",
                    "Requirements for the notation and the address of a link, which takes the reader to another document or section.",
                    "9960ac60d039",
                ),
                ru=(
                    "Ссылки",
                    "Требования к записи и адресу ссылки, по которой читатель переходит к другому документу или разделу.",
                    "0666ecdb07a7",
                ),
                rules="fmt_link-file-exists fmt_link-heading-exists fmt_linked-heading-is-unique fmt_no-html-anchors fmt_no-links-to-changes",
            ),
            Group(
                "proposed-changes",
                block=COMMON,
                en=(
                    "Proposed changes",
                    "Requirements for describing a change that is not in the code yet, which separate a proposal from the specification in force.",
                    "0beaeef0cc45",
                ),
                ru=(
                    "Предлагаемые изменения",
                    "Требования к описанию изменений, ещё не внесённых в код, по которым читатель отличает предложение от действующей спецификации.",
                    "426993d53d83",
                ),
                rules="fmt_no-work-status fmt_change-in-own-folder fmt_change-names-its-place fmt_change-action fmt_change-target-exists"
                " fmt_change-moved-rows-removed fmt_change-done-removed fmt_change-new-version-folder",
            ),
        ],
    ),
    Section(
        "wording",
        en=(
            "Wording",
            "Requirements for the wording, which give every sentence one meaning.",
            "10c54dc348df",
        ),
        ru=(
            "Формулировки",
            "Требования к формулировкам, при соблюдении которых каждое предложение имеет одно толкование.",
            "27b30685e292",
        ),
        groups=[
            Group(
                "quantities",
                en=(
                    "Quantities and generalizations",
                    "Requirements for naming quantities, by which the reader sees which things a rule is about.",
                    "9faaa1b8d05c",
                ),
                ru=(
                    "Количество и обобщения",
                    "Требования к указанию количества, по которым читатель определяет, к каким предметам относится правило.",
                    "9cb12fafe146",
                ),
                rules="text_each-not-all text_name-after-each text_exact-amount text_no-absolutes",
            ),
            Group(
                "measures",
                en=(
                    "Measures, time, and comparisons",
                    "Requirements for giving the limit, the unit, and the time, which make it possible to check that a rule is met.",
                    "96880483e53b",
                ),
                ru=(
                    "Величины, сроки и сравнения",
                    "Требования к указанию границы, единицы измерения и срока, по которым выполнение правила можно проверить.",
                    "f1dff9b45d20",
                ),
                rules="text_measure-has-limit text_range-ends text_unit-is-named text_percent-of-what text_exact-time text_full-comparison",
            ),
            Group(
                "ambiguous-expressions",
                en=(
                    "Ambiguous expressions",
                    "Requirements for names, conditions, and lists, which keep a text from being read in two ways.",
                    "3632686e9616",
                ),
                ru=(
                    "Неоднозначные выражения",
                    "Требования к названиям, условиям и перечням, которые исключают двойное толкование текста.",
                    "63033c4e6494",
                ),
                rules="text_no-vague-words text_no-escape-clauses text_closed-list text_no-pronouns text_exact-reference",
            ),
            Group(
                "sentence-structure",
                en=(
                    "Sentence structure",
                    "Requirements for the form and the length of a sentence, which make a specification easier to read.",
                    "dc06623e885b",
                ),
                ru=(
                    "Построение предложений",
                    "Требования к форме и длине предложения, которые облегчают чтение спецификации.",
                    "6ddb42f0c9cf",
                ),
                rules="text_no-questions text_sentence-length",
            ),
            Group(
                "spelling-and-style",
                en=(
                    "Spelling and style",
                    "Requirements for spelling and style, which keep out unfinished text and mistakes that change the meaning.",
                    "40baac9c839e",
                ),
                ru=(
                    "Правописание и стиль",
                    "Требования к правописанию и стилю, которые исключают искажение смысла и незаконченный текст.",
                    "335e019d0b33",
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
            "Requirements for describing objects, concepts, and links, which give the people of a project the same understanding of the domain.",
            "ce8deec25ec6",
        ),
        ru=(
            "Модель предметной области",
            "Требования к описанию объектов, понятий и связей, по которым участники проекта одинаково понимают предметную область.",
            "524e4ac062c6",
        ),
        groups=[
            Group(
                "terms",
                en=(
                    "Terms and abbreviations",
                    "Requirements for defining terms and abbreviations, which give a word one meaning in the whole specification.",
                    "de4df5fef522",
                ),
                ru=(
                    "Термины и сокращения",
                    "Требования к определению терминов и сокращений, благодаря которым слово имеет одно и то же значение в каждом документе.",
                    "1adb67850c00",
                ),
                rules="model_definition-says-what model_term-defined-once model_term-is-used model_short-forms-explained",
            ),
            Group(
                "unique-names",
                en=(
                    "Unique names",
                    "Requirements for names, which make one name stand for one thing.",
                    "3841c7933eff",
                ),
                ru=(
                    "Уникальность имён",
                    "Требования к именам, при соблюдении которых одно имя обозначает один предмет.",
                    "398444c1dad0",
                ),
                rules="model_object-described-once model_type-one-document model_type-one-heading model_no-repeated-names model_method-names-unique"
                " model_parameter-not-a-field",
            ),
            Group(
                "object-boundaries",
                en=(
                    "Object boundaries",
                    "Requirements for dividing data and methods, which let only the object itself change its data.",
                    "4f2371600aff",
                ),
                ru=(
                    "Границы объекта",
                    "Требования к распределению данных и методов, при соблюдении которых данные объекта изменяет только сам объект.",
                    "170e0c8f3824",
                ),
                rules="model_method-changes-own-object model_nested-type-owner model_invariant-own-fields",
            ),
            Group(
                "external-objects",
                en=(
                    "External objects",
                    "Requirements for describing systems outside the project, by which the generator replaces external calls in tests.",
                    "c2d789644dd6",
                ),
                ru=(
                    "Внешние объекты",
                    "Требования к описанию систем за пределами проекта, по которым генератор заменяет внешние вызовы в тестах.",
                    "01a1955976d9",
                ),
                rules="model_external-folder model_external-has-method model_external-no-tables model_external-no-storage"
                " model_external-module-folder",
            ),
            Group(
                "types",
                en=(
                    "Data types",
                    "Requirements for giving the type, by which a script checks the values of fields and parameters.",
                    "a37c30b0c76c",
                ),
                ru=(
                    "Типы данных",
                    "Требования к указанию типа, по которому скрипт проверяет значения реквизитов и параметров.",
                    "1639f14ea039",
                ),
                rules="model_known-types model_number-has-size model_type-link-exists model_value-list-once",
            ),
            Group(
                "constraints",
                en=(
                    "Constraints and invariants",
                    "Requirements for constraints and invariants, which define the allowed state of an object after its creation and after a method has run.",
                    "4f5fe36696c0",
                ),
                ru=(
                    "Ограничения и инварианты",
                    "Требования к ограничениям и инвариантам, которые определяют допустимое состояние объекта после создания и после выполнения метода.",
                    "1badbffb51a3",
                ),
                rules="model_constraint-one-field model_no-limit-on-parameter model_constraint-true-as-time-goes model_defaults-keep-invariants",
            ),
            Group(
                "code",
                en=(
                    "Link to the code",
                    "Requirements for naming the code, by which a developer finds the implementation of an object.",
                    "c87ade47f9d7",
                ),
                ru=(
                    "Связь с кодом",
                    "Требования к указанию кода, по которым разработчик находит реализацию объекта.",
                    "d8c4e506f6b8",
                ),
                rules="model_module-is-named model_module-exists model_code-in-technical-part",
            ),
        ],
    ),
    Section(
        "behavior",
        en=(
            "System behavior",
            "Requirements for describing the actions of a system, which make the result of every method known before the code is written.",
            "8dcceb82b2b3",
        ),
        ru=(
            "Поведение системы",
            "Требования к описанию действий системы, по которым результат каждого метода известен до написания кода.",
            "2c110b345c07",
        ),
        groups=[
            Group(
                "conditions",
                en=(
                    "Choice by conditions",
                    "Requirements for choosing an action by conditions, which give every case one result.",
                    "5d965517c1b6",
                ),
                ru=(
                    "Выбор по условиям",
                    "Требования к выбору действия по условиям, при соблюдении которых для каждого случая указан один результат.",
                    "7f14b0e23e33",
                ),
                rules="behavior_last-row-open behavior_empty-value-is-covered behavior_no-repeated-rows behavior_reachable-row",
            ),
            Group(
                "steps",
                en=(
                    "Order of steps",
                    "Requirements for numbering the steps, which sets the order of the actions of a method.",
                    "61e105c076d8",
                ),
                ru=(
                    "Порядок шагов",
                    "Требования к нумерации шагов, по которой определяется порядок действий метода.",
                    "780cc53e3b6e",
                ),
                rules="behavior_steps-in-order",
            ),
            Group(
                "failures",
                en=(
                    "Failures and compensation",
                    "Requirements for refusals and compensation, which keep a refused method from being half done and restore the old field values after a failure.",
                    "fa9d1b8da378",
                ),
                ru=(
                    "Отказы и компенсации",
                    "Требования к отказам и компенсации, которые исключают частичное выполнение метода при отказе и возвращают прежние значения реквизитов после сбоя.",
                    "527913847550",
                ),
                rules="behavior_refusal-changes-nothing behavior_refusing-call-first behavior_step-undoes-its-changes behavior_last-step-no-undo"
                " behavior_previous-only-in-undo",
            ),
            Group(
                "termination",
                en=(
                    "Recursion and termination",
                    "Requirements for repeated actions, which keep a method from running forever.",
                    "a9d93181d859",
                ),
                ru=(
                    "Рекурсия и завершение",
                    "Требования к повторяющимся действиям, которые исключают бесконечное выполнение метода.",
                    "bb470cfa674c",
                ),
                rules="behavior_rule-ends",
            ),
            Group(
                "life-cycle",
                en=(
                    "Object life cycle",
                    "Requirements for the states of an object and the changes between them, by which unreachable states are found and final states are marked.",
                    "af7ee4c0dd79",
                ),
                ru=(
                    "Жизненный цикл объекта",
                    "Требования к состояниям объекта и переходам, по которым находят недостижимые состояния и определяют конечные.",
                    "289f29127bfe",
                ),
                rules="behavior_first-state behavior_state-change-names-its-start behavior_state-is-reachable behavior_last-state-is-named",
            ),
            Group(
                "special-methods",
                en=(
                    "Special methods",
                    "Requirements for special methods, whose names tell the program when to call them.",
                    "f26aabefbc82",
                ),
                ru=(
                    "Специальные методы",
                    "Требования к специальным методам, по именам которых программа определяет момент вызова.",
                    "0c9d08546509",
                ),
                rules="behavior_special-method-known-name behavior_special-method-no-parameters behavior_special-method-not-called",
            ),
        ],
    ),
    Section(
        "data",
        en=(
            "Data and calls",
            "Requirements for data and calls, which make the source and the use of every value known.",
            "2aaf9749cced",
        ),
        ru=(
            "Данные и вызовы",
            "Требования к данным и вызовам, по которым для каждого значения известны источник и назначение.",
            "66b784e2e86b",
        ),
        groups=[
            Group(
                "input",
                en=(
                    "Input parameters",
                    "Requirements for the parameters of a method, which show what data the method accepts and what it refuses.",
                    "3e459dc65085",
                ),
                ru=(
                    "Входные параметры",
                    "Требования к параметрам метода, по которым определяется, какие данные метод принимает, а какие отклоняет.",
                    "8046e492af09",
                ),
                rules="data_parameter-is-used data_parameter-has-type data_parameter-bad-value-refused",
            ),
            Group(
                "output",
                en=(
                    "Output data",
                    "Requirements for the answer of a method, which show the caller what data comes back.",
                    "d6e8d105f394",
                ),
                ru=(
                    "Выходные данные",
                    "Требования к ответу метода, по которым вызывающая сторона определяет, какие данные получит.",
                    "d5a26d4afba2",
                ),
                rules="data_answer-is-given data_answer-needs-type data_steps-do-not-answer",
            ),
            Group(
                "names",
                en=(
                    "Existence of fields and names",
                    "Requirements for defining fields and names, which keep out references to data that does not exist.",
                    "cad74737e1fd",
                ),
                ru=(
                    "Существование реквизитов и имён",
                    "Требования к определению реквизитов и имён, которые исключают ссылку на несуществующие данные.",
                    "8e09f6257d2e",
                ),
                rules="data_names-exist data_known-fields data_linked-field-exists",
            ),
            Group(
                "allowed-values",
                en=(
                    "Allowed values",
                    "Requirements for values, which keep them within their type, their constraint, and the rules of calculation.",
                    "4a8e1d74f17a",
                ),
                ru=(
                    "Допустимость значений",
                    "Требования к значениям, которые исключают нарушение типа, ограничения или правил вычисления.",
                    "779ecd4e15c6",
                ),
                rules="data_value-fits-field data_answer-fits-header data_property-value-fits-type data_default-is-allowed"
                " data_default-from-own-list data_number-fits-size data_same-kind-of-values data_no-division-by-zero",
            ),
            Group(
                "calls",
                en=(
                    "Calls of methods",
                    "Requirements for a call of a method, by which the call is compared with the header of the method.",
                    "294a8285b544",
                ),
                ru=(
                    "Вызов методов",
                    "Требования к вызову метода, по которым вызов сверяют с заголовком метода.",
                    "eee4d40ebe7e",
                ),
                rules="data_called-method-exists data_call-argument-count",
            ),
        ],
    ),
    Section(
        "examples",
        en=(
            "Examples in a specification",
            "Requirements for the examples by which a person and a script check the rules of a method.",
            "d16199465f1f",
        ),
        ru=(
            "Примеры в спецификации",
            "Требования к примерам, по которым человек и скрипт проверяют правила метода.",
            "716473669ccc",
        ),
        groups=[
            Group(
                "correctness",
                en=(
                    "Correctness of an example",
                    "Requirements for the input data of an example, which make the example check the rule that it names.",
                    "7bba756d26ef",
                ),
                ru=(
                    "Корректность примера",
                    "Требования к входным данным примера, при соблюдении которых пример проверяет указанное правило.",
                    "7e6eb8be6040",
                ),
                rules="example_hits-its-row example_keeps-limits",
            ),
            Group(
                "completeness",
                en=(
                    "Completeness of an example",
                    "Requirements for the completeness of an example, which make it possible to run the example as a test.",
                    "5d506bc3b454",
                ),
                ru=(
                    "Полнота примера",
                    "Требования к полноте примера, при соблюдении которых пример можно выполнить как тест.",
                    "3dc317bfebcb",
                ),
                rules="example_rule-exists example_all-parameters",
            ),
        ],
    ),
]
