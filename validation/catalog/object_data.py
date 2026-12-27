"""Checks of the data of an object: fields, types, constraints."""

from __future__ import annotations

from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Group, Part
from validation.catalog.object_example import (
    CASE,
    FIELDS,
    PART,
    TECHNICAL_HEAD,
    WITH_PART,
    add,
    change,
    lines,
)

LINES = TASK.split("\n")
INVARIANT = next(line for line in LINES if line.startswith("| ДатаТолькоУЗакрытой"))


LETTER = """### СтатусПисьма

\\# Стадии письма.

| Имя | Описание |
|---|---|
| Отправлено | Письмо ушло |
| Доставлено | Письмо пришло |

"""
WITH_LETTER = TASK.replace("### СтатусЗадачи\n", LETTER + "### СтатусЗадачи\n")
CASE_TYPES = "## Типы и перечисления\n\n### ВидДела\n\n\\# Какие бывают дела.\n\n| Имя | Описание |\n|---|---|\n| Личное | Своё дело |\n\n"
CASE_WITH_TYPES = CASE.replace(TECHNICAL_HEAD, CASE_TYPES + TECHNICAL_HEAD)
CASE_FIELD = "| Текст | Что записано | Строка(100) | — |\n"
STATUS_POINTS = TASK.replace(
    "| Имя | Описание |\n|---|---|\n| Открыта | Ещё не сделана |\n| Закрыта | Сделана |",
    "| Имя | Описание | Баллы: Число(3) |\n|---|---|---|\n| Открыта | Ещё не сделана | 0 |\n| Закрыта | Сделана | 5 |",
)


