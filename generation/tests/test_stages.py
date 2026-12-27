"""Every step works from the result of the step before it and sees nothing else."""

import ast
import unittest
from datetime import datetime
from pathlib import Path

from cases.model import Answer, Created, External, ExternalCall, Group, MethodCase
from generation.writer import write

ROOT = Path(__file__).parents[2]
STEPS = ("validation", "cases", "generation")


def imported(path: Path) -> set[str]:
    """Modules of the three steps that the file imports."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            found |= {node.module} | {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
    modules = {
        ".".join(path.relative_to(ROOT).with_suffix("").parts)
        for s in STEPS
        for path in ROOT.glob(f"{s}/*.py")
    }
    return found & (modules | set(STEPS))


def files(step: str) -> list[Path]:
    """Files of the step itself: __main__.py joins the steps, the tests and the catalog use all of them."""
    return [path for path in ROOT.glob(f"{step}/*.py") if path.stem not in ("__main__", "__init__")]


class Stages(unittest.TestCase):
    def outside(self, step: str) -> set[str]:
        self.assertTrue(files(step))
        return {module for path in files(step) for module in imported(path) if module.split(".")[0] != step}

    def test_validation_knows_nothing_of_the_next_steps(self) -> None:
        self.assertEqual(self.outside("validation"), set())

    def test_cases_see_only_the_parsed_specification(self) -> None:
        self.assertEqual(self.outside("cases") - {"validation"}, {"validation.spec"})

    def test_generation_sees_only_the_cases(self) -> None:
        self.assertEqual(self.outside("generation") - {"cases"}, {"cases.model"})


class Writer(unittest.TestCase):
    def test_a_case_is_enough_to_write_a_test(self) -> None:
        stock = Created("Склад", {"Остаток": 5, "Почта": External("Почта")})
        case = MethodCase(
            name="Заказ_Отгрузить_Отгрузка",
            about=["Отгрузка: всегда → Склад.Списать(2)", "Вход: Склад = Склад", "Ожидается: ответ 3"],
            object=Created("Заказ", {"Склад": stock}),
            method="Отгрузить",
            arguments=[2],
            now=datetime(2026, 1, 15, 12, 0),
            result=Answer(3),
            after={"Склад": {"Остаток": 3}},
            calls=[ExternalCall("Почта", "Отправить", ("Списано",))],
        )
        text = write([Group("Заказ_Отгрузить", "Заказ.Отгрузить(Сколько)", [case])])
        ast.parse(text)
        for line in (
            "class Тест_Заказ_Отгрузить(unittest.TestCase):",
            "внешний_почта = тест_обвязка.внешний('Почта', вызовы)",
            "'Склад': тест_обвязка.создать('Склад', {'Остаток': 5, 'Почта': внешний_почта})",
            "self.assertEqual(объект.Отгрузить(2), 3)",
            "self.assertEqual(тест_обвязка.прочитать(объект), {'Склад': {'Остаток': 3}})",
            "self.assertEqual(вызовы, [('Почта', 'Отправить', ('Списано',))])",
        ):
            with self.subTest(line=line):
                self.assertIn(line, text)


if __name__ == "__main__":
    unittest.main()
