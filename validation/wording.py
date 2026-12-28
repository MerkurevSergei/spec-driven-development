"""Script "Wording": sentences, terms and examples of any document.

The rules come from guides on writing requirements: INCOSE Guide to Writing Requirements, ISO/IEC/IEEE 29148,
NASA SE Handbook (appendix C). Pure functions: text in, messages out.

Actions of an algorithm get the strictest rules: a violation is an error. In any other document it is
a question, and a person decides.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field

from validation.algorithm import CALL, STEP_HEAD, Action, blocks_of, parse, table, without_title
from validation.report import Report
from validation.words import (
    QUOTED,
    WORD,
    every,
    in_dictionary,
    is_infinitive,
    mentions,
    names_in,
    parses,
    same_name,
    some,
    words,
)

MAX_ACTION = 110
MAX_SENTENCE = 200
RESULT_VERBS = frozenset(
    {"записать", "найти", "выбрать", "разделить", "соединить", "заменить", "добавить", "убрать"}
    | {"сложить", "составить", "создать", "завершить"}
)
# Words in the form they are searched in: «ё» is replaced with «е», so «всё» is «все»
TOTAL = re.compile(r"\b(?:все|всех|всем|всеми|люб(?:ой|ая|ое|ые|ого|ую|ых|ому|ым|ыми)|оба|обе|обоих|обеих)\b")
TOTAL_ONE = re.compile(r"\b(?:весь|вся|всю|всей|всего|всегда|никогда)\b")
PRONOUN = re.compile(
    r"\b(?:он|она|оно|они|его|ее|ему|ей|им|ими|их|него|нее|ней|нему|ним|ними|них|нем"
    r"|[а-я]+-(?:то|нибудь|либо)|кое-[а-я]+|то(?! же|\s+есть)|того(?! же)|тому(?! же)|те(?! же)|тех(?! же))\b"
)
THIS = frozenset({"этот", "такой", "данный"})
THIS_KIND = THIS | {"указанный", "соответствующий", "остальной", "прочий"}
LOOPHOLES = re.compile(
    r"\b(?:при необходимости|по возможности|если возможно|если нужно|как правило|желательно|по усмотрению"
    r"|на выбор|по желанию)\b"
)
SOFT = re.compile(r"\b(?:обычно|самостоятельно)\b")
OPEN_LIST = re.compile(
    r"\bи т\. ?[пд]\.|\bи (?:др|пр)\.|\bи други[ехм]\w*|\bи подобн\w+|\bи прочее\b|\bи так далее\b"
)
VAGUE = re.compile(
    r"\b(?:достаточно|правильно|кратко|быстро|понятно|возможно|скорее всего"
    r"|(?:достаточн|правильн|быстр|понятн|типичн|недостающ|похож|нужн|важн|удобн|подходящ)[а-я]{1,3})\b"
)
AMOUNT = re.compile(
    r"\b(?:несколько|нескольких|много|мало|некотор[а-я]+|иногда|часто|редко|примерно|около|регулярно|периодически)\b"
)
MEASURES = frozenset(
    {"большой", "маленький", "крупный", "мелкий", "дорогой", "дешевый", "долгий", "короткий", "высокий"}
    | {"низкий"}
)
NUMBER = r"\d[\d\s]*(?:[.,:]\d+)?\s*(?:[а-я%₽$€]+\s+){0,2}"  # with a unit: «1000 рублей», «9:00»
RANGE = re.compile(rf"\b(?:от|с)\s+{NUMBER}до\s+\d[\d\s:]*|\bмежду\s+{NUMBER}и\s+\d[\d\s:]*")
# In a condition a single end is a limit too: «если сумма до 5000», «если вес 5–10 кг»
LIMIT_IN_CONDITION = re.compile(rf"\bдо\s+{NUMBER}|(?<![\d.])\d+\s*–\s*\d+(?![\d.])")
ENDS_ARE_NAMED = re.compile(r"\b(?:включительно|включая|исключая)\b")
PERCENT = re.compile(r"(\S*)\s+(\d+(?:[.,]\d+)?\s*(?:%|процент[а-я]*))\s*([^.,;:()\d]*)")
COMPARED = frozenset(
    {"больше", "меньше", "более", "менее", "выше", "ниже", "превышает", "до", "от", "равен", "равна", "равно"}
    | {"равны", "≥", "≤", ">", "<", "="}
)
SOON = re.compile(
    r"\b(?:своевременно|вовремя|вскоре|скоро|срочно|оперативно|немедленно|незамедлительно|в ближайшее время"
    r"|в кратчайшие сроки|как можно скорее)\b"
)
SHORT_FORM = re.compile(r"(?<![\w-])(?:[А-ЯЁ]{2,5}|[A-Z]{2,5})(?![\w-])")
# Roman numerals, sizes of clothes and forms that nobody reads in full
KNOWN_FORM = re.compile(r"[IVXLC]+|X*[SL]|OK|ID|PDF|QR|URL|SMS|USB|GPS|API|HTTPS?|HTML|XML|JSON|CSV")
ELSE = re.compile(r", иначе\b|\bв противном случае\b|\bв ином случае\b")
HIDDEN_IF = re.compile(
    r"\bпри (?:отсутствии|наличии)\b|\bв остальных случаях\b|\bдо тех пор\b|\bкроме случаев\b"
)
WHEN = re.compile(r"\b(?:когда|пока)\b")
DOUBLE_NOT = re.compile(r"\bне может не\b|\bнельзя не\b")
ORDER = re.compile(r"\b(?:затем|потом|сначала|позже|после этого)\b")
PURPOSE = re.compile(r"\b(?:чтобы|потому что|так как|поскольку|то есть|например)\b")
STUB = re.compile(r"\bTODO\b|\?\?\?|\((?:уточнить|дописать)\)|^(?:уточнить|дописать)\.?$", re.IGNORECASE)
FENCED = re.compile(r"^ *(`{3,}|~{3,})[^`\n]*\n.*?(?:^ *\1|\Z)", re.MULTILINE | re.DOTALL)
# «| Дата? |», «(Срок: Дата?)»: the type of a value that can be empty
OPTIONAL_TYPE = re.compile(
    r"(?:^|[|\[(.:]) *(?:(?:Строка|Число|Булево|Дата)(?:\([^)]*\))?|Ссылка\.\"[^\"]*\" *)\?(?= *(?:[|\]),=]|$))"
)
STEP_COLUMN = f"| {STEP_HEAD[0]} |"  # a proposed change can have a step without «**Вход:**»
INNER_QUOTE = re.compile(r"«[^«»]*»")
LINK_ADDRESS = re.compile(r"\]\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|https?://[^\s<>«»|]*[^\s<>«»|.,;:!?)]")
ASKED = re.compile(r"(?<!\?)\?+(?![^\W_]|[?/=&])")  # not a part of an address
MIXED = re.compile(r"[а-яё][a-z]|[a-z][а-яё]", re.IGNORECASE)
HISTORY = re.compile(r"\b\d{1,2}\.\d{2}(?:\.\d{4})?\b|владел(?:ец|ьца) решил", re.IGNORECASE)


@dataclass
class Documents:
    """The other documents: names and repeats are compared with them."""

    texts: Mapping[str, str] = field(default_factory=dict)  # name of another document → its text
    names: Collection[str] = ()  # names defined outside the documents


def check(name: str, is_algorithm: bool, text: str, rest: Documents) -> Report:
    """Check a document. is_algorithm: the script "Algorithm" checks it too, so violations are errors."""
    report, article = Report(), parse(text)
    for step in article.steps:
        for i, column in enumerate(step.columns, start=1):
            for action in column.actions:
                report.add(
                    _action(action, bold_names(text)),
                    f"{step.number}.{i} {column.name}: ",
                    f": {action.text}",
                )
    for sentence in _texts(text):
        found = _wording(sentence, bold_names(text))
        length = len(re.sub(r"`[^`]*`", "", sentence))
        if length > MAX_SENTENCE:
            found.question("length-limit", f"{length} знаков при пределе {MAX_SENTENCE}")
        report.add(found, after=f": {sentence[:60]}")
    _check_marks(text, report)
    report.add(check_questions(text, is_algorithm))
    _check_first(name, is_algorithm, text, report)
    if is_algorithm:  # elsewhere «quotes» are both a citation and a reference: a program cannot tell
        _check_quoted(name, text, rest, report)
    _check_concepts(name, text, rest, report)
    _check_short_forms([*_texts(text), *(a.text for a in article.actions)], text, rest, report)
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    return report if is_algorithm else report.as_questions()


def check_notes(notes: Collection[str], rest: Documents) -> Report:
    """Check separate notes, such as comments and descriptions in the document of an object. All are questions.

    `check_questions` is a separate call: it needs the whole document.
    """
    report, text = Report(), "\n\n".join(notes)
    for sentence in _sentences(text):
        report.add(_wording(sentence), after=f": {sentence[:60]}")
    _check_marks(text, report)
    _check_short_forms(notes, text, rest, report)
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    return report.as_questions()


def check_questions(text: str, is_algorithm: bool = False, stubs: bool = False) -> Report:
    """Questions of the author. A text for the user, code, an address and the type «Дата?» are not questions.

    stubs: «???» is a question too. It is for the texts where nobody looks for `no-stubs`.
    """
    has_steps = is_algorithm or STEP_COLUMN in text  # there «quotes» are for names
    screen = "записать как `код`" if has_steps else "взять в «ёлочки»"
    what = f"вопрос в тексте, записать ответ утверждением, а текст экрана {screen}"
    report = Report()
    for line in FENCED.sub("", _without_data(text, is_algorithm)).split("\n"):
        bare = re.sub(r"`[^`]*`", _blank, line)
        for allowed in (INNER_QUOTE, INNER_QUOTE, LINK_ADDRESS, OPTIONAL_TYPE):  # twice: «Удалить «Лампу»?»
            bare = allowed.sub(_blank, bare)
        for mark in ASKED.finditer(bare):
            if len(mark[0]) > 2 and not stubs:
                continue
            starts = [end.start() + 1 for end in re.finditer(r"[.!?|]\s", bare[: mark.start()])]
            asked = line[starts[-1] if starts else 0 : mark.start()].strip(" #|>*_\\-")
            if not asked:  # a cell «?»: only the whole line says where it is
                shown = line.strip()[:60]
            else:
                shown = f"{asked}?" if len(asked) < 60 else f"{asked[:60]}…"
            report.error("no-questions", f"{what}: {shown}")
    return report


def _blank(match: re.Match[str]) -> str:
    """Spaces of the same length: places in the line stay the same."""
    return " " * len(match[0])


def _without_data(text: str, is_algorithm: bool) -> str:
    """The text without examples of an algorithm: «Can you help?» in «Пример» and «Результат» is a value.

    A proposed change has the same tables with «Изменение» before them.
    """
    kept = [text[: len(text) - len(without_title(text))].strip()]
    for block in blocks_of(text):
        rows = table(block)
        if rows:
            head = [cell.strip("*") for cell in rows[0]]
            changed = head[0] == "Изменение"
            if head[changed:] == STEP_HEAD:
                block = "\n".join(f"| {' | '.join(row[:-1])} |" for row in rows)
            elif head[changed : changed + 1] == ["№"] and (is_algorithm or changed):
                continue
        kept.append(block)
    return "\n\n".join(kept)


def _prose(text: str) -> str:
    """The author's own words: no `code`, no «quoted names», «ё» is «е»."""
    return QUOTED.sub(" ", text.lower()).replace("ё", "е")


def _is(word: str, lemmas: Collection[str]) -> bool:
    return every(word, lambda p: p.lemma in lemmas)


def _found(pattern: re.Pattern[str], prose: str) -> Iterable[str]:
    return dict.fromkeys(pattern.findall(prose))


def _wording(text: str, terms: Collection[str] = ()) -> Report:
    """Rules for any text. terms: what the document defines, «**Крупный заказ** — от 10 000 рублей»."""
    prose, report = _prose(text), Report()
    for word in _found(TOTAL, prose):
        report.error("each-not-all", f"вместо «{word}» — «каждый» и что именно")
    for word in _found(PRONOUN, prose):
        report.error("no-pronouns", f"местоимение «{word}»: назвать предмет")
    for word in _found(LOOPHOLES, prose):
        report.error("no-escape-clauses", f"оговорка «{word}»: назвать точное условие")
    for word in _found(OPEN_LIST, prose):
        report.error("closed-list", f"открытый список «{word}»: назвать каждый случай")
    if any(every(w, lambda p: bool(p.tags & {"1per", "2per"})) for w in words(prose)):
        report.error("impersonal", "форма безличная")
    if any(not _names_thing(text[m.end() :]) for m in re.finditer(r"\bкажд[а-я]+", text, re.IGNORECASE)):
        report.error("name-after-each", "после «каждый» назвать предмет")
    for word in _found(TOTAL_ONE, prose):
        report.question("no-absolutes", f"«{word}» — что именно?")
    for word in _found(VAGUE, prose):
        report.question("no-vague-words", f"неточное «{word}»: сказать точнее?")
    for word in _found(AMOUNT, prose):
        report.question("exact-amount", f"«{word}» — сколько именно?")
    for word in _found(SOFT, prose):
        report.question("no-vague-words", f"«{word}» — уточнить?")
    for word in _found(SOON, prose):
        report.question("exact-time", f"«{word}» — через какое время?")
    if not ENDS_ARE_NAMED.search(prose):
        _, _, condition = prose.partition("если ")
        ranges = [found[0].strip() for found in RANGE.finditer(prose)]
        limits = [found[0].strip() for found in LIMIT_IN_CONDITION.finditer(condition)]
        for limit in ranges or limits:
            report.question("range-ends", f"«{limit}»: входит ли сама граница?")
    for before, number, after in PERCENT.findall(prose):
        if before not in COMPARED and not _is_base(after):
            report.question("percent-of-what", f"«{number}» — от чего?")
    if DOUBLE_NOT.search(prose):
        report.question("no-double-negation", "двойное отрицание")
    for clause in re.split(r"[.,;:—()]", prose):
        pointed, vague = _pointing(words(clause))
        for word in pointed:
            report.error("no-pronouns", f"«{word}» — назвать предмет")
        for word in vague:
            report.question("exact-reference", f"«{word}» — какой именно?")
        for word in _compared(words(clause), prose):
            report.question("full-comparison", f"«{word}» — чем что?")
        for word in _unmeasured(words(clause), clause, terms):
            report.question("measure-has-limit", f"«{word}» — начиная с какого числа?")
    for verb, what in re.findall(r"\b([а-я]+) (что|чего)\b", prose):
        if some(verb, "INFN") or some(verb, "VERB"):
            report.error("no-pronouns", f"«{verb} {what}»: назвать предмет")
    return report


def _names_thing(rest: str) -> bool:
    """After «каждый» comes a noun or a name, with only adjectives before it."""
    tokens = re.findall(r"`[^`]*`|«[^»]*»|[а-яё]+(?:-[а-яё]+)*|[a-z]+|\S", rest.lower())
    for i, token in enumerate(tokens):
        if token[0] in "`«" or re.fullmatch(r"[a-z]+", token):
            return True
        if i == 0 and tokens[0] == "из":
            continue
        if not WORD.fullmatch(token):
            return False
        if some(token, "NOUN"):
            return True
        if not any(p.tags & {"ADJF", "PRTF", "NUMR"} for p in parses(token)):
            return False
    return False


def _pointing(tokens: list[str]) -> tuple[list[str], list[str]]:
    """«этот», «такой» without a noun is a violation; «этот случай», «остальные слова» is a question."""
    alone, vague = [], []
    for i, word in enumerate(tokens):
        if tokens[i + 1 : i + 2] == ["же"]:
            continue
        noun_later = any(some(w, "NOUN") for w in tokens[i + 1 :])
        if _is(word, THIS | {"это"}) and not noun_later:
            alone.append(word)
        elif _is(word, THIS_KIND) and noun_later and some(tokens[i + 1], "NOUN"):
            vague.append(word)
    return alone, vague


