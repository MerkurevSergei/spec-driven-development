"""Checks of the methods of an object. Some mistakes show only when the cases are picked."""

from __future__ import annotations

from dataclasses import replace

from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Part
from validation.catalog.object_example import (
    CASE,
    DECISIONS,
    add,
    change,
    decisions,
    lines,
)

CLOSE_HEAD = (
    "Отметить задачу выполненной и записать дату закрытия.\n\n| Правило | Условие | Действия | Ответ |"
)


WITH_PARAMETER = (
    TASK.replace("### ПовыситьПриоритет()", "### ПовыситьПриоритет(На: Число(1))")
    .replace("Приоритет := Приоритет + 1", "Приоритет := Приоритет + На")
    .replace("Повысить приоритет на 1.", "Повысить приоритет на заданное число.")
)
RAISE_TITLE = "### ПовыситьПриоритет(На: Число(1))"
START = """### ПриСоздании()

Новая задача получает приоритет 2.

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Начало | — | Приоритет := 2 | — |

"""
WITH_START = TASK.replace("### Закрыть()\n", START + "### Закрыть()\n")
CASE_METHODS = """## Методы

### Закончить()

Закрыть задачу, о которой сделана запись.

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Конец | — | Предмет.Закрыть() | — |

"""
CASE_ABOUT_TASK = CASE.replace(
    "| Текст | Что записано | Строка(100) | — |\n",
    '| Предмет | О чём запись | [Ссылка."Задача"](Задача.md) | — |\n',
).replace("## Техническое соответствие", CASE_METHODS + "## Техническое соответствие")


CLOSED = "| ЗакрытиеЗакрытой | Статус ≠ Открыта | — | Ошибка «Задача уже закрыта» |"
CLOSING = "| Закрытие | — | Статус := Закрыта; ДатаЗакрытия := Сейчас | — |"
BAD_NUMBER = "| ПлохойШаг | На < 1 | — | Ошибка «Приоритет повышают на 1 или больше» |"
RAISE = "| Повышение | — | Приоритет := Приоритет + 1 | — |"
RAISE_BY = "| Повышение | — | Приоритет := Приоритет + На | — |"
WITH_GUARD = WITH_PARAMETER.replace(RAISE_BY, f"{BAD_NUMBER}\n{RAISE_BY}")
BY_NUMBER = WITH_GUARD[WITH_GUARD.index(RAISE_TITLE) : WITH_GUARD.index("+ На |") + len("+ На")]
DIVISION = "| Повышение | — | Приоритет := 6 / (Приоритет - 3) | — |"
NO_DIVISOR = "| НулевойДелитель | Приоритет = 3 | — | Ошибка «Делитель равен нулю» |"
HIGHEST = "| Наивысший | Приоритет = 5 | — | Ошибка «Приоритет уже наивысший» |"
RAISE_AND_ANSWER = "| Повышение | — | Приоритет := Приоритет + 1 | Приоритет |"
RAISE_AND_WRITE = (
    "| Повышение | — | Почта.Отправить(Адрес, «Задача важнее»); Приоритет := Приоритет + 1 | — |"
)
WITH_LETTER = TASK.replace(RAISE, f"{HIGHEST}\n{RAISE_AND_WRITE}")
NO_TERM = "| БезСрока | Срок = null | — | Ошибка «У задачи нет срока» |"
LATE = "| Опоздание | Срок < Сейчас | — | Истина |"
IN_TIME = "| ЕщёЕстьВремя | — | — | Ложь |"
WITH_TERM = add("«Приоритет уже наивысший» |\n", "| Срок | Когда закончить | Дата? | — |\n").replace(
    "### ПовыситьПриоритет()",
    f"### Опоздала(): Булево\n\nСказать, прошёл ли срок.\n\n{DECISIONS}\n|---|---|---|---|\n{NO_TERM}\n{LATE}\n{IN_TIME}\n\n"
    "### ПовыситьПриоритет()",
)
CASE_IS_FINISHED = CASE_ABOUT_TASK.replace(
    '[Ссылка."Задача"](Задача.md) | — |\n',
    '[Ссылка."Задача"](Задача.md) | — |\n| Закончено | Есть ли ещё работа | Булево = Ложь | — |\n',
).replace("Предмет.Закрыть()", "Предмет.Закрыть(); Закончено := Истина")


