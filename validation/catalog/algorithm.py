"""Checks of the script "Algorithm"."""

from __future__ import annotations

from collections.abc import Mapping

from validation import algorithm
from validation.catalog.fixtures import (
    ABOUT,
    DAY,
    NOT_FOUND,
    PRODUCT,
    SERVICE,
    SHIPMENT,
    STOCK,
    SUM,
)
from validation.catalog.model import Check, Example, Part, Run
from validation.report import Report

OUTPUT = SHIPMENT[SHIPMENT.index("| Параметр | Описание |\n") : SHIPMENT.index("**Понятия:**")]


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
        ru=(
            "Обязательные параметры указаны первыми",
            "Порядок: «да», «да, если …», «нет».",
        ),
        example=change(
            place="адрес | да |",
            good="адрес | да |\n| Срок | Когда привезти | нет |",
            bad="адрес | нет |\n| Срок | Когда привезти | да |",
            underline="нет",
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
        ru=(
            "Каждое понятие алгоритма используется",
            "Понятие, которое в алгоритме не упомянуто, удаляют.",
        ),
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
        en=(
            "A column is filled before it is used",
            "The row below fills the column “Zone”.",
        ),
        ru=(
            "Колонка заполнена до использования",
            "Колонку «Зона» заполняет строка ниже.",
        ),
        example=change(
            good="Если заказ оформлен до полудня,",
            bad="Если зона заказа близко,",
            underline="зона",
        ),
    ),
    Check(
        "value-source",
        en=(
            "An action names the source of the value",
            "The action does not say which parts to add.",
        ),
        ru=(
            "Указано, откуда взять значение",
            "По действию неизвестно, какие части сложить.",
        ),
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
        ru=(
            "Для проверки условия есть данные",
            "На входе есть заказ, но сведений о погоде в заказе нет.",
        ),
        example=change(
            good="Если заказ оформлен до полудня,",
            bad="Если погода ясная,",
            underline="погода ясная",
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
        ru=(
            "Таблица примера содержит только колонки алгоритма",
            "Колонку «Склад» не заполняет ни один шаг.",
        ),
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
        "nothing-found-is-covered",
        en=(
            "The case when a search finds nothing is described",
            "The price list may have no such district.",
        ),
        ru=(
            "Описан случай, когда поиск не дал результата",
            "Района из заказа может не быть в тарифах.",
        ),
        example=change(
            good=f"{FIND} | Тверская, 5 — центр |\n|  | {NOT_FOUND} |  |",
            bad=f"{FIND} | Тверская, 5 — центр |",
            underline=FIND,
        ),
    ),
    Check(
        "tie-is-broken",
        en=(
            "The text says which of equal values to take",
            "Two districts can be equally near.",
        ),
        ru=(
            "Указано, какое из равных значений выбрать",
            "Два района могут быть на одинаковом расстоянии.",
        ),
        example=change(
            place=FIND,
            good="Найти ближайший к адресу заказа район, а из равных — первый по алфавиту.",
            bad="Найти ближайший к адресу заказа район.",
            underline="ближайший",
        ),
    ),
]
