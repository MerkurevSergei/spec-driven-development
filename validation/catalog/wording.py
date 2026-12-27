"""Checks of the script "Wording"."""

from __future__ import annotations

from functools import partial

from validation import wording
from validation.catalog.fixtures import ABOUT, GUIDES, SHIPMENT, SUM
from validation.catalog.model import Check, Example, Group, Part

OTHERS = wording.Documents(texts={"Справочники": GUIDES})
run_action = partial(wording.check, "Отправка", True, rest=OTHERS)
run_term = partial(wording.check, "Возврат", False, rest=OTHERS)


def act(bad: str, good: str, says: str, mark: str) -> Example:
    """The place that changes is the last action of the algorithm."""
    shown = Part([bad]), Part([good])
    return Example(run_action, SHIPMENT.replace(SUM, bad), SHIPMENT.replace(SUM, good), says, mark, shown)


def about(bad: str, good: str, says: str, mark: str) -> Example:
    """The place that changes is the description of the input."""
    first = SHIPMENT.replace(ABOUT, bad)
    return Example(run_action, first, SHIPMENT.replace(ABOUT, good), says, mark, (Part([bad]), Part([good])))


def term(bad: str, good: str, says: str, mark: str) -> Example:
    """A whole document that defines a term."""
    shown = (
        Part([line for line in bad.split("\n") if line]),
        Part([line for line in good.split("\n") if line]),
    )
    return Example(run_term, bad, good, says, mark, shown)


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
                    "Найти адрес заказа. Проверить.", "Найти адрес заказа.", "одно предложение", "Проверить."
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
                example=act("Найти адрес и записать зону.", "Найти адрес.", "одно действие", "и записать"),
            ),
            Check(
                "one-condition-per-row",
                en=("One row holds one condition", "“Otherwise” is a second case. It goes to its own row."),
                ru=("В строке одно условие", "«Иначе» — это второй случай, ему нужна своя строка."),
                example=act(
                    "Если заказ срочный, записать курьера, иначе записать почту.",
                    "Если заказ срочный, записать курьера.",
                    "одно условие",
                    ", иначе",
                ),
            ),
            Check(
                "single-meaning-condition",
                en=("No “and” or “or” inside a condition", "It can be read in two ways. Split it into rows."),
                ru=("В условии нет «и» и «или»", "Такое условие читается двояко. Разбейте его на строки."),
                example=act(
                    "Если адрес есть и зона есть, сложить адрес и зону.",
                    "Если адрес есть, сложить адрес и зону.",
                    "читаются двояко",
                    "есть и зона",
                ),
            ),
            Check(
                "length-limit",
                en=("An action has at most 110 characters", "A long action usually contains two."),
                ru=("В действии не больше 110 знаков", "В длинном действии обычно спрятано два."),
                example=act(
                    "Сложить адрес, зону и службу в том порядке, в котором каждая колонка стоит в таблице результата первого и второго шага.",
                    "Сложить адрес, зону и службу.",
                    "короче",
                    "",
                ),
            ),
            Check(
                "no-parentheses",
                en=("No parentheses or slashes", "Is the word in parentheses optional, or is it a synonym?"),
                ru=("Нет скобок и косой черты", "Слово в скобках можно пропустить или это синоним?"),
                example=act("Сложить адрес (зону).", "Сложить адрес и зону.", "скобки", "(зону)"),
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
                    "Записать курьера, если заказ срочный.",
                    "Если заказ срочный, записать курьера.",
                    "стоит оно в начале",
                    "если заказ срочный",
                ),
            ),
            Check(
                "verb-first",
                en=("An action starts with a verb", "Without a verb it is not clear what to do."),
                ru=("Действие начинается с глагола", "Без глагола непонятно, что сделать."),
                example=act(
                    "Адрес вместе с зоной.", "Сложить адрес и зону.", "неопределённой форме", "Адрес вместе"
                ),
            ),
            Check(
                "impersonal",
                en=("No “we” and no “you”", "A rule does not depend on who follows it."),
                ru=("Без «мы» и «вы»", "Правило не зависит от того, кто его выполняет."),
                example=about(
                    "Заказ, который мы берём из корзины", "Заказ, взятый из корзины", "безличная", "мы берём"
                ),
            ),
            Check(
                "say-what-to-do",
                en=("Say what to do, not what to avoid", "A ban does not tell which value to write."),
                ru=("Сказано, что делать, а не чего избегать", "Запрет не говорит, какое значение записать."),
                example=act(
                    "Если адреса нет, не записывать зону.",
                    "Если адреса нет, записать «нет».",
                    "чего не делать",
                    "не записывать",
                ),
            ),
            Check(
                "no-double-negation",
                en=("No double negation", "Two negatives are read as a riddle."),
                ru=("Нет двойного отрицания", "Два «не» подряд приходится разгадывать."),
                example=about(
                    "Заказ, который не может не подойти",
                    "Заказ, который подходит",
                    "двойное отрицание",
                    "не может не",
                ),
            ),
            Check(
                "no-reasons",
                en=("No reasons inside an action", "The reason belongs to the text around the table."),
                ru=("В действии нет причин", "Причине место в тексте рядом с таблицей."),
                example=act(
                    "Сложить адрес и зону, чтобы получить метку.",
                    "Сложить адрес и зону.",
                    "цель, причина",
                    "чтобы получить метку",
                ),
            ),
            Check(
                "no-order-words",
                en=("Rows set the order", "“First” repeats what the table already shows."),
                ru=("Порядок задают строки", "«Сначала» повторяет то, что уже видно по таблице."),
                example=act(
                    "Сначала сложить адрес и зону.",
                    "Сложить адрес и зону.",
                    "порядок задают строки",
                    "Сначала",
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
                example=act("Сложить все цены.", "Сложить каждую цену.", "вместо «все»", "все"),
            ),
            Check(
                "name-after-each",
                en=("Name the thing after “each”", "Each what?"),
                ru=("После «каждый» назван предмет", "Каждый — кто или что?"),
                example=act("Записать каждый.", "Записать каждый адрес.", "после «каждый»", "каждый"),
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
                example=act("Сложить его с зоной.", "Сложить адрес с зоной.", "местоимение", "его"),
            ),
            Check(
                "exact-reference",
                en=("Say exactly which one", "“The other” products: other than which?"),
                ru=("Сказано, какой именно", "Остальные товары — это какие?"),
                example=act(
                    "Записать цену остальных товаров.",
                    "Записать цену каждого товара.",
                    "какой именно",
                    "остальных",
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
                example=act("Записать курьера или почту.", "Записать курьера.", "по какому правилу", "или"),
            ),
            Check(
                "no-escape-clauses",
                en=("No escape clauses", "“If necessary” hides a condition. State it."),
                ru=("Нет оговорок", "За «при необходимости» прячется условие. Назовите его."),
                example=act(
                    "Сложить адрес и при необходимости зону.",
                    "Если зона есть, сложить адрес и зону.",
                    "оговорка",
                    "при необходимости",
                ),
            ),
            Check(
                "closed-list",
                en=("A list is complete", "“Etc.” leaves the rest of the list to the reader."),
                ru=("Список закончен", "«И т. п.» оставляет конец списка читателю."),
                example=act(
                    "Сложить адрес, зону и т. п.",
                    "Сложить адрес, зону и службу.",
                    "открытый список",
                    "и т. п.",
                ),
            ),
            Check(
                "no-vague-words",
                en=("No words that cannot be checked", "“Suitable” is an opinion, not a test."),
                ru=("Нет слов, которые нельзя проверить", "«Подходящий» — это мнение, а не проверка."),
                example=act(
                    "Выбрать подходящую службу.", "Выбрать службу по зоне.", "неточное", "подходящую"
                ),
            ),
            Check(
                "exact-amount",
                en=("The amount is exact", "“Several” is two for one reader and five for another."),
                ru=("Количество точное", "«Несколько» для одного читателя два, для другого пять."),
                example=act(
                    "Записать несколько адресов.", "Записать два адреса.", "сколько именно", "несколько"
                ),
            ),
            Check(
                "result-verb",
                en=("The verb gives a result", "After “check” nothing is written down."),
                ru=("Глагол даёт результат", "После «проверить» записывать нечего."),
                example=act("Проверить адрес заказа.", "Найти адрес заказа.", "какой результат", "Проверить"),
            ),
            Check(
                "full-comparison",
                en=("A comparison has two sides", "Cheaper than what?"),
                ru=("У сравнения две стороны", "Дешевле чего?"),
                example=act("Выбрать службу дешевле.", "Выбрать службу дешевле почты.", "чем что", "дешевле"),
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
                    "Найти зону по «Словарю улиц».",
                    "Найти зону по «Тарифам доставки».",
                    "нет в документах",
                    "«Словарю улиц»",
                ),
            ),
            Check(
                "one-definition",
                en=("A term is defined once", "Two definitions drift apart after the first edit."),
                ru=("Термин определён один раз", "После первой же правки два определения разойдутся."),
                example=term(
                    "**Возврат** — ряд.\n\n- **Тарифы доставки** — цены.",
                    "**Возврат** — ряд цен из «Тарифов доставки».",
                    "определено и в",
                    "**Тарифы доставки**",
                ),
            ),
            Check(
                "definition-says-what",
                en=("A definition says what it is", "“Not an order” fits everything else in the world."),
                ru=("Определение говорит, что это", "«Не заказ» подходит ко всему остальному на свете."),
                example=term(
                    "**Возврат** — не заказ.",
                    "**Возврат** — заказ, который вернул покупатель.",
                    "а не чем это не является",
                    "не заказ",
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
                example=about("Покупка (уточнить)", "Покупка: товар и адрес", "заглушка", "(уточнить)"),
            ),
            Check(
                "paired-marks",
                en=(
                    "Brackets and quotes are paired",
                    "Also: no double spaces and no Latin letters inside Russian words.",
                ),
                ru=(
                    "Скобки и кавычки парные",
                    "Ещё скрипт ищет двойные пробелы и латинские буквы внутри русских слов.",
                ),
                example=about("Покупка (товар и адрес", "Покупка (товар и адрес)", "незакрытые", "(товар"),
            ),
            Check(
                "no-history",
                en=("No decision history", "The document says what is true now. Git keeps the history."),
                ru=("Нет истории решений", "Документ говорит, как сейчас. История хранится в git."),
                example=about(
                    "Покупка, решено 19.12.2026", "Покупка: товар и адрес", "дата или история", "19.12.2026"
                ),
            ),
            Check(
                "no-repeats",
                en=("No repeated sentences", "The same rule in two places will be fixed in one of them."),
                ru=("Нет повторов предложений", "Одно правило в двух местах поправят только в одном."),
                example=term(
                    "**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата. Каждый возврат относится к одному заказу и хранит причину возврата.",
                    "**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата.",
                    "повтор",
                    "",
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
                    run_action,
                    SHIPMENT.replace("| Тверская, 5 — центр |", "| чайник в 10:00 — срочная |"),
                    SHIPMENT,
                    "один пример",
                    "чайник в 10:00 — срочная",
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
                    "**Возврат** — ряд закказов.", "**Возврат** — ряд заказов.", "опечатка", "закказов"
                ),
            ),
        ],
    ),
]
