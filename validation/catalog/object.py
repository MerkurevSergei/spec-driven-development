"""Checks of the document of an object. Some mistakes show only when the cases are picked, so both steps run here."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from cases.build import build
from validation.catalog.fixtures import SPECS, TASK
from validation.catalog.model import Check, Example, Group, Part
from validation.document import read_folder
from validation.report import Note, Report
from validation.spec import SpecError

LINES = TASK.split("\n")
PURPOSE = next(line for line in LINES if line.startswith("\\#"))
INVARIANT = next(line for line in LINES if line.startswith("| ДатаТолькоУЗакрытой"))
MODULE = next(line for line in LINES if line.startswith("| Модуль"))
TECHNICAL = TASK[TASK.index("## Техническое соответствие") :]
CLOSE_HEAD = "### Закрыть()\n\n| Правило | Условие | Действия | Ответ |"


def run_task(text: str) -> Report:
    """The specification of the example with another text of Задача.md."""
    with tempfile.TemporaryDirectory() as copy:
        shutil.copytree(SPECS, copy, dirs_exist_ok=True)
        Path(copy, "Задача.md").write_text(text, encoding="utf-8")
        try:
            build(read_folder(Path(copy)))
        except SpecError as error:
            return Report(errors=[Note("", str(error))])
    return Report()


def change(
    *, good: str, bad: str, script_says: str, underline: str = "", shown: tuple[Part, Part] | None = None
) -> Example:
    """One place of the correct document changes from good to bad."""
    assert good in TASK, good
    return Example(
        run=run_task,
        good=TASK,
        bad=TASK.replace(good, bad, 1),
        script_says=script_says,
        underline=underline,
        shown=shown,
    )


GROUPS = [
    Group(
        "document",
        en=("Document", "Is every section here, in the right order?"),
        ru=("Документ", "Все ли разделы на месте и по порядку?"),
        checks=[
            Check(
                "title-matches-file",
                en=("The title matches the file name", "The file is Задача.md."),
                ru=("Заголовок совпадает с именем файла", "Файл называется Задача.md."),
                example=change(
                    good="# Задача\n",
                    bad="# Дело\n",
                    script_says="не совпадает с именем файла",
                    underline="Дело",
                ),
            ),
            Check(
                "purpose-line",
                en=(
                    "The document starts with its purpose",
                    "One comment line under the title says what the object is for.",
                ),
                ru=(
                    "Документ начинается с назначения",
                    "Одна строка под заголовком говорит, зачем нужен объект.",
                ),
                example=change(
                    good=PURPOSE + "\n\n",
                    bad="",
                    script_says="комментар",
                    shown=(
                        Part(["# Задача", "## Реквизиты и инварианты"]),
                        Part(
                            [
                                "# Задача",
                                "# Дело из списка: его можно закрыть один раз…",
                                "## Реквизиты и инварианты",
                            ]
                        ),
                    ),
                ),
            ),
            Check(
                "known-sections",
                en=("Sections have fixed names", "The generator does not know a section called “Behaviour”."),
                ru=("У разделов постоянные названия", "Раздела «Поведение» генератор не знает."),
                example=change(
                    good="## Методы",
                    bad="## Поведение",
                    script_says="неизвестный раздел",
                    underline="Поведение",
                ),
            ),
            Check(
                "section-order",
                en=("Sections go in a fixed order", "Data, methods, types, technical part."),
                ru=("Разделы идут в одном порядке", "Данные, методы, типы, техническая часть."),
                example=Example(
                    run=run_task,
                    good=TASK,
                    bad=TASK.replace(TECHNICAL, "").replace(
                        "## Методы", TECHNICAL.rstrip() + "\n\n## Методы", 1
                    ),
                    script_says="разделы идут в порядке",
                    underline="## Техническое соответствие",
                    shown=(
                        Part(["## Реквизиты и инварианты", "## Техническое соответствие", "## Методы"]),
                        Part(
                            [
                                "## Реквизиты и инварианты",
                                "## Методы",
                                "## Типы и перечисления",
                                "## Техническое соответствие",
                            ]
                        ),
                    ),
                ),
            ),
            Check(
                "required-sections",
                en=(
                    "Required sections are present",
                    "Without the technical part it is not known where the code is.",
                ),
                ru=("Есть все обязательные разделы", "Без технической части неизвестно, где лежит код."),
                example=change(
                    good=TECHNICAL,
                    bad="",
                    script_says="нет раздела",
                    shown=(
                        Part(["## Методы", "## Типы и перечисления"]),
                        Part(["## Методы", "## Типы и перечисления", "## Техническое соответствие"]),
                    ),
                ),
            ),
            Check(
                "module-is-named",
                en=("The module is named", "The tests need the file with the class."),
                ru=("Модуль назван", "Тестам нужен файл с классом."),
                example=change(
                    good=MODULE + "\n",
                    bad="",
                    script_says="нет свойства «Модуль»",
                    shown=(
                        Part(head=["Свойство", "Значение"], rows=[["Вид", "Объект"]]),
                        Part(
                            head=["Свойство", "Значение"],
                            rows=[["Вид", "Объект"], ["Модуль", "`код/задача.py`"]],
                        ),
                    ),
                ),
            ),
        ],
    ),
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
        ],
    ),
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
]
