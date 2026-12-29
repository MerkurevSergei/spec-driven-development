"""Names, types and answers of a specification: errors that the catalog does not show."""

import unittest

from cases.build import build
from validation.document import accept
from validation.document import read as read_texts
from validation.spec import SpecError, Specification

DOCUMENT = """# Заказ

Покупка в магазине.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Статус | Стадия | [Ссылка."СтатусЗаказа"](#СтатусЗаказа) = Новый | — |
| Сумма | Цена всех товаров | Число(5) | ≥ 0 «Сумма меньше нуля» |
| Штук | Сколько товаров | Число(3) | — |

## Методы

### {title}

{table}

## Типы и перечисления

### СтатусЗаказа

Стадии заказа.

| Имя | Описание |
|---|---|
| Новый | Оформлен |
| Оплачен | Деньги пришли |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Сущность |
| Модуль | `код/заказ.py` |
"""
DECISIONS = "| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n"
STEPS = "| Правило | Шаг | Условие | Действия | Компенсация |\n|---|---|---|---|---|\n"


def read(title: str, rows: str, head: str = DECISIONS) -> Specification:
    text = DOCUMENT.format(title=title, table=head + rows)
    return accepted(text)


def accepted(text: str) -> Specification:
    return accept(read_texts({"Заказ.md": text}), {"Заказ.md": frozenset()})


class Names(unittest.TestCase):
    def refuses(self, message: str, title: str, rows: str, head: str = DECISIONS) -> None:
        with self.assertRaisesRegex(SpecError, message):
            read(title, rows, head)

    def test_correct_document_passes(self) -> None:
        read(
            "Оплатить(Деньги: Число(5))",
            "| Оплата | Деньги = Сумма | Статус := Оплачен | — |\n| Мало | — | — | Ошибка «Мало» |",
        )

    def test_former_kind_names_the_new_one(self) -> None:
        text = DOCUMENT.format(title="Узнать()", table=DECISIONS + "| Узнать | — | — | — |")
        with self.assertRaisesRegex(SpecError, "вида «Объект» больше нет.*«Вид [|] Сущность»"):
            accepted(text.replace("| Вид | Сущность |", "| Вид | Объект |"))

    def test_parameter_named_as_a_field(self) -> None:
        self.refuses(
            "«Сумма» уже есть у реквизита",
            "Задать(Сумма: Число(5))",
            "| Задать | — | Сумма := Сумма | — |",
        )

    def test_parameter_twice(self) -> None:
        self.refuses(
            "«А» повторяется",
            "Задать(А: Число(5), А: Число(5))",
            "| Задать | — | Сумма := А | — |",
        )

    def test_unknown_type(self) -> None:
        self.refuses(
            "неизвестный тип «Клиент»",
            'Продать(Кому: [Ссылка."Клиент"](#Клиент))',
            "| Продажа | Кому = null | — | — |\n| Иначе | — | — | — |",
        )

    def test_unknown_field_of_another_type(self) -> None:
        self.refuses(
            "у «Заказ» нет реквизита «Вес»",
            'Сравнить(С: [Ссылка."Заказ"](Заказ.md))',
            "| Вес | — | Сумма := С.Вес | — |",
        )

    def test_answer_without_a_type_in_the_header(self) -> None:
        self.refuses("в заголовке нет его типа", "Узнать()", "| Узнать | — | — | Сумма |")

    def test_steps_do_not_answer(self) -> None:
        self.refuses(
            "у таблицы шагов нет колонки «Ответ»",
            "Провести(): Булево",
            "| Оплата | 1 | — | Статус := Оплачен | — |",
            STEPS,
        )

    def test_steps_out_of_order(self) -> None:
        rows = "| Второй | 2 | — | Сумма := 2 | Сумма := 0 |\n| Первый | 1 | — | Сумма := 1 | — |"
        self.refuses("номер шага 2, а по порядку это шаг 1", "Провести()", rows, STEPS)

    def test_step_number_in_words(self) -> None:
        self.refuses(
            "а не «один»",
            "Провести()",
            "| Оплата | один | — | Статус := Оплачен | — |",
            STEPS,
        )

    def test_default_from_another_enumeration(self) -> None:
        other = (
            "### Оплата\n\nСтадии оплаты.\n\n| Имя | Описание |\n|---|---|\n| Возвращена | Деньги ушли |\n\n"
        )
        text = DOCUMENT.format(title="Узнать()", table=DECISIONS + "| Узнать | — | — | — |")
        text = text.replace("= Новый |", "= Возвращена |").replace("## Техническое", other + "## Техническое")
        with self.assertRaisesRegex(SpecError, "«Возвращена» нет в перечислении СтатусЗаказа"):
            accepted(text)

    def with_type(self, kind: str) -> None:
        """Read a document whose field «Сумма» has this type and this constraint."""
        text = DOCUMENT.format(title="Узнать()", table=DECISIONS + "| Узнать | — | — | — |")
        accepted(text.replace("Число(5) | ≥ 0 «Сумма меньше нуля»", kind))

    def test_empty_default_has_nothing_to_check(self) -> None:
        self.with_type("Строка(100)? = null | Длина ≥ 1")
        self.with_type("Число(5)? = null | ≥ 1")

    def test_default_divided_by_zero(self) -> None:
        with self.assertRaisesRegex(SpecError, "Сумма: в значении по умолчанию деление на ноль"):
            self.with_type("Число(5) = 1 / 0 | —")

    def test_default_breaks_a_constraint(self) -> None:
        text = DOCUMENT.format(title="Узнать()", table=DECISIONS + "| Узнать | — | — | — |")
        with self.assertRaisesRegex(SpecError, "значение по умолчанию -1 нарушает ограничение"):
            accepted(text.replace("Число(5) |", "Число(5) = -1 |"))


class Calculation(unittest.TestCase):
    """The first step does not count, so these errors come from the second one. They name the row."""

    def refuses(self, message: str, title: str, rows: str) -> None:
        specification = read(title, rows)
        with self.assertRaisesRegex(SpecError, message):
            build(specification)

    def test_division_by_zero(self) -> None:
        self.refuses(
            "Заказ.Цена: ЗаШтуку: «/» не применить к .* и 0",
            "Цена(): Число(5)",
            "| ЗаШтуку | — | — | Сумма / Штук |",
        )

    def test_text_plus_number(self) -> None:
        self.refuses(
            "Заказ.Сложить: Сложить: «\\+» не применить",
            "Сложить()",
            "| Сложить | — | Сумма := «Итого» + Сумма | — |",
        )


if __name__ == "__main__":
    unittest.main()
