"""Documents without a single remark. A bad example in the catalog is one of them with one place changed."""

from __future__ import annotations

from pathlib import Path

GUIDES = "# Справочники\n\n**Справочники** — перечень таблиц.\n\n- **Тарифы доставки** — цены по районам."

SPECS = Path(__file__).parents[2] / "пример" / "спеки"
TASK = (SPECS / "Задача.md").read_text(encoding="utf-8")
