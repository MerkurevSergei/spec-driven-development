"""Questions about an object: when they are asked and, more important, when they are not."""

import unittest

from cases.build import build
from validation.document import accept
from validation.document import read as read_texts
from validation.spec import SpecError

ORDER = """# Заказ

Покупка в магазине.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия | [Ссылка."СтатусЗаказа"](#СтатусЗаказа) = Новый | — |
| Счёт | Кто платит | [Ссылка."Счёт"](Счёт.md) | — |
| Счета | Кто платит вместе | Список.[Ссылка."Счёт"](Счёт.md) | — |
| Почта | Служба отправки писем | [Ссылка."Почта"](Интеграции/Почта.md) | — |
| Срок | Когда отдать | Дата? | — |
| Сумма | Сколько стоит | Число(5) | ≥ 0 |

## Методы

{methods}

## Типы и перечисления

### СтатусЗаказа

Стадии заказа.

| Имя | Описание |
|---|---|
| Новый | Оформлен |
| Оплачен | Деньги пришли |
| Отдан | У покупателя, конечное состояние |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Сущность |
| Модуль | `код/заказ.py` |
"""
ACCOUNT = """# Счёт

Деньги покупателя.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Остаток | Сколько денег | Число(5) = 9 | ≥ 0 «Не хватает денег» |

## Методы

### Списать(Сколько: Число(5))

Пояснение.

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Списание | — | Остаток := Остаток - Сколько | — |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Сущность |
| Модуль | `код/счёт.py` |
"""
MAIL = """# Почта

Отправка писем.

## Методы

### Отправить(Текст: Строка(200))

Пояснение.

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Внешний объект |
| Модуль | `код/почта.py` |
"""
DECISIONS = "| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n"
STEPS = "| Правило | Шаг | Условие | Действия | Компенсация |\n|---|---|---|---|---|\n"
PAY = (
    "### Оплатить()\n\nПояснение.\n\n"
    + DECISIONS
    + "| Оплата | Статус = Новый | Статус := Оплачен | — |\n| Нет | — | — | — |"
)
GIVE = (
    "### Отдать()\n\nПояснение.\n\n"
    + DECISIONS
    + "| Выдача | Статус = Оплачен | Статус := Отдан | — |\n| Нет | — | — | — |"
)


def texts(*methods: str, **changes: str) -> dict[str, str]:
    order = ORDER.format(methods="\n\n".join(methods))
    for old, new in changes.items():
        assert old in order, old
        order = order.replace(old, new)
    return {"Заказ.md": order, "Счёт.md": ACCOUNT, "Интеграции/Почта.md": MAIL}


def decide(rows: str, title: str = "Сделать()") -> str:
    return f"### {title}\n\nПояснение.\n\n{DECISIONS}{rows}"


