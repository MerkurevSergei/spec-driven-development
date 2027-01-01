"""Script "Wording": sentences and terms of any document.

The rules come from guides on writing requirements: INCOSE Guide to Writing Requirements, ISO/IEC/IEEE 29148,
NASA SE Handbook (appendix C). Pure functions: text in, messages out.

Every remark is a question, and a person decides.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import dropwhile

from validation.markdown import table_of, tidy, without_title
from validation.report import Report
from validation.words import (
    QUOTED,
    WORD,
    every,
    in_dictionary,
    mentions,
    names_in,
    parses,
    same_name,
    some,
    words,
)

MAX_SENTENCE = 200
# Words in the form they are searched in: «ё» is replaced with «е», so «всё» is «все»
TOTAL = re.compile(
    r"\b(?:все(?!\s+(?:еще|равно|же)\b|-таки)|всех|всем|всеми|люб(?:ой|ая|ое|ые|ого|ую|ых|ому|ым|ыми|ом|ою)|оба|обе|обоих|обеих|обоим|обеим|обоими|обеими)\b"
)
TOTAL_ONE = re.compile(r"(?<!скорее )\b(?:весь|вся|всю|всей|всего|всему|всегда|никогда)\b")
PRONOUN = re.compile(
    r"\b(?:он|она|оно|они|его|ее|ему|ей|им|ими|их|него|нее|ней|нему|ним|ними|них|нем"
    r"|[а-я]+-(?:то|нибудь|либо)|кое-[а-я]+|то(?! же|\s+есть)|того(?! же)|тому(?! же| подобн)|те(?! же)|тех(?! же))\b"
)
IN_TOTAL = re.compile(r"\bвсего(?=\s+(?:\d|[а-я]+(?:ов|ев|ей|ий)\b))")  # «всего 5», «всего товаров»
# «После того как заказ оплачен»: a conjunction, it does not stand for a thing
CONJUNCTION = re.compile(
    r"\b(?:после|до|вместо|для|из-за|ввиду|кроме|более|помимо) того,? (?:как|что|чтобы)\b|\b(?:кроме|более|помимо) того(?=,)"
    r"|\b(?:перед|тем) тем,? как\b"
)
IF_THEN = re.compile(r"(\bесли\b.*?,) то\b(?! же)")  # «если …, то …»: a part of the conjunction
THIS = frozenset({"этот", "такой", "данный"})
PERSONAL, OURS = frozenset({"1per", "2per"}), frozenset({"наш", "ваш"})
THIS_KIND = THIS | {"указанный", "соответствующий", "остальной", "прочий"}
LOOPHOLES = re.compile(
    r"\b(?:при необходимости|в случае необходимости|по мере (?:необходимости|возможности)|по возможности"
    r"|если (?:возможно|нужно|необходимо|потребуется|понадобится)|как правило|желательно|по усмотрению"
    r"|на выбор|по желанию)\b"
)
SOFT = re.compile(r"\b(?:обычно|самостоятельно)\b")
OPEN_LIST = re.compile(
    r"\bи т\. ?[пд]\.|\bи (?:др|пр)\.|\bи други[ехм]\w*|\bи подобн\w+|\bи прочее\b|\bи так далее\b|\bи тому подобн\w+"
)
VAGUE = re.compile(
    r"\b(?!достаточно\s+(?:\d|одн|двух|трех))(?:достаточно|правильно|кратко|быстро|понятно|возможно|скорее всего"
    r"|нужно(?!\s+[а-я]+(?:ть|ти|чь)\b)"  # «нужно сделать» is a duty
    r"|(?:достаточн|правильн|быстр|понятн|типичн|недостающ|похож|важн|удобн|подходящ)[а-я]{1,3}|нужн(?!о\b)[а-я]{1,3})\b"
)
AMOUNT = re.compile(
    r"\b(?:несколько|нескольким?и?|нескольких|много|мало|некотор[а-я]+|иногда|часто|редко|примерно|регулярно|периодически)\b"
    r"|\bоколо(?=\s+(?:\d|(?:двух|трех|четырех|пяти|шести|семи|восьми|девяти|[а-я]*десяти|[а-я]+дцати|сорока|девяноста|ста|тысячи|полутора|половины|часа|суток|недели|месяца|года)\b))"
)
MEASURES = frozenset(
    {
        "большой",
        "маленький",
        "крупный",
        "мелкий",
        "дорогой",
        "дешевый",
        "долгий",
        "короткий",
        "высокий",
    }
    | {"низкий"}
)
NUMBER = r"\d[\d\s]*(?:[.,:]\d+)?\s*(?:[а-я%₽$€]+\s+){0,2}"  # with a unit: «1000 рублей», «9:00»
MONTHS = "января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря"
RANGE = re.compile(
    rf"\b(?:от|с)\s+{NUMBER}до\s+\d[\d\s:]*|\bмежду\s+{NUMBER}и\s+\d[\d\s:]*"
    rf"|(?<![\d.–])\d+\s*–\s*\d+(?=\s+(?!(?:{MONTHS})\b)[а-я]|\s*[%₽$€])"
)
# In a condition a single end is a limit too: «если сумма до 5000», «если вес 5–10 кг»
LIMIT_IN_CONDITION = re.compile(rf"\bдо\s+{NUMBER}|(?<![\d.])\d+\s*–\s*\d+(?![\d.])")
# «пункты 1–4» are numbers of things, both ends are among them
NUMBERED = frozenset(
    {"вопрос", "глава", "номер", "правило", "пункт", "раздел", "рисунок"}
    | {"статья", "страница", "строка", "таблица", "шаг"}
)
ENDS_ARE_NAMED = re.compile(r"\b(?:включительно|включая|исключая)\b")
PERCENT = re.compile(r"(?:(\S+)\s+|^\s*)(\d+(?:[.,]\d+)?\s*(?:%|процент[а-я]*))(?=\s*([^.,;:()\d]*))")
COMPARED = frozenset(
    {
        "больше",
        "меньше",
        "более",
        "менее",
        "выше",
        "ниже",
        "превышает",
        "до",
        "от",
        "равен",
        "равна",
        "равно",
    }
    | {"равны", "≥", "≤", ">", "<", "="}
)
SOON = re.compile(
    r"\b(?:своевременн[а-я]+|вовремя|вскоре|скоро|срочно|оперативно|немедленно|незамедлительно|в ближайшее время"
    r"|в кратчайш(?:ие сроки|ий срок)|как можно скорее)\b"
)
SHORT_FORM = re.compile(r"(?<![\w-])(?:[А-ЯЁ]{2,5}|[A-Z]{2,5})(?![\w-])")
# Roman numerals, sizes of clothes and forms that nobody reads in full
KNOWN_FORM = re.compile(r"TODO|[IVXLC]+|X*[SL]|OK|ID|PDF|QR|URL|SMS|USB|GPS|API|HTTPS?|HTML|XML|JSON|CSV")
DEFINITION = re.compile(r"^ *(?:[-*+] |\d+\. )?\*\*([^*]+)\*\*(?: \([^)]+\))? — ", re.MULTILINE)
# a comment, a picture, a picture with a link, a line of links and the address of a link, the same as in «fmt_document-description»
BEFORE_DESCRIPTION = re.compile(
    r"<!--.*?(?:-->|\Z)|\[?!\[[^\]\n]*\]\([^)\n]*\)(?:\]\([^)\n]*\))?"
    r"|^ *(?:\[[^\]\n]+\]\([^)\n]*\)[ ·,|/]*)+$|^ {0,3}\[[^\]\n]+\]:[ \t]*\S+(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*$",
    re.DOTALL | re.MULTILINE,
)
# «Партия — это не заказ», but not «Партия — не менее десяти упаковок»
NOT_WHAT_IT_IS = re.compile(
    r"(?:это )?не (?!(?:менее|более|больше|меньше|выше|ниже|позже|позднее|раньше|ранее|дольше|короче|дальше|ближе)\b)",
    re.IGNORECASE,
)
DOUBLE_NOT = re.compile(r"\bне (?:мо[гж][а-я]*|мочь|вправе|име[а-я]+ права) не\b|\bнельзя не\b")
STUB = re.compile(
    r"\bTODO\b|\?\?\?|\((?:уточнить|дописать)[^)]*\)|^(?:уточнить|дописать)\.?$",
    re.IGNORECASE,
)
MARK = re.compile(r"^<!-- проверено ИИ: [0-9a-f]{12} -->\r?\n?", re.MULTILINE)  # of ai.py: not a text
FENCED = re.compile(r"^ *(`{3,}|~{3,})[^`\n]*\n.*?(?:^ *\1[`~]*[ \t]*$|\Z)", re.MULTILINE | re.DOTALL)
# «| Дата? |», «(Срок: Дата?)»: the type of a value that can be empty
OPTIONAL_TYPE = re.compile(
    r"(?:^|[|\[(.:]) *(?:(?:Строка|Число|Булево|Дата)(?:\([^)]*\))?|Ссылка\.\"[^\"]*\" *)\?(?= *(?:[|\]),=]|$))"
)
EMPHASIS = re.compile(r"\*+|(?<!\w)_+(?=\w)|(?<=\w)_+(?!\w)")  # «**каждого** товара», «__каждого__ товара»
INNER_QUOTE = re.compile(r"«[^«»]*»")
LINK_ADDRESS = re.compile(r"\]\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|https?://[^\s<>«»|]*[^\s<>«»|.,;:!?)]")
LINK = re.compile(rf"\[([^\]]+){LINK_ADDRESS.pattern}")
ASKED = re.compile(r"(?<!\?)\?+(?![A-Za-z0-9?/=&])")  # not a part of an address
MIXED = re.compile(r"[а-яё][a-z]|[a-z][а-яё]", re.IGNORECASE)
# A date alone can be a rule: «Срок оплаты — 31.12.2026»
DATE = (
    r"\b(?:\d{1,2}\.\d{2}\.\d{4}|[0-3]\d\.(?:0[1-9]|1[0-2])(?!\.\d)|\d{4}-\d{2}-\d{2}|\d{1,2} (?:"
    + MONTHS
    + r") \d{4})\b"
)
DECIDED = (
    r"\b(?:решен|изменен|добавлен|обновлен|утвержден|удален|исправлен|перенесен|согласован|убран)[аоы]?\b"
)
HISTORY = re.compile(rf"{DECIDED}[^|]*{DATE}|{DATE}[^|]*{DECIDED}|владел(?:ец|ьца) решил")
# What the rules read: every sentence, every line
OF_SENTENCE = (
    "text_sentence-length",
    "text_each-not-all",
    "text_name-after-each",
    "text_no-pronouns",
    "text_no-escape-clauses",
    "text_closed-list",
    "text_impersonal",
    "text_no-absolutes",
    "text_no-vague-words",
    "text_exact-amount",
    "text_exact-time",
    "text_range-ends",
    "text_percent-of-what",
    "text_no-double-negation",
    "text_exact-reference",
    "text_full-comparison",
    "text_measure-has-limit",
)
OF_LINE = ("text_no-stubs", "text_paired-marks", "text_typing-slips", "text_no-history")
HAS_NUMBER = re.compile(r"(?:\b(?:от|до|свыше|больше|более|меньше|менее)|[<>≤≥–-])\s*\d")


@dataclass
class Documents:
    """The other documents: names and repeats are compared with them."""

    texts: Mapping[str, str] = field(default_factory=dict)  # name of another document → its text
    names: Collection[str] = ()  # names defined outside the documents


def check(name: str, text: str, rest: Documents) -> Report:
    """Check a document that is not an object."""
    name, text, report = unicodedata.normalize("NFC", name), _without_code(text), Report()
    rest = _without_code_in(rest)
    for sentence in _texts(text):
        report.add(_wording(sentence, bold_names(text)), after=f": {sentence[:60]}")
    _check_marks(text, report)
    report.add(check_questions(text))
    report.add(check_terms(name, text, rest))
    _check_short_forms(_texts(text), text, rest, report)
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    return report


def check_notes(notes: Collection[str], rest: Documents) -> Report:
    """Check separate pieces of text, such as the descriptions in the document of an object.

    `check_terms` and `check_questions` are separate calls: they need the whole document.
    """
    report, text, rest = Report(), "\n\n".join(notes), _without_code_in(rest)
    for sentence in _sentences(text):
        report.add(_wording(sentence), after=f": {sentence[:60]}")
    _check_marks(text, report)
    _check_short_forms(notes, text, rest, report)
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    return report


def check_terms(name: str, text: str, rest: Documents) -> Report:
    """What the document and its terms are, and whether another document defines them too."""
    name, text, report = unicodedata.normalize("NFC", name), _without_code(text), Report()
    _check_definitions(name, text, report)
    _check_concepts(name, text, _without_code_in(rest), report)
    return report


def check_questions(text: str, stubs: bool = False) -> Report:
    """Questions of the author. A text for the user, code, an address and the type «Дата?» are not questions.

    stubs: «???» is a question too. It is for the texts where nobody looks for `text_no-stubs`.
    """
    what = "вопрос в тексте, записать ответ утверждением (текст экрана — в «ёлочках»)"
    report, lines = Report(), _without_code(text).split("\n")
    report.looks(sum(map(bool, lines)), "text_no-questions")
    for line in lines:
        bare = re.sub(r"`[^`]*`", _blank, line)
        for allowed in (
            INNER_QUOTE,
            INNER_QUOTE,
            LINK_ADDRESS,
            OPTIONAL_TYPE,
        ):  # twice: «Удалить «Лампу»?»
            bare = allowed.sub(_blank, bare)
        for mark in ASKED.finditer(bare):
            if len(mark[0]) > 2 and not stubs:
                continue
            starts = [end.start() + 1 for end in re.finditer(r"[.!?|]\s", bare[: mark.start()])]
            asked = line[starts[-1] if starts else 0 : mark.start()].strip(" #|>*_\\-")
            shown = f"{asked}?" if len(asked) <= 60 else f"{asked[:60]}…"
            if not re.search(r"\w", asked):  # a cell «?»: only the line up to the mark says where it is
                before = line[: mark.end()].strip()
                shown = before if len(before) <= 60 else f"{before[:30]}…{before[-29:]}"
            report.question("text_no-questions", f"{what}: {shown}")
    return report


@lru_cache(maxsize=2_000)
def _without_code(text: str) -> str:
    """Every rule about words reads this text: paragraphs in one line, no blocks of code."""
    return FENCED.sub("", tidy(MARK.sub("", text)))


def _without_code_in(rest: Documents) -> Documents:
    return Documents({name: _without_code(text) for name, text in rest.texts.items()}, rest.names)


def visible(text: str) -> str:
    """The text of a link without its address."""
    return LINK.sub(lambda link: link[1] or link[0], text)


def _blank(match: re.Match[str]) -> str:
    """Spaces of the same length: places in the line stay the same."""
    return " " * len(match[0])


def _prose(text: str) -> str:
    """The author's own words: no `code`, no «quoted names», «ё» is «е»."""
    return QUOTED.sub(" ", text.lower()).replace("ё", "е")


