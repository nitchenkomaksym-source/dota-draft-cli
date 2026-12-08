from __future__ import annotations

from pathlib import Path
from typing import Any

import core
from printer import Printer


def print_entries(entries: list[dict[str, Any]], role_filter: str | None = None) -> None:
    normalized_filter: str | None = None
    if role_filter is not None and str(role_filter).strip() != "":
        normalized_filter = core.normalize_role(role_filter)

    rows = [
        (idx, item)
        for idx, item in enumerate(entries, start=1)
        if normalized_filter is None or str(item.get("role")) == normalized_filter
    ]

    if not rows:
        print("Записів немає.")
        return

    for idx, item in rows:
        status = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
        role_label = core.ROLES.get(str(item.get("role")), f"Pos {item.get('role')}")
        print(f"#{idx} [{status}] — {item.get('hero')} ({role_label})")
        print(f"    Білд:    {item.get('build')}")
        print(f"    Замітка: {item.get('note')}")


def do_show(entries: list[dict[str, Any]], role: str | None = None) -> bool:
    print_entries(entries, role_filter=role)
    return True


def do_add(
    entries: list[dict[str, Any]],
    hero: str,
    role: str | int,
    build: str,
    note: str = "",
) -> bool:
    number, item = core.add_entry(entries, hero=hero, role=role, build=build, note=note)
    role_label = core.ROLES.get(item["role"], f"Pos {item['role']}")
    print(f"[+] Додано #{number}: {item['hero']} ({role_label})")
    return True


def do_edit(
    entries: list[dict[str, Any]],
    number: int,
    hero: str | None = None,
    role: str | int | None = None,
    build: str | None = None,
    note: str | None = None,
) -> bool:
    item = core.edit_entry(
        entries,
        number=number,
        hero=hero,
        role=role,
        build=build,
        note=note,
    )
    print(f"[~] Оновлено #{number}: {item['hero']}")
    return True


def do_toggle(entries: list[dict[str, Any]], number: int) -> bool:
    item = core.toggle_entry(entries, number=number)
    state = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
    print(f"[✓] #{number} ({item['hero']}) -> {state}")
    return True


def do_delete(entries: list[dict[str, Any]], number: int) -> bool:
    removed = core.delete_entry(entries, number=number)
    print(f"[-] Видалено #{number}: {removed.get('hero')}")
    return True


def do_count(entries: list[dict[str, Any]]) -> bool:
    print(f"Кількість героїв у пулі: {core.count_entries(entries)}")
    return True


def do_clear(entries: list[dict[str, Any]]) -> bool:
    core.clear_entries(entries)
    print("Список очищено.")
    return True


def do_backup(entries: list[dict[str, Any]]) -> bool:
    backup_path = core.backup_entries()
    print(f"Резервну копію створено: {backup_path}")
    return True


def do_print(entries: list[dict[str, Any]], output_path: str | None = None) -> Path:
    saved_path = Printer().export_pdf(entries, output_path=output_path)
    print(f"PDF-звіт збережено у файл: {saved_path}")
    return saved_path