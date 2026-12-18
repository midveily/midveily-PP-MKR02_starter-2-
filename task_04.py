"""МКР. Завдання 04: Звірка скрипта з DOM."""
from __future__ import annotations

import re
from bs4 import BeautifulSoup


def check_script(html: str, js: str) -> list[str]:
    if not isinstance(html, str) or not isinstance(js, str):
        raise ValueError("Очікується рядок")

    soup = BeautifulSoup(html, "html.parser")
    issues: list[str] = []

    # 1. Пошук дублів id у HTML
    id_counts: dict[str, int] = {}
    for el in soup.find_all(id=True):
        el_id = el.get("id")
        if el_id:
            id_counts[el_id] = id_counts.get(el_id, 0) + 1

    for el_id, count in id_counts.items():
        if count > 1:
            issues.append(f"Дубль id: {el_id}")

    # 2. Перевірка звернень до #id у JS
    referenced_ids: list[str] = []
    for match in re.finditer(
        r"""\bgetElementById\(\s*(['"])([^'"]+)\1\s*\)""", js
    ):
        referenced_ids.append(match.group(2))

    for match in re.finditer(
        r"""\bquerySelector(?:All)?\(\s*(['"])#([A-Za-z0-9_-]+)\1\s*\)""", js
    ):
        referenced_ids.append(match.group(2))

    seen_missing: set[str] = set()
    for el_id in referenced_ids:
        if el_id not in id_counts and el_id not in seen_missing:
            seen_missing.add(el_id)
            issues.append(f"Немає елемента #{el_id}")

    # 3. Перевірка вбудованих обробників подій (on* атрибутів) у HTML
    for el in soup.find_all(True):
        for attr_name in el.attrs:
            lower_attr = attr_name.lower()
            if lower_attr.startswith("on") and len(lower_attr) > 2:
                issues.append(f"Вбудований обробник {lower_attr} у <{el.name}>")

    return issues