def _compared(tokens: list[str], prose: str) -> list[str]:
    if "чем" in words(prose):
        return []
    return [
        w
        for i, w in enumerate(tokens)
        if "COMP" in parses(w)[0].tags and not any(some(n, "NOUN", "gent") for n in tokens[i + 1 : i + 3])
    ]


def _unmeasured(tokens: list[str], clause: str, terms: Collection[str]) -> list[str]:
    """«если заказ большой»: a measure in a condition without a number. «Самый большой» needs none."""
    if re.search(r"\d", clause) or "чем" in tokens or not {"если", "для", "при"} & set(tokens):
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
        if word == "от" or (len(word) > 1 and some(word, "NOUN", "gent")):
            return True
        if not some(word, "ADJF", "gent"):
            return False
    return False


def _action(action: Action, terms: Collection[str]) -> Report:
    """A cell «Действие». A call is not checked, the condition before it is."""
    if CALL.fullmatch(action.act):
        return _condition(action.condition)
    text, prose, act = action.text, _prose(action.text), _prose(action.act)
    report = _wording(text, terms)
    if not text.endswith(".") or re.search(r"[.?!]\s+[А-ЯЁ«]|;", QUOTED.sub("«»", text)):
        report.error("one-sentence", "нужно одно предложение с точкой в конце")
    report.add(_condition(action.condition))
    late = re.search(r"\bесли\b", act)
    if ELSE.search(prose) or (late and action.condition):
        report.error("one-condition-per-row", "в строке одно условие; второе — своей строкой")
    elif late:
        report.error("condition-first", "условие стоит в начале строки")
    if HIDDEN_IF.search(prose):
        report.error("condition-first", "условие начинается с «Если»")
    if WHEN.search(prose):
        report.question("condition-first", "«когда», «пока» — это условие «Если»?")
    tokens = words(act)
    denied = tokens[:1] == ["не"]
    tokens = tokens[denied:]
    if not tokens or not is_infinitive(tokens[0]):
        report.error("verb-first", "действие — глагол в неопределённой форме")
    else:
        if tokens[0] not in RESULT_VERBS:
            report.question("result-verb", f"«{tokens[0]}» — какой результат записан?")
        joined = re.findall(r"(?:\bи|,) ([а-я]+)", act)
        if any(is_infinitive(w) for w in joined):
            report.error("one-action-per-row", "в строке одно действие; второе — своей строкой")
        elif any(is_infinitive(w) or every(w, lambda p: "GRND" in p.tags) for w in tokens[1:]):
            report.question("one-action-per-row", "второе действие — своей строкой?")
    if denied:
        report.question("say-what-to-do", "сказать, что делать, а не чего не делать?")
    if re.search(r"\b(?:или|либо)\b", act):
        report.question("no-open-choice", "«или» — по какому правилу выбрать?")
    if PURPOSE.search(prose):
        report.question("no-reasons", "цель, причина и пример не входят в действие: убрать?")
    if ORDER.search(prose):
        report.question("no-order-words", "порядок задают строки: слово лишнее?")
    if re.search(r"\(|[а-я]/[а-я]", prose):
        report.question("no-parentheses", "скобки и «/» читаются двояко: сказать словами?")
    length = len(re.sub(r"`[^`]*`", "", text))
    if length > MAX_ACTION:
        report.question("length-limit", f"{length} знаков при пределе {MAX_ACTION}: короче?")
    return report