def _is(word: str, lemmas: Collection[str]) -> bool:
    if "данный" in lemmas and re.fullmatch(r"данн(?:ый|ая|ое|ого|ой|ому|ую|ом)", word):
        return True  # a form of «дать» too; «данным» is often «данные»
    return every(word, lambda p: p.lemma in lemmas)


def _found(pattern: re.Pattern[str], prose: str) -> Iterable[str]:
    return dict.fromkeys(pattern.findall(prose))


def _wording(text: str, terms: Collection[str] = ()) -> Report:
    """Rules for any text. terms: what the document defines, «**Крупный заказ** — от 10 000 рублей»."""
    length = len(re.sub(r"`[^`]*`", "", text))
    text = EMPHASIS.sub("", text)
    prose, report = _prose(text), Report()
    report.looks(1, *OF_SENTENCE)
    if length > MAX_SENTENCE:
        report.question("text_sentence-length", f"{length} знаков при пределе {MAX_SENTENCE}")
    for word in _found(TOTAL, prose):
        report.question("text_each-not-all", f"вместо «{word}» — «каждый» и что именно")
    for word in _found(PRONOUN, IF_THEN.sub(r"\1", CONJUNCTION.sub(" ", prose))):
        report.question("text_no-pronouns", f"местоимение «{word}»: назвать предмет")
    for word in _found(LOOPHOLES, prose):
        report.question("text_no-escape-clauses", f"оговорка «{word}»: назвать точное условие")
    for word in _found(OPEN_LIST, prose):
        report.question("text_closed-list", f"открытый список «{word}»: назвать каждый случай")
    if any(_is_personal(w) for w in words(prose)):
        report.question("text_impersonal", "форма безличная")
    if any(
        not _names_thing(text[m.end() :])
        for m in re.finditer(r"(?<!«)\bкажд[а-я]+|\bкажд[а-я]+\b(?!»)", text, re.IGNORECASE)
    ):
        report.question("text_name-after-each", "после «каждый» назвать предмет")
    for word in _found(TOTAL_ONE, IN_TOTAL.sub(" ", prose)):
        report.question("text_no-absolutes", f"«{word}» — что именно?")
    for word in _found(VAGUE, LOOPHOLES.sub(" ", prose)):
        report.question("text_no-vague-words", f"неточное «{word}»: сказать точнее?")
    for word in _found(AMOUNT, prose):
        report.question("text_exact-amount", f"«{word}» — сколько именно?")
    for word in _found(SOFT, prose):
        report.question("text_no-vague-words", f"«{word}» — уточнить?")
    for word in _found(SOON, prose):
        report.question("text_exact-time", f"«{word}» — через какое время?")
    ranges, condition = [*RANGE.finditer(prose)], prose
    if not ranges:
        _, _, condition = prose.partition("если ")
        ranges = [*LIMIT_IN_CONDITION.finditer(condition)]
    for limit, after in zip(ranges, [*ranges[1:], None]):  # «от 1 до 2 включительно, от 3 до 4»
        named = re.search(r"([а-я]+)\s+$", condition[: limit.start()])
        if named and limit[0][0].isdigit() and _is(named[1], NUMBERED):
            of_what = words(condition[: named.start()])[-1:]  # «длина строки 10–20 символов» is an amount
            if not (of_what and some(of_what[0], "NOUN") and some(named[1], "gent", "sing")):
                continue
        last_digit = limit.start() + max(i for i, sign in enumerate(limit[0]) if sign.isdigit())
        if not ENDS_ARE_NAMED.search(condition[last_digit : after.start() if after else None]):
            report.question("text_range-ends", f"«{limit[0].strip()}»: входит ли сама граница?")
    for share in PERCENT.finditer(prose):
        before, number, whose = share[1] or "", share[2], share[3]
        compared = before in COMPARED and not ("если" not in prose and before.startswith("рав"))
        base = re.search(
            r"\bот\s+([а-я]+)(?:(?! и )[^.,;:()])*$", prose[: share.start(2)]
        )  # «от суммы удерживают 5 %»
        if not (compared or _is_base(whose) or (base and some(base[1], "NOUN", "gent"))):
            report.question("text_percent-of-what", f"«{number}» — от чего?")
    if DOUBLE_NOT.search(prose):
        report.question("text_no-double-negation", "двойное отрицание")
    for dash, clause in re.findall(r"(—?)([^.,;:—()]*)", prose):
        said = words(clause)
        if dash and said[:1] == ["это"] and _is_thing(said[1:]):  # «Неделя — это семь дней»
            said = said[1:]
        pointed, vague = _pointing(said)
        for word in pointed:
            report.question("text_no-pronouns", f"«{word}» — назвать предмет")
        for word in vague:
            report.question("text_exact-reference", f"«{word}» — какой именно?")
        for word in _compared(words(clause), clause, prose):
            report.question("text_full-comparison", f"«{word}» — чем что?")
        for word in _unmeasured(words(clause), clause, terms):
            report.question("text_measure-has-limit", f"«{word}» — начиная с какого числа?")
    for verb, what in re.findall(r"\b([а-я]+) (что|чего)\b", prose):
        if some(verb, "INFN") or some(verb, "VERB"):
            report.question("text_no-pronouns", f"«{verb} {what}»: назвать предмет")
    return report


