"""Small documents, one mistake in each: what the scripts say, and that they never stop with a traceback."""

import re
import tempfile
import unittest
from pathlib import Path

from validation.__main__ import check
from validation.documents import open_documents
from validation.markdown import tidy

DECISIONS = "| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n"
STEPS = "| Правило | Шаг | Условие | Действия | Компенсация |\n|---|---|---|---|---|\n"
FIELDS = "| Имя | Описание | Тип | Ограничение |\n|---|---|---|---|\n"
NUMBER = "| К | Код | Число(1) | — |\n"
FLAG = "| Ф | Флаг | Булево | — |\n"
COLORS = "### Ц\n\nЦвета.\n\n| Имя | Описание |\n|---|---|\n| Алый | Красный |\n"
STATES = (
    "### В\n\nВиды.\n\n| Имя | Описание |\n|---|---|\n| Б | Белый |\n| Г | Голубой, конечное состояние |\n"
)


def document(
    fields: str = NUMBER, methods: str = "", types: str = "", invariants: str = "", tail: str = ""
) -> str:
    parts = [f"# А\n\nУчёт.\n\n## Реквизиты и инварианты\n\n### Реквизиты\n\n{FIELDS}{fields}", invariants]
    parts += [
        f"## Методы\n\n{methods}" if methods else "",
        f"## Типы и перечисления\n\n{types}" if types else "",
    ]
    technical = "| Свойство | Значение |\n|---|---|\n| Вид | Сущность |\n| Модуль | `а.py` |\n"
    parts.append(f"## Техническое соответствие\n\n{technical}{tail}")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(part for part in parts if part))


def decide(title: str, *rows: str) -> str:
    return f"### {title}\n\nПояснение.\n\n{DECISIONS}" + "".join(f"| {row} |\n" for row in rows)


def steps(title: str, *rows: str) -> str:
    return f"### {title}\n\nПояснение.\n\n{STEPS}" + "".join(f"| {row} |\n" for row in rows)


def status(default: str = "") -> str:
    return f'| Статус | Этап | [Ссылка."В"](#В){default} | — |\n'


