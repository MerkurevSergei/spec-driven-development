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

from validation.algorithm import CALL, Action, Report, blocks_of, parse, table
from validation.words import (
    QUOTED,
    WORD,
    every,
    in_dictionary,
    is_infinitive,
    mentions,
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
    r"\b(?:несколько|нескольких|много|мало|некотор[а-я]+|иногда|часто|редко|примерно|около)\b"
)
ELSE = re.compile(r", иначе\b|\bв противном случае\b|\bв ином случае\b")
HIDDEN_IF = re.compile(
    r"\bпри (?:отсутствии|наличии)\b|\bв остальных случаях\b|\bдо тех пор\b|\bкроме случаев\b"
)
WHEN = re.compile(r"\b(?:когда|пока)\b")
DOUBLE_NOT = re.compile(r"\bне может не\b|\bнельзя не\b")
ORDER = re.compile(r"\b(?:затем|потом|сначала|позже|после этого)\b")
PURPOSE = re.compile(r"\b(?:чтобы|потому что|так как|поскольку|то есть|например)\b")
STUB = re.compile(r"\bTODO\b|\?\?\?|\((?:уточнить|дописать)\)|^(?:уточнить|дописать)\.?$", re.IGNORECASE)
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
                where = f"{step.number}.{i} {column.name}"
                errors, questions = _action(action)
                report.errors += [f"{where}: {e}: {action.text}" for e in errors]
                report.questions += [f"{where}: {q}: {action.text}" for q in questions]
    for sentence in _texts(text):
        errors, questions = _wording(sentence)
        length = len(re.sub(r"`[^`]*`", "", sentence))
        if length > MAX_SENTENCE:
            questions.append(f"{length} знаков при пределе {MAX_SENTENCE}")
        start = sentence[:60]
        report.errors += [f"{e}: {start}" for e in errors]
        report.questions += [f"{q}: {start}" for q in questions]
    _check_marks(text, report)
    _check_first(name, is_algorithm, text, report)
    if is_algorithm:  # elsewhere «quotes» are both a citation and a reference: a program cannot tell
        _check_quoted(name, text, rest, report)
    _check_concepts(name, text, rest, report)
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    if not is_algorithm:
        report.errors, report.questions = [], report.errors + report.questions
    return report


def check_notes(notes: Collection[str], rest: Documents) -> Report:
    """Check separate notes, such as comments and descriptions in the document of an object. All are questions."""
    report, text = Report(), "\n\n".join(notes)
    for sentence in _sentences(text):
        errors, questions = _wording(sentence)
        report.questions += [f"{note}: {sentence[:60]}" for note in errors + questions]
    marks = Report()
    _check_marks(text, marks)
    report.questions += marks.errors + marks.questions
    _check_repeats(text, rest, report)
    _check_spelling(text, rest, report)
    return report


def _prose(text: str) -> str:
    """The author's own words: no `code`, no «quoted names», «ё» is «е»."""
    return QUOTED.sub(" ", text.lower()).replace("ё", "е")


def _is(word: str, lemmas: Collection[str]) -> bool:
    return every(word, lambda p: p.lemma in lemmas)


def _wording(text: str) -> tuple[list[str], list[str]]:
    """Rules for any text: (violations, questions)."""
    prose = _prose(text)
    wrong = [f"вместо «{w}» — «каждый» и что именно" for w in dict.fromkeys(TOTAL.findall(prose))]
    wrong += [f"местоимение «{w}»: назвать предмет" for w in dict.fromkeys(PRONOUN.findall(prose))]
    wrong += [f"оговорка «{w}»: назвать точное условие" for w in dict.fromkeys(LOOPHOLES.findall(prose))]
    wrong += [
        f"открытый список «{w}»: назвать каждый случай" for w in dict.fromkeys(OPEN_LIST.findall(prose))
    ]
    if any(every(w, lambda p: bool(p.tags & {"1per", "2per"})) for w in words(prose)):
        wrong.append("форма безличная")
    if any(not _names_thing(text[m.end() :]) for m in re.finditer(r"\bкажд[а-я]+", text, re.IGNORECASE)):
        wrong.append("после «каждый» назвать предмет")
    doubts = [f"«{w}» — что именно?" for w in dict.fromkeys(TOTAL_ONE.findall(prose))]
    doubts += [f"неточное «{w}»: сказать точнее?" for w in dict.fromkeys(VAGUE.findall(prose))]
    doubts += [f"«{w}» — сколько именно?" for w in dict.fromkeys(AMOUNT.findall(prose))]
    doubts += [f"«{w}» — уточнить?" for w in dict.fromkeys(SOFT.findall(prose))]
    if DOUBLE_NOT.search(prose):
        doubts.append("двойное отрицание")
    for clause in re.split(r"[.,;:—()]", prose):
        pointed, vague = _pointing(words(clause))
        wrong += [f"«{w}» — назвать предмет" for w in pointed]
        doubts += [f"«{w}» — какой именно?" for w in vague]
        doubts += [f"«{w}» — чем что?" for w in _compared(words(clause), prose)]
    wrong += [
        f"«{verb} {what}»: назвать предмет"
        for verb, what in re.findall(r"\b([а-я]+) (что|чего)\b", prose)
        if some(verb, "INFN") or some(verb, "VERB")
    ]
    return wrong, doubts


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


