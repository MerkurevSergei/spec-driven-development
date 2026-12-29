"""Checks of the script "Wording"."""

from __future__ import annotations

from functools import partial

from validation import wording
from validation.catalog.fixtures import ABOUT, GUIDES, SHIPMENT, SUM
from validation.catalog.model import Check, Example, Part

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


CHECKS = [
    Check(
        "length-limit",
        where="prose",
        en=(
            "An action has at most 110 characters",
            "A long action usually consists of two. The limit for other sentences is 200.",
        ),
        ru=(
            "Длина действия — не больше 110 знаков",
            "Длинное действие разделяют на два. Длина предложения, которое не описывает действие, — не больше 200 знаков.",
        ),
        example=act(
            good="Сложить адрес, зону и службу.",
            bad="Сложить адрес, зону и службу в том порядке, в котором каждая колонка стоит в таблице результата первого и второго шага.",
        ),
    ),
    Check(
        "impersonal",
        en=(
            "The text is impersonal",
            "A rule does not depend on who follows it, so “we” and “you” are not needed.",
        ),
        ru=(
            "Текст написан безлично",
            "Правило не зависит от исполнителя, поэтому «мы» и «вы» не используют.",
        ),
        example=about(
            good="Заказ, взятый из корзины",
            bad="Заказ, который мы берём из корзины",
            underline="мы берём",
        ),
    ),
    Check(
        "no-double-negation",
        en=(
            "A sentence has no double negation",
            "Two negatives in one sentence are easy to misread.",
        ),
        ru=(
            "Предложение не содержит двойного отрицания",
            "Два «не» в одном предложении легко понять неверно.",
        ),
        example=about(
            good="Заказ, который подходит",
            bad="Заказ, который не может не подойти",
            underline="не может не",
        ),
    ),
    Check(
        "each-not-all",
        en=(
            "“Each” and the name of the thing replace “all”, “any” and “both”",
            "“All” does not say whether to handle the items one by one or together.",
        ),
        ru=(
            "Вместо «все», «любой» и «оба» указано «каждый» с названием предмета",
            "По слову «все» неизвестно, обрабатывать предметы по одному или вместе.",
        ),
        example=act(
            good="Сложить каждую цену.",
            bad="Сложить все цены.",
            underline="все",
        ),
    ),
    Check(
        "name-after-each",
        en=(
            "“Each” is followed by the name of the thing",
            "Without the name it is not known what the rule applies to.",
        ),
        ru=(
            "После «каждый» указан предмет",
            "Без названия предмета неизвестно, к чему относится правило.",
        ),
        example=act(
            good="Записать каждый адрес.",
            bad="Записать каждый.",
            underline="каждый",
        ),
    ),
    Check(
        "no-pronouns",
        en=(
            "A name replaces a pronoun",
            "A pronoun can refer to any item in the row above.",
        ),
        ru=(
            "Вместо местоимения указано название",
            "Местоимение может относиться к каждому предмету из строки выше.",
        ),
        example=act(
            good="Сложить адрес с зоной.",
            bad="Сложить его с зоной.",
            underline="его",
        ),
    ),
    Check(
        "exact-reference",
        en=(
            "The text says which thing it means",
            "“The other products” does not say which products are excluded.",
        ),
        ru=(
            "Указано, о каком предмете идёт речь",
            "По словам «остальные товары» неизвестно, какие товары исключены.",
        ),
        example=act(
            good="Записать цену каждого товара.",
            bad="Записать цену остальных товаров.",
            underline="остальных",
        ),
    ),
    Check(
        "no-escape-clauses",
        en=(
            "A condition replaces an escape clause",
            "“If necessary” does not say when the action is needed.",
        ),
        ru=(
            "Вместо оговорки указано условие",
            "Оговорка «при необходимости» не указывает условие действия.",
        ),
        example=act(
            good="Если зона есть, сложить адрес и зону.",
            bad="Сложить адрес и при необходимости зону.",
            underline="при необходимости",
        ),
    ),
    Check(
        "closed-list",
        en=(
            "A list is complete",
            "After “etc.” the reader decides what else is in the list.",
        ),
        ru=(
            "Перечень приведён полностью",
            "После «и т. п.» состав перечня определяет читатель.",
        ),
        example=act(
            good="Сложить адрес, зону и службу.",
            bad="Сложить адрес, зону и т. п.",
            underline="и т. п.",
        ),
    ),
    Check(
        "no-vague-words",
        en=(
            "Subjective words are not used",
            "“Suitable” is an opinion and cannot be checked.",
        ),
        ru=(
            "Оценочные слова не используются",
            "«Подходящий» — это оценка. Проверить оценку нельзя.",
        ),
        example=act(
            good="Выбрать службу по зоне.",
            bad="Выбрать подходящую службу.",
            underline="подходящую",
        ),
    ),
    Check(
        "no-absolutes",
        en=(
            "“Whole”, “always” and “never” are not used",
            "Such a word covers every case, but the cases are not listed.",
        ),
        ru=(
            "Слова «весь», «всегда» и «никогда» не используются",
            "Слово охватывает каждый случай, но случаи не перечислены.",
        ),
        example=about(
            good="Заказ, который привозит курьер",
            bad="Заказ, который всегда привозит курьер",
            underline="всегда",
        ),
    ),
    Check(
        "exact-amount",
        en=(
            "Amounts and frequencies are exact",
            "“Several” is two for one reader and five for another.",
        ),
        ru=(
            "Количество и частота указаны точно",
            "«Несколько» для одного читателя означает два, для другого — пять.",
        ),
        example=act(
            good="Записать два адреса.",
            bad="Записать несколько адресов.",
            underline="несколько",
        ),
    ),
    Check(
        "full-comparison",
        en=(
            "A comparison names both sides",
            "“Cheaper” does not say what to compare with.",
        ),
        ru=(
            "В сравнении указана каждая сторона",
            "По слову «дешевле» неизвестно, с чем сравнивать.",
        ),
        example=act(
            good="Выбрать службу дешевле почты.",
            bad="Выбрать службу дешевле.",
            underline="дешевле",
        ),
    ),
    Check(
        "definition-first",
        where="text",
        en=(
            "The first sentence defines the term",
            "The form of a definition: the term, a dash, an explanation.",
        ),
        ru=(
            "Первое предложение определяет термин",
            "Форма определения: термин, тире, объяснение.",
        ),
        example=term(
            good="**Возврат** — заказ, который вернул покупатель.",
            bad="Покупатель вернул заказ.",
        ),
    ),
    Check(
        "one-definition",
        where="prose",
        en=(
            "A term is defined once",
            "The document “Справочники” (reference tables) already defines “Тарифы доставки” (delivery rates). After an edit of one definition the other stays outdated.",
        ),
        ru=(
            "Термин определён один раз",
            "Документ «Справочники» уже определяет «Тарифы доставки». После правки одного определения второе останется старым.",
        ),
        example=term(
            good="**Возврат** — ряд цен из «Тарифов доставки».",
            bad="**Возврат** — ряд.\n\n- **Тарифы доставки** — цены.",
            underline="**Тарифы доставки**",
        ),
    ),
    Check(
        "term-is-used",
        where="prose",
        en=(
            "A defined term is used in the documents",
            "A term that no document needs is removed.",
        ),
        ru=(
            "Определённый термин используется в документах",
            "Термин, который не нужен ни одному документу, удаляют.",
        ),
        example=term(
            good="**Возврат** — заказ, который едет на склад.\n\n- **Склад** — здание с товарами.",
            bad="**Возврат** — заказ, который вернул покупатель.\n\n- **Склад** — здание с товарами.",
            underline="**Склад**",
        ),
    ),
    Check(
        "definition-says-what",
        where="prose",
        en=(
            "A definition names what the thing is",
            "“Not an order” fits any other thing.",
        ),
        ru=(
            "Определение называет признаки предмета",
            "Определение «не заказ» подходит к каждому предмету, кроме заказа.",
        ),
        example=term(
            good="**Возврат** — заказ, который вернул покупатель.",
            bad="**Возврат** — не заказ.",
            underline="не заказ",
        ),
    ),
    Check(
        "no-stubs",
        en=(
            "The text has no marks of unfinished work",
            "An unfinished rule cannot be carried out.",
        ),
        ru=(
            "Текст не содержит пометок о незаконченной работе",
            "Незаконченное правило нельзя выполнить.",
        ),
        example=about(
            good="Покупка: товар и адрес",
            bad="Покупка (уточнить)",
            underline="(уточнить)",
        ),
    ),
    Check(
        "no-questions",
        en=(
            "The text has no questions",
            "A question means that the decision is not made yet. The answer is written as a statement.",
        ),
        ru=(
            "Текст не содержит вопросов",
            "Вопрос означает, что решение не принято. Ответ записывают утверждением.",
        ),
        example=about(
            good="Покупка: товар и адрес",
            bad="Покупка: товар и адрес или только товар?",
            underline="или только товар?",
        ),
    ),
    Check(
        "paired-marks",
        en=(
            "Every bracket and quotation mark is closed",
            "Without the closing bracket it is not known where the remark ends.",
        ),
        ru=(
            "Каждая скобка и кавычка закрыта",
            "Без закрывающей скобки неизвестно, где заканчивается пояснение.",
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
            "Spaces and punctuation are correct",
            "Mistakes: no space after a full stop or a comma, a space before a comma or a full stop, two spaces, two full stops, straight quotes, a Latin letter inside a Russian word.",
        ),
        ru=(
            "Пробелы и знаки расставлены верно",
            "Ошибки: нет пробела после точки или запятой, лишний пробел перед точкой или запятой, два пробела подряд, две точки подряд, прямые кавычки, латинская буква в русском слове.",
        ),
        example=about(
            good="Покупка: товар и адрес. Оплата отдельно",
            bad="Покупка: товар и адрес.Оплата отдельно",
            underline="адрес.Оплата",
        ),
    ),
    Check(
        "no-history",
        en=(
            "The document has no history of changes",
            "Git keeps the history of decisions.",
        ),
        ru=("Документ не содержит истории изменений", "Историю решений хранит git."),
        example=about(
            good="Покупка: товар и адрес",
            bad="Покупка, решено 19.12.2026",
            underline="19.12.2026",
        ),
    ),
    Check(
        "no-repeats",
        en=(
            "Sentences are not repeated",
            "After an edit one of the two places stays outdated.",
        ),
        ru=(
            "Предложения не повторяются",
            "При правке одно из двух мест останется старым.",
        ),
        example=term(
            good="**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата.",
            bad="**Возврат** — ряд заказов. Каждый возврат относится к одному заказу и хранит причину возврата. Каждый возврат относится к одному заказу и хранит причину возврата.",
        ),
    ),
    Check(
        "own-example",
        where="algorithm",
        en=(
            "Every action has its own example",
            "A shared example shows only one of the two actions.",
        ),
        ru=(
            "У каждого действия есть свой пример",
            "Общий пример показывает только одно из двух действий.",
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
            "Words are spelled correctly",
            "The word is neither in the dictionary nor in the other documents.",
        ),
        ru=(
            "Слова написаны без ошибок",
            "Этого слова нет ни в словаре, ни в других документах.",
        ),
        example=term(
            good="**Возврат** — ряд заказов.",
            bad="**Возврат** — ряд закказов.",
            underline="закказов",
        ),
    ),
    Check(
        "measure-has-limit",
        en=(
            "A measure has a threshold",
            "Without a threshold both an order for 5 000 and an order for 50 000 can be called big.",
        ),
        ru=(
            "Для признака указан порог",
            "Без порога большим считают и заказ на 5 000 рублей, и заказ на 50 000.",
        ),
        example=act(
            good="Если сумма заказа больше 10 000 рублей, записать `курьер`.",
            bad="Если заказ большой, записать `курьер`.",
            underline="большой",
        ),
    ),
    Check(
        "range-ends",
        en=(
            "A range says whether its ends are included",
            "Otherwise it is not known whether the rule applies to an order for exactly 5 000.",
        ),
        ru=(
            "Указано, входят ли границы в диапазон",
            "Иначе неизвестно, относится ли правило к заказу ровно на 5 000 рублей.",
        ),
        example=act(
            good="Если сумма от 1000 рублей включительно до 5000 рублей не включая, записать `курьер`.",
            bad="Если сумма от 1000 до 5000 рублей, записать `курьер`.",
            underline="от 1000 до 5000",
        ),
    ),
    Check(
        "unit-is-named",
        en=("A number has a unit", "A term of “2” can mean two hours or two days."),
        ru=(
            "У числа указана единица измерения",
            "Срок «2» может означать два часа или два дня.",
        ),
        example=about(
            good="Заявка: срок ответа 2 часа",
            bad="Заявка: срок ответа 2",
            underline="2",
        ),
        checked=False,
    ),
    Check(
        "percent-of-what",
        en=(
            "A percentage has a base",
            "A discount of 10 % of the item price and of the order total are different numbers.",
        ),
        ru=(
            "Указано, от чего считается процент",
            "Скидка 10 % от цены товара и от суммы заказа — разные числа.",
        ),
        example=act(
            good="Записать скидку 10 % от суммы заказа.",
            bad="Записать скидку 10 %.",
            underline="10 %",
        ),
    ),
    Check(
        "exact-time",
        en=(
            "The time is exact",
            "“In time” cannot be checked. Give a period or an event.",
        ),
        ru=(
            "Срок указан точно",
            "Слово «вовремя» нельзя проверить. Нужен срок или событие.",
        ),
        example=about(
            good="Заявка: ответ приходит за 2 часа",
            bad="Заявка: ответ приходит вовремя",
            underline="вовремя",
        ),
    ),
    Check(
        "short-forms-explained",
        en=(
            "A short form is explained",
            "One explanation per folder: the full name, then the short form in brackets.",
        ),
        ru=(
            "Сокращение расшифровано",
            "Расшифровку дают один раз на папку: полное название, в скобках — сокращение.",
        ),
        example=term(
            good="**Возврат** — передача товара продавцу.\n\nПокупатель приносит товар в пункт выдачи (ПВЗ).",
            bad="**Возврат** — передача товара продавцу.\n\nПокупатель приносит товар в ПВЗ.",
            underline="ПВЗ",
        ),
    ),
]
