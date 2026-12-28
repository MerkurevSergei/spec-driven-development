"""Checks of the data of an object: fields, types, constraints."""

from __future__ import annotations

from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Part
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
    "| Имя | Описание |\n|---|---|\n| Открыта | Ещё не сделана |\n| Закрыта | Сделана, конечное состояние |",
    "| Имя | Описание | Баллы: Число(3) |\n|---|---|---|\n| Открыта | Ещё не сделана | 0 |\n| Закрыта | Сделана, конечное состояние | 5 |",
)
CASE_WITH_LIMIT = CASE.replace(
    CASE_FIELD,
    '| Предмет | О чём запись | [Ссылка."Задача"](Задача.md) | — |\n'
    "| Важность | Чем больше, тем важнее | Число(1) = 3 | — |\n"
    "| Предел | Самая высокая важность записи | Число(1) = 5 | — |\n",
).replace(
    TECHNICAL_HEAD,
    """### Инварианты

| Правило | Условие | Ошибка |
|---|---|---|
| ВажностьВПределах | Важность ≤ Предел | «Запись слишком важная» |

"""
    + TECHNICAL_HEAD,
)
CURRENCIES = [["Рубль", "Россия"], ["Доллар", "США"], ["Евро", "Еврозона"]]
CURRENCY = """### Валюта

\\# В чём считают деньги.

| Имя | Описание |
|---|---|
| Рубль | Россия |
| Доллар | США |
| Евро | Еврозона |

"""
WITH_CURRENCY = TASK.replace(TECHNICAL_HEAD, CURRENCY + TECHNICAL_HEAD)


