"""The scripts: correct documents get no remarks, and cases that the catalog does not show."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from validation import javascript, wording
from validation.__main__ import check, main
from validation.catalog.fixtures import GUIDES, SPECS
from validation.documents import open_documents
from validation.markdown import read_sections
from validation.report import Place, Report

OTHERS = wording.Documents(texts={"Справочники": GUIDES})


class Wording(unittest.TestCase):
    def test_every_rule_says_how_much_it_has_read(self) -> None:
        """An empty document is not a reason to skip a rule: «nothing to read» and «has not run» are different."""
        looked = wording.check("А", "", wording.Documents()).looked
        self.assertEqual(looked.keys(), wording.RULES.keys())
        self.assertEqual(
            {rule for rule, places in looked.items() if places}, {"model_term-defined-once"}
        )  # «А»
        looked = javascript.report("").looked
        self.assertEqual(looked.keys(), javascript.RULES)
        self.assertEqual(
            {rule for rule, places in looked.items() if places},
            {"fmt_document-starts-with-title", "fmt_no-repeated-empty-lines"},
        )

    def test_a_description_in_an_object_is_a_text_by_itself(self) -> None:
        text = "# Большая задача\n\n**Большая задача** — задача отдела.\n"
        for note, rule in (
            (
                "Для большой задачи указан срок.",
                "text_measure-has-limit",
            ),  # the limit stands in a table of the object
            ("| ПВЗ", "model_short-forms-explained"),  # «\\|» in a cell, not a row of a table
        ):
            with self.subTest(note=note):
                found = wording.check("Большая задача", text, wording.Documents(), [note]).questions
                self.assertIn(rule, {one.id for one in found})

    def test_a_remark_about_the_wording_is_a_question(self) -> None:
        for sentence, question in (
            ("Сложить адрес этого.", "«этого» — назвать предмет"),
            ("Сложить все адреса.", "«каждый» и что именно"),
        ):
            with self.subTest(sentence=sentence):
                report = wording.check("Возврат", f"**Возврат** — ряд. {sentence}", OTHERS)
                self.assertEqual(report.errors, [])
                self.assertTrue(any(question in q.text for q in report.questions), report.questions)

    def test_a_word_in_quotes_is_named_and_not_used(self) -> None:
        for text, asked in (
            ("После «каждый» указан предмет.", False),
            ("Показать «Курьер звонит каждому».", True),
            ("Курьер звонит каждому.", True),
        ):
            with self.subTest(text=text):
                found = {q.id for q in wording.check("Возврат", text, OTHERS).questions}
                self.assertEqual("text_name-after-each" in found, asked)

    def test_a_header_of_a_table_is_a_text(self) -> None:
        text = "Порядок возврата.\n\n| Его название | Адрес |\n|---|---|\n| Склад | Минск |\n"
        self.assertIn("text_no-pronouns", {q.id for q in wording.check("Возврат", text, OTHERS).questions})

    def test_a_mark_of_an_agent_is_not_a_text(self) -> None:
        said = "Порядок возврата заказа на склад магазина после отмены доставки курьером."
        text = f"# Возврат\n\n{said}\n<!-- проверено ИИ: 3f9a1c07be52 -->\n\n{said}\n"
        self.assertIn("text_no-repeats", {q.id for q in wording.check("Возврат", text, OTHERS).questions})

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
            ("- ~~~\n  Кто платит?\n  ~~~", False),
            ("- ~~~\n  код\n- Кто платит?", True),
            ("- ~~~\n  <!-- пример\n  ~~~\n\nКто платит?", True),
            ("```\nКод\n```\nКто платит?", True),
            ("| Срок | Дата? |", False),
            ("| Цена | Число(7, 2)? |", False),
            ('| Заказ | [Ссылка."Заказ"?](Заказ.md) |', False),
            ("| Даты | Список.Дата? |", False),
            ("### Закрыть(Срок: Дата?)", False),
            ("Открыть https://example.com/?заказ=1.", False),
            ("Адрес ???", False),  # text_no-stubs says it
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
                report = wording.check("Доставка", f"# Доставка\n\n{text}\n", OTHERS)
                self.assertEqual(report.errors, [])
                self.assertEqual("text_no-questions" in [note.id for note in report.questions], asked)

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
        numbered = "| № | Описание |\n|---|---|\n| 1 | Кто платит? |"
        self.assertEqual(self.asked(numbered), ["Кто платит?"])
        self.assertEqual(self.asked("Кто платит???"), [])  # text_no-stubs says it
        self.assertEqual(self.asked("Кто платит???", stubs=True), ["Кто платит?"])

    def asked(self, text: str, stubs: bool = False) -> list[str]:
        found = wording.check(
            "А", text, wording.Documents(), () if stubs else None, only={"text_no-questions"}
        ).questions
        return [note.text.partition(": ")[2] for note in found]

    def test_one_remark_or_none(self) -> None:
        for phrase, rule in (
            ("Каждый второй получает подарок.", "text_name-after-each"),
            ("Доставка занимает около семи минут.", "text_exact-amount"),
            ("Пользователь имеет доступ ко всему отчёту.", "text_no-absolutes"),
            ("Когда заказ большой, доставка бесплатна.", "text_measure-has-limit"),
            ("Срок хранения заказа — 3–5 дней.", "text_range-ends"),
            ("Если сумма от 1000 рублей включительно до 5000 рублей, заказ везёт курьер.", "text_range-ends"),
            ("Скидка равна 10 %.", "text_percent-of-what"),
            ("Курьер отправляет письмо в кратчайший срок.", "text_exact-time"),
            ("Доставка дешевле на 100 рублей.", "text_full-comparison"),
            ("Курьер звонит, если необходимо.", "text_no-escape-clauses"),
            ("Курьер привозит дата, сумма и\xa0т.\xa0п.", "text_closed-list"),
            ("Курьер получает накладную и чек. Передать это покупателю.", "text_no-pronouns"),
            ("Остальные отправляются по почте.", "text_exact-reference"),
            ("Курьер привозит заказ (уточнить срок).", "text_no-stubs"),
            ("Заказ оплачен.В отчёт попадает сумма оплаты.", "text_typing-slips"),
            ("Заказ оформлен через интернет-магзин.", "text_spelling"),
            ("Оплату принимаем картой.", "text_impersonal"),
            ("Курьер не имеет права не выдать чек.", "text_no-double-negation"),
            ("Правило изменено 1 декабря 2026 года.", "text_no-history"),
            ("\n\n| Параметр | Значение |\n|---|---|\n| Срок | Несколько дней |", "text_exact-amount"),
            ("TODO: описать оплату.", "text_no-stubs"),
            ("Если скидка равна 10 %, заказ везёт курьер.", None),
            ("Товар всё ещё на складе.", None),
            ("Проверить [условия](условия.md#все-заказы).", None),
            ("Скидка действует на каждый [товар](Товар.md).", None),
            ("Для каждого вновь созданного заказа формируется чек.", None),
            ("От суммы заказа удерживается 5 %.", None),
            ("Для оплаты достаточно одной подписи.", None),
            ("\n\n```python\nstatus = 'TODO'\n```\n", None),
            ("Оценка покупателя (1, 2 или 3).", None),
            ("Если адрес изменён после 01.01.2026, отправить письмо.", None),
            ("Это правило работает. Это склад заказов. Проверить это правило.", None),
            ("Магазин открыт с 10–12 декабря.", None),
            ("Список: а) чек; б) заказ.", None),
            ("Доставка дешевле почты на 100 рублей.", None),
            ("Склад открыт от 5 до 10 рублей включительно, от 11 до 15 не включая.", None),
            ("Каждые 5 минут, каждый из заказов, каждый новый заказ.", None),
            ("Онлайн-заказ и веб-страница по-русски, бизнес-процесс.", None),
            ("Заказ в папке `код/заказ.py`. Файл Задача.md открыт.", None),
        ):
            with self.subTest(phrase=phrase):
                found = wording.check("А", f"# А\n\n**А** — вид товара. {phrase}\n", wording.Documents())
                self.assertEqual([note.id for note in found.questions], [rule] if rule else [])

    def test_repeats_in_other_documents(self) -> None:
        phrase = "Покупатель получает письмо с номером заказа, адресом и весом 1,5 кг."
        for other, asked in (
            (phrase, True),
            (phrase.replace("номером ", "номером\n"), True),
            (phrase.replace("1,5", "15"), False),
        ):
            with self.subTest(other=other):
                rest = wording.Documents({"Б": f"# Б\n\n**Б** — вид склада. {other}\n"})
                found = wording.check("А", f"# А\n\n**А** — вид товара. {phrase}\n", rest).questions
                self.assertEqual("text_no-repeats" in [note.id for note in found], asked)

    def test_terms(self) -> None:
        for name, text, rest, *rules in (
            ("Партия", "**Партия** — это не заказ.", {}, "model_definition-says-what"),
            ("Партия", "Не заказ.", {}, "model_definition-says-what"),
            ("Партия", "Партия — не заказ.", {}, "model_definition-says-what"),
            ("Партия", "<!-- Заметка. -->\n\n![Схема](а.png)\n\nНе заказ.", {}, "model_definition-says-what"),
            ("Партия", "Не сообщать номер партии по телефону.", {}),
            ("Партия", "Не менее десяти упаковок одного товара.", {}),
            ("Партия", "Десять упаковок одного товара.", {}),
            ("Партия", "**Партия** — не менее десяти упаковок одного товара.", {}),
            (
                "Счёт",
                "**Счёт** — вид документа.",
                {"Банк/Счёт": "**Счёт** — вид записи."},
                "model_term-defined-once",
            ),
            ("Счёт", "**Счёт** — вид документа.", {"Объекты/Счёт": "# Счёт\n\nДеньги покупателя."}),
            (
                "Счёт",
                "**Счёт** — вид документа.\n\n* **Пеня** — вид долга.\n* **Пеня** — вид платы.\n\nПеня растёт.",
                {},
                "model_term-defined-once",
            ),
            ("Счёт", "**Счёт** — вид документа.\n\n- **Пеня** — вид долга.", {}, "model_term-is-used"),
            (
                "Счёт",
                "**Счёт** — вид документа.\n\n- **Пункт выдачи** (ПВЗ) — вид склада.\n\nПокупатель выбирает ПВЗ.",
                {},
            ),
            (
                "Счёт",
                "**Счёт** — вид документа. Срок доставки в ПВЗ — два дня.",
                {},
                "model_short-forms-explained",
            ),
            (
                "Счёт",
                "**Счёт** — вид документа. Заказ лежит в пункте выдачи (**ПВЗ**). ПВЗ открыт с утра.",
                {},
            ),
            ("Счёт", "**Счёт** — вид документа. ПВЗ — пункт выдачи заказов. ПВЗ открыт с утра.", {}),
        ):
            with self.subTest(text=text):
                found = wording.check(name, f"# {name}\n\n{text}\n", wording.Documents(rest))
                self.assertEqual([note.id for note in found.questions], rules)

    def test_a_sentence_that_starts_with_a_number(self) -> None:
        first, second = f"Магазин {'и склад ' * 13}открыт.", f"15 марта магазин {'и склад ' * 12}закрыт."
        found = wording.check("А", f"# А\n\n**А** — вид товара. {first} {second}\n", wording.Documents())
        self.assertNotIn("text_sentence-length", [note.id for note in found.questions])

    def test_measures(self) -> None:
        for text, expected in (
            ("Для дорогих товаров нужна страховка.", ["text_measure-has-limit"]),
            ("Взять самый дорогой товар, если товаров больше 3.", []),
            ("Если короткий срок меньше 2 дней, доставить.", []),
            ("Дорогой товар лежит на складе.", []),  # not a condition
            ("Склад открыт с 9:00 до 18:00.", ["text_range-ends"]),
            ("Склад открыт с 9:00 до 18:00 включительно.", []),
            ("Если вес 5–10 килограммов, доставить.", ["text_range-ends"]),
            ("Пункты 1–4 не действуют.", []),
            ("Если пройдены шаги 2–5 заявки, доставить.", []),
            ("Правила в пунктах 1–4 не действуют.", []),
            ("Длина строки 10–20 символов.", ["text_range-ends"]),
            ("Размер таблицы 10–20 строк.", ["text_range-ends"]),
            ("Если пункты 1–4 выполнены, срок 3–5 дней.", ["text_range-ends"]),
            ("Если сумма до 5000 рублей, доставить.", ["text_range-ends"]),
            ("Склад открыт с 9:00 до 18:00, кроме исключений.", ["text_range-ends"]),
            ("Комиссия 3 процента.", ["text_percent-of-what"]),
            ("Комиссия 3 % и 5 % от цены.", ["text_percent-of-what"]),
            ("Комиссия более 3 %.", []),
            ("Комиссия 3 % общей суммы заказа и 5 % от цены.", []),
            ("Для самого большого заказа нужна машина.", []),
            ("Если посылка большая, вызвать грузчика.", ["text_measure-has-limit"]),
            ("Если имя начинается с большой буквы, записать имя.", []),
            (
                "Для крупного заказа нужна машина. **Крупный заказ** — заказ от 10 коробок.",
                ["text_measure-has-limit"],
            ),
            (
                "**Крупный заказ** — заказ от 10 коробок.\n\nДля крупного заказа нужна машина.",
                [],
            ),
            ("Ответить немедленно.", ["text_exact-time"]),
            ("Ответить срочно.", ["text_exact-time"]),
            ("Ответить сразу после оплаты.", []),
            ("Проверять регулярно.", ["text_exact-amount"]),
        ):
            with self.subTest(text):
                ids = [
                    "text_measure-has-limit",
                    "text_range-ends",
                    "text_percent-of-what",
                    "text_exact-time",
                    "text_exact-amount",
                ]
                found = wording.check("Склад", f"**Склад** — дом.\n\n{text}", OTHERS).questions
                self.assertEqual([note.id for note in found if note.id in ids], expected)

    def test_this_in_a_definition(self) -> None:
        for text, expected in (
            ("Неделя — это семь дней.", []),
            ("Размер пошлины — это 500 рублей.", []),
            ("Оператор звонит клиенту — это долго.", ["text_no-pronouns"]),
            ("Кладовщик меняет ярлык — это мешает работе склада.", ["text_no-pronouns"]),
        ):
            with self.subTest(text):
                found = wording.check("Склад", f"# Склад\n\nДом для товаров.\n\n{text}", OTHERS).questions
                self.assertEqual([note.id for note in found if note.id == "text_no-pronouns"], expected)

    def test_short_forms(self) -> None:
        def asked(text: str, other: str = "") -> bool:
            rest = wording.Documents(texts={"Другой": other})
            found = wording.check("Склад", f"**Склад** — дом.\n\n{text}", rest).questions
            return any(note.id == "model_short-forms-explained" for note in found)

        self.assertTrue(asked("Груз идёт в ПВЗ."))
        self.assertFalse(asked("Груз идёт в ПВЗ.", "**Пункт выдачи** (ПВЗ) — место."))
        self.assertFalse(asked("Груз идёт в ПВЗ (пункт выдачи)."))
        self.assertFalse(asked("Груз идёт в пункт выдачи (далее — ПВЗ)."))
        self.assertFalse(asked("Груз идёт в ПВЗ.", "| Имя | Смысл |\n|---|---|\n| ПВЗ | Пункт выдачи |"))
        self.assertFalse(asked("Размеры XS и XXL, глава XIV, файл PDF."))
        self.assertFalse(asked("Цена с НДС, а `ПВЗ` — код. Это НЕ склад."))

    def test_questions_about_a_definition(self) -> None:
        for text, question in (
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
                questions = wording.check("Возврат", text, OTHERS).questions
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

    def test_folder_of_objects(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        self.assertEqual(self.run_on(files)[0], 0)
        task = files["Задача.md"].replace("Служба отправки писем", "Служба отправки писем (уточнить)")
        code, out = self.run_on({**files, "Задача.md": task.replace("Булево = Ложь", "Логическое = Ложь")})
        self.assertEqual(code, 1)
        self.assertIn("Задача.md: question: заглушка: Служба отправки писем", out)
        self.assertIn(
            "Задача.md: error: Реквизиты: Срочная: неизвестный тип «Логическое» [model_known-types]\n",
            out,
        )

    def test_the_general_rules_about_definitions_work_for_objects(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        title, _, rest = files["Задача.md"].split("\n\n", 2)
        long = f"Менеджер {'проверяет заказ, ' * 14}закрывает заказ."
        for description, rule in (
            ("Не покупка.", "model_definition-says-what"),
            (long, "text_sentence-length"),
            ("**Почта** — служба отправки писем.", "model_term-defined-once"),
            ("**Черновик** — задача без срока.", "model_term-is-used"),
        ):
            with self.subTest(rule=rule):
                code, out = self.run_on({**files, "Задача.md": f"{title}\n\n{description}\n\n{rest}"})
                self.assertEqual(code, 0, out)
                self.assertRegex(out, rf"(?m)^Задача\.md: question: .*\[{rule}\]$")

    def test_every_general_rule_runs_in_an_object(self) -> None:
        reports = check(open_documents([SPECS]))
        self.assertLessEqual({*wording.RULES, *javascript.RULES}, reports["Задача.md"].looked.keys())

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
                method = f"{head}{table and table + chr(10)}{types}"
                code, out = self.run_on({**files, "Задача.md": files["Задача.md"].replace(types, method)})
                errors = [line for line in out.split("\n") if ": error: " in line]
                self.assertEqual((code, len(errors)), (1, 1), out)
                self.assertIn(said, errors[0])
                self.assertIn("[fmt_method-has-rules]", errors[0])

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
                        self.assertEqual([note.id for note in report.errors], ["fmt_table-no-empty-cells"])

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
                self.assertEqual(wording.check("А", "", OTHERS, [text]).questions, [])

    def test_wrong_wording_has_a_remark(self) -> None:
        for text, rule in (
            ("Каждому выдаётся чек.", "text_name-after-each"),
            ("Оплата в любом банке.", "text_each-not-all"),
            ("Доставка по нескольким адресам.", "text_exact-amount"),
            ("Для крупных заказов срок 2 дня.", "text_measure-has-limit"),
            ("Вес от 1 до 2 кг включительно, цена от 3 до 4 рублей.", "text_range-ends"),
            ("5 % при оплате картой.", "text_percent-of-what"),
            ("Скидка 5 % от цены и сбор 2 %.", "text_percent-of-what"),
            ("Скидка при своевременной оплате.", "text_exact-time"),
            ("Показать цену остальных хрупких товаров.", "text_exact-reference"),
            ("Оплата (дописать условия).", "text_no-stubs"),
            ("Вес )кг(.", "text_paired-marks"),
            ("Закказ оплачен.", "text_spelling"),
            ("Покупатели не могут не заплатить.", "text_no-double-negation"),
            ("Изменено 2026-12-01.", "text_no-history"),
            ("Доставка в ПВЗ (бесплатно).", "model_short-forms-explained"),
            ("Оплата, доставка и тому подобное.", "text_closed-list"),
            ("Если нужно, склад звонит.", "text_no-escape-clauses"),
            ("После того склад собирает товар.", "text_no-pronouns"),
            ("Покупка, решено 19.12.", "text_no-history"),
            ("Всего заказа не видно.", "text_no-absolutes"),
            ("В случае необходимости звонит курьер.", "text_no-escape-clauses"),
            ("Ваш заказ принят.", "text_impersonal"),
            ("Данный заказ закрыт.", "text_exact-reference"),
            ("Заказ ,принят.", "text_typing-slips"),
            ("Заказ принят .", "text_typing-slips"),
            ("Заказ принят,оплачен.", "text_typing-slips"),
            ("Заказ принят..", "text_typing-slips"),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    [n.id for n in wording.check("А", "", OTHERS, [text]).questions],
                    [rule],
                )

    def test_what_used_to_pass_in_silence(self) -> None:
        close = "Статус := Закрыта; ДатаЗакрытия := Сейчас"
        columns = "| Правило | Условие | Ошибка |\n|---|---|---|"
        for old, new, rule in (
            (close, "Статус := Закрыта ДатаЗакрытия := Сейчас", "fmt_expression-known-notation"),
            ("(Адрес, «", "(Адрес «", "fmt_expression-known-notation"),
            (
                "| Статус ≠ Открыта |",
                "| Статус ∈ [Закрыта Открыта] |",
                "fmt_expression-known-notation",
            ),
            (close, "Статус := Закрыта; ДатаЗакрытия := 2026-10-17", "fmt_date-format"),
            (
                close,
                "Статус := Закрыта; ДатаЗакрытия := Дата«2026-10-17»",
                "fmt_date-format",
            ),
            (
                "| Статус ≠ Открыта |",
                "| не (Статус = Открыта) |",
                "fmt_no-not-before-comparison",
            ),
            ("{N: 5}", "{N: 5, N: 6}", "model_no-repeated-names"),
            ("| `код/задача.py` |", "| — |", "model_module-is-named"),
            ("| Повышение | — |", "| Повышение | - |", "fmt_table-no-empty-cells"),
            ("| Закрыта | Сделана", "|  |  |\n| Закрыта | Сделана", "fmt_table-no-empty-cells"),
            (columns, columns.partition("\n")[0], "fmt_text-in-tables"),
            (
                "| Закрыта | Сделана, конечное состояние |",
                "| Закрыта | Сделана, конечное состояние |\n\n#### Инварианты\n\n"
                "| Правило | Условие | Ошибка |\n|---|---|---|\n| Р | Имя = 1 | — |",
                "fmt_nested-type-has-fields",
            ),
            ("Стадии задачи.", "—", "fmt_type-description"),
            ("Стадии задачи.", "\\# Стадии задачи.", "fmt_text-in-tables"),
            ("Стадии задачи.", "Стадии задачи.\n\nИх две.", "fmt_text-in-tables"),
            ("Стадии задачи.", "- Стадии задачи.", "fmt_text-in-tables fmt_type-description"),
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

    def test_spaces_at_the_end_of_a_heading_do_not_change_the_kind(self) -> None:
        task = (SPECS / "Задача.md").read_text(encoding="utf-8").replace("Булево = Ложь", "Логическое = Ложь")
        mark = "## Техническое соответствие"
        expected = self.run_on({"Задача.md": task})
        self.assertEqual(expected[0], 1)
        self.assertEqual(self.run_on({"Задача.md": task.replace(mark, f"{mark}  \t")}), expected)

    def test_questions_in_objects_and_in_proposed_changes(self) -> None:
        files = {p.relative_to(SPECS).as_posix(): p.read_text(encoding="utf-8") for p in SPECS.rglob("*.md")}
        change = "предлагаемые-изменения/срок.md"
        files["Задача.md"] = files["Задача.md"].replace("| Модуль | `", "| Модуль | Какой??? `")
        files[change] = "# Срок\n\nTODO ???\n\n| Срок | Дата? |\n|---|---|\n| Нужен ли срок? | Дата? |\n"
        code, out = self.run_on(files)
        self.assertEqual(code, 0)
        found = [line for line in out.split("\n") if "[text_no-questions]" in line]
        self.assertEqual(
            [line.partition(":")[0] + line.rpartition(":")[2] for line in found],
            [
                "Задача.md Какой? [text_no-questions]",
                f"{change} TODO? [text_no-questions]",
                f"{change} Нужен ли срок? [text_no-questions]",
            ],
        )
        self.assertEqual([line for line in out.split("\n") if change in line], found[1:])
        self.assertIn("3 documents: 0 errors", out)
        self.assertNotIn("Пропущено", out)
        for section in (change, "предлагаемые-изменения/*"):
            code, out = self.run_on({**files, "rules.ini": f"[{section}]\ntext_no-questions = off\n"})
            self.assertEqual(code, 0)
            self.assertIn("2 documents: 0 errors", out)
            self.assertNotIn(change, out)


if __name__ == "__main__":
    unittest.main()
