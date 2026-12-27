"""Checks of the methods of an object. Some mistakes show only when the cases are picked."""

from __future__ import annotations

from validation.catalog.fixtures import TASK
from validation.catalog.model import Check, Group, Part
from validation.catalog.object_example import (
    CASE,
    change,
    lines,
)

CLOSE_HEAD = "### Закрыть()\n\n| Правило | Условие | Действия | Ответ |"


WITH_PARAMETER = TASK.replace("### ПовыситьПриоритет()", "### ПовыситьПриоритет(На: Число(1))").replace(
    "Приоритет := Приоритет + 1", "Приоритет := Приоритет + На"
)
START = """### ПриСоздании()

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Начало | — | Приоритет := 2 | — |

"""
WITH_START = TASK.replace("### Закрыть()\n", START + "### Закрыть()\n")
CASE_METHODS = """## Методы

### Закончить()

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Конец | — | Предмет.Закрыть() | — |

"""
CASE_ABOUT_TASK = CASE.replace(
    "| Текст | Что записано | Строка(100) | — |\n",
    '| Предмет | О чём запись | [Ссылка."Задача"](Задача.md) | — |\n',
).replace("## Техническое соответствие", CASE_METHODS + "## Техническое соответствие")


GROUPS = [
    Group(
        "methods",
        en=("Methods", "Is every method described in full?"),
        ru=("Методы", "Полностью ли описан каждый метод?"),
        checks=[
            Check(
                "method-header",
                en=("A method header has brackets", "Even without parameters."),
                ru=("В заголовке метода есть скобки", "Даже если параметров нет."),
                example=change(
                    good="### Закрыть()",
                    bad="### Закрыть",
                    script_says="заголовок метода",
                    underline="### Закрыть",
                ),
            ),
            Check(
                "typed-parameters",
                en=("Every parameter has a type", "The type decides which values the tests try."),
                ru=("У каждого параметра есть тип", "По типу тесты выбирают значения."),
                example=change(
                    good="Факториал(N: Число(3)): Число(10)",
                    bad="Факториал(N): Число(10)",
                    script_says="нет типа",
                    underline="(N)",
                ),
            ),
            Check(
                "parameter-is-used",
                en=("Every parameter is used", "No row reads “By”. The rule forgot it, or it is not needed."),
                ru=(
                    "Каждый параметр используется",
                    "Ни одна строка не читает «На». Его забыли в правиле, или он лишний.",
                ),
                example=change(
                    good="### ПовыситьПриоритет()",
                    bad="### ПовыситьПриоритет(На: Число(1))",
                    script_says="не используется",
                    underline="На: Число(1)",
                ),
            ),
            Check(
                "unique-methods",
                en=("A method is described once", "Two descriptions of “Close” give two different answers."),
                ru=("Метод описан один раз", "Два описания метода «Закрыть» дают два разных ответа."),
                example=change(
                    good="### ПовыситьПриоритет()",
                    bad="### Закрыть()",
                    script_says="описан дважды",
                    underline="### Закрыть()",
                ),
            ),
            Check(
                "decision-columns",
                en=("A method table has fixed columns", "Rule, condition, actions, answer."),
                ru=("У таблицы метода постоянные колонки", "Правило, условие, действия, ответ."),
                example=change(
                    good=CLOSE_HEAD,
                    bad=CLOSE_HEAD.replace("Условие", "Когда"),
                    script_says="здесь не ожидается",
                    underline="Когда",
                    shown=(
                        Part(head=["Правило", "Когда", "Действия", "Ответ"]),
                        Part(head=["Правило", "Условие", "Действия", "Ответ"]),
                    ),
                ),
            ),
            Check(
                "parameter-not-a-field",
                en=("A parameter and a field have different names", "Which “Priority” does the row read?"),
                ru=("Параметр и поле названы по-разному", "Какой «Приоритет» читает строка?"),
                example=change(
                    good="(На: Число(1))",
                    bad="(Приоритет: Число(1))",
                    script_says="уже есть у реквизита",
                    underline="Приоритет: Число(1)",
                    base=WITH_PARAMETER,
                ),
            ),
            Check(
                "answer-needs-type",
                en=(
                    "An answer has a type in the header",
                    "The row gives a number, and the header does not promise it.",
                ),
                ru=("У ответа есть тип в заголовке", "Строка даёт число, а заголовок его не обещает."),
                example=change(
                    good="| Повышение | — | Приоритет := Приоритет + 1 | — |",
                    bad="| Повышение | — | Приоритет := Приоритет + 1 | Приоритет |",
                    script_says="в заголовке нет его типа",
                    underline="Приоритет",
                ),
            ),
            Check(
                "steps-do-not-answer",
                en=("A method with steps gives no answer", "The table of steps has no column for it."),
                ru=("Метод с шагами ничего не отвечает", "В таблице шагов нет колонки для ответа."),
                example=change(
                    good="### Выполнить()",
                    bad="### Выполнить(): Булево",
                    script_says="нет колонки «Ответ»",
                    underline="Булево",
                ),
            ),
        ],
    ),
    Group(
        "rows",
        en=("Rows of a method", "Is every row complete?"),
        ru=("Строки метода", "Полна ли каждая строка?"),
        checks=[
            Check(
                "last-row-open",
                en=("The last row has no condition", "So the method always has an answer."),
                ru=("Последняя строка без условия", "Тогда у метода всегда есть ответ."),
                example=change(
                    good="| Закрытие | — |",
                    bad="| Закрытие | Статус = Открыта |",
                    script_says="без условия",
                    underline="Статус = Открыта",
                ),
            ),
            Check(
                "answer-is-given",
                en=(
                    "A promised answer is given",
                    "The header promises a number, and this row gives nothing.",
                ),
                ru=("Обещанный ответ есть в строке", "Заголовок обещает число, а строка не даёт ничего."),
                example=change(
                    good="| База | N = 0 | — | 1 |",
                    bad="| База | N = 0 | — | — |",
                    script_says="в строке ответа нет",
                    underline="",
                ),
            ),
            Check(
                "steps-in-order",
                en=(
                    "Steps are numbered 1, 2, 3",
                    "Step 2 is missing: was it deleted, or is the number wrong?",
                ),
                ru=("Шаги идут по номерам 1, 2, 3", "Шага 2 нет: его удалили или ошиблись номером?"),
                example=change(
                    good="| Уведомить | 2 |",
                    bad="| Уведомить | 3 |",
                    script_says="а по порядку это шаг",
                    underline="3",
                ),
            ),
            Check(
                "last-step-no-undo",
                en=("The last step has nothing to undo", "No step after it can fail."),
                ru=("Последнему шагу нечего отменять", "После него ни один шаг не может упасть."),
                example=change(
                    good="Название) | — |",
                    bad="Название) | Статус := Открыта |",
                    script_says="последнего шага",
                    underline="Статус := Открыта",
                ),
            ),
            Check(
                "example-rule-exists",
                en=("An example belongs to a real rule", "The method has no rule “Multiplication”."),
                ru=("Пример относится к существующему правилу", "Правила «Умножение» в методе нет."),
                example=change(
                    good="| Шаг | — | {N: 5} |",
                    bad="| Умножение | — | {N: 5} |",
                    script_says="нет в методе",
                    underline="Умножение",
                ),
            ),
            Check(
                "example-input",
                en=("An example gives every parameter", "The method has the parameter N, not M."),
                ru=("Пример задаёт все параметры", "У метода параметр N, а не M."),
                example=change(
                    good="{N: 5}",
                    bad="{M: 5}",
                    script_says="а у метода N",
                    underline="M",
                ),
            ),
            Check(
                "previous-only-in-undo",
                en=("“Previous” stands only in an undo", "An action has no earlier step to return to."),
                ru=("«Прежнее» стоит только в компенсации", "В действии возвращаться не к чему."),
                example=change(
                    good="Статус := Закрыта; ДатаЗакрытия := Сейчас",
                    bad="Статус := Прежнее(Статус); ДатаЗакрытия := Сейчас",
                    script_says="только в колонке",
                    underline="Прежнее(Статус)",
                ),
            ),
            Check(
                "example-hits-its-row",
                en=("An example runs its own row", "N = 5 runs the row “Step”, not “Base”."),
                ru=("Пример попадает в свою строку", "При N = 5 сработает строка «Шаг», а не «База»."),
                example=change(good="| Шаг | — | {N: 5} |", bad="| База | — | {N: 5} |", underline="База"),
                checked=False,
            ),
        ],
    ),
    Group(
        "conditions-and-actions",
        en=("Conditions and actions", "Can the generator run the row?"),
        ru=("Условия и действия", "Может ли генератор выполнить строку?"),
        checks=[
            Check(
                "known-fields",
                en=("Only existing fields are changed", "The object has “Status”, not “State”."),
                ru=("Меняются только существующие поля", "У объекта есть «Статус», а не «Состояние»."),
                example=change(
                    good="| Закрытие | — | Статус := Закрыта;",
                    bad="| Закрытие | — | Состояние := Закрыта;",
                    script_says="неизвестный реквизит",
                    underline="Состояние",
                ),
            ),
            Check(
                "names-exist",
                en=("Every name exists", "The method has the parameter N. Nobody knows what M is."),
                ru=("Каждое имя существует", "У метода есть параметр N. Что такое M, никто не знает."),
                example=change(
                    good="| База | N = 0 |",
                    bad="| База | M = 0 |",
                    script_says="неизвестное имя",
                    underline="M",
                ),
            ),
            Check(
                "known-methods",
                en=("A called method exists", "The task has “Close”, not “Finish”."),
                ru=("Вызванный метод существует", "У задачи есть «Закрыть», а не «Завершить»."),
                example=change(
                    good="| Закрыть() |",
                    bad="| Завершить() |",
                    script_says="нет метода",
                    underline="Завершить",
                ),
            ),
            Check(
                "argument-count",
                en=(
                    "A call passes every parameter",
                    "“Send” needs an address and a text. The text is missing.",
                ),
                ru=("Вызов передаёт все параметры", "Методу «Отправить» нужны адрес и текст. Текста нет."),
                example=change(
                    good="Почта.Отправить(Адрес, «Задача выполнена: » + Название)",
                    bad="Почта.Отправить(Адрес)",
                    script_says="а в вызове",
                    underline="Почта.Отправить(Адрес)",
                ),
            ),
            Check(
                "action-does-something",
                en=("An action assigns or calls", "`=` compares, `:=` assigns."),
                ru=("Действие присваивает или вызывает", "`=` сравнивает, `:=` присваивает."),
                example=change(
                    good="Приоритет := Приоритет + 1",
                    bad="Приоритет = Приоритет + 1",
                    script_says="не присваивание",
                    underline="=",
                ),
            ),
            Check(
                "no-calls-in-conditions",
                en=(
                    "No calls inside a condition",
                    "The generator must find a state where the condition is true. With a call it cannot.",
                ),
                ru=(
                    "В условии нет вызовов",
                    "Генератор подбирает состояние, при котором условие верно. С вызовом он этого не сможет.",
                ),
                example=change(
                    good="| База | N = 0 |",
                    bad="| База | Факториал(0) = N |",
                    script_says="в условии вызов",
                    underline="Факториал(0)",
                ),
            ),
            Check(
                "reachable-row",
                en=("Every row can happen", "The row above already takes every N below zero."),
                ru=("Каждая строка достижима", "Все N меньше нуля уже забрала строка выше."),
                example=change(
                    good="| База | N = 0 |",
                    bad="| База | N < -5 |",
                    script_says="не подобрать состояние",
                    underline="N < -5",
                ),
            ),
            Check(
                "rule-ends",
                en=("A rule comes to an end", "The method calls itself with the same N forever."),
                ru=("Правило завершается", "Метод без конца вызывает сам себя с тем же N."),
                example=change(
                    good="Факториал(N - 1)",
                    bad="Факториал(N)",
                    script_says="не завершается",
                    underline="Факториал(N)",
                ),
            ),
        ],
    ),
    Group(
        "expressions",
        en=("Expressions", "Can every expression be computed?"),
        ru=("Выражения", "Можно ли вычислить каждое выражение?"),
        checks=[
            Check(
                "no-not-before-comparison",
                en=("A comparison has no “not”", "Write the opposite sign: ≠, ∉, <."),
                ru=("Перед сравнением нет «не»", "Напишите обратный знак: ≠, ∉, <."),
                example=change(
                    good="| Отрицательное | N < 0 |",
                    bad="| Отрицательное | не N ≥ 0 |",
                    script_says="перед сравнением",
                    underline="не N ≥ 0",
                ),
            ),
            Check(
                "date-format",
                en=("A date has one form", "Year, month, day, then time."),
                ru=("Дата записана в одном виде", "Год, месяц, день, потом время."),
                example=change(
                    good="Дата«2026-10-17 15:00»",
                    bad="Дата«17.10.2026»",
                    script_says="не вида",
                    underline="17.10.2026",
                    base=TASK.replace("ДатаЗакрытия := Сейчас", "ДатаЗакрытия := Дата«2026-10-17 15:00»"),
                ),
            ),
            Check(
                "linked-field-exists",
                en=("A field of a linked object exists", "The document Почта.md has no field “Works”."),
                ru=("Поле объекта по ссылке существует", "В документе Почта.md нет поля «Работает»."),
                example=change(
                    good="| Уведомить | 2 | Срочная |",
                    bad="| Уведомить | 2 | Почта.Работает |",
                    script_says="нет реквизита",
                    underline="Почта.Работает",
                ),
            ),
            Check(
                "same-kind-of-values",
                en=(
                    "An operation gets values of one kind",
                    "A title is text, it cannot be added to a number.",
                ),
                ru=(
                    "Действие получает значения одного рода",
                    "Название — это текст, к числу его не прибавить.",
                ),
                example=change(
                    good="Приоритет := Приоритет + 1",
                    bad="Приоритет := Приоритет + Название",
                    script_says="не применить",
                    underline="Приоритет + Название",
                ),
            ),
            Check(
                "no-division-by-zero",
                en=("No division by zero", "The priority of a new task is 3. This case needs its own row."),
                ru=("Нет деления на ноль", "У новой задачи приоритет 3. Этому случаю нужна своя строка."),
                example=change(
                    good="Приоритет := Приоритет + 1",
                    bad="Приоритет := 6 / (Приоритет - 3)",
                    script_says="не применить",
                    underline="6 / (Приоритет - 3)",
                ),
            ),
            Check(
                "own-fields-only",
                en=(
                    "A method changes only its own object",
                    "“Close” checks the rules of the task. A direct change goes around them.",
                ),
                ru=(
                    "Метод меняет только свой объект",
                    "«Закрыть» проверит правила задачи. Прямая правка их обойдёт.",
                ),
                example=change(
                    good="Предмет.Закрыть()",
                    bad="Предмет.Срочная := Истина",
                    underline="Предмет.Срочная := Истина",
                    base=CASE_ABOUT_TASK,
                ),
                checked=False,
            ),
            Check(
                "condition-is-yes-or-no",
                en=("A condition is true or false", "A number is not an answer to “when?”."),
                ru=("Условие — это «да» или «нет»", "Число не отвечает на вопрос «когда?»."),
                example=change(good="| База | N = 0 |", bad="| База | N |", underline="N"),
                checked=False,
            ),
        ],
    ),
    Group(
        "special-methods",
        en=("Special methods", "Does the program call the method, and only the program?"),
        ru=("Специальные методы", "Вызывает ли метод программа и только она?"),
        checks=[
            Check(
                "special-names",
                en=(
                    "The names of special methods are fixed",
                    "A name that starts with При or Перед is a promise: the program calls it.",
                ),
                ru=(
                    "У специальных методов постоянные имена",
                    "Имя на «При» и «Перед» обещает, что метод вызовет программа.",
                ),
                example=change(
                    good="### ПриСоздании()", bad="### ПриНачале()", underline="ПриНачале", base=WITH_START
                ),
                checked=False,
            ),
            Check(
                "special-no-parameters",
                en=("A special method has no parameters", "The program has nothing to pass."),
                ru=("У специального метода нет параметров", "Программе нечего в него передать."),
                example=change(
                    good="### ПриСоздании()\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Начало | — | Приоритет := 2 | — |",
                    bad="### ПриСоздании(На: Число(1))\n\n| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n| Начало | — | Приоритет := На | — |",
                    underline="На: Число(1)",
                    base=WITH_START,
                    shown=(lines("### ПриСоздании(На: Число(1))"), lines("### ПриСоздании()")),
                ),
                checked=False,
            ),
            Check(
                "special-not-called",
                en=(
                    "Methods do not call a special method",
                    "It would run twice: from the row and from the program.",
                ),
                ru=(
                    "Методы не вызывают специальный метод",
                    "Он выполнится дважды: из строки и из программы.",
                ),
                example=change(
                    good="ДатаЗакрытия := Сейчас |",
                    bad="ДатаЗакрытия := Сейчас; ПриСоздании() |",
                    underline="ПриСоздании()",
                    base=WITH_START,
                ),
                checked=False,
            ),
        ],
    ),
]