CHECKS = [
    Check(
        "capital-names",
        en=(
            "A name starts with a capital letter",
            "A name has letters and digits, no spaces, and is the same in the code.",
        ),
        ru=(
            "Имя начинается с заглавной буквы",
            "Имя состоит из букв и цифр без пробелов и совпадает с именем в коде.",
        ),
        example=change(
            good="| Срочная | Срочную",
            bad="| срочная | Срочную",
            underline="срочная",
        ),
    ),
    Check(
        "no-repeated-names",
        en=(
            "Names in a document are not repeated",
            "With two fields “Title” it is not known which one the rule changes.",
        ),
        ru=(
            "Имена в документе не повторяются",
            "Если полей «Название» два, неизвестно, какое из них меняет правило.",
        ),
        example=change(
            good="| Адрес | Куда",
            bad="| Название | Куда",
            underline="Название",
        ),
    ),
    Check(
        "known-types",
        en=(
            "The type is in the list of allowed types",
            "Allowed types: text, number, boolean, date, link and list.",
        ),
        ru=(
            "Тип входит в список допустимых",
            "Допустимы строка, число, булево, дата, ссылка и список.",
        ),
        example=change(
            good="Булево = Ложь",
            bad="Логическое = Ложь",
            underline="Логическое",
        ),
    ),
    Check(
        "sized-number",
        en=("A number has a size", "The size decides how many digits the code stores."),
        ru=("Для числа указан размер", "Размер определяет, сколько цифр хранит код."),
        example=change(
            good="Число(1) = 3",
            bad="Число = 3",
            underline="Число",
        ),
    ),
    Check(
        "link-target-exists",
        en=("A linked type exists", "The specification has no document “Fax”."),
        ru=("Тип по ссылке существует", "Документа «Факс» в спецификации нет."),
        example=change(
            good='[Ссылка."Почта"](Интеграции/Почта.md)',
            bad='[Ссылка."Факс"](Интеграции/Факс.md)',
            underline='Ссылка."Факс"',
        ),
    ),
    Check(
        "type-purpose",
        en=(
            "The description of a type starts with its purpose",
            "The purpose is one line under the name of the type.",
        ),
        ru=(
            "В начале описания типа указано его назначение",
            "Назначение записывают одной строкой под названием типа.",
        ),
        example=change(
            good="\\# Стадии задачи.\n\n",
            bad="",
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
        en=(
            "The columns of a data table follow the standard",
            "The script recognizes a table by the names and the order of its columns.",
        ),
        ru=(
            "Колонки таблицы данных соответствуют стандарту",
            "Скрипт определяет таблицу по названиям и порядку колонок.",
        ),
        example=change(
            good="| Имя | Описание | Тип | Ограничение |",
            bad="| Имя | Описание | Тип | Предел |",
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
            "The document Задача.md already defines this type. A link is needed here.",
        ),
        ru=(
            "Тип определён в одном документе",
            "Тип уже определён в документе Задача.md. Здесь нужна ссылка на него.",
        ),
        example=change(
            good="### ВидДела",
            bad="### СтатусЗадачи",
            underline="СтатусЗадачи",
            base=CASE_WITH_TYPES,
        ),
    ),
    Check(
        "nested-type-items",
        en=(
            "A nested type has the item “Реквизиты” (fields)",
            "The table of fields is in this item, not right under the name of the type.",
        ),
        ru=(
            "Вложенный тип содержит пункт «Реквизиты»",
            "Таблица реквизитов находится в этом пункте, а не сразу под заголовком типа.",
        ),
        example=change(
            good=PART,
            bad="### Часть\n\n\\# Кусок задачи.\n\n"
            + FIELDS
            + "\n|---|---|---|---|\n| Готово | Сколько сделано | Число(3) | — |\n\n",
            underline="| Имя | Описание | Тип | Ограничение |",
            base=WITH_PART,
            shown=(lines("### Часть\n" + FIELDS), lines("### Часть\n#### Реквизиты\n" + FIELDS)),
        ),
    ),
    Check(
        "nested-names-exist",
        en=(
            "Every name in a nested type is defined",
            "The part has the field “Total”. It has no field “Size”.",
        ),
        ru=("Каждое имя во вложенном типе определено", "У части есть поле «Всего». Поля «Размер» нет."),
        example=change(good="Готово ≤ Всего", bad="Готово ≤ Размер", underline="Размер", base=WITH_PART),
        checked=False,
    ),
    Check(
        "nested-type-owner",
        en=(
            "Only its own object refers to a nested type",
            "A part of a task does not exist without the task.",
        ),
        ru=("На вложенный тип ссылается только его объект", "Часть задачи не существует отдельно от задачи."),
        example=change(
            good='[Ссылка."Задача"?](Задача.md)',
            bad='[Ссылка."Часть"?](Задача.md#Часть)',
            underline='[Ссылка."Часть"?](Задача.md#Часть)',
            base=add(CASE_FIELD, '| Предмет | О чём запись | [Ссылка."Задача"?](Задача.md) | — |\n', CASE),
            others=(("Задача.md", WITH_PART),),
        ),
        checked=False,
    ),
    Check(
        "number-fits-size",
        en=("A number does not exceed the declared size", "Число(2) stores two digits."),
        ru=("Число не превышает указанный размер", "Тип Число(2) хранит две цифры."),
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
        en=("The type of a value matches the type of the field", "A number is written to a date field."),
        ru=("Тип значения совпадает с типом поля", "В поле даты записано число."),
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
            "The type of an answer matches the header",
            "The header declares a number, and the row returns text.",
        ),
        ru=(
            "Тип ответа совпадает с типом в заголовке",
            "В заголовке указано число, а строка возвращает текст.",
        ),
        example=change(
            good="| База | N = 0 | — | 1 |", bad="| База | N = 0 | — | «один» |", underline="«один»"
        ),
        checked=False,
    ),
    Check(
        "example-keeps-limits",
        en=("An example keeps the constraints of the object", "The priority cannot be above 5."),
        ru=("Пример соблюдает ограничения объекта", "Приоритет не может быть больше 5."),
        example=change(
            good="| Шаг | {Приоритет: 5} | {N: 5} |",
            bad="| Шаг | {Приоритет: 9} | {N: 5} |",
            underline="{Приоритет: 9}",
            base=TASK.replace("| Шаг | — | {N: 5} |", "| Шаг | {Приоритет: 5} | {N: 5} |"),
        ),
    ),
    Check(
        "one-type-one-heading",
        en=(
            "A type is defined once in a document",
            "The second list replaces the first one without a warning.",
        ),
        ru=("Тип определён в документе один раз", "Второй список заменит первый без предупреждения."),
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
        en=(
            "The value of a property matches the type of the column",
            "The header of the column declares a number.",
        ),
        ru=("Значение свойства соответствует типу колонки", "В заголовке колонки указано число."),
        example=change(
            good="| Закрыта | Сделана, конечное состояние | 5 |",
            bad="| Закрыта | Сделана, конечное состояние | много |",
            underline="много",
            base=STATUS_POINTS,
        ),
        checked=False,
    ),
    Check(
        "list-property-name",
        en=(
            "A property of a value is not named “Тип” (type)",
            "The name is taken: the table of fields has a column “Тип”.",
        ),
        ru=(
            "Свойство значения не называется «Тип»",
            "Название «Тип» занято: так называется колонка реквизитов.",
        ),
        example=change(
            good="Баллы: Число(3)", bad="Тип: Число(3)", underline="Тип: Число(3)", base=STATUS_POINTS
        ),
        checked=False,
    ),
    Check(
        "constraint-starts-with-comparison",
        en=(
            "A constraint starts with a comparison sign",
            "The name of the field is already in the same row.",
        ),
        ru=("Ограничение начинается со знака сравнения", "Имя поля уже указано в той же строке."),
        example=change(
            good="Длина ≥ 1",
            bad="Название ≥ 1",
            underline="Название ≥ 1",
        ),
    ),
    Check(
        "constraint-one-field",
        en=("A constraint is about one field", "A rule about two fields is written as an invariant."),
        ru=("Ограничение относится к одному полю", "Правило о двух полях записывают как инвариант."),
        example=change(
            good="≤ 5 «Приоритет уже наивысший»",
            bad="≤ Срочная",
            underline="≤ Срочная",
        ),
    ),
    Check(
        "default-is-allowed",
        en=("A default value keeps the constraint", "The number 7 breaks the constraint in the same row."),
        ru=("Значение по умолчанию соблюдает ограничение", "Число 7 нарушает ограничение в той же строке."),
        example=change(
            good="Число(1) = 3",
            bad="Число(1) = 7",
            underline="= 7",
        ),
    ),
    Check(
        "invariant-error-text",
        en=(
            "The text of an error is in quotes",
            "A dash can replace the text: then the name of the rule becomes the error.",
        ),
        ru=(
            "Текст ошибки заключён в кавычки",
            "Вместо текста можно поставить тире, тогда ошибкой станет имя правила.",
        ),
        example=change(
            good=INVARIANT,
            bad=INVARIANT[:-3] + "Дата лишняя |",
            underline="Дата лишняя",
        ),
    ),
    Check(
        "limit-text-in-quotes",
        en=(
            "The text of a constraint is in quotes",
            "Without quotes the text reads as a part of the condition.",
        ),
        ru=("Текст ограничения заключён в кавычки", "Без кавычек текст читается как часть условия."),
        example=change(
            good="≤ 5 «Приоритет уже наивысший»",
            bad="≤ 5 Приоритет уже наивысший",
            underline="Приоритет уже наивысший",
        ),
    ),
    Check(
        "no-limit-on-parameter",
        en=("A parameter has no constraint", "A row of the method refuses a wrong value."),
        ru=("Для параметра не указано ограничение", "Недопустимое значение отклоняет строка метода."),
        example=change(
            good="### Факториал(N: Число(3)): Число(10)",
            bad="### Факториал(N: Число(3) ≥ 0): Число(10)",
            underline="≥ 0",
        ),
    ),
    Check(
        "default-from-own-list",
        en=(
            "A default value comes from the list of its type",
            "“Sent” is a status of a letter, not of a task.",
        ),
        ru=(
            "Значение по умолчанию взято из списка своего типа",
            "«Отправлено» — статус письма, а не задачи.",
        ),
        example=change(
            good="= Открыта | — |",
            bad="= Отправлено | — |",
            underline="Отправлено",
            base=WITH_LETTER,
        ),
    ),
    Check(
        "defaults-keep-invariants",
        en=("A new object keeps its invariants", "A new task is closed, but the closing date is missing."),
        ru=("Новый объект соблюдает инварианты", "Новая задача закрыта, но дата закрытия не указана."),
        example=change(
            good="= Открыта | — |",
            bad="= Закрыта | — |",
            underline="Закрыта",
        ),
    ),
    Check(
        "invariant-own-fields",
        en=(
            "An invariant uses only the fields of its own object",
            "A field of another object changes without a check of this invariant.",
        ),
        ru=(
            "Инвариант использует только поля своего объекта",
            "Чужое поле изменят без проверки этого инварианта.",
        ),
        example=change(
            good="| Важность ≤ Предел |",
            bad="| Важность ≤ Предмет.Приоритет |",
            underline="Предмет.Приоритет",
            base=CASE_WITH_LIMIT,
        ),
    ),
    Check(
        "true-as-time-goes",
        en=(
            "A constraint does not break as time goes",
            "Tomorrow today’s date is in the past, and the object breaks its own rule though nothing changed it.",
        ),
        ru=(
            "Ограничение не нарушается со временем",
            "Завтра сегодняшняя дата окажется в прошлом, и объект нарушит своё правило, хотя его никто не менял.",
        ),
        example=change(
            good="| Когда закрыта; пусто, пока открыта | Дата? | ≤ Сейчас |",
            bad="| Когда закрыта; пусто, пока открыта | Дата? | ≥ Сейчас |",
            underline="≥ Сейчас",
            base=TASK.replace("| Дата? | — |", "| Дата? | ≤ Сейчас |"),
        ),
    ),
    Check(
        "one-list-once",
        en=(
            "A list of values is described once",
            "A new value may get into only one of the two lists. Both fields must refer to a common list.",
        ),
        ru=(
            "Список значений описан один раз",
            "Новое значение могут добавить только в один из двух списков. Оба реквизита должны ссылаться на общий список.",
        ),
        example=change(
            good=CURRENCY,
            bad=CURRENCY + CURRENCY.replace("### Валюта", "### ВалютаОплаты"),
            underline="### ВалютаОплаты",
            shown=(
                Part(["### Валюта", "### ВалютаОплаты"], ["Имя", "Описание"], CURRENCIES),
                Part(["### Валюта"], ["Имя", "Описание"], CURRENCIES),
            ),
            base=WITH_CURRENCY,
        ),
    ),
    Check(
        "first-state",
        en=("The initial state is given", "The description does not say whether a new task is open."),
        ru=("Начальное состояние указано", "По описанию неизвестно, открыта ли новая задача."),
        example=change(
            good='[Ссылка."СтатусЗадачи"](#СтатусЗадачи) = Открыта',
            bad='[Ссылка."СтатусЗадачи"](#СтатусЗадачи)',
        ),
    ),
    Check(
        "state-is-reachable",
        en=(
            "Every state is reachable",
            "No method puts the task off: a row is missing, or the state is not needed.",
        ),
        ru=(
            "Каждое состояние достижимо",
            "Ни один метод не откладывает задачу: пропущена строка, или состояние лишнее.",
        ),
        example=change(
            good="| Открыта | Ещё не сделана |\n",
            bad="| Открыта | Ещё не сделана |\n| Отложена | Отложена до следующего месяца |\n",
            underline="Отложена",
        ),
    ),
    Check(
        "last-state-is-named",
        en=(
            "The final state is marked",
            "No transition leaves “Closed”. The description must confirm that this state is final.",
        ),
        ru=(
            "Конечное состояние указано",
            "Из состояния «Закрыта» нет перехода. В описании нужно подтвердить, что оно конечное.",
        ),
        example=change(good="| Сделана, конечное состояние |", bad="| Сделана |", underline="Сделана"),
    ),
]