class Questions(unittest.TestCase):
    def asked(self, documents: dict[str, str]) -> list[str]:
        report = read_texts(documents).reports["Заказ.md"]
        self.assertEqual(report.errors, [])
        return [note.id for note in report.questions]

    def test_a_correct_order_is_not_asked(self) -> None:
        self.assertEqual(self.asked(texts(PAY, GIVE)), [])

    def test_the_description_of_a_method(self) -> None:
        self.assertEqual(
            self.asked(texts(PAY.replace("Пояснение.\n\n", ""), GIVE)), ["fmt_method-description"]
        )
        self.assertEqual(self.asked(texts(PAY.replace("Пояснение.", "—"), GIVE)), ["fmt_method-description"])
        mail = MAIL.replace("Пояснение.\n\n", "")
        report = read_texts({"Интеграции/Почта.md": mail}).reports["Интеграции/Почта.md"]
        self.assertEqual([note.id for note in report.questions], ["fmt_method-description"])

    def test_life_cycle(self) -> None:
        with_start = decide("| Начало | — | Статус := Новый | — |", "ПриСоздании()")
        for name, methods, expected in (
            (
                "a row lets two states in",
                [PAY, decide("| Всё | — | Статус := Отдан | — |")],
                True,
            ),
            (
                "the row above names what is allowed",
                [
                    PAY,
                    decide(
                        "| Рано | Статус ≠ Оплачен | — | Ошибка «Рано» |\n| Всё | — | Статус := Отдан | — |"
                    ),
                ],
                False,
            ),
            (
                "the row above lets one of three states out",
                [
                    PAY,
                    decide("| Уже | Статус = Отдан | — | Ошибка «Уже» |\n| Всё | — | Статус := Отдан | — |"),
                ],
                True,
            ),
            (
                "a condition about something else does not hold a state",
                [
                    PAY,
                    decide(
                        "| Уже | Статус ∉ [Оплачен] и Сумма > 0 | — | — |\n"
                        "| Всё | Статус ∈ [Новый, Оплачен] | Статус := Отдан | — |\n| Нет | — | — | — |"
                    ),
                ],
                False,
            ),
        ):
            with self.subTest(name):
                self.assertEqual(
                    "behavior_state-change-names-its-start" in self.asked(texts(*methods)),
                    expected,
                )
        no_default = {"(#СтатусЗаказа) = Новый": "(#СтатусЗаказа)"}
        self.assertEqual(self.asked(texts(PAY, GIVE, **no_default)), ["behavior_first-state"])
        self.assertEqual(self.asked(texts(with_start, PAY, GIVE, **no_default)), [])
        self.assertIn("behavior_state-is-reachable", self.asked(texts(PAY)))
        self.assertEqual(
            self.asked(texts(PAY, GIVE, **{", конечное состояние": ""})),
            ["behavior_last-state-is-named"],
        )

    def test_a_computed_value_is_not_a_state(self) -> None:
        kind = decide("| Дорого | Сумма > 100 | Вид := Оплачен | — |\n| Нет | — | Вид := Новый | — |")
        renamed = {"| Статус | Стадия |": "| Вид | Какой он |"}
        self.assertEqual(self.asked(texts(kind, **renamed)), [])

    def test_a_call_that_can_refuse(self) -> None:
        for actions, expected in (
            ("Сумма := 1; Счёт.Списать(1)", True),
            ("Счёт.Списать(1); Сумма := 1", False),
            ("Сумма := 1; Почта.Отправить(«Да»)", False),
            ("Для каждого С из Счета: С.Списать(1)", True),
        ):
            with self.subTest(actions):
                found = self.asked(texts(PAY, GIVE, decide(f"| Всё | — | {actions} | — |")))
                self.assertEqual(found, ["behavior_refusing-call-first"] * expected)
        guard = "| Мало | Счёт.Остаток < 1 | — | Ошибка «Мало денег» |\n"
        guarded = decide(guard + "| Всё | — | Сумма := 1; Счёт.Списать(1) | — |")
        self.assertEqual(self.asked(texts(PAY, GIVE, guarded)), [])

    def test_undo(self) -> None:
        for actions, undo, expected in (
            ("Сумма := 1", "Сумма := Прежнее(Сумма)", 0),
            ("Сумма := 1; Срок := null", "Сумма := Прежнее(Сумма)", 1),
            ("Сумма := 1", "Сумма := 0", 1),
            ("Сумма := Сумма - 1", "Сумма := Сумма + 1", 0),
            ("Счёт.Списать(1)", "Счёт.Списать(-1)", 0),
            ("Счёт.Списать(1)", "Для каждого С из Счета: С.Списать(-1)", 1),
            ("Почта.Отправить(«Да»)", "—", 1),
            ("Почта.Отправить(«Да»)", "Почта.Отправить(«Отмена»)", 0),
        ):
            with self.subTest(actions):
                steps = f"### Сделать()\n\nПояснение.\n\n{STEPS}| Раз | 1 | — | {actions} | {undo} |\n| Два | 2 | — | Сумма := 2 | — |"
                found = self.asked(texts(PAY, GIVE, steps))
                self.assertEqual(found, ["behavior_step-undoes-its-changes"] * expected)

    def test_values(self) -> None:
        for title, rows, expected in (
            (
                "Сделать()",
                "| Поздно | Срок < Сейчас | — | — |\n| Нет | — | — | — |",
                ["behavior_empty-value-is-covered"],
            ),
            (
                "Сделать()",
                "| Поздно | Срок ≠ null и Срок < Сейчас | — | — |\n| Нет | — | — | — |",
                [],
            ),
            (
                "Сделать(Н: Число(3))",
                "| Всё | — | Сумма := Сумма + Н | — |",
                ["data_parameter-bad-value-refused"],
            ),
            (
                "Сделать(Н: Число(3))",
                "| Всё | — | Сумма := Н | — |",
                [],
            ),  # the field has a limit
            (
                "Сделать(Н: Число(3))",
                "| Всё | — | Счёт.Списать(Н) | — |",
                [],
            ),  # the account checks it
        ):
            with self.subTest(rows):
                self.assertEqual(self.asked(texts(PAY, GIVE, decide(rows, title))), expected)

    def test_invariants(self) -> None:
        table = (
            "### Инварианты\n\n| Правило | Условие | Ошибка |\n|---|---|---|\n| Верно | {} | — |\n\n## Методы"
        )
        for condition, expected in (
            ("Сумма ≤ Счёт.Остаток", ["model_invariant-own-fields"]),
            ("Срок = null или Срок ≥ Сейчас", ["model_constraint-true-as-time-goes"]),
            ("Срок = null или Срок ≤ Сейчас", []),
            ("Срок ≤ Сейчас", ["behavior_empty-value-is-covered"]),
        ):
            with self.subTest(condition):
                self.assertEqual(
                    self.asked(texts(PAY, GIVE, **{"## Методы": table.format(condition)})),
                    expected,
                )

    def test_a_list_of_objects_knows_their_type(self) -> None:
        for actions, *rules in (
            ("Для каждого С из [Счёт, Счёт]: С.Списать(1)",),
            ("Для каждого С из [Счёт, Счёт]: С.Списать()", "data_call-argument-count"),
            ("Для каждого С из [Счёт, Счёт]: С.Закрыть()", "data_called-method-exists"),
            ("Для каждого С из [Счёт, Счёт]: Сумма := С.Долг", "data_linked-field-exists"),
        ):
            with self.subTest(actions):
                documents = texts(PAY, GIVE, decide(f"| Всё | — | {actions} | — |"))
                report = read_texts(documents).reports["Заказ.md"]
                self.assertEqual([note.id for note in report.errors], rules)

    def test_an_empty_value_of_another_object(self) -> None:
        late = decide("| Поздно | {} | — | — |\n| Нет | — | — | — |")
        term = "| Конец | Когда закрыть | Дата? | — |\n"
        rule = (
            "### Инварианты\n\n| Правило | Условие | Ошибка |\n|---|---|---|\n| Есть | {} | — |\n\n## Методы"
        )
        for condition, invariant, expected in (
            ("Счёт.Конец < Сейчас", "", ["behavior_empty-value-is-covered"]),
            ("Счёт.Конец ≠ null и Счёт.Конец < Сейчас", "", []),
            ("Счёт.Конец < Сейчас", "Остаток = 0 или Конец ≠ null", []),
            ("Счёт.Конец < Сейчас", "Остаток = 0 или Конец = null", ["behavior_empty-value-is-covered"]),
        ):
            with self.subTest(condition=condition, invariant=invariant):
                documents = texts(PAY, GIVE, late.format(condition))
                account = ACCOUNT.replace("|---|---|---|---|\n", "|---|---|---|---|\n" + term, 1)
                if invariant:
                    account = account.replace("## Методы", rule.format(invariant))
                self.assertEqual(self.asked({**documents, "Счёт.md": account}), expected)

    def test_an_empty_value_of_a_nested_type(self) -> None:
        late = decide("| Поздно | Период.Конец < Сейчас | — | — |\n| Нет | — | — | — |")
        field = '| Период | Когда действует | [Ссылка."Период"](#Период) | — |\n| Срок |'
        kind = (
            "### Период\n\nВремя действия.\n\n#### Реквизиты\n\n| Имя | Описание | Тип | Ограничение |\n"
            "|---|---|---|---|\n| Конец | Последний день | Дата? | — |\n| Бессрочный | Нет конца | Булево | — |\n\n"
            "#### Инварианты\n\n| Правило | Условие | Ошибка |\n|---|---|---|\n| Есть | {} | — |\n\n"
            "## Техническое соответствие"
        )
        for invariant, expected in (
            ("Бессрочный или Конец ≠ null", []),
            ("Бессрочный или Конец = null", ["behavior_empty-value-is-covered"]),
        ):
            with self.subTest(invariant):
                changes = {"| Срок |": field, "## Техническое соответствие": kind.format(invariant)}
                self.assertEqual(self.asked(texts(PAY, GIVE, late, **changes)), expected)

    def test_an_invariant_that_tells_when_a_value_is_there(self) -> None:
        table = (
            "### Инварианты\n\n| Правило | Условие | Ошибка |\n|---|---|---|\n| Верно | {} | — |\n\n## Методы"
        )
        late = decide("| Поздно | Срок < Сейчас | — | — |\n| Нет | — | — | — |")
        for condition, expected in (
            ("Срок ≠ null или Сумма = 0", []),
            ("не (Срок = null и Сумма = 1)", []),
            ("Срок = null или Сумма = 0", ["behavior_empty-value-is-covered"]),
        ):
            with self.subTest(condition):
                documents = texts(PAY, GIVE, late, **{"## Методы": table.format(condition)})
                self.assertEqual(self.asked(documents), expected)


