"""Checks of the script "Algorithm"."""

from __future__ import annotations

from collections.abc import Mapping

from validation import algorithm
from validation.catalog.fixtures import (
    ABOUT,
    DAY,
    NOT_FOUND,
    OTHERWISE,
    PRODUCT,
    SERVICE,
    SHIPMENT,
    STOCK,
    SUM,
)
from validation.catalog.model import Check, Example, Part, Run
from validation.report import Report

OUTPUT = SHIPMENT[SHIPMENT.index("| Параметр | Описание |\n") : SHIPMENT.index("**Понятия:**")]
TERMS = SHIPMENT[SHIPMENT.index("**Понятия:**") : SHIPMENT.index("**Шаг 1.")]


FIND = "Найти район заказа в «Тарифах доставки»."


def run_shipment(text: str, known: Mapping[str, list[str]] | None = None) -> Report:
    return algorithm.check("Отправка", text, {"Выбор службы": SERVICE}, known)


def run_product(text: str) -> Report:
    return run_shipment(text, algorithm.objects([PRODUCT]))


def run_day(text: str) -> Report:
    return algorithm.check("День доставки", text, {})


def run_service(text: str) -> Report:
    """The called algorithm changes."""
    return algorithm.check("Отправка", SHIPMENT, {"Выбор службы": text})


def run_callers(text: str) -> Report:
    """The called algorithm is edited, and the callers are checked."""
    before, after = ("Выбор службы", SERVICE), ("Выбор службы", text)
    return Report(questions=algorithm.broken_calls(before, after, {"Отправка": SHIPMENT}))


def change(
    *,
    good: str,
    bad: str,
    underline: str = "",
    place: str | None = None,
    run: Run = run_shipment,
    document: str = SHIPMENT,
    shown: tuple[Part, Part] | None = None,
) -> Example:
    """One place of a correct document changes. place: what stands there now, if it is not the good text."""
    old = good if place is None else place
    assert old in document, old
    return Example(
        run=run,
        good=document.replace(old, good, 1),
        bad=document.replace(old, bad, 1),
        underline=underline,
        shown=shown,
    )


