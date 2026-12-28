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


@dataclass(frozen=True)
class Section:
    id: str
    en: Words
    ru: Words
    groups: list[Group]


SECTIONS = [
    Section(
        "words",
        en=("Words", "Do two people read a sentence in the same way?"),
        ru=("Слова", "Поймут ли два человека предложение одинаково?"),
        groups=[
            Group(
                "how-many",
                en=("All, many, few", "How many exactly?"),
                ru=("Все, много, мало", "Сколько именно?"),
                rules="each-not-all name-after-each exact-amount no-absolutes",
            ),
            Group(
                "measure-and-time",
                en=("Measure and time", "Where is the limit, and when?"),
                ru=("Мера и срок", "Где граница и когда?"),
                rules="measure-has-limit range-ends unit-is-named percent-of-what exact-time full-comparison",
            ),
            Group(
                "vague-words",
                en=("Vague words", "Can each word be checked?"),
                ru=("Нечёткие слова", "Можно ли проверить каждое слово?"),
                rules="no-vague-words no-escape-clauses closed-list no-open-choice no-pronouns exact-reference",
            ),
            Group(
                "one-thing",
                en=("One thing at a time", "Does a row say one thing?"),
                ru=("Одна мысль", "Говорит ли строка об одном?"),
                rules="one-sentence one-action-per-row one-condition-per-row single-meaning-condition"
                " no-parentheses length-limit",
            ),
            Group(
                "form-of-an-action",
                en=("Form of an action", "Is it clear what to do?"),
                ru=("Форма действия", "Видно ли, что сделать?"),
                rules="condition-first verb-first result-verb say-what-to-do no-reasons no-order-words",
            ),
            Group(
                "clean-text",
                en=("Clean text", "Is anything extra or mistyped?"),
                ru=("Чистый текст", "Нет ли лишнего и описок?"),
                rules="no-stubs paired-marks typing-slips spelling impersonal no-double-negation no-history"
                " no-repeats",
            ),
        ],
    ),
    Section(
        "model",
        en=("Model", "What is there, what is it called, and where are the borders?"),
        ru=("Модель", "Что есть, как называется и где границы?"),
        groups=[
            Group(
                "definitions",
                en=("Definitions", "Does it say what this is?"),
                ru=("Определения", "Сказано ли, что это?"),
                rules="definition-first definition-shape definition-says-what purpose-line type-purpose",
            ),
            Group(
                "terms",
                en=("Terms", "Is each word defined once, and used?"),
                ru=("Термины", "Определено ли слово один раз и нужно ли оно?"),
                rules="one-definition term-is-used known-names concept-is-used short-forms-explained",
            ),
            Group(
                "one-name-one-thing",
                en=("One name, one thing", "Do two things share a name?"),
                ru=("Одно имя — один смысл", "Не названы ли два предмета одинаково?"),
                rules="object-once one-type-one-document one-type-one-heading no-repeated-names unique-methods"
                " parameter-not-a-field unique-names no-duplicates",
            ),
            Group(
                "borders-of-an-object",
                en=("Borders of an object", "Whose data is it, and who changes it?"),
                ru=("Границы объекта", "Чьи это данные и кто их меняет?"),
                rules="own-fields-only nested-type-owner invariant-own-fields link-instead-of-copy"
                " choice-belongs-to-object ready-field",
            ),
            Group(
                "external-systems",
                en=("External systems", "Where does our program end?"),
                ru=("Внешние системы", "Где кончается наша программа?"),
                rules="external-folder external-has-method external-only-headers external-properties"
                " external-module-folder",
            ),
            Group(
                "types",
                en=("Types", "How is a type described?"),
                ru=("Типы", "Как описан тип?"),
                rules="known-types sized-number link-target-exists one-list-once",
            ),
            Group(
                "always-true",
                en=("Always true", "What keeps the data consistent?"),
                ru=("Что всегда верно", "Что держит данные в согласии?"),
                rules="constraint-one-field no-limit-on-parameter defaults-keep-invariants",
            ),
            Group(
                "code",
                en=("Link to the code", "How does a document find its code?"),
                ru=("Связь с кодом", "Как документ находит свой код?"),
                rules="module-is-named module-exists code-in-technical-part",
            ),
        ],
    ),
    Section(
        "behavior",
        en=("Behavior", "What happens in each case, and in which order?"),
        ru=("Поведение", "Что происходит в каждом случае и в каком порядке?"),
        groups=[
            Group(
                "decision",
                en=("Decision", "Is each case described?"),
                ru=("Решение", "Описан ли каждый случай?"),
                rules="remaining-case last-row-open empty-value-is-covered no-repeated-condition no-repeated-rows"
                " one-default-action reachable-row tested-value-exists",
            ),
            Group(
                "choice",
                en=("Choice of one", "Is there exactly one answer?"),
                ru=("Подбор", "Найдётся ли ровно одно значение?"),
                rules="nothing-found-is-covered tie-is-broken",
            ),
            Group(
                "steps",
                en=("Steps", "Is the order clear?"),
                ru=("Шаги", "Ясен ли порядок?"),
                rules="step-numbers steps-in-order no-jumps",
            ),
            Group(
                "failure-and-undo",
                en=("Failure and undo", "What is left when an action fails?"),
                ru=("Сбой и отмена", "Что останется, если действие сорвётся?"),
                rules="refusal-changes-nothing refusing-call-first step-undoes-its-changes last-step-no-undo"
                " previous-only-in-undo",
            ),
            Group(
                "repetition",
                en=("Repetition", "Does it end?"),
                ru=("Повтор", "Кончится ли он?"),
                rules="rule-ends no-self-call",
            ),
            Group(
                "life-cycle",
                en=("Life cycle", "Which states does an object go through?"),
                ru=("Жизненный цикл", "Через какие состояния проходит объект?"),
                rules="first-state state-change-names-its-start state-is-reachable last-state-is-named",
            ),
            Group(
                "special-methods",
                en=("Special methods", "What does the program call itself?"),
                ru=("Специальные методы", "Что программа вызывает сама?"),
                rules="special-names special-no-parameters special-not-called",
            ),
        ],
    ),
    Section(
        "values",
        en=("Values", "Where does a value come from, and where does it go?"),
        ru=("Значения", "Откуда берётся значение и куда идёт?"),
        groups=[
            Group(
                "input",
                en=("Input", "What is needed to start?"),
                ru=("Вход", "Что нужно, чтобы начать?"),
                rules="input-is-used parameter-is-used typed-parameters required-values condition-on-parameter"
                " missing-parameter parameter-order bad-argument-refused",
            ),
            Group(
                "answer",
                en=("Answer", "What comes out at the end?"),
                ru=("Ответ", "Что получится в конце?"),
                rules="output-is-filled answer-is-given answer-needs-type steps-do-not-answer column-is-used",
            ),
            Group(
                "fields",
                en=("Fields", "Is there such a field?"),
                ru=("Поля", "Есть ли такое поле?"),
                rules="names-exist nested-names-exist known-fields known-field linked-field-exists",
            ),
            Group(
                "value-source",
                en=("Where a value comes from", "Can a reader get it?"),
                ru=("Откуда значение", "Можно ли его взять?"),
                rules="value-source how-to-find condition-source no-early-use one-place-per-column",
            ),
            Group(
                "value-fits",
                en=("A value fits", "Is it of the right kind and size?"),
                ru=("Подходит ли значение", "Того ли оно рода и размера?"),
                rules="value-fits-field answer-fits-header list-property-type default-is-allowed"
                " default-from-own-list number-fits-size same-kind-of-values no-division-by-zero",
            ),
            Group(
                "calls",
                en=("Calls", "Is another algorithm or method called correctly?"),
                ru=("Вызовы", "Правильно ли вызван другой алгоритм или метод?"),
                rules="call-not-mention called-exists known-methods call-ready-values call-arguments"
                " argument-count call-output callers-still-work",
            ),
        ],
    ),
    Section(
        "examples",
        en=("Examples", "Does an example agree with the rules?"),
        ru=("Примеры", "Сходится ли пример с правилами?"),
        groups=[
            Group(
                "correct-example",
                en=("Correct example", "Do the rules give this result?"),
                ru=("Верен ли пример", "Получится ли такой результат?"),
                rules="known-values result-follows-conditions example-hits-its-row example-keeps-limits"
                " split-is-declared stable-values",
            ),
            Group(
                "full-example",
                en=("Full example", "Is everything shown?"),
                ru=("Полон ли пример", "Всё ли показано?"),
                rules="own-example result-columns result-is-complete row-numbers example-rows-exist"
                " example-rule-exists example-input",
            ),
        ],
    ),
    Section(
        "notation",
        en=("Notation", "Can a script read the document?"),
        ru=("Запись", "Прочитает ли документ скрипт?"),
        groups=[
            Group(
                "document-parts",
                en=("Document parts", "Is every part here?"),
                ru=("Части документа", "Все ли части на месте?"),
                rules="title-matches-file known-kind known-properties known-sections section-order required-sections"
                " required-parts part-order",
            ),
            Group(
                "headings",
                en=("Headings", "Are the parts nested correctly?"),
                ru=("Заголовки и пункты", "Так ли вложены части?"),
                rules="heading-levels known-subsections one-table-per-part tables-in-items nested-type-items"
                " examples-table",
            ),
            Group(
                "tables",
                en=("Tables", "Is the table correct?"),
                ru=("Таблицы", "Правильна ли таблица?"),
                rules="text-in-tables no-extra-text table-columns field-columns decision-columns full-rows"
                " no-empty-cells",
            ),
            Group(
                "conditions-and-actions",
                en=("Conditions and actions", "Are they written correctly?"),
                ru=("Условие и действие", "Так ли они записаны?"),
                rules="condition-is-yes-or-no no-calls-in-conditions no-not-before-comparison action-does-something"
                " call-shape",
            ),
            Group(
                "signs",
                en=("Signs in a cell", "Is every sign known?"),
                ru=("Знаки в ячейке", "Понятен ли каждый знак?"),
                rules="known-notation capital-names date-format method-header constraint-starts-with-comparison"
                " limit-text-in-quotes invariant-error-text list-property-name",
            ),
            Group(
                "links",
                en=("Links", "Where does a link lead?"),
                ru=("Ссылки", "Куда ведёт ссылка?"),
                rules="link-file-exists link-heading-exists linked-heading-is-unique no-html-anchors"
                " links-in-type-column no-links-to-changes",
            ),
            Group(
                "proposed-changes",
                en=("Proposed changes", "Can a change be moved into the document?"),
                ru=("Предлагаемые изменения", "Можно ли перенести изменение в документ?"),
                rules="change-names-its-place change-action change-target-exists moved-rows-are-removed"
                " empty-change-is-removed",
            ),
        ],
    ),
]