def _action(action: Action) -> tuple[list[str], list[str]]:
    """A cell «Действие»: (violations, questions). A call is not checked, the condition before it is."""
    if CALL.fullmatch(action.act):
        return _condition(action.condition) if action.condition else ([], [])
    text, act = action.text, _prose(action.act)
    wrong, doubts = _wording(text)
    if not text.endswith(".") or re.search(r"[.?!]\s+[А-ЯЁ«]|;", QUOTED.sub("«»", text)):
        wrong.append("нужно одно предложение с точкой в конце")
    more_wrong, more_doubts = _condition(action.condition)
    wrong, doubts = wrong + more_wrong, doubts + more_doubts
    if ELSE.search(_prose(text)) or re.search(r"\bесли\b", act):
        wrong.append("в строке одно условие, и стоит оно в начале; второе — своей строкой")
    if HIDDEN_IF.search(_prose(text)):
        wrong.append("условие начинается с «Если»")
    if WHEN.search(_prose(text)):
        doubts.append("«когда», «пока» — это условие «Если»?")
    tokens = words(act)
    denied = tokens[:1] == ["не"]
    tokens = tokens[denied:]
    if not tokens or not is_infinitive(tokens[0]):
        wrong.append("действие — глагол в неопределённой форме")
    else:
        if tokens[0] not in RESULT_VERBS:
            doubts.append(f"«{tokens[0]}» — какой результат записан?")
        joined = re.findall(r"(?:\bи|,) ([а-я]+)", act)
        if any(is_infinitive(w) for w in joined):
            wrong.append("в строке одно действие; второе — своей строкой")
        elif any(is_infinitive(w) or every(w, lambda p: "GRND" in p.tags) for w in tokens[1:]):
            doubts.append("второе действие — своей строкой?")
    if denied:
        doubts.append("сказать, что делать, а не чего не делать?")
    if re.search(r"\b(?:или|либо)\b", act):
        doubts.append("«или» — по какому правилу выбрать?")
    if PURPOSE.search(_prose(text)):
        doubts.append("цель, причина и пример не входят в действие: убрать?")
    if ORDER.search(_prose(text)):
        doubts.append("порядок задают строки: слово лишнее?")
    if re.search(r"\(|[а-я]/[а-я]", _prose(text)):
        doubts.append("скобки и «/» читаются двояко: сказать словами?")
    length = len(re.sub(r"`[^`]*`", "", text))
    if length > MAX_ACTION:
        doubts.append(f"{length} знаков при пределе {MAX_ACTION}: короче?")
    return wrong, doubts


def _condition(text: str) -> tuple[list[str], list[str]]:
    prose = _prose(text)
    wrong = (
        ["в строке одно условие; второе — своей строкой"] if len(re.findall(r"\bесли\b", prose)) > 1 else []
    )
    return wrong, ["«и», «или» в условии читаются двояко"] if re.search(r"\b(?:и|или)\b", prose) else []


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
        line.strip().removeprefix("- ") for line in text.split("\n") if line and not line.startswith("|")
    ]
    return [part for line in lines for part in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ«*])", line) if part]