def _condition(text: str) -> Report:
    prose, report = _prose(text), Report()
    if len(re.findall(r"\bесли\b", prose)) > 1:
        report.error("one-condition-per-row", "в строке одно условие; второе — своей строкой")
    if re.search(r"\b(?:и|или)\b", prose):
        report.question("single-meaning-condition", "«и», «или» в условии читаются двояко")
    return report


def _texts(text: str) -> list[str]:
    """Everything except actions and examples: sentences outside tables, cells «Описание» and «Обязателен»."""
    found = _sentences(text)
    for block in blocks_of(text):
        rows = table(block)
        for i, title in enumerate(rows[0] if rows else []):
            if title in ("Описание", "Обязателен", "Обязательно"):
                found += [row[i] for row in (rows or [])[1:] if i < len(row)]
    return found


def _sentences(text: str) -> list[str]:
    """Sentences outside tables: a full stop, a space, then a capital letter, a quote or bold."""
    lines = [
        line.strip().removeprefix("- ")
        for line in without_title(text).split("\n")
        if line and not line.startswith("|")
    ]
    return [part for line in lines for part in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ«*])", line) if part]


def _check_marks(text: str, report: Report) -> None:
    """Placeholders, paired marks, typos in marks, decision history."""
    for line in text.split("\n"):
        start = line.strip()[:60]
        if any(STUB.search(cell.strip()) for cell in line.split("|")):
            report.error("no-stubs", f"заглушка: {start}")
        bare = re.sub(r"`[^`]*`", " ", line)
        lists = re.sub(r"(?<!\w)\w\)", "", bare)  # «а)», «1)» is a number in a list
        if any(lists.count(a) != lists.count(b) for a, b in ("()", "«»", "[]")):
            report.error("paired-marks", f"незакрытые скобки или «ёлочки»: {start}")
        if "<br" in bare:
            report.error("typing-slips", f"перенос <br> в тексте: {start}")
        if not line.startswith("|") and re.search(r"\S {2,}\S", re.sub(r"`[^`]*`", "`", line)):
            report.error("typing-slips", f"двойной пробел: {start}")
        if re.search(r"[а-яё]{2,}\.[а-яё]{2,}", bare, re.IGNORECASE):
            report.error("typing-slips", f"после точки нет пробела: {start}")
        if MIXED.search(bare):
            report.error("typing-slips", f"латинская буква в русском слове: {start}")
        if '"' in bare and re.search(r"[а-яё]", bare, re.IGNORECASE):
            report.error("typing-slips", f"прямые кавычки вместо «ёлочек»: {start}")
    if HISTORY.search(text):
        report.question("no-history", "дата или история решения: в документе не нужна")


