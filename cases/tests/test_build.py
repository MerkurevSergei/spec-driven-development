"""Cases picked for a specification written in the test. The whole example is checked by its generated tests."""

import unittest

from cases.build import build
from cases.model import Answer, Created, FailedStep, MethodCase, Refused
from validation.document import read_document
from validation.spec import SpecError

DOCUMENT = """# Счёт

\\# Деньги покупателя.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Сумма | Сколько денег | Число(5) | ≥ 0 «Денег нет» |
| Закрыт | Больше не работает | Булево | — |

## Методы

{methods}

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Объект |
| Модуль | `код/счёт.py` |
"""
DECISIONS = "| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n"
STEPS = "| Правило | Шаг | Условие | Действия | Компенсация |\n|---|---|---|---|---|\n"


STOCK = """# Склад

\\# Хранит остаток товара.

## Реквизиты и инварианты

### Реквизиты

| Имя | Описание | Тип | Ограничение |
|---|---|---|---|
| Остаток | Сколько лежит | Число(5) = 2 | — |

## Методы

### Списать()

| Правило | Условие | Действия | Ответ |
|---|---|---|---|
| Пусто | Остаток < 1 | — | Ошибка «Товара нет» |
| Списание | — | Остаток := Остаток - 1 | — |

## Техническое соответствие

| Свойство | Значение |
|---|---|
| Вид | Объект |
| Модуль | `код/склад.py` |
"""


def cases_of(methods: str) -> dict[str, MethodCase]:
    account = read_document(DOCUMENT.format(methods=methods), "Счёт.md")
    stock = read_document(STOCK, "Склад.md")
    return {
        case.name: case
        for group in build({"Счёт": account, "Склад": stock})
        for case in group.cases
        if isinstance(case, MethodCase)
    }


class Build(unittest.TestCase):
    def test_every_row_has_a_case_where_the_formula_is_visible(self) -> None:
        rows = "| Закрытый | Закрыт | — | Ошибка «Счёт закрыт» |\n| Скидка | — | — | Сумма * 2 |"
        cases = cases_of(f"### Скидка(): Число(5)\n\n{DECISIONS}{rows}")
        self.assertEqual(cases["Счёт_Скидка_Закрытый"].result, Refused("Счёт закрыт"))
        self.assertEqual(cases["Счёт_Скидка_Скидка"].object.fields, {"Сумма": 1, "Закрыт": False})
        self.assertEqual(cases["Счёт_Скидка_Скидка"].result, Answer(2))

    def test_a_broken_constraint_has_its_own_case(self) -> None:
        cases = cases_of(f"### Снять()\n\n{DECISIONS}| Снятие | — | Сумма := Сумма - 1 | — |")
        self.assertEqual(cases["Счёт_Снять_Снятие"].after["Сумма"], 0)
        refused = cases["Счёт_Снять_НарушениеСумма"]
        self.assertEqual((refused.result, refused.after["Сумма"]), (Refused("Денег нет"), 0))

    def test_steps_are_skipped_and_undone(self) -> None:
        rows = (
            "| Начислить | 1 | — | Сумма := Сумма + 5 | Сумма := Прежнее(Сумма) |\n"
            "| Закрыть | 2 | Сумма ≥ 10 | Закрыт := Истина | — |"
        )
        cases = cases_of(f"### Завершить()\n\n{STEPS}{rows}")
        after = {name.removeprefix("Счёт_Завершить_"): case.after for name, case in cases.items()}
        self.assertTrue(after["ВсеШаги"]["Закрыт"])
        self.assertFalse(after["БезЗакрыть"]["Закрыт"])
        failed = cases["Счёт_Завершить_СбойНаШаге2"]
        self.assertEqual(failed.result, FailedStep(2))
        self.assertEqual(failed.after, failed.object.fields)

    def test_every_trial_gets_its_own_linked_object(self) -> None:
        """The search runs the method many times, and every run takes goods from the stock (#137)."""
        rows = (
            "| Списать | 1 | — | Откуда.Списать() | — |\n| Закрыть | 2 | Сумма ≥ 100 | Закрыт := Истина | — |"
        )
        cases = cases_of(f'### Отгрузить(Откуда: Ссылка."Склад")\n\n{STEPS}{rows}')
        for name in ("Счёт_Отгрузить_ВсеШаги", "Счёт_Отгрузить_БезЗакрыть"):
            with self.subTest(case=name):
                self.assertEqual(cases[name].arguments, [Created("Склад", {"Остаток": 2})])

    def test_a_row_without_an_input_is_an_error(self) -> None:
        rows = "| Мало | Сумма < 5 | — | 1 |\n| Меньше | Сумма < 3 | — | 2 |\n| Много | — | — | 3 |"
        with self.assertRaisesRegex(SpecError, "для строки «Меньше» не подобрать состояние"):
            cases_of(f"### Размер(): Число(1)\n\n{DECISIONS}{rows}")


if __name__ == "__main__":
    unittest.main()
