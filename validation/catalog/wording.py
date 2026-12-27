"""Checks of the script "Wording"."""

from __future__ import annotations

from functools import partial

from validation import wording
from validation.catalog.fixtures import ABOUT, GUIDES, SHIPMENT, SUM
from validation.catalog.model import Check, Example, Group, Part

OTHERS = wording.Documents(texts={"Справочники": GUIDES})
run_action = partial(wording.check, "Отправка", True, rest=OTHERS)
run_term = partial(wording.check, "Возврат", False, rest=OTHERS)


def act(*, good: str, bad: str, underline: str = "") -> Example:
    """The place that changes is the last action of the algorithm."""
    return _in_shipment(SUM, good, bad, underline)


def about(*, good: str, bad: str, underline: str = "") -> Example:
    """The place that changes is the description of the input."""
    return _in_shipment(ABOUT, good, bad, underline)


def _in_shipment(place: str, good: str, bad: str, underline: str) -> Example:
    return Example(
        run=run_action,
        good=SHIPMENT.replace(place, good),
        bad=SHIPMENT.replace(place, bad),
        underline=underline,
        shown=(Part([bad]), Part([good])),
    )


def term(*, good: str, bad: str, underline: str = "") -> Example:
    """A whole document that defines a term."""
    shown = (
        Part([line for line in bad.split("\n") if line]),
        Part([line for line in good.split("\n") if line]),
    )
    return Example(run=run_term, good=good, bad=bad, underline=underline, shown=shown)


