from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path("data")
FILEPATH = DATA_DIR / "draft_pool.json"


def ensure_storage(filepath: Path = FILEPATH) -> Path:
    path = Path(filepath)
    if path.parent and str(path.parent) not in (".", ""):
        path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]", encoding="utf-8")
    return path


def get_entries(filepath: Path = FILEPATH) -> list[dict[str, Any]]:
    path = ensure_storage(filepath)
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Некоректний формат файлу даних (очікувався список).")
    return [item for item in data if isinstance(item, dict)]


def write_entries(entries: list[dict[str, Any]], filepath: Path = FILEPATH) -> None:
    path = ensure_storage(filepath)
    path.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )