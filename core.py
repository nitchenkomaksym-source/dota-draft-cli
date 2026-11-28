from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import functions

ROLES: dict[str, str] = {
    "1": "Carry (Pos 1)",
    "2": "Mid (Pos 2)",
    "3": "Offlane (Pos 3)",
    "4": "Soft Support (Pos 4)",
    "5": "Hard Support (Pos 5)",
}


def normalize_role(role: str | int) -> str:
    value = str(role).strip()
    if value not in ROLES:
        raise ValueError("Роль має бути від 1 до 5 (1-Carry, 2-Mid, 3-Offlane, 4-Soft Sup, 5-Hard Sup).")
    return value


def _validate_index(entries: list[dict[str, Any]], number: int) -> int:
    if number < 1 or number > len(entries):
        raise IndexError(f"Запис #{number} не знайдено.")
    return number - 1


def add_entry(
    entries: list[dict[str, Any]],
    hero: str,
    role: str | int,
    build: str,
    note: str = "",
    filepath: Path = functions.FILEPATH,
) -> tuple[int, dict[str, Any]]:
    hero_clean = hero.strip()
    build_clean = build.strip()
    if not hero_clean:
        raise ValueError("Вкажи назву героя.")
    if not build_clean:
        raise ValueError("Вкажи білд.")

    role_clean = normalize_role(role)
    item: dict[str, Any] = {
        "hero": hero_clean,
        "role": role_clean,
        "build": build_clean,
        "note": note.strip() or "Без замітки",
        "tested": False,
    }
    entries.append(item)
    functions.write_entries(entries, filepath)
    return len(entries), item


def edit_entry(
    entries: list[dict[str, Any]],
    number: int,
    hero: str | None = None,
    role: str | int | None = None,
    build: str | None = None,
    note: str | None = None,
    filepath: Path = functions.FILEPATH,
) -> dict[str, Any]:
    idx = _validate_index(entries, number)
    item = dict(entries[idx])

    if hero is not None:
        hero_clean = hero.strip()
        if not hero_clean:
            raise ValueError("Назва героя не може бути порожньою.")
        item["hero"] = hero_clean

    if role is not None and str(role).strip() != "":
        item["role"] = normalize_role(role)

    if build is not None:
        build_clean = build.strip()
        if not build_clean:
            raise ValueError("Білд не може бути порожнім.")
        item["build"] = build_clean

    if note is not None:
        item["note"] = note.strip() or "Без замітки"

    entries[idx] = item
    functions.write_entries(entries, filepath)
    return item


def toggle_entry(
    entries: list[dict[str, Any]],
    number: int,
    filepath: Path = functions.FILEPATH,
) -> dict[str, Any]:
    idx = _validate_index(entries, number)
    item = dict(entries[idx])
    item["tested"] = not bool(item.get("tested", False))
    entries[idx] = item
    functions.write_entries(entries, filepath)
    return item


def delete_entry(
    entries: list[dict[str, Any]],
    number: int,
    filepath: Path = functions.FILEPATH,
) -> dict[str, Any]:
    idx = _validate_index(entries, number)
    removed = entries.pop(idx)
    functions.write_entries(entries, filepath)
    return removed


def count_entries(entries: list[dict[str, Any]]) -> int:
    return len(entries)


def clear_entries(
    entries: list[dict[str, Any]],
    filepath: Path = functions.FILEPATH,
) -> None:
    entries.clear()
    functions.write_entries(entries, filepath)


def backup_entries(filepath: Path = functions.FILEPATH) -> Path:
    source = Path(functions.ensure_storage(filepath))
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = source.with_name(f"{source.stem}-backup-{timestamp}{source.suffix}")
    shutil.copy2(source, backup)
    return backup