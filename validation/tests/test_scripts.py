"""The scripts: correct documents get no remarks, and cases that the catalog does not show."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from validation import algorithm, wording
from validation.__main__ import main
from validation.algorithm import parse
from validation.catalog.fixtures import (
    DAY,
    GUIDES,
    PRODUCT,
    SERVICE,
    SHIPMENT,
    SPECS,
    STOCK,
    SUM,
)
from validation.markdown import read_sections
from validation.report import Note, Place, Report

OTHERS = wording.Documents(texts={"Справочники": GUIDES})
DOCUMENTS = {"Отправка": SHIPMENT, "Выбор службы": SERVICE, "День доставки": DAY}


def shipment(text: str) -> Report:
    return algorithm.check("Отправка", text, {"Выбор службы": SERVICE}, algorithm.objects([PRODUCT]))


class Algorithm(unittest.TestCase):
    def says(self, part: str, notes: list[Note]) -> None:
        self.assertTrue(any(part in note.text for note in notes), f"«{part}» is not in {notes}")

    def test_correct_documents_pass(self) -> None:
        for name, text in DOCUMENTS.items():
            others = {n: t for n, t in DOCUMENTS.items() if n != name}
            with self.subTest(document=name):
                self.assertEqual(algorithm.check(name, text, others), Report())
                self.assertEqual(wording.check(name, True, text, OTHERS), Report())
        self.assertEqual(shipment(STOCK), Report())

    def test_errors(self) -> None:
        for old, new, error in (
            (
                "| № | Заказ | **Срочность**",
                "| № | Тон | **Срочность**",
                "нет колонки «Заказ»",
            ),
        ):
            with self.subTest(error=error):
                self.assertIn(old, SHIPMENT)
                self.says(error, shipment(SHIPMENT.replace(old, new)).errors)

    def test_rows_and_values(self) -> None:
        for old, new, error in (
            (
                "`лампа` | `на складе`",
                "`лампа` | `под заказ`",
                "по условиям `на складе`",
            ),
            ("| 1.2 | Чайник и лампа", "| 1.2 | Лампа", "в «Заказ» раньше стояло"),
            ("| 1.2 |", "| 1.3 |", "строки — 1, 2, 3 по запускам"),
        ):
            with self.subTest(error=error):
                self.assertIn(old, STOCK)
                self.says(error, shipment(STOCK.replace(old, new)).errors)

    def test_condition_needs_a_source(self) -> None:
        text = SHIPMENT.replace("Если заказ оформлен до полудня", "Если погода ясная")
        self.says("откуда известно условие", shipment(text).questions)

    def test_unused_column_may_drop_out_of_the_result(self) -> None:
        step = "\n**Шаг 3. Итог**\n\n| Заполняется | Действие | Пример |\n| --- | --- | --- |\n"
        step += "| Итог | Повторить метку. | Срочная |\n\n**Результат:**\n\n| № | Метка | Итог |\n"
        step += "| --- | --- | --- |\n| 1 | Срочная, центр, курьер | Срочная, центр, курьер |\n"
        self.assertEqual(shipment(SHIPMENT + step).errors, [])

    def test_call_follows_required(self) -> None:
        """A call passes the required parameters and does not pass what the condition rules out."""
        calls = ("заказ, срочность", "срочность, заказ", "заказ", "срочность")
        for first, second, accepted in (
            ("да", "да", ["заказ, срочность"]),
            ("да", "нет", ["заказ, срочность", "заказ"]),
            ("да", "да, если едет курьер", ["заказ, срочность", "заказ"]),
            ("да, если нет срочности", "да, если нет заказа", ["заказ", "срочность"]),
            ("да", "да, если есть заказ", ["заказ, срочность"]),
        ):
            text = SERVICE.replace("адрес | да |", f"адрес | {first} |")
            called = parse(text.replace("завтра | да |", f"завтра | {second} |"))
            with self.subTest(first=first, second=second):
                self.assertEqual([c for c in calls if called.accepts(c.split(", "))], accepted)

    def test_edit_that_breaks_callers(self) -> None:
        before, callers = ("Выбор службы", SERVICE), {"Отправка": SHIPMENT}
        renamed = SERVICE.replace("| Срочность | Когда", "| Срок | Когда")
        for after in (("Выбор службы", renamed), ("Другой выбор", SERVICE), None):
            with self.subTest(after=after and after[0]):
                self.assertEqual(len(algorithm.broken_calls(before, after, callers)), 1)
        self.assertEqual(algorithm.broken_calls(before, before, callers), [])
        # the call was wrong before the edit too
        self.assertEqual(algorithm.broken_calls(("Выбор службы", renamed), None, callers), [])

    def test_fields_of_an_object(self) -> None:
        self.assertEqual(algorithm.objects([PRODUCT, SHIPMENT]), {"Товар": ["Цена", "Скидка", "Вес"]})
        for action, error, question in (
            ("Записать цену товара.", "", ""),
            ("Если у товара есть вес, записать вес товара.", "", ""),
            ("Записать цену каждого товара.", "", ""),
            (
                "Если у товара нет скидки, записать цену товара.",
                "",
                "выбор между полями",
            ),
        ):
            report = shipment(SHIPMENT.replace(SUM, action))
            for expected, notes in (
                (error, report.errors),
                (question, report.questions),
            ):
                about = [note.text for note in notes if "«Товар»" in note.text]
                with self.subTest(action=action):
                    self.assertEqual([expected in note for note in about], [True] if expected else [])


class Wording(unittest.TestCase):
    def test_violation_is_an_error_only_in_an_algorithm(self) -> None:
        for action, error in (
            ("Сложить адрес этого.", "«этого» — назвать предмет"),
            ("Сложить все адреса.", "«каждый» и что именно"),
        ):
            with self.subTest(action=action):
                errors = wording.check("Отправка", True, SHIPMENT.replace(SUM, action), OTHERS).errors
                self.assertTrue(any(error in e.text for e in errors), errors)
                self.assertEqual(
                    wording.check("Возврат", False, f"**Возврат** — ряд. {action}", OTHERS).errors,
                    [],
                )

    def test_questions(self) -> None:
        for text, asked in (
            ("Кто платит за доставку?", True),
            ("## Кто платит", False),
            ("## Кто платит?", True),
            ("- **Кто платит?** Покупатель.", True),
            ("| Кто платит? | Покупатель |", True),
            ("Адрес (?) из заказа.", True),
            ("Кто платит??", True),
            ("Кто платит?!", True),
            ("Кто платит? Покупатель.", True),
            ("Указана ли Дата?", True),
            ("Показать «Удалить заказ?».", False),
            ("Показать `Удалить заказ?`.", False),
            ("```\nКто платит?\n```", False),
            ("```\nКод\n```\nКто платит?", True),
            ("| Срок | Дата? |", False),
            ("| Цена | Число(7, 2)? |", False),
            ('| Заказ | [Ссылка."Заказ"?](Заказ.md) |', False),
            ("| Даты | Список.Дата? |", False),
            ("### Закрыть(Срок: Дата?)", False),
            ("Открыть https://example.com/?заказ=1.", False),
            ("Адрес ???", False),  # no-stubs says it
            ("_Кто платит?_ Покупатель.", True),
            ("| Число? Или название |", True),
            ("| Имя | Строка? |", False),
            ("| Имя | Строка(20)? = Пусто |", False),
            ("| Срочная | Булево? |", False),
            ("Показать «Удалить заказ «Лампа»?».", False),
            ("Показать «Удалить?» Кто показывает?", True),
            (
                "Вызвать [закрытие](Заказ.md#Закрыть(Вес:%20Число(5,%202),%20Срок:%20Дата?)).",
                False,
            ),
            ("Открыть /orders?page=1.", False),
            ("Комиссия ?%.", True),
            ("Открыть https://example.com/orders?$top=5.", False),
            ("Открыть https://example.com/orders?", True),
            ("```Код``` стоит в строке.\nКто платит?", True),
            ("~~~\nКто платит?\n~~~", False),
            ("```\nКто платит?", False),
            ('| Почта | [Ссылка."Почта"](Интеграции/Почта.md)? |', False),
        ):
            with self.subTest(text=text):
                report = wording.check("Доставка", True, f"# Доставка\n\n{text}\n", OTHERS)
                self.assertEqual(
                    [n.id for n in report.errors if n.id == "no-questions"],
                    ["no-questions"] * asked,
                )
                notes = wording.check("Доставка", False, f"# Доставка\n\n{text}\n", OTHERS)
                self.assertEqual([n.id for n in notes.errors if n.id == "no-questions"], [])
                self.assertEqual("no-questions" in [n.id for n in notes.questions], asked)

    def test_the_purpose_of_an_algorithm_is_free_and_not_required(self) -> None:
        purpose = "**Отправка** — алгоритм, который находит службу и метку заказа.\n\n"
        self.assertIn(purpose, SHIPMENT)
        for text in ("", "Находит службу и метку заказа.\n\n"):
            with self.subTest(text=text):
                changed = SHIPMENT.replace(purpose, text)
                self.assertEqual(shipment(changed).errors, shipment(SHIPMENT).errors)
                self.assertEqual(wording.check("Отправка", True, changed, OTHERS).errors, [])

    def test_an_algorithm_with_lost_or_moved_blocks_is_read_to_the_end(self) -> None:
        blocks = SHIPMENT.split("\n\n")
        for first in range(1, len(blocks)):
            for last in range(first + 1, len(blocks) + 1):
                text = "\n\n".join([*blocks[:first], *blocks[last:]])
                with self.subTest(without=blocks[first:last]):
                    shipment(text)
                    wording.check("Отправка", True, text, OTHERS)
                moved = "\n\n".join([*blocks[:first], *blocks[last:], *blocks[first:last]])
                with self.subTest(at_the_end=blocks[first:last]):
                    shipment(moved)

    def test_a_remark_shows_the_question(self) -> None:
        text = f"{'Склад собирает заказ. ' * 9}Кто оплачивает «Доставку»? Покупатель. **Когда?** Сразу."
        self.assertEqual(self.asked(text), ["Кто оплачивает «Доставку»?", "Когда?"])
        self.assertEqual(
            self.asked("| Зона | «Центр» входит в зону? | да |"),
            ["«Центр» входит в зону?"],
        )
        self.assertEqual(self.asked("Склад закрыт. «Срочная» нужна?"), ["«Срочная» нужна?"])
        self.assertEqual(self.asked("| Вес | Вес посылки | ? |"), ["| Вес | Вес посылки | ?"])
        row = "| ДатаЗакрытия | Когда закрыта; пусто, пока открыта | Дата? | ? |"
        self.assertEqual(
            self.asked(row),
            ["| ДатаЗакрытия | Когда закрыта…сто, пока открыта | Дата? | ?"],
        )
        self.assertEqual(
            self.asked(f"Нужен ли {'склад ' * 20}?"),
            [f"Нужен ли {'склад ' * 20}"[:60] + "…"],
        )

    def asked(self, text: str, is_algorithm: bool = False, stubs: bool = False) -> list[str]:
        found = wording.check_questions(text, is_algorithm, stubs).errors
        return [note.text.partition(": ")[2] for note in found]

    def test_questions_of_a_proposed_change(self) -> None:
        step = "| Изменение | Заполняется | Действие | Пример |\n|---|---|---|---|\n"
        self.assertEqual(
            self.asked(f"{step}| Добавить | Просьба | Найти просьбу. | Can you help? |"),
            [],
        )
        self.assertEqual(
            self.asked(f"{step}| Добавить | Просьба | Нужна? | Can you help? |"),
            ["Нужна?"],
        )
        self.assertEqual(
            self.asked("| Изменение | № | Просьба |\n|---|---|---|\n| Добавить | 1 | Can you help? |"),
            [],
        )
        self.assertEqual(self.asked("Кто платит???", stubs=True), ["Кто платит?"])

    def test_data_of_an_algorithm_is_not_a_question(self) -> None:
        for old, new, asked in (
            ("| Тверская, 5 — центр |", "| Can you help? |", 0),
            ("| 1 | Чайник, Тверская, 5 |", "| 1 | Can you help? |", 0),
            (SUM, "Кто складывает?", 1),
            ("**Шаг 2. Подпись**", "**Шаг 2. Подпись?**", 1),
            ("Как подписать посылку", "Как подписать посылку?", 1),
            ("# Отправка\n", "# Отправка?\n", 1),
        ):
            with self.subTest(new=new):
                self.assertIn(old, SHIPMENT)
                found = wording.check("Отправка", True, SHIPMENT.replace(old, new, 1), OTHERS).errors
                self.assertEqual([n.id for n in found].count("no-questions"), asked)
        bold = SHIPMENT.replace(
            "| Заполняется | Действие | Пример |",
            "| **Заполняется** | **Действие** | **Пример** |",
        )
        self.assertEqual(self.asked(bold.replace("Тверская, 5 — центр", "Can you help?"), True), [])
        numbered = "| № | Описание |\n|---|---|\n| 1 | Кто платит? |"
        self.assertEqual(self.asked(numbered), ["Кто платит?"])

    def test_measures(self) -> None:
        for text, expected in (
            ("Для дорогих товаров нужна страховка.", ["measure-has-limit"]),
            ("Взять самый дорогой товар, если товаров больше 3.", []),
            ("Если короткий срок меньше 2 дней, доставить.", []),
            ("Дорогой товар лежит на складе.", []),  # not a condition
            ("Склад открыт с 9:00 до 18:00.", ["range-ends"]),
            ("Склад открыт с 9:00 до 18:00 включительно.", []),
            ("Если вес 5–10 килограммов, доставить.", ["range-ends"]),
            ("Если сумма до 5000 рублей, доставить.", ["range-ends"]),
            ("Склад открыт с 9:00 до 18:00, кроме исключений.", ["range-ends"]),
            ("Комиссия 3 процента.", ["percent-of-what"]),
            ("Комиссия 3 % и 5 % от цены.", ["percent-of-what"]),
            ("Комиссия более 3 %.", []),
            ("Комиссия 3 % общей суммы заказа и 5 % от цены.", []),
            ("Для самого большого заказа нужна машина.", []),
            ("Если посылка большая, вызвать грузчика.", ["measure-has-limit"]),
            ("Если имя начинается с большой буквы, записать имя.", []),
            (
                "Для крупного заказа нужна машина. **Крупный заказ** — заказ от 10 коробок.",
                ["measure-has-limit"],
            ),
            (
                "**Крупный заказ** — заказ от 10 коробок.\n\nДля крупного заказа нужна машина.",
                [],
            ),
            ("Ответить немедленно.", ["exact-time"]),
            ("Ответить срочно.", ["exact-time"]),
            ("Ответить сразу после оплаты.", []),
            ("Проверять регулярно.", ["exact-amount"]),
        ):
            with self.subTest(text):
                ids = [
                    "measure-has-limit",
                    "range-ends",
                    "percent-of-what",
                    "exact-time",
                    "exact-amount",
                ]
                found = wording.check("Склад", False, f"**Склад** — дом.\n\n{text}", OTHERS).questions
                self.assertEqual([note.id for note in found if note.id in ids], expected)

    def test_short_forms(self) -> None:
        def asked(text: str, other: str = "") -> bool:
            rest = wording.Documents(texts={"Другой": other})
            found = wording.check("Склад", False, f"**Склад** — дом.\n\n{text}", rest).questions
            return any(note.id == "short-forms-explained" for note in found)

        self.assertTrue(asked("Груз идёт в ПВЗ."))
        self.assertFalse(asked("Груз идёт в ПВЗ.", "**Пункт выдачи** (ПВЗ) — место."))
        self.assertFalse(asked("Груз идёт в ПВЗ (пункт выдачи)."))
        self.assertFalse(asked("Груз идёт в пункт выдачи (далее — ПВЗ)."))
        self.assertFalse(asked("Груз идёт в ПВЗ.", "| Имя | Смысл |\n|---|---|\n| ПВЗ | Пункт выдачи |"))
        self.assertFalse(asked("Размеры XS и XXL, глава XIV, файл PDF."))
        self.assertFalse(asked("Цена с НДС, а `ПВЗ` — код. Это НЕ склад."))

    def test_a_choice_of_one(self) -> None:
        def asked(*rows: str) -> list[str]:
            old = "| Зона | Найти район заказа в «Тарифах доставки». | Тверская, 5 — центр |\n|  | Если район"
            self.assertIn(old, SHIPMENT)
            new = "\n".join(rows) + "\n|  | Если район"
            text = SHIPMENT.replace(old, new).replace("|  | Если район не найден, записать «нет». |  |\n", "")
            ids = ("nothing-found-is-covered", "tie-is-broken")
            return [note.id for note in shipment(text).questions if note.id in ids]

        nearest = "| Зона | Найти ближайший к адресу заказа склад. | центр |"
        self.assertEqual(asked(nearest), ["nothing-found-is-covered", "tie-is-broken"])
        self.assertEqual(
            asked(nearest, "|  | Если склад не найден, записать «нет». |  |"),
            ["tie-is-broken"],
        )
        equal = "|  | Если складов несколько, выбрать первый склад по алфавиту. | центр |"
        self.assertEqual(asked(nearest, equal), ["nothing-found-is-covered"])
        self.assertEqual(
            asked("| Зона | Найти наименьшую цену заказа. | 5 |"),
            ["nothing-found-is-covered"],
        )
        self.assertEqual(asked("| Зона | Записать зону заказа. | центр |"), [])
        self.assertEqual(asked("| Зона | Найти сумму заказа. | 5 |"), [])
        self.assertEqual(asked("| Зона | Записать ближайший склад. | центр |"), ["tie-is-broken"])
        self.assertEqual(asked("| Зона | Записать самую раннюю дату заказа. | 5 мая |"), [])
        empty = "| Зона | Если адреса заказа нет, записать «нет». |  |"
        find = "|  | Найти район, к которому относится адрес заказа. | центр |"
        self.assertEqual(asked(empty, find), ["nothing-found-is-covered"])
        self.assertEqual(asked("| Зона | Если района нет в тарифах, записать «нет». |  |", find), [])
        self.assertEqual(
            asked(
                find.replace("|  |", "| Зона |"),
                "|  | Если ни один район не подошёл, записать «нет». |  |",
            ),
            [],
        )

    def test_questions_about_a_definition(self) -> None:
        for text, question in (
            ("**Группа** — ряд заказов.", "первая фраза"),
            (f"**Возврат** — ряд {'заказов ' * 30}.", "знаков при пределе 200"),
            ("**Возврат** — ряд из нескольких заказов.", "сколько именно"),
            ("**Возврат** — ряд зaказов.", "латинская буква"),
            ("**Возврат** — ряд. TODO", "заглушка"),
            ("**Возврат** — ряд. Срок ???", "заглушка"),
            (
                "**Возврат** — ряд.\n\n- **Склад** — часть города.",
                "«Склад» нигде не используется",
            ),
        ):
            with self.subTest(question=question):
                questions = wording.check("Возврат", False, text, OTHERS).questions
                self.assertTrue(any(question in q.text for q in questions), questions)


class CommandLine(unittest.TestCase):
    def run_on(self, files: dict[str, str]) -> tuple[int, str]:
        with (
            tempfile.TemporaryDirectory() as folder,
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            for path, text in files.items():
                Path(folder, path).parent.mkdir(parents=True, exist_ok=True)
                Path(folder, path).write_text(text, encoding="utf-8")
            return main([folder]), out.getvalue()

    def test_folder_of_algorithms(self) -> None:
        files = {f"{name}.md": text for name, text in {**DOCUMENTS, "Справочники": GUIDES}.items()}
        self.assertEqual(self.run_on(files), (0, "4 documents: 0 errors, 0 questions\n"))
        code, out = self.run_on({**files, "Отправка.md": SHIPMENT.replace("| № | Заказ |", "| № | Тон |")})
        self.assertEqual(code, 1)
        self.assertIn("Отправка.md: error: шаг 1, результат: нет колонки «Заказ»", out)
        self.assertIn("[result-is-complete]\n", out)

    def test_folder_of_objects(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        self.assertEqual(self.run_on(files)[0], 0)
        task = files["Задача.md"].replace("Служба отправки писем", "Служба отправки писем (уточнить)")
        code, out = self.run_on({**files, "Задача.md": task.replace("Булево = Ложь", "Логическое = Ложь")})
        self.assertEqual(code, 1)
        self.assertIn("Задача.md: question: заглушка: Служба отправки писем", out)
        self.assertIn(
            "Задача.md: error: Реквизиты: Срочная: неизвестный тип «Логическое» [known-types]\n",
            out,
        )

    def test_a_method_without_rules(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        head = "### Отложить()\n\n"
        decisions = "| Правило | Условие | Действия | Ответ |\n|---|---|---|---|\n"
        steps = "| Правило | Шаг | Условие | Действия | Компенсация |\n|---|---|---|---|---|\n"
        types = "## Типы и перечисления"
        for table, said in (
            ("", "нет таблицы решений или шагов"),
            (decisions, "нет ни одного правила"),
            (steps, "нет ни одного правила"),
        ):
            with self.subTest(table=table):
                method = f"{head}{table}\n{types}"
                code, out = self.run_on({**files, "Задача.md": files["Задача.md"].replace(types, method)})
                errors = [line for line in out.split("\n") if ": error: " in line]
                self.assertEqual((code, len(errors)), (1, 1), out)
                self.assertIn(said, errors[0])
                self.assertIn("[method-has-rules]", errors[0])

    def test_every_empty_cell_is_reported(self) -> None:
        for path in sorted(SPECS.rglob("*.md")):
            lines = path.read_text(encoding="utf-8").split("\n")
            for i, line in enumerate(lines):
                row = line.startswith("|") and i > 1 and lines[i - 1].startswith("|")
                if not row or line.startswith("|---"):
                    continue
                cells = line.split("|")
                for n in range(1, len(cells) - 1):
                    emptied = "|".join([*cells[:n], "  ", *cells[n + 1 :]])
                    with self.subTest(document=path.name, row=emptied):
                        report = Report()
                        read_sections(
                            "\n".join([*lines[:i], emptied, *lines[i + 1 :]]),
                            Place(report),
                        )
                        self.assertEqual([note.id for note in report.errors], ["no-empty-cells"])

    def test_correct_wording_has_no_remarks(self) -> None:
        for text in (
            "Каждые 5 минут служба проверяет статус.",
            "После того как заказ оплачен, склад собирает товар.",
            "Кроме того, чек печатается.",
            "Магазин открыт в 09.00, чек стоит 12.50 рублей.",
            "Больше не используется.",
            "Скидка действует при сумме больше 100.",
            "Всего товаров — 5.",
            "Файл Задача.md и адрес example.com указаны в письме.",
            "Склад хранит **каждый** товар.",
            "Склад стоит около вокзала.",
            "Описание говорит, что нужно сделать.",
            "Если заказ оплачен, то склад собирает товар.",
            "Вес (г) указан на коробке (1).",
            "Адрес сайта — [сайт](https://магазин.рф).",
            "Срок оплаты — 31.12.2026.",
            "Если вес заказа меньше 5 кг, звонит курьер. Если вес заказа < 5 кг, звонит курьер.",
        ):
            with self.subTest(text=text):
                self.assertEqual(wording.check_notes([text], OTHERS).questions, [])

    def test_wrong_wording_has_a_remark(self) -> None:
        for text, rule in (
            ("Каждому выдаётся чек.", "name-after-each"),
            ("Оплата в любом банке.", "each-not-all"),
            ("Доставка по нескольким адресам.", "exact-amount"),
            ("Для крупных заказов срок 2 дня.", "measure-has-limit"),
            ("Вес от 1 до 2 кг включительно, цена от 3 до 4 рублей.", "range-ends"),
            ("5 % при оплате картой.", "percent-of-what"),
            ("Скидка 5 % от цены и сбор 2 %.", "percent-of-what"),
            ("Скидка при своевременной оплате.", "exact-time"),
            ("Показать цену остальных хрупких товаров.", "exact-reference"),
            ("Оплата (дописать условия).", "no-stubs"),
            ("Вес )кг(.", "paired-marks"),
            ("Закказ оплачен.", "spelling"),
            ("Покупатели не могут не заплатить.", "no-double-negation"),
            ("Изменено 2026-12-01.", "no-history"),
            ("Доставка в ПВЗ (бесплатно).", "short-forms-explained"),
            ("Оплата, доставка и тому подобное.", "closed-list"),
            ("Если нужно, склад звонит.", "no-escape-clauses"),
            ("После того склад собирает товар.", "no-pronouns"),
            ("Покупка, решено 19.12.", "no-history"),
            ("Всего заказа не видно.", "no-absolutes"),
            ("В случае необходимости звонит курьер.", "no-escape-clauses"),
            ("Ваш заказ принят.", "impersonal"),
            ("Данный заказ закрыт.", "exact-reference"),
            ("Заказ ,принят.", "typing-slips"),
            ("Заказ принят .", "typing-slips"),
            ("Заказ принят,оплачен.", "typing-slips"),
            ("Заказ принят..", "typing-slips"),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    [n.id for n in wording.check_notes([text], OTHERS).questions],
                    [rule],
                )

    def test_what_used_to_pass_in_silence(self) -> None:
        close = "Статус := Закрыта; ДатаЗакрытия := Сейчас"
        columns = "| Правило | Условие | Ошибка |\n|---|---|---|"
        for old, new, rule in (
            (close, "Статус := Закрыта ДатаЗакрытия := Сейчас", "known-notation"),
            ("(Адрес, «", "(Адрес «", "known-notation"),
            (
                "| Статус ≠ Открыта |",
                "| Статус ∈ [Закрыта Открыта] |",
                "known-notation",
            ),
            (close, "Статус := Закрыта; ДатаЗакрытия := 2026-10-17", "date-format"),
            (
                close,
                "Статус := Закрыта; ДатаЗакрытия := Дата«2026-10-17»",
                "date-format",
            ),
            (
                "| Статус ≠ Открыта |",
                "| не (Статус = Открыта) |",
                "no-not-before-comparison",
            ),
            ("{N: 5}", "{N: 5, N: 6}", "no-repeated-names"),
            ("| `код/задача.py` |", "| — |", "module-is-named"),
            ("| Повышение | — |", "| Повышение | - |", "no-empty-cells"),
            ("| Закрыта | Сделана", "|  |  |\n| Закрыта | Сделана", "no-empty-cells"),
            (columns, columns.partition("\n")[0], "text-in-tables"),
            ("Стадии задачи.", "—", "type-purpose"),
            ("Стадии задачи.", "\\# Стадии задачи.", "text-in-tables"),
            ("Стадии задачи.", "Стадии задачи.\n\nИх две.", "text-in-tables"),
            ("Стадии задачи.", "- Стадии задачи.", "text-in-tables type-purpose"),
        ):
            files = {
                p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")
            }
            self.assertIn(old, files["Задача.md"])
            files["Задача.md"] = files["Задача.md"].replace(old, new)
            with self.subTest(new=new):
                _, out = self.run_on(files)
                errors = [line for line in out.split("\n") if ": error: " in line]
                self.assertEqual(
                    [line.rpartition(" ")[2] for line in errors], [f"[{id}]" for id in rule.split()], out
                )

    def test_a_file_from_windows_is_read(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        expected = self.run_on(files)
        self.assertEqual(
            self.run_on({name: f"\ufeff{text}" for name, text in files.items()}),
            expected,
        )

    def test_spaces_at_the_end_of_a_line_do_not_change_the_kind(self) -> None:
        task = (SPECS / "Задача.md").read_text(encoding="utf-8").replace("Булево = Ложь", "Логическое = Ложь")
        for text, mark in (
            (SHIPMENT.replace("| № | Заказ |", "| № | Тон |"), "**Вход:**"),
            (task, "## Техническое соответствие"),
        ):
            with self.subTest(mark=mark):
                name = text.partition("\n")[0].removeprefix("# ")
                expected = self.run_on({f"{name}.md": text})
                self.assertEqual(expected[0], 1)
                self.assertEqual(
                    self.run_on({f"{name}.md": text.replace(mark, f"{mark}  \t")}),
                    expected,
                )

    def test_questions_in_objects_and_in_proposed_changes(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        change = "предлагаемые-изменения/срок.md"
        files["Задача.md"] = files["Задача.md"].replace("| Модуль | `", "| Модуль | Какой??? `")
        files[change] = "# Срок\n\nTODO ???\n\n| Срок | Дата? |\n|---|---|\n| Нужен ли срок? | Дата? |\n"
        version = "предлагаемые-изменения/Отправка.md"
        files[version] = SHIPMENT.replace("| 1 | Чайник, Тверская, 5 |", "| 1 | Can you help? |").replace(
            SUM, "Нужна?"
        )
        code, out = self.run_on(files)
        self.assertEqual(code, 0)
        found = [line for line in out.split("\n") if "[no-questions]" in line]
        self.assertEqual(
            [line.partition(":")[0] + line.rpartition(":")[2] for line in found],
            [
                "Задача.md Какой? [no-questions]",
                f"{version} Нужна? [no-questions]",
                f"{change} TODO? [no-questions]",
                f"{change} Нужен ли срок? [no-questions]",
            ],
        )
        self.assertEqual([line for line in out.split("\n") if change in line], found[2:])
        self.assertIn("4 documents: 0 errors", out)
        self.assertNotIn("Пропущено", out)
        del files[version]
        for section in (change, "предлагаемые-изменения/*"):
            code, out = self.run_on({**files, "rules.ini": f"[{section}]\nno-questions = off\n"})
            self.assertEqual(code, 0)
            self.assertIn("2 documents: 0 errors", out)
            self.assertNotIn(change, out)


if __name__ == "__main__":
    unittest.main()