def _is_personal(word: str) -> bool:
    """«мы», «наш», «принимаем»: the last one is a rare participle too."""
    return every(word, lambda p: bool(p.tags & (PERSONAL | {"PRTS"})) or p.lemma in OURS) and not every(
        word, lambda p: "PRTS" in p.tags
    )


def _is_thing(tokens: list[str]) -> bool:
    """«семь дней», but not «повышает цену заказа»."""
    return any(some(w, "NOUN") for w in tokens) and not any(
        every(w, lambda p: "VERB" in p.tags) for w in tokens
    )


def _names_thing(rest: str) -> bool:
    """After «каждый» comes a noun or a name, with only adjectives before it."""
    tokens = re.findall(r"`[^`]*`|«[^»]*»|[а-яё]+(?:-[а-яё]+)*|[a-z]+|\S", rest.lower())
    for i, token in enumerate(tokens):
        if token.isdigit():  # «каждые 5 минут»
            continue
        if token[0] in "`«" or re.fullmatch(r"[a-z]+", token):
            return True
        if i == 0 and tokens[0] == "из":
            continue
        if not WORD.fullmatch(token):
            return False
        if some(token, "NOUN") and not some(token, "Anum"):  # «каждый второй»
            return True
        if not any(p.tags & {"ADJF", "PRTF", "NUMR", "ADVB"} for p in parses(token)):
            return False
    return False