class SmallDocuments(unittest.TestCase):
    def found(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "А.md").write_text(text, encoding="utf-8")
            report = check(open_documents([Path(folder)]))["А.md"]
        return [note.id for note in (*report.errors, *report.questions)]

    def test_a_paragraph_of_several_lines(self) -> None:
        for purpose, *rules in (
            ("Учёт каждого\nзаказа.",),
            ("Учёт при\nнеобходимости.", "text_no-escape-clauses"),
            ("Экран «Удалить\nзаказ?».",),
            ("Учёт в версии\n2. Поиск.",),
            ("Учёт в версии\n1. Поиск.", "fmt_text-in-tables"),
            ("Учёт __всех__ заказов.", "text_each-not-all"),
            ("<!-- Учёт. -->", "fmt_document-description"),
            ("Учёт.\n***\nПоиск.", "fmt_text-in-tables", "fmt_text-in-tables"),
            ("  \\# Учёт.", "fmt_text-in-tables"),
        ):
            with self.subTest(purpose=purpose):
                self.assertEqual(self.found(document().replace("Учёт.", purpose)), rules)

    def test_tidy(self) -> None:
        for text, expected in (
            ("# А\nтекст\nещё\n\nа", "# А\nтекст ещё\n\nа"),
            ("- раз\n  два\n- три", "- раз два\n- три"),
            ("1. раз\n2. два\n  три", "1. раз\n2. два три"),
            ("**А** — раз\n**Б** — два\nтри", "**А** — раз\n**Б** — два три"),
            ("а\n```\nб\nв\n```\nг\nд", "а\n```\nб\nв\n```\nг д"),
            (" | а |\n |---|\nб", "| а |\n|---|\nб"),
            ("а\n---\nб", "а\n---\nб"),
        ):
            with self.subTest(text=text):
                self.assertEqual(tidy(text), expected)
                self.assertEqual(tidy(expected), expected)

    def test_a_link_in_the_header(self) -> None:
        text = document("| К | Код всех заказов | Число(1) | — |\n")
        for header in ("Описание", "[Описание](#Методы)"):
            with self.subTest(header=header):
                changed = text.replace("| Имя | Описание |", f"| Имя | {header} |")
                self.assertIn("text_each-not-all", self.found(changed))

    def test_quotes_and_signs_in_cells(self) -> None:
        for fields, methods in (
            ("| К | Код «А\\|Б» | Число(1) | — |\n", ""),
            (" | К | Код | Число(1) | — |\n", ""),
            ("| К | Код | Строка | = «а» + «б» |\n", ""),
            (NUMBER, decide("М(П: Строка = «,»)", "Р | П = «а» | К := 1 | —", "Н | — | — | —")),
            (NUMBER, decide("М(П: Строка = «(»)", "Р | П = «а» | К := 1 | —", "Н | — | — | —")),
        ):
            with self.subTest(fields=fields, methods=methods):
                self.assertEqual(self.found(document(fields, methods)), [])

    def test_fields_and_types(self) -> None:
        for text, *rules in (
            (document("| А | Код | Число(1) = 1 | ≥ Длина() |\n"), "data_call-argument-count"),
            (document("| А | Код | Число(1) = Длина() | — |\n"), "data_call-argument-count"),
            (document("| Д | Срок | Дата | ≥ Дата«2026-10-17 15:00» |\n"),),
            (document("| Дата | Срок | Дата | ≤ Сейчас |\n"),),
            (document("| Б | Код | Строка | Длина ∈ [1, 2] |\n"),),
            (document("| Б | Код | Число(1) | = Б |\n"), "fmt_constraint-starts-with-comparison"),
            (document("| Б | Код | Число(2,1) = 0.1 + 0.2 | ≤ 0.3 |\n"),),
            (document("| Б | Код | Булево = не Истина | = Истина |\n"), "data_default-is-allowed"),
            (document("| Б | Код | Число(1) = 1 | ≥ 1 / 0 |\n"), "data_no-division-by-zero"),
            (document("| Б | Код | Строка = «а» * 99999999999999 | — |\n"), "data_same-kind-of-values"),
            (
                document(
                    '| К | Цвет | [Ссылка."Ц"](#Ц) = Прежнее(К) | — |\n', types=COLORS.replace("Алый", "К")
                ),
                "behavior_previous-only-in-undo",
            ),
            (
                document(
                    '| Б | Цвет | [Ссылка."Ц"](#Ц) = Первый([К]) | — |\n',
                    types=COLORS + COLORS.replace("### Ц", "\n### О").replace("Алый", "К"),
                ),
                "data_default-from-own-list",
            ),
            (
                document(
                    types=COLORS.replace("Описание |", "Описание | Баллы |")
                    .replace("---|\n", "---|---|\n")
                    .replace("Красный |", "Красный | 1 |")
                ),
                "fmt_data-table-columns",
            ),
            (
                document(
                    types=COLORS.replace("Описание |", "Описание | Балл: Логическое |")
                    .replace("---|\n", "---|---|\n")
                    .replace("Красный |", "Красный | 1 |")
                ),
                "model_known-types",
            ),
            (
                document(
                    types=COLORS.replace("Описание |", "Описание |  |")
                    .replace("---|\n", "---|---|\n")
                    .replace("Красный |", "Красный | 1 |")
                ),
                "fmt_table-no-empty-cells",
            ),
            (
                document(types=COLORS.replace("### Ц", "### Реквизиты")).replace(
                    f"### Реквизиты\n\n{FIELDS}{NUMBER}\n", ""
                ),
                "fmt_required-sections",
            ),
            (document(methods="\n"), "fmt_one-table-per-part"),
            (document(tail="|  |  |\n"), "fmt_table-no-empty-cells"),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.found(text), rules)

    def test_methods(self) -> None:
        for text, *rules in (
            (decide("М()", "Р | — | Для каждого Э из [1]: | —"), "fmt_action-does-something"),
            (decide("М()", "Р | — | Длина(«а») | —"), "fmt_action-does-something"),
            (decide("М()", "Р | — | Для каждого э из [1]: К := э | —"), "fmt_capital-names"),
            (decide("М(): Булево", "Р | — | — | Истина.Флаг"), "fmt_expression-known-notation"),
            (decide("М(): Строка", "Р | — | — | «чай» или «кофе»"), "data_same-kind-of-values"),
            (
                decide("М(): Булево", "Р | — | — | К = 1 или не К = 2 и К"),
                "fmt_no-not-before-comparison",
                "data_same-kind-of-values",
            ),
            (decide(f"М(): Дата = {'[' * 200}", "Р | — | — | 1"), "fmt_expression-known-notation"),
            (decide("М(П: Строка = «>»): Строка", "Р | — | — | П"),),
            (
                decide("М(П: Число(5, 2) ∈ [1, 2], Р: Строка): Строка", "Р | П = 1 | — | Р", "Н | — | — | Р"),
                "model_no-limit-on-parameter",
            ),
            (
                decide("М(Э: Строка): Список.Число(1)", "Р | — | — | Отбор([1], Э = 1)"),
                "data_parameter-is-used",
            ),
            (
                decide("М(П: Число(1))", "Рост | П < 5 | К := К + П | —", "Предел | — | — | Ошибка «Много»"),
                "data_parameter-bad-value-refused",
            ),
            (decide("М(П: Число(1))", "Предел | П < К | — | Ошибка «Мало»", "Рост | — | К := П | —"),),
            (
                decide("М(): Булево", "Р | — | К := 1 | Стоп()")
                + "\n"
                + decide("Стоп(): Булево", "Р | — | — | Ошибка «Стоп»"),
                "behavior_refusing-call-first",
            ),
            (steps("М()", "Р | 1 | — | К := 1 | К := {}", "С | 2 | — | — | —"),),
            (
                steps("М()", "Р | 1 | — | К := 1 | К := К", "С | 2 | — | К := 2 | —"),
                "behavior_step-undoes-its-changes",
            ),
            (
                steps("М()", "Р | 1 | К = 0 или К = 2 | К := 1 | К := 0", "С | 2 | — | К := 2 | —"),
                "behavior_step-undoes-its-changes",
            ),
            (steps("М()", "Р | 1 | К = 0 | К := 1 | К := 0", "С | 2 | — | К := 2 | —"),),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.found(document(methods=text)), rules)

    def test_values_of_lists(self) -> None:
        rate = NUMBER + "| Т | Тариф | {} | — |\n"
        rates = "### Тариф\n\nТарифы.\n\n| Имя | Описание |\n|---|---|\n| Базовый | Обычный |\n"
        for kind, *rules in (
            ('[Ссылка."Тариф"](#Тариф) = Базовый',),
            ('[Ссылка."Тариф"](#Тариф) = Льготный', "data_default-from-own-list"),
            ('[Ссылка."Тариф"](#Тариф) = «Базовый»', "data_default-from-own-list"),
            ('[Ссылка."Тариф"](#Тариф)? = null',),
            ('Список.[Ссылка."Тариф"](#Тариф) = [Базовый]',),
            ('Список.[Ссылка."Тариф"](#Тариф) = [Базовый, Сайт]', "data_default-from-own-list"),
            ('[Ссылка."Тариф"](#Тариф) = 1', "data_default-from-own-list"),
            ('[Ссылка."Тариф"](#Тариф) = Ложь', "data_default-from-own-list"),
            ('Список.[Ссылка."Тариф"](#Тариф) = [1]', "data_default-from-own-list"),
        ):
            with self.subTest(kind=kind):
                self.assertEqual(self.found(document(rate.format(kind), types=rates)), rules)

    def test_default_values(self) -> None:
        for row, *rules in (
            ("Число(4, 2) = 1 / 10 | ≤ 0.1",),
            ("Число(4, 2) = 2 / 10 | ≤ 0.1", "data_default-is-allowed"),
            ("Дата = Дата«2024-05-01 00:00» | ≤ Сейчас; ≥ Дата«2025-01-01 00:00»", "data_default-is-allowed"),
            ("Дата = Дата«2025-05-01 00:00» | ≤ Сейчас; ≥ Дата«2025-01-01 00:00»",),
        ):
            with self.subTest(row=row):
                self.assertEqual(self.found(document(f"| С | Ставка | {row} |\n")), rules)

    def test_negative_arguments(self) -> None:
        use = "Рост | {} | К := К + П | —"
        for rows, *rules in (
            (
                ["Много | П > 0 и К + П > 9 | — | Ошибка «Много»", use.format("—")],
                "data_parameter-bad-value-refused",
            ),
            ([use.format("П ≥ 7"), "Отказ | — | — | Ошибка «Мало»"],),
            ([use.format("П ∈ [1, 2]"), "Отказ | — | — | Ошибка «Мало»"],),
            (["Мало | П < 1 | — | Ошибка «Мало»", use.format("—")],),
            (["Мало | П < -50 | — | Ошибка «Холодно»", use.format("—")],),
            (
                [use.format("П > 0"), use.format("—").replace("Рост", "Иначе")],
                "data_parameter-bad-value-refused",
            ),
            (["Ноль | П = 0 | — | Ошибка «Ноль»", use.format("—")], "data_parameter-bad-value-refused"),
            (["Мало | П ≤ 0 | — | Ошибка «Мало»", use.format("—")],),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(self.found(document(methods=decide("М(П: Число(1))", *rows))), rules)

    def test_values_in_rows(self) -> None:
        clear = decide("Очистить()", "Р | — | К := 0 | —")
        stop = decide("Стоп()", "Р | — | — | Ошибка «Стоп»")
        for methods, *rules in (
            (decide("М(): Число(2)", "Р | — | — | К + Ф"), "data_same-kind-of-values"),
            (decide("М(): Число(2)", "Р | — | — | К + (не Ф)"), "data_same-kind-of-values"),
            (decide("М(): Число(2)", "Р | — | — | К * (К > 1)"), "data_same-kind-of-values"),
            (decide("М(): Число(2)", "Р | — | — | К * Истина"), "data_same-kind-of-values"),
            (decide("М(): Число(2)", "Р | — | — | К * (К + 1)"),),
            (decide("М(): Булево", "Р | — | — | Ф и Сейчас"), "data_same-kind-of-values"),
            (decide("М(): Число(1)", "Р | — | — | Очистить()") + "\n" + clear, "data_answer-is-given"),
            (decide("М(): Число(1)", "Р | — | — | Стоп()") + "\n" + stop,),
            (
                steps("М()", "Р | 1 | — | К := 1 | К := Прежнее(Сумм)", "С | 2 | — | К := 2 | —"),
                "data_known-fields",
            ),
            (
                decide("М(П: Число(1)): Число(1)", "Р | П < 1 | — | 0", "С | — | — | П").replace(
                    DECISIONS, f"#### Решения\n\n{DECISIONS}"
                )
                + "\n#### Примеры\n\n| Правило | Реквизиты | Параметры |\n|---|---|---|\n| Р | — | П = 1 |\n",
                "example_all-parameters",
            ),
        ):
            with self.subTest(methods=methods):
                self.assertEqual(self.found(document(NUMBER + FLAG, methods)), rules)

    def test_a_method_of_an_external_object(self) -> None:
        head = "# Почта\n\nСлужба писем.\n\n## Методы\n\n### М()\n\nПояснение.\n\n"
        end = "## Техническое соответствие\n\n| Свойство | Значение |\n|---|---|\n| Вид | Внешний объект |\n| Модуль | `а.py` |\n"
        table = f"{DECISIONS}| Р | — | — | — |\n\n"
        for middle, *rules in (
            ("",),
            (table, "model_external-no-tables"),
            (f"#### Решения\n\n{table}", "model_external-no-tables"),
            ("## Типы и перечисления\n\n", "fmt_one-table-per-part"),
        ):
            with self.subTest(middle=middle), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "Интеграции" / "Почта.md"
                path.parent.mkdir()
                path.write_text(head + middle + end, encoding="utf-8")
                report = check(open_documents([Path(folder)]))["Интеграции/Почта.md"]
                self.assertEqual([note.id for note in (*report.errors, *report.questions)], rules)

    def test_undo_of_a_flag(self) -> None:
        two = NUMBER + "| Л | Счёт | Число(1) | — |\n" + FLAG
        for text, *rules in (
            (steps("М()", "Р | 1 | не Ф | Ф := Истина | Ф := Ложь", "С | 2 | — | К := 2 | —"),),
            (steps("М()", "Р | 1 | Ф | Ф := Ложь | Ф := Истина", "С | 2 | — | К := 2 | —"),),
            (
                steps("М()", "Р | 1 | Ф | Ф := Истина | Ф := Ложь", "С | 2 | — | К := 2 | —"),
                "behavior_step-undoes-its-changes",
            ),
            (
                steps("М()", "Р | 1 | — | К := 1 | К := Прежнее(Л)", "С | 2 | — | К := 2 | —"),
                "behavior_step-undoes-its-changes",
            ),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.found(document(two, text)), rules)

    def test_nested_types(self) -> None:
        fields = '| Г | Гость | [Ссылка."Гость"](#Гость) | — |\n'
        rules_of = "\n#### Инварианты\n\n| Правило | Условие | Ошибка |\n|---|---|---|\n| И | {} | — |\n"
        for limit, condition, *rules in (
            ("≤ Сейчас", "Срок ≤ Сейчас"),
            ("≥ Сейчас", "Срок ≤ Сейчас", "model_constraint-true-as-time-goes"),
            ("—", "Срок ≥ Сейчас", "model_constraint-true-as-time-goes"),
            ("—", "Конец ≤ Сейчас", "data_names-exist"),
        ):
            with self.subTest(limit=limit, condition=condition):
                guest = (
                    f"### Гость\n\nКто живёт.\n\n#### Реквизиты\n\n{FIELDS}| Срок | День | Дата | {limit} |\n"
                )
                self.assertEqual(
                    self.found(document(fields, types=guest + rules_of.format(condition))), rules
                )

    def test_columns_of_a_list(self) -> None:
        colors = COLORS.replace("Описание |", "Описание | Цена: Число(1) | Цена: Число(1) |")
        colors = colors.replace("|---|---|", "|---|---|---|---|").replace("Красный |", "Красный | 1 | 2 |")
        self.assertEqual(self.found(document(types=colors)), ["model_no-repeated-names"])
        one = "### Валюта{}\n\nДеньги.\n\n| Имя | Описание |\n|---|---|\n{}"
        rows = ["| Рубль | Россия |\n", "| Доллар | Америка |\n", "| Евро | Европа |\n"]
        both = one.format("", "".join(rows)) + "\n" + one.format("Счёта", "".join(reversed(rows)))
        self.assertEqual(self.found(document(types=both)), ["model_value-list-once"])

    def test_the_start_of_a_change(self) -> None:
        for methods, *rules in (
            (
                steps("М()", "Р | 1 | — | Статус := Г | Статус := Прежнее(Статус)", "С | 2 | — | К := 1 | —"),
                "behavior_state-change-names-its-start",
            ),
            (steps("М()", "Р | 1 | Статус = Б | Статус := Г | —"),),
            (
                steps("М()", "Р | 1 | — | Стоп() | —", "С | 2 | — | Статус := Г | —")
                + "\n"
                + decide("Стоп()", "П | Статус ≠ Б | — | Ошибка «Поздно»", "Р | — | — | —"),
            ),
            (
                steps("М()", "Р | 1 | — | Стоп() | —", "С | 2 | — | Статус := Г | —")
                + "\n"
                + decide("Стоп()", "П | К = 0 | — | Ошибка «Пусто»", "Р | — | — | —"),
                "behavior_state-change-names-its-start",
            ),
            (
                steps("М()", "Р | 1 | — | Начать() | —", "С | 2 | — | Статус := Г | —")
                + "\n"
                + decide("Начать()", "Р | — | Стоп() | —")
                + "\n"
                + decide("Стоп()", "П | Статус = Б | — | —", "Р | — | — | Ошибка «Поздно»"),
            ),
            (decide('М(П: Ссылка."В")', "Р | — | Статус := П | —"),),
        ):
            with self.subTest(methods=methods):
                self.assertEqual(self.found(document(status(" = Б") + NUMBER, methods, STATES)), rules)
        chosen = decide('М(П: Ссылка."В")', "Р | — | Статус := П | —")
        self.assertEqual(self.found(document(status(), chosen, STATES)), ["behavior_first-state"])
        buyer = STATES.replace("Голубой, конечное состояние", "Получен от конечного покупателя")
        change = decide("М()", "Р | Статус = Б | Статус := Г | —", "С | — | — | —")
        self.assertEqual(
            self.found(document(status(" = Б"), change, buyer)), ["behavior_last-state-is-named"]
        )

    def test_states(self) -> None:
        change = decide("М()", "Р | Статус = Б | Статус := Г | —", "С | — | — | —")
        partly = decide("ПриСоздании()", "Р | Ф | Статус := Б | —", "С | — | — | —")
        for default, methods, states, *rules in (
            ("", partly + "\n" + change, STATES, "behavior_first-state"),
            (" = Б", partly + "\n" + change, STATES),
            (
                " = Б",
                change,
                STATES.replace("Голубой, конечное состояние", "Бесконечность"),
                "behavior_last-state-is-named",
            ),
            (" = Б", steps("ПриСоздании()", "Р | 1 | Ф | Статус := Г | —") + "\n" + change, STATES),
        ):
            with self.subTest(methods=methods, default=default):
                self.assertEqual(self.found(document(status(default) + FLAG, methods, states)), rules)


if __name__ == "__main__":
    unittest.main()