def _check_marks(text: str, report: Report) -> None:
    """Placeholders, paired marks, typos in marks, decision history."""
    for line in text.split("\n"):
        start = line.strip()[:60]
        if any(STUB.search(cell.strip()) for cell in line.split("|")):
            report.errors.append(f"заглушка: {start}")
        bare = re.sub(r"`[^`]*`", " ", line)
        lists = re.sub(r"(?<!\w)\w\)", "", bare)  # «а)», «1)» is a number in a list
        if any(lists.count(a) != lists.count(b) for a, b in ("()", "«»", "[]")):
            report.errors.append(f"незакрытые скобки или «ёлочки»: {start}")
        if "<br" in bare:
            report.errors.append(f"перенос <br> в тексте: {start}")
        if not line.startswith("|") and re.search(r"\S {2,}\S", re.sub(r"`[^`]*`", "`", line)):
            report.errors.append(f"двойной пробел: {start}")
        if re.search(r"[а-яё]{2,}\.[а-яё]{2,}", bare, re.IGNORECASE):
            report.errors.append(f"после точки нет пробела: {start}")
        if MIXED.search(bare):
            report.errors.append(f"латинская буква в русском слове: {start}")
        if '"' in bare and re.search(r"[а-яё]", bare, re.IGNORECASE):
            report.errors.append(f"прямые кавычки вместо «ёлочек»: {start}")
    if HISTORY.search(text):
        report.questions.append("дата или история решения: в документе не нужна")


def _check_first(name: str, is_algorithm: bool, text: str, report: Report) -> None:
    first = next(iter(_sentences(text)), "")
    if not is_algorithm and not first.startswith(f"**{name}** — "):
        report.questions.append(f"первая фраза — «**{name}** — род понятия и отличие»")
    if first.partition(" — ")[2].startswith("не "):
        report.questions.append("определение говорит, что это, а не чем это не является")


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
    for source, notes in ((strict, report.errors), (loose, report.questions)):
        for quoted in dict.fromkeys(re.findall(r"«([^«»]+)»(?!\()", re.sub(r"`[^`]*`", "", source))):
            if quoted != "нет" and not any(same_name(quoted, k) for k in known):
                notes.append(f"«{quoted}» нет в документах")


def _check_concepts(name: str, text: str, rest: Documents, report: Report) -> None:
    """A term is defined in one document and used somewhere."""
    own = [term for term in bold_names(text) if term.lower() != name.lower()]
    for other, other_text in rest.texts.items():
        both = {t.lower() for t in bold_names(other_text)} | {other.lower()}
        report.questions += [
            f"«{term}» определено и в документе «{other}»" for term in own if term.lower() in both
        ]
    body = [_unquoted(text), *map(_unquoted, rest.texts.values())]
    for term in own:
        if sum(_count(each, term) for each in body) < 2:
            report.questions.append(f"понятие «{term}» нигде не используется")


def _unquoted(text: str) -> str:
    return re.sub(r"[«»*]", "", text)


def _count(text: str, term: str) -> int:
    return sum(mentions(line, term) for line in text.split("\n"))


def _check_repeats(text: str, rest: Documents, report: Report) -> None:
    """No equal sentences, actions or examples."""
    actions = [a for a in parse(text).actions if not (a.writes_no or a.is_otherwise or CALL.search(a.act))]
    mine = Counter([_bare(a.text) for a in actions] + [_bare(s) for s in _long(text)])
    report.questions += [f"повтор: {s[:60]}" for s, n in mine.items() if n > 1]
    for other, other_text in rest.texts.items():
        theirs = {_bare(s): s for s in [*_long(other_text), *(a.text for a in parse(other_text).actions)]}
        same = [s for bare, s in theirs.items() if bare in mine and len(s.split()) > 7]
        report.questions += [f"та же фраза в документе «{other}»: {s[:60]}" for s in same]
    examples = Counter(a.example for a in parse(text).actions if a.example)
    report.questions += [
        f"один пример у {n} действий: {e}"
        for e, n in examples.items()
        if n > 1 and not re.match(r"строк[аи] \d", e)
    ]


def _long(text: str) -> Iterable[str]:
    return (s for s in _sentences(text) if len(s.split()) > 7)


def _bare(text: str) -> str:
    return re.sub(r"[^а-яёa-z0-9` ]", "", text.lower())


def _check_spelling(text: str, rest: Documents, report: Report) -> None:
    """A word is neither in the dictionary nor in the other documents. Capitalised names are not checked."""
    known = {w for each in (*rest.texts.values(), *rest.names) for w in words(each)}
    bare = QUOTED.sub(" ", " . ".join([*_texts(text), *(a.text for a in parse(text).actions)]))
    found = [w for w in re.findall(r"(?<![\w-])[а-яё]{3,}(?![\w-])", bare) if w not in known]
    report.questions += [f"опечатка? «{w}»" for w in dict.fromkeys(found) if not in_dictionary(w)]