def _pointing(tokens: list[str]) -> tuple[list[str], list[str]]:
    """«этот», «такой» without a noun is a violation; «этот случай», «остальные слова» is a question."""
    alone, vague = [], []
    for i, word in enumerate(tokens):
        if tokens[i + 1 : i + 2] == ["же"]:
            continue
        noun_later = any(some(w, "NOUN") for w in tokens[i + 1 :])
        if (
            _is(word, THIS | {"это"})
            and not noun_later
            or word == "это"
            and not _can_be_about(tokens[i + 1 :])
        ):
            alone.append(word)
        elif (
            _is(word, {"остальной"})
            or _is(word, THIS_KIND)
            and noun_later
            and _starts_with_noun(tokens[i + 1 :])
        ):
            vague.append(word)
    return alone, vague


def _can_be_about(tokens: list[str]) -> bool:
    """«это правило», «это склад»: the noun is in the same case as «это»."""
    noun = next(word for word in tokens if some(word, "NOUN"))
    return some(noun, "NOUN", "nomn") or some(noun, "NOUN", "accs")


def _starts_with_noun(tokens: list[str]) -> bool:
    """«товаров», «хрупких товаров»."""
    rest = dropwhile(lambda w: not some(w, "NOUN") and some(w, "ADJF"), tokens)
    return some(next(rest, ""), "NOUN")