CHECKS = [
    Check(
        "definition-shape",
        en=(
            "The first line after the title defines the algorithm",
            "One sentence holds the name, the word “algorithm” and the purpose.",
        ),
        ru=(
            "Первая строка после заголовка определяет алгоритм",
            "Одно предложение содержит название, слово «алгоритм» и назначение.",
        ),
        example=change(
            good="**Отправка** — алгоритм, который",
            bad="**Отправка** — то, что",
            underline="то, что",
        ),
    ),
    Check(
        "required-parts",
        en=(
            "An algorithm has an input, an output and at least one step",
            "There is no table under the heading “Output”.",
        ),
        ru=("Алгоритм содержит вход, выход и хотя бы один шаг", "Под заголовком «Выход» нет таблицы."),
        example=change(
            good=OUTPUT,
            bad="",
            shown=(
                Part(["**Выход:**", "**Понятия:**"]),
                Part(["**Выход:**"], ["Параметр", "Описание"], [["Метка", "Как подписать посылку"]]),
            ),
        ),
    ),
    Check(
        "part-order",
        en=(
            "The order of the parts of an algorithm follows the standard",
            "The order: input, output, concepts, steps. Every step is followed by its result.",
        ),
        ru=(
            "Порядок частей алгоритма соответствует стандарту",
            "Порядок: вход, выход, понятия, шаги. После каждого шага стоит результат шага.",
        ),
        example=Example(
            run=run_shipment,
            good=SHIPMENT,
            bad=SHIPMENT.replace(TERMS, "").replace("**Вход:**", TERMS + "**Вход:**"),
            underline="**Понятия:**",
            shown=(
                Part(["**Понятия:**", "**Вход:**", "**Выход:**"]),
                Part(["**Вход:**", "**Выход:**", "**Понятия:**"]),
            ),
        ),
    ),
    Check(
        "no-extra-text",
        en=(
            "The rules of an algorithm are only in tables",
            "A rule in a paragraph is neither checked nor carried out. It belongs to the table of a step, as an action.",
        ),
        ru=(
            "Правила алгоритма записаны только в таблицах",
            "Правило из абзаца не проверяется и не выполняется. Правило записывают действием в таблице шага.",
        ),
        example=change(
            good="**Шаг 2. Подпись**",
            bad="Это важный шаг.\n\n**Шаг 2. Подпись**",
            underline="Это важный шаг.",
            shown=(Part(["Это важный шаг.", "**Шаг 2. Подпись**"]), Part(["**Шаг 2. Подпись**"])),
        ),
    ),
    Check(
        "table-columns",
        en=(
            "The column names of an algorithm follow the standard",
            "The script recognises a table by its column names.",
        ),
        ru=(
            "Названия колонок алгоритма соответствуют стандарту",
            "Скрипт определяет таблицу по названиям колонок.",
        ),
        example=change(
            good="| Заполняется | Действие | Пример |",
            bad="| Поле | Действие | Пример |",
            underline="Поле",
        ),
    ),
    Check(
        "no-duplicates",
        en=(
            "Column names are not repeated",
            "With two columns of one name it is not known which one the next step uses.",
        ),
        ru=(
            "Названия колонок не повторяются",
            "Если колонок с одним названием две, неизвестно, какую использует следующий шаг.",
        ),
        example=change(
            good="| № | Заказ | **Срочность** | Зона |",
            bad="| № | Заказ | **Срочность** | Срочность |",
        ),
    ),
    Check(
        "step-numbers",
        en=(
            "The steps of an algorithm are numbered in sequence from 1",
            "Step 3 follows step 1, and step 2 is missing.",
        ),
        ru=("Шаги алгоритма пронумерованы подряд, начиная с 1", "После шага 1 идёт шаг 3, шага 2 нет."),
        example=change(
            good="**Шаг 2. Подпись**",
            bad="**Шаг 3. Подпись**",
            underline="Шаг 3",
        ),
    ),
    Check(
        "no-empty-cells",
        en=(
            "The required cells in the tables of an algorithm are filled",
            "An empty cell can mean “no” or an omission.",
        ),
        ru=(
            "Обязательные ячейки таблиц алгоритма заполнены",
            "Пустая ячейка может означать «нет» или пропуск.",
        ),
        example=change(
            good="| Покупка: товар и адрес | да |",
            bad="| Покупка: товар и адрес |  |",
        ),
    ),
    Check(
        "unique-names",
        en=(
            "Inputs and columns have different names",
            "If two values share a name, the rows below are ambiguous.",
        ),
        ru=(
            "Названия входов и колонок различаются",
            "Если у двух значений одно название, строки ниже неоднозначны.",
        ),
        example=change(
            good="| Зона | Найти",
            bad="| Заказ | Найти",
            underline="Заказ",
        ),
    ),
    Check(
        "link-instead-of-copy",
        en=(
            "A link to the object replaces a copy of its fields",
            "The fields are already listed in the document of the object.",
        ),
        ru=(
            "Вместо копии реквизитов указана ссылка на объект",
            "Реквизиты уже перечислены в документе объекта.",
        ),
        example=change(
            place=ABOUT,
            good="«Товар» каталога",
            bad="«Товар» каталога: цена",
            underline="цена",
            run=run_product,
        ),
    ),
    Check(
        "required-values",
        en=(
            "“Обязателен” (required) holds “да” (yes), “нет” (no) or “да, если …” (yes, if …)",
            "The script checks every call against this cell.",
        ),
        ru=(
            "В колонке «Обязателен» указано «да», «нет» или «да, если …»",
            "По ячейке «Обязателен» скрипт проверяет каждый вызов.",
        ),
        example=change(
            good="адрес | да |",
            bad="адрес | нужно одно из двух |",
            underline="нужно одно из двух",
        ),
    ),
    Check(
        "condition-on-parameter",
        en=(
            "The condition for “required” names another parameter",
            "“Yes, if there is no zone” names the parameter “zone”, but the input does not have it.",
        ),
        ru=(
            "Условие обязательности называет другой параметр",
            "Условие «да, если нет зоны» называет параметр «зона», но параметра «зона» на входе нет.",
        ),
        example=change(
            good="адрес | да |",
            bad="адрес | да, если нет зоны |",
            underline="зоны",
        ),
    ),
    Check(
        "parameter-order",
        en=("Required parameters come first", "The order: yes, yes-if, no."),
        ru=("Обязательные параметры указаны первыми", "Порядок: «да», «да, если …», «нет»."),
        example=change(
            place="адрес | да |",
            good="адрес | да |\n| Срок | Когда привезти | нет |",
            bad="адрес | нет |\n| Срок | Когда привезти | да |",
            underline="нет",
        ),
    ),
    Check(
        "input-is-used",
        en=(
            "Every input parameter of an algorithm is used",
            "An unused parameter is not needed, or the algorithm misses a rule.",
        ),
        ru=(
            "Каждый входной параметр алгоритма используется",
            "Неиспользуемый параметр лишний, или в алгоритме пропущено правило.",
        ),
        example=change(
            good="адрес | да |",
            bad="адрес | да |\n| Подарок | Нужна ли упаковка | да |",
            underline="Подарок",
        ),
    ),
    Check(
        "missing-parameter",
        en=(
            "The case when an optional parameter is not passed is described",
            "The parameter can be left out, but no action covers this case.",
        ),
        ru=(
            "Описан случай, когда необязательный параметр не передан",
            "Параметр можно не передать, но действия для этого случая нет.",
        ),
        example=change(
            good="адрес | да |",
            bad="адрес | нет |",
            underline="нет",
        ),
    ),
    Check(
        "output-is-filled",
        en=("Every output has an action that fills it", "No action fills the output “Weight”."),
        ru=(
            "Для каждого выхода есть действие, которое заполняет выход",
            "Выход «Вес» не заполняет ни одно действие.",
        ),
        example=change(
            good="| Метка | Как подписать посылку |",
            bad="| Вес | Вес посылки |",
            underline="Вес",
        ),
    ),
    Check(
        "column-is-used",
        en=(
            "Every column is used later or belongs to the output",
            "Step 1 fills the column “Zone”, but nothing uses it later.",
        ),
        ru=(
            "Каждая колонка используется в следующих действиях или входит в выход",
            "Колонку «Зона» заполняет шаг 1, но следующие действия колонку не используют.",
        ),
        example=change(
            good=SUM,
            bad="Сложить срочность и службу.",
        ),
    ),
    Check(
        "concept-is-used",
        en=(
            "Every concept of the algorithm is used",
            "A concept that the algorithm does not mention is removed.",
        ),
        ru=("Каждое понятие алгоритма используется", "Понятие, которое в алгоритме не упомянуто, удаляют."),
        example=change(
            good="- **Район** —",
            bad="- **Склад** —",
            underline="Склад",
        ),
    ),
    Check(
        "one-place-per-column",
        en=(
            "One step fills a column",
            "To learn where a value comes from, it is enough to read one step.",
        ),
        ru=(
            "Колонку заполняет один шаг",
            "Источник значения указан в одном шаге.",
        ),
        example=change(
            good="| Зона | Найти",
            bad="| Метка | Найти",
            underline="Метка",
        ),
    ),
    Check(
        "no-early-use",
        en=("A column is filled before it is used", "The row below fills the column “Zone”."),
        ru=("Колонка заполнена до использования", "Колонку «Зона» заполняет строка ниже."),
        example=change(
            good="Если заказ оформлен до полудня,",
            bad="Если зона заказа близко,",
            underline="зона",
        ),
    ),
    Check(
        "no-repeated-condition",
        en=(
            "Conditions in a column are not repeated",
            "The second row replaces the value of the first one without a warning.",
        ),
        ru=("Условия в колонке не повторяются", "Вторая строка заменит значение первой без предупреждения."),
        example=change(
            good=OTHERWISE,
            bad="Если заказ оформлен до полудня, записать «нет».",
            underline="Если заказ оформлен до полудня",
        ),
    ),
    Check(
        "one-default-action",
        en=(
            "An action without a condition does not replace the values above",
            "Such an action runs in every case, and the value above is lost.",
        ),
        ru=(
            "Действие без условия не заменяет значения строк выше",
            "Действие без условия выполняется в каждом случае, и значение выше теряется.",
        ),
        example=change(
            good=OTHERWISE,
            bad="Записать «нет».",
            underline="Записать",
        ),
    ),
    Check(
        "remaining-case",
        en=(
            "The case when no condition is true is described",
            "Without this row the column gets “нет” (no), and it is not known whether this is intended.",
        ),
        ru=(
            "Описан случай, когда ни одно условие не выполнено",
            "Без строки для случая «ни одно условие не выполнено» колонка получит значение «нет». Неизвестно, задумано ли значение «нет».",
        ),
        example=change(
            good=f"|  | {OTHERWISE} |  |\n",
            bad="",
        ),
    ),
    Check(
        "tested-value-exists",
        en=(
            "A condition tests a possible value",
            "No action writes “soon”, so the condition is false in every case.",
        ),
        ru=(
            "Условие проверяет одно из допустимых значений",
            "Ни одно действие не записывает «скоро», поэтому условие ложно в каждом случае.",
        ),
        example=change(
            good="Если наличие — `под заказ`",
            bad="Если наличие — `скоро`",
            underline="`скоро`",
            document=STOCK,
        ),
    ),
    Check(
        "no-jumps",
        en=(
            "An action does not jump to another step",
            "The rows set the order. A jump creates a loop that is hard to check.",
        ),
        ru=(
            "Действие не содержит перехода к другому шагу",
            "Порядок задан строками. Переход создаёт цикл, который трудно проверить.",
        ),
        example=change(
            good=SUM,
            bad="Вернуться к шагу 1 для метки.",
            underline="Вернуться к шагу 1",
        ),
    ),
    Check(
        "value-source",
        en=("An action names the source of the value", "The action does not say which parts to add."),
        ru=("Указано, откуда взять значение", "По действию неизвестно, какие части сложить."),
        example=change(
            good=SUM,
            bad="Сложить части.",
            underline="части",
        ),
    ),
    Check(
        "how-to-find",
        en=(
            "An action says how to get the value",
            "“Write the label of the order” only repeats the name of the column.",
        ),
        ru=(
            "Указано, как получить значение",
            "«Записать метку заказа» только повторяет название колонки.",
        ),
        example=change(
            good=SUM,
            bad="Записать метку заказа.",
            underline="метку заказа",
        ),
    ),
    Check(
        "condition-source",
        en=(
            "There is data to check the condition",
            "The input has an order, but the order says nothing about the weather.",
        ),
        ru=("Для проверки условия есть данные", "На входе есть заказ, но сведений о погоде в заказе нет."),
        example=change(
            good="Если заказ оформлен до полудня,", bad="Если погода ясная,", underline="погода ясная"
        ),
    ),
    Check(
        "known-field",
        en=(
            "An algorithm uses an existing field of the object",
            "“Product” has a price, a discount and a weight. It has no brand.",
        ),
        ru=(
            "Алгоритм использует существующий реквизит объекта",
            "У объекта «Товар» есть цена, скидка и вес. Бренда нет.",
        ),
        example=change(
            place=SUM,
            good="Записать цену товара.",
            bad="Записать бренд товара.",
            underline="бренд",
            run=run_product,
        ),
    ),
    Check(
        "choice-belongs-to-object",
        en=(
            "The object itself describes a choice between its fields",
            "It is a rule of “Product”, so it belongs to that document.",
        ),
        ru=(
            "Выбор между реквизитами объекта описан в самом объекте",
            "Правило относится к объекту «Товар». Правило записывают в документе «Товар».",
        ),
        example=change(
            place=SUM,
            good="Записать цену товара.",
            bad="Если у товара нет скидки, записать цену товара.",
            underline="нет скидки",
            run=run_product,
        ),
    ),
    Check(
        "ready-field",
        en=(
            "An algorithm takes the value of a field without conversion",
            "The conversion of the weight belongs to a method of the object “Товар” (product).",
        ),
        ru=(
            "Алгоритм берёт значение реквизита без пересчёта",
            "Пересчёт веса описывают в методе объекта «Товар».",
        ),
        example=change(
            place=SUM,
            good="Если у товара есть вес, записать вес товара.",
            bad="Если у товара есть вес, перевести вес в граммы.",
            underline="перевести",
            run=run_product,
        ),
    ),
    Check(
        "call-shape",
        en=("An action with a call has no other text", "No full stop and no words follow the brackets."),
        ru=("Действие с вызовом не содержит другого текста", "После скобок не ставят ни точку, ни слова."),
        example=change(
            good="(заказ, срочность)",
            bad="(заказ, срочность).",
            underline=").",
        ),
    ),
    Check(
        "call-not-mention",
        en=(
            "A call of an algorithm lists its parameters",
            "The name alone does not say which values to pass.",
        ),
        ru=(
            "Вызов алгоритма записан с параметрами",
            "По одному названию неизвестно, какие значения передать.",
        ),
        example=change(
            good="«Выбор службы»(заказ, срочность)",
            bad="«Выбор службы» для заказа.",
            underline="«Выбор службы» для заказа",
        ),
    ),
    Check(
        "called-exists",
        en=("The called algorithm exists", "There is no document with this name."),
        ru=("Вызванный алгоритм существует", "Документа с названием из вызова нет."),
        example=change(
            good="«Выбор службы»(",
            bad="«Расчёт веса»(",
            underline="«Расчёт веса»",
        ),
    ),
    Check(
        "call-ready-values",
        en=("A call uses columns that are already filled", "The row below fills the column “Label”."),
        ru=("В вызове используются заполненные колонки", "Колонку «Метка» заполняет строка ниже."),
        example=change(
            good="(заказ, срочность)",
            bad="(заказ, метка)",
            underline="метка",
        ),
    ),
    Check(
        "call-arguments",
        en=(
            "The values in a call match the input of the algorithm",
            "“Choice of service” needs two parameters.",
        ),
        ru=(
            "Значения в вызове соответствуют входу алгоритма",
            "У алгоритма «Выбор службы» два параметра.",
        ),
        example=change(
            good="(заказ, срочность)",
            bad="(заказ)",
            underline="(заказ)",
        ),
    ),
    Check(
        "call-output",
        en=(
            "The column has the name of the output",
            "The called algorithm returns “Service”, not “Warehouse”.",
        ),
        ru=(
            "Колонка названа так же, как выход алгоритма",
            "Вызванный алгоритм возвращает «Службу», а не «Склад».",
        ),
        example=change(
            good="| «Служба» | «Выбор службы»",
            bad="| Склад | «Выбор службы»",
            underline="Склад",
        ),
    ),
    Check(
        "no-self-call",
        en=(
            "An algorithm does not call itself",
            "A call through another algorithm is not allowed either: here “Choice of service” calls the first one.",
        ),
        ru=(
            "Алгоритм не вызывает сам себя",
            "Вызов через другой алгоритм тоже запрещён: здесь «Выбор службы» вызывает исходный алгоритм.",
        ),
        example=Example(
            run=run_service,
            good=SERVICE,
            bad=SERVICE.replace("Найти службу по заказу и срочности.", "«Отправка»(заказ)"),
            underline="«Отправка»(заказ)",
        ),
    ),
    Check(
        "callers-still-work",
        en=(
            "After an edit the calls of the algorithm stay correct",
            "The parameter is renamed, but another algorithm passes the old name.",
        ),
        ru=(
            "После правки алгоритма вызовы алгоритма остаются верными",
            "Параметр переименован, но другой алгоритм передаёт старое название.",
        ),
        example=Example(
            run=run_callers,
            good=SERVICE,
            bad=SERVICE.replace("| Срочность | Когда", "| Срок | Когда"),
            underline="Срок",
        ),
    ),
    Check(
        "known-values",
        en=("The result holds only possible values", "No action writes “yesterday”."),
        ru=(
            "Результат содержит только возможные значения",
            "Ни одно действие не записывает «вчера».",
        ),
        example=change(
            good="| 1 | `центр` | `сегодня` |",
            bad="| 1 | `центр` | `вчера` |",
            underline="вчера",
            run=run_day,
            document=DAY,
        ),
    ),
    Check(
        "result-follows-conditions",
        en=(
            "The result follows from the conditions",
            "For the zone “centre” the action writes “today”, but the example shows “tomorrow”.",
        ),
        ru=(
            "Результат следует из условий",
            "Для зоны «центр» действие записывает «сегодня», а в примере указано «завтра».",
        ),
        example=change(
            good="| 1 | `центр` | `сегодня` |",
            bad="| 1 | `центр` | `завтра` |",
            underline="завтра",
            run=run_day,
            document=DAY,
        ),
    ),
    Check(
        "result-columns",
        en=(
            "The table of an example has only columns of the algorithm",
            "No step fills the column “Warehouse”.",
        ),
        ru=("Таблица примера содержит только колонки алгоритма", "Колонку «Склад» не заполняет ни один шаг."),
        example=change(
            good="| № | Срочность | Зона | **Служба**",
            bad="| № | Срочность | Склад | **Служба**",
            underline="Склад",
        ),
    ),
    Check(
        "result-is-complete",
        en=(
            "The table of the result holds every column it needs",
            "The first table needs the input, every table needs the columns of its step, the last one needs the output. Here the output “Label” is missing.",
        ),
        ru=(
            "Таблица результата содержит каждую обязательную колонку",
            "Таблица первого шага содержит вход, таблица каждого шага — колонки шага, таблица последнего шага — выход. В примере нет выхода «Метка».",
        ),
        example=change(
            good="| **Служба** | **Метка** |",
            bad="| **Служба** | Итог |",
            underline="Итог",
        ),
    ),
    Check(
        "row-numbers",
        en=(
            "The rows of an example are numbered by runs",
            "Runs have the numbers 1, 2, 3. Parts of row 1 are 1.1 and 1.2.",
        ),
        ru=(
            "Строки примера пронумерованы по запускам",
            "Запуски имеют номера 1, 2, 3, части строки 1 — номера 1.1 и 1.2.",
        ),
        example=change(
            good="| 1 | Срочная | `центр` | `курьер` |",
            bad="| 2 | Срочная | `центр` | `курьер` |",
            underline="2",
        ),
    ),
    Check(
        "split-is-declared",
        en=(
            "The action “Разделить строку” (split the row) or a call of an algorithm splits a row",
            "The example has rows 1.1 and 1.2, but no action splits the row.",
        ),
        ru=(
            "Строку делит действие «Разделить строку» или вызов алгоритма",
            "В примере есть строки 1.1 и 1.2, но действия «Разделить строку» нет.",
        ),
        example=change(
            good="Разделить строку по предметам заказа.",
            bad="Найти предмет заказа.",
            underline="Найти",
            document=STOCK,
        ),
    ),
    Check(
        "stable-values",
        en=(
            "A value stays the same from step to step",
            "Step 1 writes “express”, and step 2 shows “standard”.",
        ),
        ru=(
            "Значение не меняется от шага к шагу",
            "На шаге 1 записано «Срочная», на шаге 2 указано «Обычная».",
        ),
        example=change(
            good="| 1 | Срочная | `центр` | `курьер` |",
            bad="| 1 | Обычная | `центр` | `курьер` |",
            underline="Обычная",
        ),
    ),
    Check(
        "example-rows-exist",
        en=("An example refers to existing rows", "The table has only one row."),
        ru=("Пример ссылается на существующие строки", "В таблице одна строка."),
        example=change(
            place=f"{SUM} | «Срочная, центр, курьер»",
            good=f"{SUM} | строка 1",
            bad=f"{SUM} | строки 1–4",
            underline="1–4",
        ),
    ),
    Check(
        "nothing-found-is-covered",
        en=("The case when a search finds nothing is described", "The price list may have no such district."),
        ru=("Описан случай, когда поиск не дал результата", "Района из заказа может не быть в тарифах."),
        example=change(
            good=f"{FIND} | Тверская, 5 — центр |\n|  | {NOT_FOUND} |  |",
            bad=f"{FIND} | Тверская, 5 — центр |",
            underline=FIND,
        ),
    ),
    Check(
        "tie-is-broken",
        en=("The text says which of equal values to take", "Two districts can be equally near."),
        ru=("Указано, какое из равных значений выбрать", "Два района могут быть на одинаковом расстоянии."),
        example=change(
            place=FIND,
            good="Найти ближайший к адресу заказа район, а из равных — первый по алфавиту.",
            bad="Найти ближайший к адресу заказа район.",
            underline="ближайший",
        ),
    ),
]