CHECKS = [
    Check(
        "fmt_method-header-brackets",
        en=(
            "A method header has brackets",
            "A method without parameters needs them too.",
        ),
        ru=(
            "В заголовке метода есть скобки",
            "Скобки обязательны и для метода без параметров.",
        ),
        example=change(
            good="### Закрыть()",
            bad="### Закрыть",
            underline="### Закрыть",
        ),
    ),
    Check(
        "data_parameter-has-type",
        en=(
            "Every parameter has a type",
            "The generator uses the type to choose values for the tests.",
        ),
        ru=(
            "Для каждого параметра указан тип",
            "По типу генератор выбирает значения для тестов.",
        ),
        example=change(
            good="Факториал(N: Число(3)): Число(10)",
            bad="Факториал(N): Число(10)",
            underline="(N)",
        ),
    ),
    Check(
        "data_parameter-is-used",
        en=(
            "Every parameter of a method is used",
            "No row uses the parameter “By”: it is not needed, or a rule is missing.",
        ),
        ru=(
            "Каждый параметр метода используется",
            "Параметр «На» не использует ни одна строка. Параметр лишний, или пропущено правило.",
        ),
        example=change(
            good="### ПовыситьПриоритет()",
            bad="### ПовыситьПриоритет(На: Число(1))",
            underline="На: Число(1)",
        ),
    ),
    Check(
        "model_method-names-unique",
        en=(
            "The name of a method is not repeated in a document",
            "Two methods with the name “Close” are an error even when their parameters are different.",
        ),
        ru=(
            "Имя метода в документе не повторяется",
            "Два метода с именем «Закрыть» — ошибка, даже если параметры методов различаются.",
        ),
        example=change(
            good="### ПовыситьПриоритет()",
            bad="### Закрыть()",
            underline="### Закрыть()",
        ),
    ),
    Check(
        "fmt_method-table-columns",
        en=(
            "The columns of a method table follow the standard",
            "The names and the order of the columns tell what the table is.",
        ),
        ru=(
            "Колонки таблицы метода соответствуют стандарту",
            "Назначение таблицы определяют названия и порядок колонок.",
        ),
        example=change(
            good=CLOSE_HEAD,
            bad=CLOSE_HEAD.replace("Условие", "Когда"),
            underline="Когда",
            shown=(
                Part(head=["Правило", "Когда", "Действия", "Ответ"]),
                Part(head=["Правило", "Условие", "Действия", "Ответ"]),
            ),
        ),
    ),
    Check(
        "model_parameter-not-a-field",
        en=(
            "A parameter and a field have different names",
            "A parameter hides a field with the same name, and the row can no longer use the field.",
        ),
        ru=(
            "Имена параметра и реквизита различаются",
            "Параметр скрывает реквизит с тем же именем, и строка уже не может использовать реквизит.",
        ),
        example=change(
            good=BY_NUMBER,
            bad=BY_NUMBER.replace("На: ", "Приоритет: ")
            .replace("На < 1", "Приоритет < 1")
            .replace("+ На", "+ Приоритет"),
            shown=(
                lines("### ПовыситьПриоритет(Приоритет: Число(1))"),
                lines(RAISE_TITLE),
            ),
            underline="Приоритет: Число(1)",
            base=WITH_GUARD,
        ),
    ),
    Check(
        "data_answer-needs-type",
        en=(
            "The type of the answer is in the method header",
            "The row returns a number, but the header has no type.",
        ),
        ru=(
            "Тип ответа указан в заголовке метода",
            "Строка возвращает число, но в заголовке типа нет.",
        ),
        example=change(
            good="### ПовыситьПриоритет(): Число(1)",
            bad="### ПовыситьПриоритет()",
            underline="### ПовыситьПриоритет()",
            base=TASK.replace("### ПовыситьПриоритет()", "### ПовыситьПриоритет(): Число(1)").replace(
                RAISE, RAISE_AND_ANSWER
            ),
            shown=(
                replace(decisions(RAISE_AND_ANSWER), text=["### ПовыситьПриоритет()"]),
                replace(
                    decisions(RAISE_AND_ANSWER),
                    text=["### ПовыситьПриоритет(): Число(1)"],
                ),
            ),
        ),
    ),
    Check(
        "data_steps-do-not-answer",
        en=(
            "A method with steps returns no answer",
            "The table of steps has no column for an answer.",
        ),
        ru=(
            "Метод с шагами не возвращает ответ",
            "В таблице шагов нет колонки для ответа.",
        ),
        example=change(
            good="### Выполнить()",
            bad="### Выполнить(): Булево",
            underline="Булево",
        ),
    ),
    Check(
        "behavior_last-row-open",
        en=(
            "The last row of a decision table has no condition",
            "The last row runs when no row above has run.",
        ),
        ru=(
            "Последняя строка таблицы решений не содержит условия",
            "Последняя строка срабатывает, если не сработала ни одна строка выше.",
        ),
        example=change(
            good="| Закрытие | — |",
            bad="| Закрытие | Статус = Открыта |",
            underline="Статус = Открыта",
        ),
    ),
    Check(
        "data_answer-is-given",
        en=(
            "Every row of a method with an answer type returns a value or an error",
            "The header declares a number, but the row has no answer.",
        ),
        ru=(
            "Каждая строка метода с типом ответа возвращает значение или ошибку",
            "В заголовке указано число, но ответа в строке нет.",
        ),
        example=change(
            good="| База | N = 0 | — | 1 |",
            bad="| База | N = 0 | — | — |",
            underline="",
        ),
    ),
    Check(
        "behavior_steps-in-order",
        en=(
            "Steps are numbered in a row from 1",
            "Step 2 was deleted, or the number is wrong.",
        ),
        ru=(
            "Шаги пронумерованы подряд, начиная с 1",
            "Шаг 2 удалён, или в номере ошибка.",
        ),
        example=change(
            good="| Уведомить | 2 |",
            bad="| Уведомить | 3 |",
            underline="3",
        ),
    ),
    Check(
        "behavior_last-step-no-undo",
        en=(
            "The last step has no compensation",
            "There is no step after it that can fail.",
        ),
        ru=(
            "У последнего шага нет компенсации",
            "После последнего шага нет шага, который может завершиться сбоем.",
        ),
        example=change(
            good="Название) | — |",
            bad="Название) | Статус := Открыта |",
            underline="Статус := Открыта",
        ),
    ),
    Check(
        "example_rule-exists",
        en=(
            "An example belongs to an existing rule",
            "The method has no rule “Multiplication”.",
        ),
        ru=(
            "Пример относится к существующему правилу",
            "В методе нет правила «Умножение».",
        ),
        example=change(
            good="| Шаг | — | {N: 5} |",
            bad="| Умножение | — | {N: 5} |",
            underline="Умножение",
        ),
    ),
    Check(
        "example_all-parameters",
        en=(
            "An example gives all parameters of the method",
            "The example and the method header have the same parameters. The method has the parameter N, not M.",
        ),
        ru=(
            "В примере указан каждый параметр метода",
            "Набор параметров в примере совпадает с заголовком метода. У метода параметр N, а не M.",
        ),
        example=change(
            good="{N: 5}",
            bad="{M: 5}",
            underline="M",
        ),
    ),
    Check(
        "behavior_previous-only-in-undo",
        en=(
            "“Прежнее” (previous) is used only in a compensation",
            "The previous value is needed only to undo a step.",
        ),
        ru=(
            "«Прежнее» используется только в компенсации",
            "Прежнее значение используют только для отмены шага.",
        ),
        example=change(
            good="Статус := Закрыта; ДатаЗакрытия := Сейчас",
            bad="Статус := Прежнее(Статус); ДатаЗакрытия := Сейчас",
            underline="Прежнее(Статус)",
        ),
    ),
    Check(
        "example_hits-its-row",
        en=(
            "The example runs the row that it names",
            "The row “Base” runs when N = 0. With N = 5 the row “Step” runs.",
        ),
        ru=(
            "В примере срабатывает указанная строка",
            "Строка «База» срабатывает при N = 0. При N = 5 срабатывает строка «Шаг».",
        ),
        example=change(good="| Шаг | — | {N: 5} |", bad="| База | — | {N: 5} |", underline="База"),
        checked=False,
    ),
    Check(
        "data_known-fields",
        en=(
            "The field of the object exists",
            "The object has the field “Status”. It has no field “State”.",
        ),
        ru=(
            "Реквизит объекта существует",
            "У объекта есть реквизит «Статус». Реквизита «Состояние» нет.",
        ),
        example=change(
            good="| Закрытие | — | Статус := Закрыта;",
            bad="| Закрытие | — | Состояние := Закрыта;",
            underline="Состояние",
        ),
    ),
    Check(
        "data_names-exist",
        en=(
            "Every name is defined",
            "The method has the parameter N. The name M is not defined.",
        ),
        ru=("Каждое имя определено", "У метода есть параметр N. Имя M не определено."),
        example=change(
            good="| База | N = 0 |",
            bad="| База | M = 0 |",
            underline="M",
        ),
    ),
    Check(
        "data_called-method-exists",
        en=(
            "The called method exists",
            "The task has the method “Close”. It has no method “Finish”.",
        ),
        ru=(
            "Вызванный метод существует",
            "У задачи есть метод «Закрыть». Метода «Завершить» нет.",
        ),
        example=change(
            good="| Закрыть() |",
            bad="| Завершить() |",
            underline="Завершить",
        ),
    ),
    Check(
        "data_call-argument-count",
        en=(
            "A call passes as many values as the method has parameters",
            "“Send” needs an address and a text. The text is not passed.",
        ),
        ru=(
            "Количество значений в вызове равно количеству параметров",
            "У метода «Отправить» два параметра: адрес и текст. Текст не передан.",
        ),
        example=change(
            good="Почта.Отправить(Адрес, «Задача выполнена: » + Название)",
            bad="Почта.Отправить(Адрес)",
            underline="Почта.Отправить(Адрес)",
        ),
    ),
    Check(
        "fmt_action-does-something",
        en=(
            "An action is an assignment, a method call or a loop",
            "`=` compares, `:=` assigns.",
        ),
        ru=(
            "Действие — это присваивание, вызов метода или цикл",
            "`=` сравнивает, `:=` присваивает.",
        ),
        example=change(
            good="Приоритет := Приоритет + 1",
            bad="Приоритет = Приоритет + 1",
            underline="=",
        ),
    ),
    Check(
        "fmt_no-calls-in-conditions",
        en=(
            "The only call allowed in a condition is “Длина” (length)",
            "The generator looks for data that make the condition true. It cannot do so for other calls.",
        ),
        ru=(
            "Из вызовов в условии допустима только «Длина»",
            "Генератор подбирает данные, при которых условие верно. Для других вызовов подбор данных невозможен.",
        ),
        example=change(
            good="| База | N = 0 |",
            bad="| База | Факториал(0) = N |",
            underline="Факториал(0)",
        ),
    ),
    Check(
        "behavior_reachable-row",
        en=(
            "Every row can be reached",
            "The row above already handles every N below zero.",
        ),
        ru=(
            "Каждая строка может сработать",
            "Каждое N меньше нуля уже обрабатывает строка выше.",
        ),
        example=change(
            good="| База | N = 0 |",
            bad="| База | N < -5 |",
            underline="N < -5",
        ),
    ),
    Check(
        "behavior_rule-ends",
        en=(
            "A rule comes to an end",
            "The method calls itself with the same N without end.",
        ),
        ru=(
            "Выполнение правила завершается",
            "Метод вызывает сам себя с тем же N без конца.",
        ),
        example=change(
            good="Факториал(N - 1)",
            bad="Факториал(N)",
            underline="Факториал(N)",
        ),
    ),
    Check(
        "fmt_expression-known-notation",
        en=(
            "A cell has only signs of the expression language",
            "One sign = stands for equality.",
        ),
        ru=(
            "Ячейка содержит только знаки языка выражений",
            "Равенство обозначают одним знаком =.",
        ),
        example=change(good="| База | N = 0 |", bad="| База | N == 0 |", underline="N == 0"),
    ),
    Check(
        "fmt_no-not-before-comparison",
        en=(
            "The opposite sign replaces “not” before a comparison",
            "Pairs of opposite signs: = and ≠, ∈ and ∉, < and ≥, > and ≤.",
        ),
        ru=(
            "Вместо «не» перед сравнением стоит обратный знак",
            "Пары обратных знаков: = и ≠, ∈ и ∉, < и ≥, > и ≤.",
        ),
        example=change(
            good="| Отрицательное | N < 0 |",
            bad="| Отрицательное | не N ≥ 0 |",
            underline="не N ≥ 0",
        ),
    ),
    Check(
        "fmt_date-format",
        en=(
            "A date has the format of the standard",
            "The format: `2026-10-17 15:00`, that is year, month, day, time.",
        ),
        ru=(
            "Дата записана в формате стандарта",
            "Формат: `2026-10-17 15:00` — год, месяц, день, время.",
        ),
        example=change(
            good="Дата«2026-10-17 15:00»",
            bad="Дата«17.10.2026»",
            underline="17.10.2026",
            base=TASK.replace("ДатаЗакрытия := Сейчас", "ДатаЗакрытия := Дата«2026-10-17 15:00»"),
        ),
    ),
    Check(
        "data_linked-field-exists",
        en=(
            "A field of another object exists",
            "The document Почта.md has no field “Works”.",
        ),
        ru=(
            "Реквизит другого объекта существует",
            "В документе Почта.md нет реквизита «Работает».",
        ),
        example=change(
            good="| Уведомить | 2 | Срочная |",
            bad="| Уведомить | 2 | Почта.Работает |",
            underline="Почта.Работает",
        ),
    ),
    Check(
        "data_same-kind-of-values",
        en=(
            "The types of the values suit the operation",
            "A title is text and cannot be added to a number.",
        ),
        ru=(
            "Типы значений подходят для операции",
            "Название — это текст. Сложить текст с числом нельзя.",
        ),
        example=change(
            good="Приоритет := Приоритет + 1",
            bad="Приоритет := Приоритет + Название",
            underline="Приоритет + Название",
        ),
    ),
    Check(
        "data_no-division-by-zero",
        en=(
            "Division by zero is excluded",
            "With priority 3 the divisor is zero. This case needs its own row.",
        ),
        ru=(
            "Деление на ноль исключено",
            "При приоритете 3 делитель равен нулю. Случай с нулевым делителем записывают в отдельной строке.",
        ),
        example=change(
            good=f"{NO_DIVISOR}\n",
            bad="",
            underline="6 / (Приоритет - 3)",
            shown=(decisions(DIVISION), decisions(NO_DIVISOR, DIVISION)),
            base=TASK.replace(RAISE, f"{NO_DIVISOR}\n{DIVISION}"),
        ),
    ),
    Check(
        "model_method-changes-own-object",
        en=(
            "A method changes only its own object",
            "“Close” checks the rules of the task. A direct change of a field bypasses them.",
        ),
        ru=(
            "Метод меняет только свой объект",
            "Метод «Закрыть» проверяет правила задачи. Прямое изменение реквизита выполняется без проверки.",
        ),
        example=change(
            good="Предмет.Закрыть()",
            bad="Предмет.Статус := Закрыта",
            underline="Предмет.Статус := Закрыта",
            base=CASE_ABOUT_TASK,
        ),
        checked=False,
    ),
    Check(
        "fmt_condition-is-yes-or-no",
        en=(
            "A condition gives yes or no",
            "`N` is a number, so it is not known when the condition holds. `N = 0` is either true or false.",
        ),
        ru=(
            "Условие даёт ответ «да» или «нет»",
            "`N` — это число, и неизвестно, когда условие выполнено. `N = 0` либо верно, либо неверно.",
        ),
        example=change(good="| База | N = 0 |", bad="| База | N |", underline="N"),
        checked=False,
    ),
    Check(
        "behavior_special-method-known-name",
        en=(
            "The name of a special method is in the list of allowed names",
            "Names that start with При (on) and Перед (before) are kept for the methods that the program calls itself: `ПриСоздании` (on creation), `ПередУдалением` (before deletion), `ПриОбновлении` (on update), `ПриЗапуске` (on start).",
        ),
        ru=(
            "Имя специального метода взято из списка допустимых",
            "Имена на «При» и «Перед» оставлены для методов, которые вызывает сама программа: `ПриСоздании`, `ПередУдалением`, `ПриОбновлении`, `ПриЗапуске`.",
        ),
        example=change(
            good="### ПриСоздании()",
            bad="### ПриОплате()",
            underline="ПриОплате",
            base=WITH_START,
        ),
        checked=False,
    ),
    Check(
        "behavior_special-method-no-parameters",
        en=(
            "A special method has no parameters",
            "The program passes no values in this call.",
        ),
        ru=(
            "У специального метода нет параметров",
            "При вызове программа не передаёт значений.",
        ),
        example=change(
            good="### ПриСоздании()\n\nНовая задача получает приоритет 2.\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Начало | — | Приоритет := 2 | — |",
            bad="### ПриСоздании(На: Число(1))\n\nНовая задача получает приоритет 2.\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Начало | — | Приоритет := На | — |",
            underline="На: Число(1)",
            base=WITH_START,
            shown=(lines("### ПриСоздании(На: Число(1))"), lines("### ПриСоздании()")),
        ),
        checked=False,
    ),
    Check(
        "behavior_special-method-not-called",
        en=(
            "Only the program calls a special method",
            "If a row calls it too, it runs twice.",
        ),
        ru=(
            "Специальный метод вызывает только программа",
            "Если специальный метод вызовет и строка таблицы, метод выполнится дважды.",
        ),
        example=change(
            good="Приоритет := Приоритет + 1 |",
            bad="Приоритет := Приоритет + 1; ПриСоздании() |",
            underline="ПриСоздании()",
            base=WITH_START,
        ),
        checked=False,
    ),
    Check(
        "behavior_empty-value-is-covered",
        en=(
            "The case when a compared value is empty is described",
            "`Срок` (deadline) can be empty. Then a condition with `<` or `>` is false, and the last row answers.",
        ),
        ru=(
            "Описан случай, когда сравниваемое значение пусто",
            "`Срок` может быть пустым. Тогда условие с `<` или `>` ложно, и сработает последняя строка.",
        ),
        example=change(
            good=f"{NO_TERM}\n",
            bad="",
            underline="Срок < Сейчас",
            shown=(decisions(LATE, IN_TIME), decisions(NO_TERM, LATE, IN_TIME)),
            base=WITH_TERM,
        ),
    ),
    Check(
        "data_parameter-bad-value-refused",
        en=(
            "A wrong value of a parameter is refused",
            "With −1 the method lowers the priority.",
        ),
        ru=(
            "Недопустимое значение параметра отклоняется",
            "При значении −1 метод понизит приоритет.",
        ),
        example=change(
            good=f"{BAD_NUMBER}\n",
            bad="",
            underline="Приоритет + На",
            shown=(decisions(RAISE_BY), decisions(BAD_NUMBER, RAISE_BY)),
            base=WITH_GUARD,
        ),
    ),
    Check(
        "behavior_refusing-call-first",
        en=(
            "A call that can refuse runs first",
            "If the task is closed, the method answers an error, but the case is already finished.",
        ),
        ru=(
            "Вызов, который может отказать, выполняется первым",
            "Если задача закрыта, метод отвечает ошибкой, но дело уже завершено.",
        ),
        example=change(
            good="Предмет.Закрыть(); Закончено := Истина",
            bad="Закончено := Истина; Предмет.Закрыть()",
            underline="Предмет.Закрыть()",
            base=CASE_IS_FINISHED,
        ),
    ),
    Check(
        "behavior_refusal-changes-nothing",
        en=(
            "A refusal changes nothing",
            "With priority 5 the method answers an error, but the letter is already sent. A row with the answer `Ошибка` (error) can change fields itself, for example count attempts.",
        ),
        ru=(
            "При отказе ничего не изменяется",
            "При приоритете 5 метод отвечает ошибкой, но письмо уже отправлено. Строка с ответом `Ошибка` может сама изменить реквизиты, например посчитать попытки.",
        ),
        example=change(
            good=f"{HIGHEST}\n",
            bad="",
            shown=(decisions(RAISE_AND_WRITE), decisions(HIGHEST, RAISE_AND_WRITE)),
            underline="Почта.Отправить(Адрес, «Задача важнее»)",
            base=WITH_LETTER,
        ),
    ),
    Check(
        "behavior_step-undoes-its-changes",
        en=(
            "The compensation restores every field that the step changed",
            "If the step “Notify” fails, the task is open again, but the closing date stays.",
        ),
        ru=(
            "Компенсация возвращает каждый реквизит, который изменил шаг",
            "При сбое шага «Уведомить» задача снова открыта, но дата закрытия остаётся.",
        ),
        example=change(
            good="Статус := Прежнее(Статус); ДатаЗакрытия := Прежнее(ДатаЗакрытия)",
            bad="Статус := Прежнее(Статус)",
            underline="Статус := Прежнее(Статус)",
        ),
    ),
    Check(
        "behavior_state-change-names-its-start",
        en=(
            "A transition names its source state",
            "Without a check of the source state a closed task is closed again with a new date. The rule also runs for states added later.",
        ),
        ru=(
            "Для перехода указано исходное состояние",
            "Без проверки исходного состояния закрытую задачу закроют ещё раз с новой датой. Правило сработает и для состояний, которые добавят в следующих версиях.",
        ),
        example=change(
            good=f"{CLOSED}\n",
            bad="",
            shown=(decisions(CLOSING), decisions(CLOSED, CLOSING)),
            underline="Статус := Закрыта",
        ),
    ),
]