def _compared(tokens: list[str], clause: str, prose: str) -> list[str]:
    """«не больше 100» names a number, «больше не используется» compares nothing."""
    if "чем" in words(prose):
        return []
    return [
        w
        for i, w in enumerate(tokens)
        if "COMP" in parses(w)[0].tags
        and tokens[i + 1 : i + 2] != ["не"]
        and not re.search(rf"\b{w}\s+\d", clause)
        and (  # «дешевле почты», but «дешевле на 100 рублей»
            tokens[i + 1 : i + 2] == ["на"] or not any(some(n, "NOUN", "gent") for n in tokens[i + 1 : i + 3])
        )
    ]


def _unmeasured(tokens: list[str], clause: str, terms: Collection[str]) -> list[str]:
    """«если заказ большой»: a measure in a condition without a number. «Самый большой» needs none."""
    if HAS_NUMBER.search(clause) or "чем" in tokens or not {"если", "когда", "для", "при"} & set(tokens):
        return []
    defined = {word for term in names_in(clause, terms) for word in tokens if _in_name(word, term)}
    return [
        word
        for before, word, after in zip(["", *tokens], tokens, [*tokens[1:], ""])
        if any(p.lemma in MEASURES and p.tags & {"ADJF", "ADJS"} for p in parses(word))
        and word not in defined
        and not any(p.lemma == "самый" for p in parses(before))
        and not any(p.lemma == "буква" for p in parses(after))
    ]