def _check_first(name: str, is_algorithm: bool, text: str, report: Report) -> None:
    first = next(iter(_sentences(text)), "")
    if not is_algorithm and not first.startswith(f"**{name}** — "):
        report.question("definition-first", f"первая фраза — «**{name}** — род понятия и отличие»")
    if first.partition(" — ")[2].startswith("не "):
        report.question("definition-says-what", "определение говорит, что это, а не чем это не является")


def bold_names(text: str) -> list[str]:
    """Terms that a document defines: «**Имя** — …» at the start of a paragraph or a list item. A subheading
    «**Название.**» and parts of an algorithm are not terms."""
    return re.findall(r"^(?:- |\d+\. )?\*\*([^*]+)\*\*(?: \([^)]+\))? — ", text, re.MULTILINE)


def _linked(text: str) -> list[str]:
    """What «quotes» can refer to: bold text outside tables and a short name in brackets right after it."""
    lines = "\n".join(line for line in text.split("\n") if not line.startswith("|"))
    return [n.strip(" .:") for m in re.findall(r"\*\*([^*]+)\*\*(?: \(([^)]+)\))?", lines) for n in m if n]


def _check_quoted(name: str, text: str, rest: Documents, report: Report) -> None:
    """A name in «quotes» is defined in one of the documents."""
    article = parse(text)
    known = {*rest.names, *rest.texts, name, *article.params, *(c.name for c in article.columns)}
    known |= {term for each in (text, *rest.texts.values()) for term in _linked(each)}
    strict = " ".join(
        [a.text for a in article.actions] + [row[1] for row in article.inputs + article.outputs]
    )
    loose = " ".join(line for _, line in article.concepts)
    for source, note in ((strict, report.error), (loose, report.question)):
        for quoted in dict.fromkeys(re.findall(r"«([^«»]+)»(?!\()", re.sub(r"`[^`]*`", "", source))):
            if quoted != "нет" and not any(same_name(quoted, k) for k in known):
                note("known-names", f"«{quoted}» нет в документах")


