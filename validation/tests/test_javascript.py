"""The rules in JavaScript: their answers, and that the commands of a project run them."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import validation
from validation import javascript
from validation.catalog.fixtures import GUIDES, TASK
from validation.markdown import code_in

ROOT = Path(validation.__file__).parents[1]
NOT_FIRST, OTHER = (
    "первой строкой нужен «# Заголовок документа»",
    "заголовок «{}» не совпадает с именем файла",
)
TITLES = [  # a document, its path, what is wrong
    ("# Задача", "Задача.md", None),
    ("#  Задача  ", "Задача.md", None),
    ("# Задача", "Архив/Задача.md", None),
    ("# Задача", "Задача.новая.md", OTHER.format("Задача")),
    ("# Дело", "Задача.md", OTHER.format("Дело")),
    (
        "# Задача\n\n# Дело",
        "Задача.md",
        None,
    ),  # the second title is the matter of another rule
    ("# Дело\n\n# Задача", "Задача.md", OTHER.format("Дело")),
    ("# Задача\n\n```\n# Дело\n```", "Задача.md", None),
    ("# Дело\u2028", "Задача.md", OTHER.format("Дело")),
    ("\ufeff# Задача", "Задача.md", None),
    ("# \u0419", "\u0418\u0306.md", None),  # «Й» of macOS is two signs
    ("# ", "Задача.md", None),
    ("Задача", "Задача.md", None),  # no title at all: another rule says it
]
FIRST_LINES = [  # a document, is the title its first line
    ("# Задача\n\nТекст", True),
    ("\n# Задача", False),
    ("  \n# Задача", False),
    ("# Задача\r\n", True),
    ("\ufeff# Задача", True),
    ("", False),
    ("Задача", False),
    ("#Задача", False),
    ("# ", False),
    ("## Методы\n\n# Задача", False),
    ("Дело из списка.\n\n# Задача", False),
]
EMPTY_LINES = [  # a document, the lines with a remark
    ("# Задача\n\nТекст\n", []),
    ("# Задача\n\n\nТекст\n", [3]),
    ("# Задача\r\n\r\n\r\nТекст\r\n", [3]),
    ("# Задача\n\n  \n\t\n\nТекст", [3]),
    ("# Задача\n\n\nТекст\n\n\nТекст", [3, 6]),
    ("# Задача\n\n```\nа\n\n\nб\n```\n\nТекст", []),
    ("# Задача\n\n~~~\n```\n\n\n~~~\n\n\nТекст", [9]),
    ("# Задача\n\n- ```text\n  а\n\n\n  б\n  ```\n\n\nТекст", [10]),
    ("# Задача\n\n1. ~~~\n   а\n\n\n   - ```\n   ~~~\n\nТекст", []),
    ("# Задача\n\nТекст\n\n", []),
    ("# Задача\n\nТекст\n\n\n", [5]),
    ("", []),
]
DESCRIBED = [  # a document, is there a paragraph right under its title
    ("# Задача\n\nДело из списка.", True),
    ("# Задача\nДело из списка.\n\n## Методы", True),
    ("# Задача\n\n**Задача** — дело из списка.", True),
    ("# Задача\n\n<!-- заметка -->\n\nДело из списка.", True),
    ("# Задача\n\n![Схема](схема.png)\n\n[![CI](ci.svg)](https://ci.ru)\n\nДело из списка.", True),
    ("# Задача\n\n![Схема](схема.png)", False),
    ("# Задача\n\n[English](README.md)\n\nДело из списка.", True),
    ("# Задача\n\n[English](README.md) · [Русский](README.ru.md)\n\n## Методы", False),
    ("# Задача\n\n[Дело](Дело.md) из списка.", True),
    ("```\n# Пример\n```\n\n# Задача\n\nДело из списка.", True),
    ("Дело из списка.", True),  # no title at all: another rule says it
    ("Дело из списка.\n\n# Задача\n\n## Методы", False),
    ("# Задача", False),
    ("# Задача\n\n## Методы\n\nДело из списка.", False),
    ("# Задача\n\n- Дело из списка.", False),
    ("# Задача\n\n1. Дело из списка.", False),
    ("# Задача\n\n| Имя | Описание |\n|---|---|", False),
    ("# Задача\n\n> Дело из списка.", False),
    ("# Задача\n\n    print(1)", False),
    ("# Задача\n\n<!-- Дело\nиз списка -->", False),
    ("# Задача\n\n—", False),
    ("# Задача\n\n[город]: /city", False),
    ('# Задача\n\n[город]: /city "Город"', False),
    ("# Задача\n\n[Устарело]: дело из прошлого списка.", True),
    ("# Задача\n\n---\n\nДело из списка.", False),
    ("# Задача\n\n[город]: /city\n\nДело из списка.", True),
]
REPEATED = [  # a document, the name that its description repeats
    ("# Java\n\nJavaScript и Java — разные языки.", ""),
    ("# СтатусЗадачи\n\nСТАТУСЗАДАЧИ — этап работы.", "СтатусЗадачи"),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ЗаписатьСобытие()\n\nЗаписать событие: время входа и имя.\n\n## Техническое соответствие",
        "",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ЗаписатьСобытие()\n\nзаписатьСобытие добавляет строку.\n\n## Техническое соответствие",
        "ЗаписатьСобытие",
    ),
    ("# Счёт\n\nСчёт‑фактура для покупателя.", ""),
    ("# Статус задачи\n\nСтатусЗадачи — этап работы.", "Статус задачи"),
    ("# ИННКонтрагента\n\nИНН контрагента из договора.", "ИННКонтрагента"),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ОтправитьПисьмо()\n\nОтправить письмо-подтверждение.\n\n## Техническое соответствие",
        "",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ПовыситьПриоритет()\n\nПовыситьПриоритет увеличивает приоритет.\n\n## Техническое соответствие",
        "ПовыситьПриоритет",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ПовыситьПриоритет()\n\nПовыситьПриоритет () — увеличить приоритет.\n\n## Техническое соответствие",
        "ПовыситьПриоритет",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### ПовыситьПриоритет()\n\nПовысить приоритет задачи.\n\n## Техническое соответствие",
        "",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### Закрыть()\n\nЗакрыть - отметить задачу.\n\n## Техническое соответствие",
        "Закрыть",
    ),
    ("# А\n\nВид.\n\n## **\n\nМесто.", ""),
    ("# Задача\n\nДело из списка.", ""),
    ("# Задача\n\nЗадача — дело из списка.", "Задача"),
    ("# Задача\n\n**Задача** — дело из списка.", "Задача"),
    ("# Задача\n\n<!-- учёт -->\n«Задача» описывает дело.", "Задача"),
    ("# Задача\n\nЗадачами управляет владелец.", ""),
    ("# Задача\n\n| Задача | Срок |\n|---|---|", ""),
    ("# Доставка заказов\n\nДоставка заказов описывает порядок.", "Доставка заказов"),
    ("# Доставка заказов\n\nДоставка со склада покупателю.", ""),
    ("# Пункт-склад [А/Б]\n\nПункт-склад [А/Б] хранит товар.", "Пункт-склад [А/Б]"),
    ("# Цена (руб.)\n\nЦена (руб.) товара.", "Цена (руб.)"),
    ("# А\n\nВид.\n\n# Б\n\nБ — вид.", "Б"),
    ("# А\n\nВид.\n\n## Склад\n\nСклад — место для товара.", ""),
    ("# А\n\nВид.\n\n## Склад\n\nМесто для товара.", ""),
    (
        "# А\n\nВид.\n\n## [Склад](Склад.md)\n\nСклад — место для товара.\n\n### Полки\n\nМесто для коробок.",
        "Склад",
    ),
    (
        "# А\n\nВид.\n\n## Типы и перечисления\n\n### СтатусЗадачи\n\nСтатус задачи в списке.\n\n## Техническое соответствие",
        "СтатусЗадачи",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### Закрыть(Когда: Дата)\n\nЗакрыть задачу.\n\n## Техническое соответствие",
        "",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### Закрыть(Когда: Дата)\n\nЗакрыть() — отметить задачу.\n\n## Техническое соответствие",
        "Закрыть",
    ),
    ("```\n# А\n```\n\nА — вид.", ""),
    ("# Порядок доставки\n\nПорядок\nдоставки заказов.", "Порядок доставки"),
    ("# API\n\nAPI-методы магазина.", ""),
    ("# На стройке\n\nНастройке крана отводят час.", ""),
    (
        "# А\n\nВид.\n\n## Методы\n\n### Закрыть()\n\nЗакрыть() меняет статус.\n\n## Техническое соответствие",
        "Закрыть",
    ),
    (
        "# А\n\nВид.\n\n## Методы\n\n### Закрыть()\n\nЗакрыть (навсегда) задачу.\n\n## Техническое соответствие",
        "",
    ),
    (
        "# А\n\nВид.\n\n## 1.2 Сроки доставки\n\nСроки доставки зависят от адреса.\n\n### По городу\n\nОдин день.",
        "Сроки доставки",
    ),
    ("# А\n\nВид.\n\n## Методы\n\n### Опрос\n\nОпрос — сбор ответов.", ""),  # a plain text
    (
        "# А\n\nВид.\n\n## Методы\n\n### Отправить(Адрес: Строка(100))\n\n"
        "Отправить(Адрес: Строка(100)) — отправить письмо.\n\n## Техническое соответствие",
        "Отправить",
    ),
]
SECTIONS = [  # a document, the section without a description
    ("# А\n\nВид.\n\n## Сроки\n\n### По городу\n\nОдин день.", "Сроки"),
    ("# А\n\nВид.\n\n## Сроки\n\nСрок зависит от адреса.\n\n### По городу\n\nОдин день.", ""),
    ("# А\n\nВид.\n\n## Сроки\n\n| Адрес |\n|---|\n| Город |\n\n### По городу\n\nОдин день.", "Сроки"),
    ("# А\n\nВид.\n\n## Сроки\n\n## Цены\n\nЦена в рублях.", ""),  # no subsections
    (
        "# А\n\nВид.\n\n## Методы\n\nОпрос.\n\n## Сроки\n\n### По городу\n\nОдин день.",
        "Сроки",
    ),  # a plain text
    ("# А\n\n## Сроки\n\nСрок зависит от адреса.", ""),  # the title has a rule of its own
    (
        "# А\n\nВид.\n\n## Сроки\n\nСрок зависит от адреса.\n\n### По городу\n\n#### Утром\n\nДва часа.",
        "По городу",
    ),
    ("# А\n\nВид.\n\n```\n## Сроки\n\n### По городу\n```", ""),
    ("# А\n\nВид.\n\n## Типы и перечисления\n\nВид.\n\n## Сроки\n\n### По городу\n\nОдин день.", "Сроки"),
    (TASK, ""),  # the standard says what the sections of an object hold
]
TITLE_RULES = ("fmt_document-starts-with-title", "fmt_document-title-matches-file")
KINDS = {"объект": TASK, "текст": GUIDES}


def command(step: str, *arguments: str, path: str = os.environ["PATH"]) -> tuple[int, str]:
    environment = {**os.environ, "PATH": path, "PYTHONUTF8": "1"}
    run = [sys.executable, "-m", step, *arguments]
    answer = subprocess.run(
        run,
        cwd=ROOT,
        env=environment,
        check=False,
        capture_output=True,
        encoding="utf-8",
    )
    return answer.returncode, answer.stdout + answer.stderr


class JavaScript(unittest.TestCase):
    def test_the_title_is_the_name_of_the_file(self) -> None:
        for text, file, wrong in TITLES:
            with self.subTest(text=text, file=file):
                said = [
                    note.text
                    for note in javascript.check(text, file)
                    if note.id == "fmt_document-title-matches-file"
                ]
                self.assertEqual(said, [wrong] if wrong else [])

    def test_the_title_is_the_first_line(self) -> None:
        for text, right in FIRST_LINES:
            with self.subTest(text=text):
                said = [
                    note.text
                    for note in javascript.check(text, "Задача.md")
                    if note.id == "fmt_document-starts-with-title"
                ]
                self.assertEqual(said, [] if right else [NOT_FIRST])

    def test_empty_lines_do_not_repeat(self) -> None:
        for text, lines in EMPTY_LINES:
            with self.subTest(text=text):
                said = [
                    note.text for note in javascript.check(text) if note.id == "fmt_no-repeated-empty-lines"
                ]
                self.assertEqual(said, [f"строка {n}: повторная пустая строка" for n in lines])

    def test_the_description_is_under_the_title(self) -> None:
        for text, right in DESCRIBED:
            with self.subTest(text=text):
                said = [note.id for note in javascript.check(text) if note.id == "fmt_document-description"]
                self.assertEqual(said, [] if right else ["fmt_document-description"])

    def test_the_description_does_not_repeat_the_heading(self) -> None:
        for text, name in REPEATED:
            with self.subTest(text=text):
                said = [
                    note.text
                    for note in javascript.check(text)
                    if note.id == "fmt_description-without-heading"
                ]
                self.assertEqual(
                    said, [f"описание начинается с названия «{name}» из заголовка"] if name else []
                )

    def test_a_section_with_subsections_has_a_description(self) -> None:
        for text, title in SECTIONS:
            with self.subTest(text=text):
                said = [note.text for note in javascript.check(text) if note.id == "fmt_section-description"]
                self.assertEqual(
                    said, [f"под заголовком «{title}» нет абзаца с описанием раздела"] if title else []
                )

    def test_python_and_javascript_see_the_same_code(self) -> None:
        cases = json.loads(Path(__file__).with_name("code.json").read_text(encoding="utf-8"))
        script = (
            f"import {{ linesOf }} from {json.dumps((javascript.FOLDER / 'lines.mjs').as_uri())};"
            "let text = ''; for await (const part of process.stdin) text += part;"
            "console.log(JSON.stringify(JSON.parse(text).map((one) => linesOf(one).map(({ code }) => code))));"
        )
        done = subprocess.run(
            [javascript._program(), "--input-type=module", "-e", script],
            input=json.dumps([case["text"] for case in cases]),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        for case, found in zip(cases, json.loads(done.stdout), strict=True):
            with self.subTest(text=case["text"]):
                expected = [*map(bool, case["code"])]
                self.assertEqual(code_in(case["text"].split("\n")), expected)
                self.assertEqual(found, expected)

    def test_a_sign_of_a_comment_inside_code_hides_nothing(self) -> None:
        below = "\n\n## Раздел\n\n### Часть\n\nТекст.\n"
        for code in ("Знак `<!--` начинает комментарий.", "```html\n<!--\n```", "- ~~~\n  <!--\n  ~~~"):
            with self.subTest(code=code):
                found = [
                    note.id for note in javascript.check(f"# Текст\n\nОписание.\n\n{code}{below}", "Текст.md")
                ]
                self.assertEqual(found, ["fmt_section-description"])

    def test_every_kind_of_document_has_a_title(self) -> None:
        for kind, text in KINDS.items():
            title = text.split("\n")[0]
            for changed, rule in (
                (text, None),
                (text.replace(title, "", 1), "fmt_document-starts-with-title"),
                (text.replace(title, "# Другое", 1), "fmt_document-title-matches-file"),
            ):
                with (
                    self.subTest(kind=kind, rule=rule),
                    tempfile.TemporaryDirectory() as folder,
                ):
                    path = Path(folder, f"{title.removeprefix('# ')}.md")
                    path.write_text(changed, encoding="utf-8")
                    said = command("validation", folder)[1]
                    self.assertEqual(
                        [said.count(f"[{id}]") for id in TITLE_RULES],
                        [id == rule for id in TITLE_RULES],
                    )

    def test_every_command_stops_at_a_wrong_title_until_the_rule_is_off(self) -> None:
        for title, rule in (
            ("# Дело\n", "fmt_document-title-matches-file"),
            ("", "fmt_document-starts-with-title"),
        ):
            text = TASK.replace("# Задача\n", title, 1)
            with tempfile.TemporaryDirectory() as folder:
                Path(folder, "Задача.md").write_text(text, encoding="utf-8")
                commands = [
                    ("validation", folder),
                    ("cases", folder),
                    ("generation", folder, f"{folder}/test.py"),
                ]
                for step in commands:
                    with self.subTest(step=step[0], rule=rule):
                        code, said = command(*step)
                        self.assertEqual(code, 1, said)
                        self.assertIn(f"[{rule}]", said)
                Path(folder, "rules.ini").write_text(f"[rules]\n{rule} = off\n", encoding="utf-8")
                for step in commands:
                    code, said = command(*step)
                    self.assertNotIn(f"[{rule}]", said)
                    self.assertNotIn("Traceback", said)

    def test_only_the_named_rules_answer(self) -> None:
        self.assertEqual(
            javascript.check("Задача", only={"fmt_document-starts-with-title"})[0].id,
            "fmt_document-starts-with-title",
        )
        self.assertEqual(javascript.check("# Задача", only={"fmt_document-starts-with-title"}), [])

    def test_a_stopped_process_starts_again(self) -> None:
        javascript.check("# Задача")
        process = javascript._node()
        process.kill()
        process.wait()
        with self.assertRaises(RuntimeError):
            javascript.check("# Задача")
        self.assertEqual(javascript.check("# Задача\n\nДело.", "Задача.md"), [])

    def test_many_checks_at_once(self) -> None:
        texts = ["# Задача" if n % 3 else "Задача" for n in range(300)]
        with ThreadPoolExecutor(8) as pool:
            answers = list(
                pool.map(lambda text: javascript.check(text, only={"fmt_document-starts-with-title"}), texts)
            )
        self.assertEqual([bool(answer) for answer in answers], [not n % 3 for n in range(300)])

    def test_without_node_the_rules_are_not_skipped(self) -> None:
        for step, *more in (("validation",), ("cases",), ("generation", "test.py")):
            code, said = command(step, "пример/спеки", *more, path="")
            self.assertEqual(code, 1)
            self.assertIn("нужен Node.js", said)
            self.assertNotIn("Traceback", said)


if __name__ == "__main__":
    unittest.main()