def _in_name(word: str, name: str) -> bool:
    return any(same_name(word, part) for part in words(name))


def _is_base(after: str) -> bool:
    """«от суммы», «суммы заказа», «общей суммы»."""
    for word in words(after):
        if some(word, "PREP") and word != "от":  # «при» is a form of «пря» too
            return False
        if word == "от" or (len(word) > 1 and some(word, "NOUN", "gent")):
            return True
        if not some(word, "ADJF", "gent"):
            return False
    return False


def _texts(text: str) -> list[str]:
    """Sentences outside tables and in every cell."""
    cells = [part for rows in tables_of(text) for row in rows for cell in row for part in _split(cell)]
    return [visible(part) for part in (*_sentences(text), *cells)]


def tables_of(text: str) -> list[list[list[str]]]:
    """A table can stand right under a heading, without an empty line."""
    return [
        rows
        for lines in re.findall(r"(?:^\|.*\n?)+", text, re.MULTILINE)
        if (rows := table_of(lines.strip()))
    ]


def _sentences(text: str) -> list[str]:
    """Sentences outside tables: a full stop, a space, then a capital letter, a quote or bold."""
    lines = [
        line.strip().removeprefix("- ")
        for line in without_title(text).split("\n")
        if line and not line.startswith("|")
    ]
    return [part for line in lines for part in _split(line)]


def _split(line: str) -> list[str]:
    return [part for part in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ«*])|(?<=[а-яё]{5}\.)\s+(?=\d)", line) if part]


