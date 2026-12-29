"""Checks of the script "Wording"."""

from __future__ import annotations

from functools import partial

from validation import wording
from validation.catalog.fixtures import GUIDES, TASK
from validation.catalog.model import Check, Example, Part
from validation.catalog.object_example import change

OTHERS = wording.Documents(texts={"Справочники": GUIDES})
run_delivery = partial(wording.check, "Доставка", rest=OTHERS)
run_term = partial(wording.check, "Возврат", rest=OTHERS)


def sentence(*, good: str, bad: str, underline: str = "") -> Example:
    """The place that changes is one sentence of a correct document."""
    document = "# Доставка\n\n**Доставка** — перевозка заказа покупателю.\n\n{}\n"
    return Example(
        run=run_delivery,
        good=document.format(good),
        bad=document.format(bad),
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
        where="text",
        en=(
            "A sentence has at most 200 characters",
            "A long sentence is split into two.",
        ),
        ru=(
            "Длина предложения — не больше 200 знаков",
            "Длинное предложение разделяют на два.",
        ),
        example=sentence(
            good="Курьер забирает заказ со склада и привозит по адресу. После доставки курьер отправляет отчёт.",
            bad="Курьер забирает заказ со склада, проверяет упаковку, отмечает заказ в приложении, звонит покупателю, уточняет время, привозит заказ по адресу, получает подпись и отправляет отчёт о доставке менеджеру магазина.",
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
        example=sentence(
            good="Магазин берёт заказ из корзины.",
            bad="Мы берём заказ из корзины.",
            underline="Мы берём",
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
        example=sentence(
            good="Покупатель обязан подписать чек.",
            bad="Покупатель не может не подписать чек.",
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
        example=sentence(
            good="Склад проверяет каждый заказ.",
            bad="Склад проверяет все заказы.",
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
        example=sentence(
            good="Курьер звонит каждому покупателю.",
            bad="Курьер звонит каждому.",
            underline="каждому",
        ),
    ),
    Check(
        "no-pronouns",
        en=(
            "A name replaces a pronoun",
            "A pronoun does not show the thing when the text names two things.",
        ),
        ru=(
            "Вместо местоимения указано название",
            "По местоимению нельзя определить предмет, если в тексте названы два предмета.",
        ),
        example=sentence(
            good="Курьер привозит заказ покупателю.",
            bad="Курьер привозит его покупателю.",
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
        example=sentence(
            good="Склад проверяет вес каждого товара.",
            bad="Склад проверяет вес остальных товаров.",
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
        example=sentence(
            good="Если покупатель не отвечает, курьер звонит ещё раз.",
            bad="При необходимости курьер звонит ещё раз.",
            underline="При необходимости",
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
        example=sentence(
            good="Курьер привозит заказ, чек и договор.",
            bad="Курьер привозит заказ, чек и т. п.",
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
        example=sentence(
            good="Заказ везёт служба с наименьшей ценой.",
            bad="Заказ везёт подходящая служба.",
            underline="подходящая",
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
        example=sentence(
            good="Заказ привозит курьер.",
            bad="Заказ всегда привозит курьер.",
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
        example=sentence(
            good="Курьер звонит два раза.",
            bad="Курьер звонит несколько раз.",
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
        example=sentence(
            good="Курьер стоит дешевле почты.",
            bad="Курьер стоит дешевле.",
            underline="дешевле",
        ),
    ),
    Check(
        "definition-first",
        where="text",
        en=(
            "The first sentence defines the term",
            "The term is bold, an explanation follows the dash.",
        ),
        ru=(
            "Первое предложение определяет термин",
            "Термин выделяют жирным шрифтом, после тире записывают объяснение.",
        ),
        example=term(
            good="**Возврат** — заказ, который вернул покупатель.",
            bad="Покупатель вернул заказ.",
        ),
    ),
    Check(
        "one-definition",
        where="text",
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
            bad="**Возврат** — ряд цен из «Тарифов доставки».\n\n- **Тарифы доставки** — цены по районам.",
            underline="**Тарифы доставки**",
        ),
    ),
    Check(
        "term-is-used",
        where="text",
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
        where="text",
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
        example=sentence(
            good="Курьер привозит заказ и чек.",
            bad="Курьер привозит заказ (уточнить).",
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
        example=sentence(
            good="Курьер привозит заказ и чек.",
            bad="Курьер привозит заказ и чек или только заказ?",
            underline="или только заказ?",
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
        example=sentence(
            good="Курьер привозит документы (чек и договор).",
            bad="Курьер привозит документы (чек и договор.",
            underline="(чек",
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
        example=sentence(
            good="Курьер привозит заказ. Чек приходит по почте.",
            bad="Курьер привозит заказ.Чек приходит по почте.",
            underline="заказ.Чек",
        ),
    ),
    Check(
        "no-history",
        en=(
            "The document has no history of changes",
            "Git keeps the history of decisions.",
        ),
        ru=("Документ не содержит истории изменений", "Историю решений хранит git."),
        example=sentence(
            good="Заказ привозит курьер.",
            bad="Заказ привозит курьер, решено 19.12.2026.",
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
        example=sentence(
            good="Если сумма заказа больше 10 000 рублей, заказ везёт курьер.",
            bad="Если заказ большой, заказ везёт курьер.",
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
        example=sentence(
            good="Если сумма от 1000 рублей включительно до 5000 рублей не включая, заказ везёт курьер.",
            bad="Если сумма от 1000 до 5000 рублей, заказ везёт курьер.",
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
        example=change(
            good="Служба отвечает за 2 часа",
            bad="Служба отвечает за 2",
            underline="2",
            shown=(Part(["Служба отвечает за 2"]), Part(["Служба отвечает за 2 часа"])),
            base=TASK.replace("Служба отправки писем", "Служба отвечает за 2 часа"),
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
        example=sentence(
            good="Доставка стоит 10 % от суммы заказа.",
            bad="Доставка стоит 10 %.",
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
        example=sentence(
            good="Магазин отвечает за 2 часа.",
            bad="Магазин отвечает вовремя.",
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