class Refusals(unittest.TestCase):
    """The second step finds the input after which something is left."""

    def left(self, rows: str, **changes: str) -> str:
        documents = texts(PAY, GIVE, decide(rows), **changes)
        try:
            build(accept(read_texts(documents), dict.fromkeys(documents, frozenset[str]())))
        except SpecError as error:
            self.assertEqual(error.id, "behavior_refusal-changes-nothing")
            return str(error)
        return ""

    def test_other_limits_do_not_exhaust_the_search(self) -> None:
        last = "| Сумма | Сколько стоит | Число(5) | ≥ 0 |\n"
        more = "".join(f"| Число{n} | Счёт | Число(5) = 5 | ≥ 1; ≤ 90 |\n" for n in range(6))
        letter = "| Всё | — | Почта.Отправить(«Да») | — |"
        self.assertEqual(self.left(letter, **{last: more + last}), "")
        letter = "| Всё | — | Почта.Отправить(«Да»); Сумма := Сумма - 1 | — |"
        self.assertIn("остаётся: Почта.Отправить", self.left(letter, **{last: more + last}))

    def test_a_refusal_after_an_action(self) -> None:
        for rows, says in (
            (
                "| Всё | — | Почта.Отправить(«Да»); Сумма := Сумма - 1 | — |",
                "остаётся: Почта.Отправить",
            ),
            ("| Всё | — | Счёт.Списать(1); Сумма := Сумма - 1 | — |", "остаётся: Счёт"),
            ("| Всё | — | Срок := Сейчас; Счёт.Списать(10) | — |", "остаётся: Срок"),
            (
                "| Всё | — | Для каждого С из Счета: С.Списать(1); Сумма := Сумма - 1 | — |",
                r"остаётся: Счёт\.Остаток",
            ),
            (
                "| Всё | — | Сумма := Сумма - 1; Срок := Сейчас | — |",
                "",
            ),  # own fields come back
            ("| Всё | — | Счёт.Списать(10); Срок := Сейчас | — |", ""),
            (
                (
                    "| Мало | Сумма < 1 | — | Ошибка «Мало» |\n"
                    "| Всё | — | Почта.Отправить(«Да»); Сумма := Сумма - 1 | — |"
                ),
                "",
            ),
            (
                "| Всё | — | Почта.Отправить(«Чужой») | Ошибка «Нельзя» |",
                "",
            ),  # the row says it itself
        ):
            with self.subTest(rows):
                self.assertRegex(self.left(rows), says or "^$")


if __name__ == "__main__":
    unittest.main()