def _check_marks(text: str, report: Report) -> None:
    """Placeholders, paired marks, typos in marks, decision history."""
    report.looks(sum(map(bool, text.split("\n"))), *OF_LINE)
    for line in text.split("\n"):
        start = line.strip()[:60]
        line = LINK_ADDRESS.sub(lambda link: "]" if link[0][0] == "]" else "`", line)
        bare = re.sub(r"`[^`]*`", " ", line)
        if any(STUB.search(cell.strip()) for cell in bare.split("|")):
            report.question("text_no-stubs", f"заглушка: {start}")
        if not all(
            _is_paired(one, *pair) for one, pair in ((_no_numbers(bare), "()"), (bare, "«»"), (bare, "[]"))
        ):
            report.question("text_paired-marks", f"незакрытые скобки или «ёлочки»: {start}")
        if "<br" in bare:
            report.question("text_typing-slips", f"перенос <br> в тексте: {start}")
        cells = (
            re.sub(r"`[^`]*`", "`", line).split("|")
            if line.startswith("|")
            else [re.sub(r"`[^`]*`", "`", line)]
        )
        if any(re.search(r"\S {2,}\S", cell) for cell in cells):
            report.question("text_typing-slips", f"двойной пробел: {start}")
        if re.search(r"[а-яёА-ЯЁ]{2,}\.(?:[а-яёА-ЯЁ]{2,}|[А-ЯЁ])", bare):
            report.question("text_typing-slips", f"после точки нет пробела: {start}")
        solid = re.sub(r"`[^`]*`", "`", line)  # «`центр` ближе»: the code keeps its place
        if re.search(r"[а-яё0-9»)] +(?:[,;]|[.!?](?=\s|$))", solid, re.IGNORECASE):
            report.question("text_typing-slips", f"пробел перед знаком: {start}")
        if re.search(r"[а-яё»)][,;][а-яё«]", solid, re.IGNORECASE):
            report.question("text_typing-slips", f"после запятой нет пробела: {start}")
        if re.search(r"[а-яё»)]\.\.(?!\.)", solid, re.IGNORECASE):
            report.question("text_typing-slips", f"две точки подряд: {start}")
        if MIXED.search(bare):
            report.question("text_typing-slips", f"латинская буква в русском слове: {start}")
        if '"' in bare and re.search(r"[а-яё]", bare, re.IGNORECASE):
            report.question("text_typing-slips", f"прямые кавычки вместо «ёлочек»: {start}")
    if any(_is_history(sentence) for line in text.split("\n") for sentence in _split(line)):
        report.question("text_no-history", "дата или история решения: в документе не нужна")


def _is_history(sentence: str) -> bool:
    """«Если адрес изменён после 01.01.2026» is a condition."""
    prose = sentence.lower().replace("ё", "е")
    found = HISTORY.search(prose)
    return bool(found) and not re.search(r"\b(?:если|когда)\b", prose[: found.start()] if found else "")


def _no_numbers(text: str) -> str:
    """«а)», «1)» is a number in a list, and the last bracket in «(1, 2 или 3)» is not."""
    while (shorter := re.sub(r"\([^()]*\)", " ", text)) != text:
        text = shorter
    return re.sub(r"(?<!\w)\w\)", "", text)


def _is_paired(text: str, opening: str, closing: str) -> bool:
    depth = 0
    for sign in text:
        depth += (sign == opening) - (sign == closing)
        if depth < 0:
            return False
    return depth == 0


def _check_definitions(name: str, text: str, report: Report) -> None:
    """The first sentence says what the document is about, a line «**Термин** — …» what the term is."""
    first = next(iter(_sentences(BEFORE_DESCRIPTION.sub("", text))), "")
    first = re.sub(rf"^[*_]*{re.escape(name)}[*_]* — ", "", first, flags=re.IGNORECASE)
    lines = [line for line in (first, *text.split("\n")) if DEFINITION.match(line)]
    report.looks(len(lines) or 1, "model_definition-says-what")
    if any(map(_only_denies, (first, *(line.partition(" — ")[2] for line in lines)))):
        report.question(
            "model_definition-says-what",
            "определение говорит, что это, а не чем это не является",
        )


def _only_denies(definition: str) -> bool:
    """«не заказ», but not «не сообщать код»: this is a ban."""
    found = NOT_WHAT_IT_IS.match(definition)
    return found is not None and not some(next(iter(words(definition[found.end() :])), ""), "INFN")


def bold_names(text: str) -> list[str]:
    """Terms that a document defines: «**Имя** — …» at the start of a paragraph or a list item. A subheading
    «**Название.**» is not a term."""
    return DEFINITION.findall(text)


