"""Checks of the script "Algorithm"."""

from __future__ import annotations

from collections.abc import Mapping

from validation import algorithm
from validation.catalog.fixtures import (
    ABOUT,
    DAY,
    OTHERWISE,
    PRODUCT,
    SERVICE,
    SHIPMENT,
    STOCK,
    SUM,
)
from validation.catalog.model import Check, Example, Group, Part, Run
from validation.report import Report

OUTPUT = SHIPMENT[SHIPMENT.index("| Параметр | Описание |\n") : SHIPMENT.index("**Понятия:**")]
TERMS = SHIPMENT[SHIPMENT.index("**Понятия:**") : SHIPMENT.index("**Шаг 1.")]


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


GROUPS = [
    Group(
        "document-parts",
        en=("Document parts", "Is every part here, in the right order?"),
        ru=("Части документа", "Все ли части на месте и по порядку?"),
        checks=[
            Check(
                "definition-shape",
                en=(
                    "The first line says it is an algorithm",
                    "One sentence: the name, the word “algorithm” and what it does.",
                ),
                ru=(
                    "Первая строка говорит, что это алгоритм",
                    "Одно предложение: название, слово «алгоритм» и что он делает.",
                ),
                example=change(
                    good="**Отправка** — алгоритм, который",
                    bad="**Отправка** — то, что",
                    underline="то, что",
                ),
            ),
            Check(
                "required-parts",
                en=("Input, output and steps are there", "The heading “Output” has no table under it."),
                ru=("Есть вход, выход и шаги", "Под заголовком «Выход» нет таблицы."),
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
                    "Parts go in a fixed order",
                    "Input, output, terms, steps. A reader finds each part in the same place.",
                ),
                ru=(
                    "Части идут в одном порядке",
                    "Вход, выход, понятия, шаги. Читатель находит каждую часть на своём месте.",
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
                en=("No text outside the tables", "A rule in a paragraph is a rule nobody executes."),
                ru=("Вне таблиц нет текста", "Правило в абзаце никто не выполнит."),
                example=change(
                    good="**Шаг 2. Подпись**",
                    bad="Это важный шаг.\n\n**Шаг 2. Подпись**",
                    underline="Это важный шаг.",
                    shown=(Part(["Это важный шаг.", "**Шаг 2. Подпись**"]), Part(["**Шаг 2. Подпись**"])),
                ),
            ),
        ],
    ),
    Group(
        "tables",
        en=("Tables", "Are the tables built correctly?"),
        ru=("Таблицы", "Правильно ли построены таблицы?"),
        checks=[
            Check(
                "table-columns",
                en=("Table columns have fixed names", "The script recognises a table by its header."),
                ru=("У колонок постоянные названия", "Скрипт узнаёт таблицу по её шапке."),
                example=change(
                    good="| Заполняется | Действие | Пример |",
                    bad="| Поле | Действие | Пример |",
                    underline="Поле",
                ),
            ),
            Check(
                "no-duplicates",
                en=(
                    "A column appears once in a table",
                    "Two columns with one name: which one does the next step read?",
                ),
                ru=("Колонка в таблице одна", "Две колонки с одним названием: какую читает следующий шаг?"),
                example=change(
                    good="| № | Заказ | **Срочность** | Зона |",
                    bad="| № | Заказ | **Срочность** | Срочность |",
                ),
            ),
            Check(
                "step-numbers",
                en=("Steps are numbered in a row", "Step 3 after step 1: is step 2 missing?"),
                ru=("Шаги пронумерованы подряд", "После шага 1 идёт шаг 3: шаг 2 потерян?"),
                example=change(
                    good="**Шаг 2. Подпись**",
                    bad="**Шаг 3. Подпись**",
                    underline="Шаг 3",
                ),
            ),
            Check(
                "no-empty-cells",
                en=("No empty cells", "An empty cell can mean “no” or “forgot”."),
                ru=("Нет пустых ячеек", "Пустая ячейка значит «нет» или «забыли»?"),
                example=change(
                    good="| Покупка: товар и адрес | да |",
                    bad="| Покупка: товар и адрес |  |",
                ),
            ),
            Check(
                "unique-names",
                en=(
                    "Input and columns have different names",
                    "One name for two values makes every later row ambiguous.",
                ),
                ru=(
                    "Вход и колонки названы по-разному",
                    "Одно название у двух значений — и все строки ниже читаются двояко.",
                ),
                example=change(
                    good="| Зона | Найти",
                    bad="| Заказ | Найти",
                    underline="Заказ",
                ),
            ),
        ],
    ),
    Group(
        "input",
        en=("Input", "What does the algorithm receive?"),
        ru=("Вход", "Что получает алгоритм?"),
        checks=[
            Check(
                "link-instead-of-copy",
                en=(
                    "Link to an object, do not copy its fields",
                    "The fields are listed in the document of the object.",
                ),
                ru=("Ссылка на объект вместо копии его полей", "Поля перечислены в документе объекта."),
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
                    "“Required” is yes, no, or a condition",
                    "The script checks every call against this cell.",
                ),
                ru=(
                    "«Обязателен» — это да, нет или условие",
                    "По этой ячейке скрипт проверяет каждый вызов.",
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
                    "A condition names another parameter",
                    "“Yes, if there is no zone” — but the input has no “zone”.",
                ),
                ru=(
                    "Условие называет другой параметр",
                    "«Да, если нет зоны» — но параметра «зона» на входе нет.",
                ),
                example=change(
                    good="адрес | да |",
                    bad="адрес | да, если нет зоны |",
                    underline="зоны",
                ),
            ),
            Check(
                "parameter-order",
                en=("Required parameters go first", "Yes, then yes-if, then no."),
                ru=("Обязательные параметры идут первыми", "Сначала «да», потом «да, если», потом «нет»."),
                example=change(
                    place="адрес | да |",
                    good="адрес | да |\n| Срок | Когда привезти | нет |",
                    bad="адрес | нет |\n| Срок | Когда привезти | да |",
                    underline="нет",
                ),
            ),
            Check(
                "input-is-used",
                en=("Every input is used", "An input that no action reads is noise or a forgotten rule."),
                ru=("Каждый вход используется", "Если вход никто не читает, он лишний или забыто правило."),
                example=change(
                    good="адрес | да |",
                    bad="адрес | да |\n| Подарок | Нужна ли упаковка | да |",
                    underline="Подарок",
                ),
            ),
            Check(
                "missing-parameter",
                en=(
                    "Say what happens without an optional input",
                    "The parameter is optional, and no action covers its absence.",
                ),
                ru=(
                    "Сказано, что делать без необязательного входа",
                    "Параметр необязательный, а случай без него не описан.",
                ),
                example=change(
                    good="адрес | да |",
                    bad="адрес | нет |",
                    underline="нет",
                ),
            ),
        ],
    ),
    Group(
        "output",
        en=("Output", "Is every column filled once and used?"),
        ru=("Выход", "Каждая ли колонка заполнена один раз и нужна?"),
        checks=[
            Check(
                "output-is-filled",
                en=("Every output is filled", "No action fills “Weight”."),
                ru=("Каждый выход заполнен", "«Вес» не заполняет ни одно действие."),
                example=change(
                    good="| Метка | Как подписать посылку |",
                    bad="| Вес | Вес посылки |",
                    underline="Вес",
                ),
            ),
            Check(
                "column-is-used",
                en=("Every column is needed", "“Zone” is filled in step 1 and never read."),
                ru=("Каждая колонка нужна", "«Зона» заполнена в шаге 1, и дальше её никто не читает."),
                example=change(
                    good=SUM,
                    bad="Сложить срочность и службу.",
                ),
            ),
            Check(
                "concept-is-used",
                en=("Every term is used", "A term nobody mentions can be removed."),
                ru=("Каждое понятие используется", "Понятие, которое нигде не упомянуто, можно убрать."),
                example=change(
                    good="- **Район** —",
                    bad="- **Склад** —",
                    underline="Склад",
                ),
            ),
            Check(
                "one-place-per-column",
                en=(
                    "A column is filled in one place",
                    "To learn how a value appears, the reader opens one step, not two.",
                ),
                ru=(
                    "Колонка заполняется в одном месте",
                    "Чтобы узнать, откуда значение, достаточно открыть один шаг.",
                ),
                example=change(
                    good="| Зона | Найти",
                    bad="| Метка | Найти",
                    underline="Метка",
                ),
            ),
            Check(
                "no-early-use",
                en=("A column is filled before it is read", "“Zone” is filled in the next row."),
                ru=("Колонка заполнена до того, как её читают", "«Зона» заполняется строкой ниже."),
                example=change(
                    good="Если заказ оформлен до полудня,",
                    bad="Если зона заказа близко,",
                    underline="зона",
                ),
            ),
        ],
    ),
    Group(
        "conditions",
        en=("Conditions", "Is there one answer for every case?"),
        ru=("Условия", "Есть ли один ответ на каждый случай?"),
        checks=[
            Check(
                "no-repeated-condition",
                en=("Conditions in a column differ", "The second row replaces the first one without a word."),
                ru=("Условия в колонке разные", "Вторая строка молча заменяет первую."),
                example=change(
                    good=OTHERWISE,
                    bad="Если заказ оформлен до полудня, записать «нет».",
                    underline="Если заказ оформлен до полудня",
                ),
            ),
            Check(
                "one-default-action",
                en=(
                    "An action without “if” does not erase the rows above",
                    "It always runs, so the value above is lost.",
                ),
                ru=(
                    "Действие без «если» не стирает строки выше",
                    "Оно выполняется всегда, поэтому значение выше пропадает.",
                ),
                example=change(
                    good=OTHERWISE,
                    bad="Записать «нет».",
                    underline="Записать",
                ),
            ),
            Check(
                "remaining-case",
                en=("The remaining case is covered", "What is the value when no condition is true?"),
                ru=("Остальной случай описан", "Какое значение записать, если не выполнено ни одно условие?"),
                example=change(
                    good=f"|  | {OTHERWISE} |  |\n",
                    bad="",
                ),
            ),
            Check(
                "tested-value-exists",
                en=(
                    "A condition tests a value that can appear",
                    "No action writes “soon”, so the condition is never true.",
                ),
                ru=(
                    "Условие проверяет значение, которое бывает",
                    "«Скоро» не записывает ни одно действие, поэтому условие никогда не выполнится.",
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
                    "No jumps between steps",
                    "The rows set the order. A jump makes a loop nobody can follow.",
                ),
                ru=(
                    "Нет переходов между шагами",
                    "Порядок задают строки. Переход создаёт петлю, за которой трудно уследить.",
                ),
                example=change(
                    good=SUM,
                    bad="Вернуться к шагу 1 для метки.",
                    underline="Вернуться к шагу 1",
                ),
            ),
        ],
    ),
    Group(
        "value-source",
        en=("Source of a value", "Where does the value come from?"),
        ru=("Источник значения", "Откуда берётся значение?"),
        checks=[
            Check(
                "value-source",
                en=("The action says where the value comes from", "Which parts?"),
                ru=("Сказано, откуда взять значение", "Какие части?"),
                example=change(
                    good=SUM,
                    bad="Сложить части.",
                    underline="части",
                ),
            ),
            Check(
                "how-to-find",
                en=(
                    "The action says how to find the value",
                    "“Write the label of the order” only repeats the column title.",
                ),
                ru=(
                    "Сказано, как найти значение",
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
                    "It is clear how to check the condition",
                    "The input has an order. It says nothing about the weather.",
                ),
                ru=("Понятно, как проверить условие", "На входе есть заказ. О погоде он ничего не говорит."),
                example=change(
                    good="Если заказ оформлен до полудня,", bad="Если погода ясная,", underline="погода ясная"
                ),
            ),
            Check(
                "known-field",
                en=(
                    "The object has this field",
                    "A “Product” has a price, a discount and a weight. It has no brand.",
                ),
                ru=("У объекта есть такое поле", "У «Товара» есть цена, скидка и вес. Бренда нет."),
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
                    "The object decides between its own fields",
                    "The choice is a rule of “Product”, so it lives in that document.",
                ),
                ru=(
                    "Между своими полями выбирает объект",
                    "Этот выбор — правило «Товара», ему место в документе «Товара».",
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
                en=("A field is taken as it is", "Converting the weight is a job of the object."),
                ru=("Поле берётся как есть", "Переводить вес — работа объекта."),
                example=change(
                    place=SUM,
                    good="Если у товара есть вес, записать вес товара.",
                    bad="Если у товара есть вес, перевести вес в граммы.",
                    underline="перевести",
                    run=run_product,
                ),
            ),
        ],
    ),
    Group(
        "calls",
        en=("Calls", "Does one algorithm use another correctly?"),
        ru=("Вызовы", "Правильно ли один алгоритм использует другой?"),
        checks=[
            Check(
                "call-shape",
                en=("A call is the whole action", "No full stop and no words after the brackets."),
                ru=("Вызов занимает всё действие", "После скобок нет ни точки, ни слов."),
                example=change(
                    good="(заказ, срочность)",
                    bad="(заказ, срочность).",
                    underline=").",
                ),
            ),
            Check(
                "call-not-mention",
                en=(
                    "An algorithm is called, not mentioned",
                    "The name without brackets does not say what to pass.",
                ),
                ru=("Алгоритм вызван, а не упомянут", "Название без скобок не говорит, что передать."),
                example=change(
                    good="«Выбор службы»(заказ, срочность)",
                    bad="«Выбор службы» для заказа.",
                    underline="«Выбор службы» для заказа",
                ),
            ),
            Check(
                "called-exists",
                en=("The called algorithm exists", "There is no document with this name."),
                ru=("Вызванный алгоритм существует", "Документа с таким названием нет."),
                example=change(
                    good="«Выбор службы»(",
                    bad="«Расчёт веса»(",
                    underline="«Расчёт веса»",
                ),
            ),
            Check(
                "call-ready-values",
                en=("Only ready values are passed", "“Label” is filled one row below."),
                ru=("Передаются готовые значения", "«Метка» заполняется строкой ниже."),
                example=change(
                    good="(заказ, срочность)",
                    bad="(заказ, метка)",
                    underline="метка",
                ),
            ),
            Check(
                "call-arguments",
                en=("All required parameters are passed", "“Choice of service” needs two parameters."),
                ru=("Переданы все обязательные параметры", "«Выбору службы» нужны два параметра."),
                example=change(
                    good="(заказ, срочность)",
                    bad="(заказ)",
                    underline="(заказ)",
                ),
            ),
            Check(
                "call-output",
                en=(
                    "The column is named after the output",
                    "The called algorithm returns “Service”, not “Warehouse”.",
                ),
                ru=("Колонка названа как выход", "Вызванный алгоритм возвращает «Службу», а не «Склад»."),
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
                    "Directly or through another algorithm: here “Choice of service” calls back.",
                ),
                ru=(
                    "Алгоритм не вызывает сам себя",
                    "Ни прямо, ни через другой: здесь «Выбор службы» вызывает его обратно.",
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
                    "An edit does not break the callers",
                    "The parameter was renamed, and another algorithm still passes the old name.",
                ),
                ru=(
                    "Правка не ломает тех, кто вызывает",
                    "Параметр переименован, а другой алгоритм передаёт старое название.",
                ),
                example=Example(
                    run=run_callers,
                    good=SERVICE,
                    bad=SERVICE.replace("| Срочность | Когда", "| Срок | Когда"),
                    underline="Срок",
                ),
            ),
        ],
    ),
    Group(
        "worked-example",
        en=("Worked example", "Does the example follow the rules?"),
        ru=("Разбор примера", "Следует ли пример правилам?"),
        checks=[
            Check(
                "known-values",
                en=("The result holds a value that actions can write", "No action writes “yesterday”."),
                ru=(
                    "В результате значение, которое можно получить",
                    "«Вчера» не записывает ни одно действие.",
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
                    "The rule says: if the zone is “centre”, write “today”. The example shows “tomorrow”.",
                ),
                ru=(
                    "Результат следует из условий",
                    "По правилу для зоны «центр» нужно «сегодня». В примере стоит «завтра».",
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
                en=("The table shows columns that exist", "No step fills “Warehouse”."),
                ru=("В таблице колонки, которые есть", "«Склад» не заполняет ни один шаг."),
                example=change(
                    good="| № | Срочность | Зона | **Служба**",
                    bad="| № | Срочность | Склад | **Служба**",
                    underline="Склад",
                ),
            ),
            Check(
                "result-is-complete",
                en=(
                    "The last table shows every output",
                    "The output is called “Label”, and the table has no such column.",
                ),
                ru=(
                    "В последней таблице есть каждый выход",
                    "Выход называется «Метка», а такой колонки в таблице нет.",
                ),
                example=change(
                    good="| **Служба** | **Метка** |",
                    bad="| **Служба** | Итог |",
                    underline="Итог",
                ),
            ),
            Check(
                "row-numbers",
                en=("Row numbers show the run", "Runs are 1, 2, 3. Parts of row 1 are 1.1 and 1.2."),
                ru=("По номерам строк виден прогон", "Прогоны — 1, 2, 3. Части строки 1 — 1.1 и 1.2."),
                example=change(
                    good="| 1 | Срочная | `центр` | `курьер` |",
                    bad="| 2 | Срочная | `центр` | `курьер` |",
                    underline="2",
                ),
            ),
            Check(
                "split-is-declared",
                en=(
                    "Rows split only by an action",
                    "The table has rows 1.1 and 1.2, but no action splits the row.",
                ),
                ru=(
                    "Строку делит только действие",
                    "В таблице есть строки 1.1 и 1.2, но ни одно действие строку не делит.",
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
                    "A value does not change between steps",
                    "Step 1 wrote “express”. Step 2 shows “standard”.",
                ),
                ru=(
                    "Значение не меняется между шагами",
                    "В шаге 1 записано «Срочная», а в шаге 2 стоит «Обычная».",
                ),
                example=change(
                    good="| 1 | Срочная | `центр` | `курьер` |",
                    bad="| 1 | Обычная | `центр` | `курьер` |",
                    underline="Обычная",
                ),
            ),
            Check(
                "example-rows-exist",
                en=("The example points to a real row", "The table has one row."),
                ru=("Пример ссылается на существующую строку", "В таблице всего одна строка."),
                example=change(
                    place=f"{SUM} | «Срочная, центр, курьер»",
                    good=f"{SUM} | строка 1",
                    bad=f"{SUM} | строки 1–4",
                    underline="1–4",
                ),
            ),
        ],
    ),
]