GROUPS = [
    Group(
        "fields-and-types",
        en=("Fields and types", "What does the object store?"),
        ru=("Поля и типы", "Что хранит объект?"),
        checks=[
            Check(
                "capital-names",
                en=(
                    "Names start with a capital letter",
                    "Letters and digits, no spaces. The same name is used in the code.",
                ),
                ru=(
                    "Имена начинаются с заглавной буквы",
                    "Буквы и цифры без пробелов. То же имя стоит в коде.",
                ),
                example=change(
                    good="| Срочная | Срочную",
                    bad="| срочная | Срочную",
                    script_says="с заглавной буквы",
                    underline="срочная",
                ),
            ),
            Check(
                "no-repeated-names",
                en=("A name is used once", "Two fields called “Title”: which one does the rule change?"),
                ru=("Имя встречается один раз", "Два поля «Название»: какое из них меняет правило?"),
                example=change(
                    good="| Адрес | Куда",
                    bad="| Название | Куда",
                    script_says="повторяется",
                    underline="Название",
                ),
            ),
            Check(
                "known-types",
                en=(
                    "Only known types are used",
                    "Text, number, boolean, date, link and list. “Logical” is not in the list.",
                ),
                ru=(
                    "Типы только известные",
                    "Строка, число, булево, дата, ссылка и список. «Логического» среди них нет.",
                ),
                example=change(
                    good="Булево = Ложь",
                    bad="Логическое = Ложь",
                    script_says="неизвестный тип",
                    underline="Логическое",
                ),
            ),
            Check(
                "sized-number",
                en=("A number has a size", "How many digits? The size decides what the code must store."),
                ru=("У числа есть размер", "Сколько цифр? От размера зависит, что должен хранить код."),
                example=change(
                    good="Число(1) = 3",
                    bad="Число = 3",
                    script_says="неизвестный тип «Число»",
                    underline="Число",
                ),
            ),
            Check(
                "link-target-exists",
                en=("A linked type exists", "There is no document “Fax”."),
                ru=("Тип по ссылке существует", "Документа «Факс» нет."),
                example=change(
                    good='[Ссылка."Почта"](Интеграции/Почта.md)',
                    bad='[Ссылка."Факс"](Интеграции/Факс.md)',
                    script_says="неизвестный тип",
                    underline='Ссылка."Факс"',
                ),
            ),
            Check(
                "type-purpose",
                en=("A type starts with its purpose", "One comment line under the name of the type."),
                ru=("Тип начинается с назначения", "Одна строка под названием типа."),
                example=change(
                    good="\\# Стадии задачи.\n\n",
                    bad="",
                    script_says="комментарий о назначении",
                    shown=(
                        Part(["### СтатусЗадачи"], ["Имя", "Описание"], [["Открыта", "Ещё не сделана"]]),
                        Part(
                            ["### СтатусЗадачи", "# Стадии задачи."],
                            ["Имя", "Описание"],
                            [["Открыта", "Ещё не сделана"]],
                        ),
                    ),
                ),
            ),
            Check(
                "field-columns",
                en=("A table of fields has four columns", "Name, description, type, limit."),
                ru=("У таблицы реквизитов четыре колонки", "Имя, описание, тип, ограничение."),
                example=change(
                    good="| Имя | Описание | Тип | Ограничение |",
                    bad="| Имя | Описание | Тип | Предел |",
                    script_says="нет таблицы Имя",
                    underline="Предел",
                    shown=(
                        Part(head=["Имя", "Описание", "Тип", "Предел"]),
                        Part(head=["Имя", "Описание", "Тип", "Ограничение"]),
                    ),
                ),
            ),
            Check(
                "one-type-one-document",
                en=(
                    "A type is defined in one document",
                    "The document Задача.md already has this type. Link to it.",
                ),
                ru=(
                    "Тип определён в одном документе",
                    "В Задача.md такой тип уже есть. Поставьте на него ссылку.",
                ),
                example=change(
                    good="### ВидДела",
                    bad="### СтатусЗадачи",
                    script_says="уже определён",
                    underline="СтатусЗадачи",
                    base=CASE_WITH_TYPES,
                ),
            ),
        ],
    ),
    Group(
        "types-and-values",
        en=("Types and values", "Does every value fit its type?"),
        ru=("Типы и значения", "Подходит ли каждое значение своему типу?"),
        checks=[
            Check(
                "nested-type-items",
                en=(
                    "A nested type has the item “Fields”",
                    "Its table stands in an item, as in the object itself.",
                ),
                ru=(
                    "У вложенного типа есть пункт «Реквизиты»",
                    "Его таблица стоит в пункте, как и у самого объекта.",
                ),
                example=change(
                    good=PART,
                    bad="### Часть\n\n\\# Кусок задачи.\n\n"
                    + FIELDS
                    + "\n|---|---|---|---|\n| Готово | Сколько сделано | Число(3) | — |\n\n",
                    script_says="у вложенного типа реквизиты",
                    underline="| Имя | Описание | Тип | Ограничение |",
                    base=WITH_PART,
                    shown=(lines("### Часть\n" + FIELDS), lines("### Часть\n#### Реквизиты\n" + FIELDS)),
                ),
            ),
            Check(
                "nested-names-exist",
                en=("Names inside a nested type exist", "The part has “Total”, not “Size”."),
                ru=("Имена внутри вложенного типа существуют", "У части есть «Всего», а не «Размер»."),
                example=change(
                    good="Готово ≤ Всего", bad="Готово ≤ Размер", underline="Размер", base=WITH_PART
                ),
                checked=False,
            ),
            Check(
                "nested-type-owner",
                en=(
                    "Only the owner refers to its nested type",
                    "A part of a task means nothing without the task.",
                ),
                ru=("На вложенный тип ссылается только хозяин", "Часть задачи без задачи ничего не значит."),
                example=change(
                    good='[Ссылка."Задача"?](Задача.md)',
                    bad='[Ссылка."Часть"?](Задача.md#Часть)',
                    underline='[Ссылка."Часть"?](Задача.md#Часть)',
                    base=add(
                        CASE_FIELD, '| Предмет | О чём запись | [Ссылка."Задача"?](Задача.md) | — |\n', CASE
                    ),
                    others=(("Задача.md", WITH_PART),),
                ),
                checked=False,
            ),
            Check(
                "number-fits-size",
                en=("A number fits its size", "Число(2) holds two digits."),
                ru=("Число помещается в свой размер", "Число(2) — это две цифры."),
                example=change(
                    good="Число(2) = 50",
                    bad="Число(2) = 500",
                    underline="500",
                    base=add(CASE_FIELD, "| Оценка | Сколько баллов | Число(2) = 50 | — |\n", CASE),
                ),
                checked=False,
            ),
            Check(
                "value-fits-field",
                en=("A field gets a value of its type", "The closing date is a day, not a number."),
                ru=("Поле получает значение своего типа", "Дата закрытия — это день, а не число."),
                example=change(
                    good="ДатаЗакрытия := Сейчас |",
                    bad="ДатаЗакрытия := 5 |",
                    underline="ДатаЗакрытия := 5",
                ),
                checked=False,
            ),
            Check(
                "answer-fits-header",
                en=(
                    "The answer has the promised type",
                    "The header promises a number, and the row gives text.",
                ),
                ru=("Ответ того типа, который обещан", "Заголовок обещает число, а строка даёт текст."),
                example=change(
                    good="| База | N = 0 | — | 1 |", bad="| База | N = 0 | — | «один» |", underline="«один»"
                ),
                checked=False,
            ),
        ],
    ),
    Group(
        "value-lists",
        en=("Lists of values", "Is every list of values clear?"),
        ru=("Списки значений", "Понятен ли каждый список значений?"),
        checks=[
            Check(
                "one-type-one-heading",
                en=(
                    "A type is defined once in the document",
                    "The second list silently replaces the first one.",
                ),
                ru=("Тип определён в документе один раз", "Второй список молча заменит первый."),
                example=change(
                    good="### СтатусПисьма",
                    bad="### СтатусЗадачи",
                    underline="СтатусЗадачи",
                    base=WITH_LETTER,
                    shown=(
                        lines(
                            "### СтатусЗадачи\n| Отправлено | Письмо ушло |\n### СтатусЗадачи\n| Открыта | Ещё не сделана |"
                        ),
                        lines(
                            "### СтатусПисьма\n| Отправлено | Письмо ушло |\n### СтатусЗадачи\n| Открыта | Ещё не сделана |"
                        ),
                    ),
                ),
                checked=False,
            ),
            Check(
                "list-property-type",
                en=("A property of a list value fits its type", "The column promises a number."),
                ru=("Свойство значения подходит под свой тип", "Колонка обещает число."),
                example=change(
                    good="| Закрыта | Сделана | 5 |",
                    bad="| Закрыта | Сделана | много |",
                    underline="много",
                    base=STATUS_POINTS,
                ),
                checked=False,
            ),
            Check(
                "list-property-name",
                en=("A property is not named Тип", "The word is taken: the table of fields has this column."),
                ru=("Свойство не называется «Тип»", "Слово занято: такая колонка есть в таблице реквизитов."),
                example=change(
                    good="Баллы: Число(3)", bad="Тип: Число(3)", underline="Тип: Число(3)", base=STATUS_POINTS
                ),
                checked=False,
            ),
        ],
    ),
    Group(
        "limits",
        en=("Limits and defaults", "Which values are allowed?"),
        ru=("Ограничения", "Какие значения разрешены?"),
        checks=[
            Check(
                "constraint-starts-with-comparison",
                en=("A constraint starts with a comparison", "The field name is already in the row."),
                ru=("Ограничение начинается со сравнения", "Имя поля уже стоит в этой строке."),
                example=change(
                    good="Длина ≥ 1",
                    bad="Название ≥ 1",
                    script_says="начинается со сравнения",
                    underline="Название ≥ 1",
                ),
            ),
            Check(
                "constraint-one-field",
                en=("A constraint is about one field", "A rule about two fields is an invariant."),
                ru=("Ограничение говорит об одном поле", "Правило о двух полях — это инвариант."),
                example=change(
                    good="≤ 5 «Приоритет уже наивысший»",
                    bad="≤ Срочная",
                    script_says="упомянут реквизит",
                    underline="≤ Срочная",
                ),
            ),
            Check(
                "default-is-allowed",
                en=("The default value is allowed", "The default 7 breaks the constraint of the same row."),
                ru=("Значение по умолчанию разрешено", "Число 7 нарушает ограничение в той же строке."),
                example=change(
                    good="Число(1) = 3",
                    bad="Число(1) = 7",
                    script_says="нарушает ограничение",
                    underline="= 7",
                ),
            ),
            Check(
                "invariant-error-text",
                en=("An error text is in quotes", "Or a dash: then the name of the rule is the text."),
                ru=("Текст ошибки стоит в кавычках", "Или тире: тогда текстом станет имя правила."),
                example=change(
                    good=INVARIANT,
                    bad=INVARIANT[:-3] + "Дата лишняя |",
                    script_says="в колонке Ошибка",
                    underline="Дата лишняя",
                ),
            ),
            Check(
                "limit-text-in-quotes",
                en=(
                    "The text of a limit stands in quotes",
                    "Without quotes the text looks like a part of the condition.",
                ),
                ru=("Текст ограничения стоит в кавычках", "Без кавычек текст похож на продолжение условия."),
                example=change(
                    good="≤ 5 «Приоритет уже наивысший»",
                    bad="≤ 5 Приоритет уже наивысший",
                    script_says="лишнее",
                    underline="Приоритет уже наивысший",
                ),
            ),
            Check(
                "no-limit-on-parameter",
                en=("A parameter has no limit", "A wrong value is refused by a row of the method."),
                ru=("У параметра нет ограничения", "Плохое значение отсекает строка метода."),
                example=change(
                    good="### Факториал(N: Число(3)): Число(10)",
                    bad="### Факториал(N: Число(3) ≥ 0): Число(10)",
                    script_says="неизвестный тип",
                    underline="≥ 0",
                ),
            ),
            Check(
                "default-from-own-list",
                en=(
                    "A default value comes from its own list",
                    "“Sent” is a status of a letter, not of a task.",
                ),
                ru=("Значение по умолчанию из своего списка", "«Отправлено» — статус письма, а не задачи."),
                example=change(
                    good="= Открыта | — |",
                    bad="= Отправлено | — |",
                    script_says="нет в перечислении",
                    underline="Отправлено",
                    base=WITH_LETTER,
                ),
            ),
            Check(
                "defaults-keep-invariants",
                en=("A new object keeps its invariants", "A new task is closed, but has no closing date."),
                ru=("Новый объект не нарушает инварианты", "Новая задача закрыта, а даты закрытия нет."),
                example=change(
                    good="= Открыта | — |",
                    bad="= Закрыта | — |",
                    script_says="нарушают инвариант",
                    underline="Закрыта",
                ),
            ),
        ],
    ),
]