GROUPS = [
    Group(
        "one-thing",
        en=("One thing per row", "Can a row be read as two rows?"),
        ru=("Одно в строке", "Можно ли прочитать строку как две?"),
        checks=[
            Check(
                "one-sentence",
                en=(
                    "One row holds one sentence",
                    "A second sentence hides a second action. The cell ends with a full stop.",
                ),
                ru=(
                    "В строке одно предложение",
                    "Второе предложение прячет второе действие. В конце ячейки стоит точка.",
                ),
                example=act(
                    good="Найти адрес заказа.",
                    bad="Найти адрес заказа. Проверить.",
                    underline="Проверить.",
                ),
            ),
            Check(
                "one-action-per-row",
                en=(
                    "One row holds one action",
                    "Two verbs in one row are two rows: each result needs its own place.",
                ),
                ru=(
                    "В строке одно действие",
                    "Два глагола — это две строки: у каждого результата своё место.",
                ),
                example=act(
                    good="Найти адрес.",
                    bad="Найти адрес и записать зону.",
                    underline="и записать",
                ),
            ),
            Check(
                "one-condition-per-row",
                en=("One row holds one condition", "“Otherwise” is a second case. It goes to its own row."),
                ru=("В строке одно условие", "«Иначе» — это второй случай, ему нужна своя строка."),
                example=act(
                    good="Если заказ срочный, записать курьера.",
                    bad="Если заказ срочный, записать курьера, иначе записать почту.",
                    underline=", иначе",
                ),
            ),
            Check(
                "single-meaning-condition",
                en=("No “and” or “or” inside a condition", "It can be read in two ways. Split it into rows."),
                ru=("В условии нет «и» и «или»", "Такое условие читается двояко. Разбейте его на строки."),
                example=act(
                    good="Если адрес есть, сложить адрес и зону.",
                    bad="Если адрес есть и зона есть, сложить адрес и зону.",
                    underline="есть и зона",
                ),
            ),
            Check(
                "length-limit",
                en=(
                    "An action has at most 110 characters",
                    "A long action usually contains two. Any other sentence has at most 200.",
                ),
                ru=(
                    "В действии не больше 110 знаков",
                    "В длинном действии обычно спрятано два. В любом другом предложении — до 200.",
                ),
                example=act(
                    good="Сложить адрес, зону и службу.",
                    bad="Сложить адрес, зону и службу в том порядке, в котором каждая колонка стоит в таблице результата первого и второго шага.",
                ),
            ),
            Check(
                "no-parentheses",
                en=("No parentheses or slashes", "Is the word in parentheses optional, or is it a synonym?"),
                ru=("Нет скобок и косой черты", "Слово в скобках можно пропустить или это синоним?"),
                example=act(
                    good="Сложить адрес и зону.",
                    bad="Сложить адрес (зону).",
                    underline="(зону)",
                ),
            ),
        ],
    ),
    Group(
        "sentence-form",
        en=("Sentence form", "Does every action read in the same way?"),
        ru=("Форма предложения", "Все ли действия читаются одинаково?"),
        checks=[
            Check(
                "condition-first",
                en=("The condition comes first", "The reader must know the condition before the action."),
                ru=(
                    "Условие стоит первым",
                    "Читатель сначала узнаёт, когда действовать, а потом — что делать.",
                ),
                example=act(
                    good="Если заказ срочный, записать курьера.",
                    bad="Записать курьера, если заказ срочный.",
                    underline="если заказ срочный",
                ),
            ),
            Check(
                "verb-first",
                en=("An action starts with a verb", "Without a verb it is not clear what to do."),
                ru=("Действие начинается с глагола", "Без глагола непонятно, что сделать."),
                example=act(
                    good="Сложить адрес и зону.",
                    bad="Адрес вместе с зоной.",
                    underline="Адрес вместе",
                ),
            ),
            Check(
                "impersonal",
                en=("No “we” and no “you”", "A rule does not depend on who follows it."),
                ru=("Без «мы» и «вы»", "Правило не зависит от того, кто его выполняет."),
                example=about(
                    good="Заказ, взятый из корзины",
                    bad="Заказ, который мы берём из корзины",
                    underline="мы берём",
                ),
            ),
            Check(
                "say-what-to-do",
                en=("Say what to do, not what to avoid", "A ban does not tell which value to write."),
                ru=("Сказано, что делать, а не чего избегать", "Запрет не говорит, какое значение записать."),
                example=act(
                    good="Если адреса нет, записать «нет».",
                    bad="Если адреса нет, не записывать зону.",
                    underline="не записывать",
                ),
            ),
            Check(
                "no-double-negation",
                en=("No double negation", "Two negatives are read as a riddle."),
                ru=("Нет двойного отрицания", "Два «не» подряд приходится разгадывать."),
                example=about(
                    good="Заказ, который подходит",
                    bad="Заказ, который не может не подойти",
                    underline="не может не",
                ),
            ),
            Check(
                "no-reasons",
                en=("No reasons inside an action", "The reason belongs to the text around the table."),
                ru=("В действии нет причин", "Причине место в тексте рядом с таблицей."),
                example=act(
                    good="Сложить адрес и зону.",
                    bad="Сложить адрес и зону, чтобы получить метку.",
                    underline="чтобы получить метку",
                ),
            ),
            Check(
                "no-order-words",
                en=("Rows set the order", "“First” repeats what the table already shows."),
                ru=("Порядок задают строки", "«Сначала» повторяет то, что уже видно по таблице."),
                example=act(
                    good="Сложить адрес и зону.",
                    bad="Сначала сложить адрес и зону.",
                    underline="Сначала",
                ),
            ),
        ],
    ),
    Group(
        "which-one",
        en=("Which one", "Is it clear what the word points to?"),
        ru=("Какой именно", "Понятно ли, на что указывает слово?"),
        checks=[
            Check(
                "each-not-all",
                en=(
                    "Write “each” and name the thing",
                    "“All” does not say whether to handle the items one by one or together.",
                ),
                ru=(
                    "Пишите «каждый» и называйте предмет",
                    "«Все» не говорит, брать предметы по одному или вместе.",
                ),
                example=act(
                    good="Сложить каждую цену.",
                    bad="Сложить все цены.",
                    underline="все",
                ),
            ),
            Check(
                "name-after-each",
                en=("Name the thing after “each”", "Each what?"),
                ru=("После «каждый» назван предмет", "Каждый — кто или что?"),
                example=act(
                    good="Записать каждый адрес.",
                    bad="Записать каждый.",
                    underline="каждый",
                ),
            ),
            Check(
                "no-pronouns",
                en=(
                    "Repeat the name instead of a pronoun",
                    "A pronoun can point to two things in the row above.",
                ),
                ru=(
                    "Название вместо местоимения",
                    "В строке выше может быть два предмета, и «его» подойдёт к обоим.",
                ),
                example=act(
                    good="Сложить адрес с зоной.",
                    bad="Сложить его с зоной.",
                    underline="его",
                ),
            ),
            Check(
                "exact-reference",
                en=("Say exactly which one", "“The other” products: other than which?"),
                ru=("Сказано, какой именно", "Остальные товары — это какие?"),
                example=act(
                    good="Записать цену каждого товара.",
                    bad="Записать цену остальных товаров.",
                    underline="остальных",
                ),
            ),
        ],
    ),
    Group(
        "exact-words",
        en=("Exact words", "Will two people do the same thing?"),
        ru=("Точные слова", "Сделают ли два человека одно и то же?"),
        checks=[
            Check(
                "no-open-choice",
                en=("No choice without a rule", "“Or” leaves the decision to the reader."),
                ru=("Нет выбора без правила", "«Или» оставляет решение читателю."),
                example=act(
                    good="Записать курьера.",
                    bad="Записать курьера или почту.",
                    underline="или",
                ),
            ),
            Check(
                "no-escape-clauses",
                en=("No escape clauses", "“If necessary” hides a condition. State it."),
                ru=("Нет оговорок", "За «при необходимости» прячется условие. Назовите его."),
                example=act(
                    good="Если зона есть, сложить адрес и зону.",
                    bad="Сложить адрес и при необходимости зону.",
                    underline="при необходимости",
                ),
            ),
            Check(
                "closed-list",
                en=("A list is complete", "“Etc.” leaves the rest of the list to the reader."),
                ru=("Список закончен", "«И т. п.» оставляет конец списка читателю."),
                example=act(
                    good="Сложить адрес, зону и службу.",
                    bad="Сложить адрес, зону и т. п.",
                    underline="и т. п.",
                ),
            ),
            Check(
                "no-vague-words",
                en=("No words that cannot be checked", "“Suitable” is an opinion, not a test."),
                ru=("Нет слов, которые нельзя проверить", "«Подходящий» — это мнение, а не проверка."),
                example=act(
                    good="Выбрать службу по зоне.",
                    bad="Выбрать подходящую службу.",
                    underline="подходящую",
                ),
            ),
            Check(
                "no-absolutes",
                en=(
                    "No “always” and no “never”",
                    "The word promises every case, and nobody has listed them.",
                ),
                ru=("Без «всегда» и «никогда»", "Слово обещает каждый случай, но никто их не перечислил."),
                example=about(
                    good="Заказ, который привозит курьер",
                    bad="Заказ, который всегда привозит курьер",
                    underline="всегда",
                ),
            ),
            Check(
                "exact-amount",
                en=("The amount is exact", "“Several” is two for one reader and five for another."),
                ru=("Количество точное", "«Несколько» для одного читателя два, для другого пять."),
                example=act(
                    good="Записать два адреса.",
                    bad="Записать несколько адресов.",
                    underline="несколько",
                ),
            ),
            Check(
                "result-verb",
                en=("The verb gives a result", "After “check” nothing is written down."),
                ru=("Глагол даёт результат", "После «проверить» записывать нечего."),
                example=act(
                    good="Найти адрес заказа.",
                    bad="Проверить адрес заказа.",
                    underline="Проверить",
                ),
            ),
            Check(
                "full-comparison",
                en=("A comparison has two sides", "Cheaper than what?"),
                ru=("У сравнения две стороны", "Дешевле чего?"),
                example=act(
                    good="Выбрать службу дешевле почты.",
                    bad="Выбрать службу дешевле.",
                    underline="дешевле",
                ),
            ),
        ],
    ),
    Group(
        "terms",
        en=("Terms", "Does every name lead to a definition?"),
        ru=("Термины", "Ведёт ли каждое название к определению?"),
        checks=[
            Check(
                "known-names",
                en=("A quoted name exists", "The name in quotes must be defined in one of the documents."),
                ru=("Название в кавычках существует", "Оно должно быть определено в одном из документов."),
                example=act(
                    good="Найти зону по «Тарифам доставки».",
                    bad="Найти зону по «Словарю улиц».",
                    underline="«Словарю улиц»",
                ),
            ),
            Check(
                "definition-first",
                en=(
                    "The first sentence defines the term",
                    "The name of the document, a dash, and what it is.",
                ),
                ru=("Первое предложение определяет термин", "Название документа, тире и что это такое."),
                example=term(
                    good="**Возврат** — заказ, который вернул покупатель.", bad="Покупатель вернул заказ."
                ),
            ),
            Check(
                "one-definition",
                en=("A term is defined once", "Two definitions drift apart after the first edit."),
                ru=("Термин определён один раз", "После первой же правки два определения разойдутся."),
                example=term(
                    good="**Возврат** — ряд цен из «Тарифов доставки».",
                    bad="**Возврат** — ряд.\n\n- **Тарифы доставки** — цены.",
                    underline="**Тарифы доставки**",
                ),
            ),
            Check(
                "term-is-used",
                en=("A defined term is used", "A definition that no document needs can be removed."),
                ru=(
                    "Определённый термин используется",
                    "Определение, которое не нужно ни одному документу, можно убрать.",
                ),
                example=term(
                    good="**Возврат** — заказ, который едет на склад.\n\n- **Склад** — здание с товарами.",
                    bad="**Возврат** — заказ, который вернул покупатель.\n\n- **Склад** — здание с товарами.",
                    underline="**Склад**",
                ),
            ),
            Check(
                "definition-says-what",
                en=("A definition says what it is", "“Not an order” fits everything else in the world."),
                ru=("Определение говорит, что это", "«Не заказ» подходит ко всему остальному на свете."),
                example=term(
                    good="**Возврат** — заказ, который вернул покупатель.",
                    bad="**Возврат** — не заказ.",
                    underline="не заказ",
                ),
            ),
        ],
    ),
    Group(
        "finished-text",
        en=("Finished text", "Is anything left from the draft?"),
        ru=("Готовый текст", "Не осталось ли чего-то от черновика?"),
        checks=[
            Check(
                "no-stubs",
                en=("No placeholders", "An unfinished rule must not reach the reader."),
                ru=("Нет заглушек", "Недописанное правило не должно попасть к читателю."),
                example=about(
                    good="Покупка: товар и адрес",
                    bad="Покупка (уточнить)",
                    underline="(уточнить)",
                ),
            ),
            Check(
                "paired-marks",
                en=(
                    "Brackets and quotes are paired",
                    "Without the second bracket it is not clear where the remark ends.",
                ),
                ru=(
                    "Скобки и кавычки парные",
                    "Без второй скобки непонятно, где кончается пояснение.",
                ),
                example=about(
                    good="Покупка (товар и адрес)",
                    bad="Покупка (товар и адрес",
                    underline="(товар",
                ),
            ),
            Check(
                "typing-slips",
                en=(
                    "No typing slips",
                    "No space after a full stop, two spaces, straight quotes, a Latin letter inside a Russian word.",
                ),
                ru=(
                    "Нет описок",
                    "Нет пробела после точки, два пробела подряд, прямые кавычки, латинская буква в русском слове.",
                ),
                example=about(
                    good="Покупка: товар и адрес. Оплата отдельно",
                    bad="Покупка: товар и адрес.Оплата отдельно",
                    underline="адрес.Оплата",
                ),
            ),
            Check(
                "no-history",
                en=("No decision history", "The document says what is true now. Git keeps the history."),
                ru=("Нет истории решений", "Документ говорит, как сейчас. История хранится в git."),
                example=about(
                    good="Покупка: товар и адрес",
                    bad="Покупка, решено 19.12.2026",
                    underline="19.12.2026",
                ),
            ),
            Check(
                "no-repeats",
                en=("No repeated sentences", "The same rule in two places will be fixed in one of them."),
                ru=("Нет повторов предложений", "Одно правило в двух местах поправят только в одном."),
                example=term(
                    good="**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата.",
                    bad="**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата. Каждый возврат относится к одному заказу и хранит причину возврата.",
                ),
            ),
            Check(
                "own-example",
                en=(
                    "Every action has its own example",
                    "One example for two actions means that one of them is not shown.",
                ),
                ru=(
                    "У каждого действия свой пример",
                    "Один пример на два действия значит, что одно из них не показано.",
                ),
                example=Example(
                    run=run_action,
                    good=SHIPMENT,
                    bad=SHIPMENT.replace("| Тверская, 5 — центр |", "| чайник в 10:00 — срочная |"),
                    underline="чайник в 10:00 — срочная",
                ),
            ),
            Check(
                "spelling",
                en=(
                    "No misspelled words",
                    "The word is neither in the dictionary nor in the other documents.",
                ),
                ru=("Нет опечаток", "Слова нет ни в словаре, ни в других документах."),
                example=term(
                    good="**Возврат** — ряд заказов.",
                    bad="**Возврат** — ряд закказов.",
                    underline="закказов",
                ),
            ),
        ],
    ),
]