def _check_concepts(name: str, text: str, rest: Documents, report: Report) -> None:
    """A term is defined in one document and used somewhere."""
    own = [*dict.fromkeys(term for term in bold_names(text) if term.lower() != name.lower())]
    report.looks(len(own) + 1, "model_term-defined-once")
    report.looks(len(own), "model_term-is-used")
    for other, other_text in rest.texts.items():
        defined = {term.lower() for term in bold_names(other_text)}
        for term in [
            name,
            *own,
        ]:  # an object can have the name of a term: its document has no bold definition
            if term.lower() in defined or (term != name and term.lower() == other.lower()):
                report.question("model_term-defined-once", f"«{term}» определено и в документе «{other}»")
    for term in dict.fromkeys([name, *own]):
        if sum(one.lower() == term.lower() for one in bold_names(text)) > 1:
            report.question("model_term-defined-once", f"«{term}» определено в документе дважды")
    body = [_unquoted(DEFINITION.sub("", one)) for one in (text, *rest.texts.values())]
    for term in own:
        short = re.search(rf"\*\*{re.escape(term)}\*\* \(([^)]+)\) — ", text)  # «**Пункт выдачи** (ПВЗ) — …»
        if not any(
            mentions(each, one) for each in body for one in (term, *(short.groups() if short else ()))
        ):
            report.question("model_term-is-used", f"понятие «{term}» нигде не используется")


def _check_short_forms(sentences: Iterable[str], text: str, rest: Documents, report: Report) -> None:
    """A short form is explained once in the folder: «Пункт выдачи (ПВЗ)», «(далее — ПВЗ)», «**ПВЗ** — …» or
    a row of a table, «| ПВЗ | Пункт выдачи заказов |»."""
    everything = "\n".join([text, *rest.texts.values()])
    report.looks(0, "model_short-forms-explained")
    for word in dict.fromkeys(SHORT_FORM.findall(QUOTED.sub(" ", " . ".join(sentences)))):
        explained = (
            rf"\((?:далее\s*[—–-]?\s*)?\**{word}\**\)|(?m:(?:^[^а-яёa-z\n]*|[(.!?;:]\s*\**)\b{word}\**\s—)"
            rf"|\b{word}\**\s\([^)]*[а-яёa-z]+ [а-яёa-z]+"
            rf"|(?m:^\|\s*\**{word}\**\s*\|\s*[а-яёА-ЯЁa-zA-Z]+ [а-яёa-zA-Z]+)"
        )
        if in_dictionary(word) or KNOWN_FORM.fullmatch(word):
            continue
        report.looks(1, "model_short-forms-explained")
        if not re.search(explained, everything):
            report.question("model_short-forms-explained", f"«{word}» — как читается полностью?")


def _unquoted(text: str) -> str:
    return re.sub(r"[«»*]", "", text)


def _check_repeats(text: str, rest: Documents, report: Report) -> None:
    """No equal sentences."""
    mine = Counter(_bare(s) for s in _long(text))
    report.looks(len(mine), "text_no-repeats")
    for sentence, count in mine.items():
        if count > 1:
            report.question("text_no-repeats", f"повтор: {sentence[:60]}")
    for other, other_text in rest.texts.items():
        for bare, sentence in {_bare(s): s for s in _long(other_text)}.items():
            if bare in mine:
                report.question("text_no-repeats", f"та же фраза в документе «{other}»: {sentence[:60]}")


def _long(text: str) -> Iterable[str]:
    return (s for s in _sentences(text) if len(s.split()) > 7)


def _bare(text: str) -> str:
    return re.sub(r"[^а-яёa-z0-9`<>≤≥=≠_ ]", "", re.sub(r"(?<=\d),(?=\d)", "_", text.lower()))


def _check_spelling(text: str, rest: Documents, report: Report) -> None:
    """A word is neither in the dictionary nor in the other documents. A capitalised word is checked only when it
    starts a sentence and stands nowhere else: the others are names."""
    known = {w for each in (*rest.texts.values(), *rest.names) for w in words(each)}
    texts = _texts(text)
    report.looks(len(texts), "text_spelling")
    for first in [m[0] for m in map(re.compile(r"[А-ЯЁ][а-яё]{2,}(?![\w-])").match, texts) if m]:
        if len(re.findall(rf"\b{first}\b", text)) == 1:
            texts.append(first.lower())
    bare = QUOTED.sub(" ", " . ".join(texts))
    found = [w for w in re.findall(r"(?<![\w-])[а-яё]{3,}(?![\w-])", bare) if w not in known]
    for whole in re.findall(r"(?<![\w-])[а-яё]+(?:-[а-яё]+)+(?![\w-])", bare):  # «интернет-магазин»
        if whole not in known and not in_dictionary(whole):
            found += [part for part in whole.split("-") if len(part) > 3 and part not in known]
    for word in dict.fromkeys(found):
        if not in_dictionary(word):
            report.question("text_spelling", f"опечатка? «{word}»")