def _check_concepts(name: str, text: str, rest: Documents, report: Report) -> None:
    """A term is defined in one document and used somewhere."""
    own = [term for term in bold_names(text) if term.lower() != name.lower()]
    for other, other_text in rest.texts.items():
        both = {t.lower() for t in bold_names(other_text)} | {other.lower()}
        for term in own:
            if term.lower() in both:
                report.question("one-definition", f"«{term}» определено и в документе «{other}»")
    body = [_unquoted(text), *map(_unquoted, rest.texts.values())]
    for term in own:
        if sum(_count(each, term) for each in body) < 2:
            report.question("term-is-used", f"понятие «{term}» нигде не используется")


def _check_short_forms(sentences: Iterable[str], text: str, rest: Documents, report: Report) -> None:
    """A short form is explained once in the folder: «Пункт выдачи (ПВЗ)», «(далее — ПВЗ)», «**ПВЗ** — …» or
    a row of a table, «| ПВЗ | Пункт выдачи заказов |»."""
    everything = "\n".join([text, *rest.texts.values()])
    for word in dict.fromkeys(SHORT_FORM.findall(QUOTED.sub(" ", " . ".join(sentences)))):
        explained = (
            rf"\((?:далее\s*[—–-]?\s*)?{word}\)|\b{word}\*{{0,2}} (?:—|\()"
            rf"|(?m:^\|\s*\**{word}\**\s*\|\s*[а-яёА-ЯЁa-zA-Z]+ [а-яёa-zA-Z]+)"
        )
        if in_dictionary(word) or KNOWN_FORM.fullmatch(word):
            continue
        if not re.search(explained, everything):
            report.question("short-forms-explained", f"«{word}» — как читается полностью?")


def _unquoted(text: str) -> str:
    return re.sub(r"[«»*]", "", text)


def _count(text: str, term: str) -> int:
    return sum(mentions(line, term) for line in text.split("\n"))


def _check_repeats(text: str, rest: Documents, report: Report) -> None:
    """No equal sentences, actions or examples."""
    actions = [a for a in parse(text).actions if not (a.writes_no or a.is_otherwise or CALL.search(a.act))]
    mine = Counter([_bare(a.text) for a in actions] + [_bare(s) for s in _long(text)])
    for sentence, count in mine.items():
        if count > 1:
            report.question("no-repeats", f"повтор: {sentence[:60]}")
    for other, other_text in rest.texts.items():
        theirs = {_bare(s): s for s in [*_long(other_text), *(a.text for a in parse(other_text).actions)]}
        for bare, sentence in theirs.items():
            if bare in mine and len(sentence.split()) > 7:
                report.question("no-repeats", f"та же фраза в документе «{other}»: {sentence[:60]}")
    examples = Counter(a.example for a in parse(text).actions if a.example)
    for example, count in examples.items():
        if count > 1 and not re.match(r"строк[аи] \d", example):
            report.question("own-example", f"один пример у {count} действий: {example}")


def _long(text: str) -> Iterable[str]:
    return (s for s in _sentences(text) if len(s.split()) > 7)


def _bare(text: str) -> str:
    return re.sub(r"[^а-яёa-z0-9` ]", "", text.lower())


def _check_spelling(text: str, rest: Documents, report: Report) -> None:
    """A word is neither in the dictionary nor in the other documents. Capitalised names are not checked."""
    known = {w for each in (*rest.texts.values(), *rest.names) for w in words(each)}
    bare = QUOTED.sub(" ", " . ".join([*_texts(text), *(a.text for a in parse(text).actions)]))
    found = [w for w in re.findall(r"(?<![\w-])[а-яё]{3,}(?![\w-])", bare) if w not in known]
    for word in dict.fromkeys(found):
        if not in_dictionary(word):
            report.question("spelling", f"опечатка? «{word}»")
