from __future__ import annotations

import os
import FreeSimpleGUI as sg

import core
import functions
from printer import Printer

sg.theme("DarkGrey13")

BANNER_PATH = os.path.join("assets", "sf_banner.png")


def format_entry(idx: int, item: dict) -> str:
    status = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
    role_label = core.ROLES.get(str(item.get("role")), f"Pos {item.get('role')}")
    hero = item.get("hero", "")
    build = item.get("build", "")
    note = item.get("note", "")
    return f"#{idx} [{status}] — {hero} ({role_label}) | Білд: {build} | Замітка: {note}"


def refresh_listbox(window: sg.Window, entries: list[dict], role_filter: str | None = None) -> list[int]:
    visible_indices: list[int] = []
    lines: list[str] = []
    for idx, item in enumerate(entries, start=1):
        if role_filter is None or str(item.get("role")) == role_filter:
            visible_indices.append(idx)
            lines.append(format_entry(idx, item))
    window["-LIST-"].update(lines)
    window["-COUNT-"].update(f"Записів: {len(lines)} (всього: {core.count_entries(entries)})")
    return visible_indices


def main() -> None:
    functions.ensure_storage()
    entries = functions.get_entries()
    role_values = ["Всі"] + [f"{k} - {v}" for k, v in core.ROLES.items()]
    role_choices = [f"{k} - {v}" for k, v in core.ROLES.items()]

    banner_row = (
        [sg.Image(filename=BANNER_PATH, size=(760, 140), key="-BANNER-")]
        if os.path.exists(BANNER_PATH)
        else []
    )

    layout = [
        *([banner_row] if banner_row else []),
        [sg.Text("Dota 2 Draft Tracker — GUI", font=("Any", 14, "bold"))],
        [
            sg.Text("Фільтр ролі:"),
            sg.Combo(role_values, default_value="Всі", key="-FILTER-", readonly=True, enable_events=True),
            sg.Text("", key="-COUNT-"),
        ],
        [sg.Listbox(values=[], size=(95, 14), key="-LIST-", enable_events=True)],
        [
            sg.Text("Герой:"),
            sg.Input(key="-HERO-", size=(18, 1)),
            sg.Text("Роль:"),
            sg.Combo(role_choices, default_value=role_choices[0], key="-ROLE-", readonly=True, size=(20, 1)),
            sg.Text("Білд:"),
            sg.Input(key="-BUILD-", size=(22, 1)),
            sg.Text("Замітка:"),
            sg.Input(key="-NOTE-", size=(20, 1)),
        ],
        [
            sg.Button("Додати", key="-ADD-"),
            sg.Button("Зберегти зміни", key="-EDIT-"),
            sg.Button("Змінити статус", key="-TOGGLE-"),
            sg.Button("Видалити", key="-DELETE-"),
            sg.Button("Бекап", key="-BACKUP-"),
            sg.Button("Очистити", key="-CLEAR-"),
            sg.Button("Експорт у PDF", key="-PDF-"),
            sg.Button("Вихід", key="-EXIT-"),
        ],
    ]

    window = sg.Window("Dota 2 Draft Tracker", layout, finalize=True)
    visible_indices = refresh_listbox(window, entries)

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "-EXIT-"):
            break

        selected_filter = values["-FILTER-"]
        role_filter = None if selected_filter == "Всі" else selected_filter.split(" ")[0]

        if event == "-FILTER-":
            visible_indices = refresh_listbox(window, entries, role_filter)

        elif event == "-LIST-" and values["-LIST-"]:
            sel_idx = window["-LIST-"].get_indexes()
            if sel_idx:
                real_num = visible_indices[sel_idx[0]]
                item = entries[real_num - 1]
                window["-HERO-"].update(item.get("hero", ""))
                r_str = f"{item.get('role')} - {core.ROLES.get(str(item.get('role')), '')}"
                if r_str in role_choices:
                    window["-ROLE-"].update(r_str)
                window["-BUILD-"].update(item.get("build", ""))
                raw_note = item.get("note", "")
                window["-NOTE-"].update("" if raw_note == "Без замітки" else raw_note)

        elif event == "-ADD-":
            try:
                role_num = values["-ROLE-"].split(" ")[0]
                core.add_entry(
                    entries,
                    hero=values["-HERO-"],
                    role=role_num,
                    build=values["-BUILD-"],
                    note=values["-NOTE-"],
                )
                window["-HERO-"].update("")
                window["-BUILD-"].update("")
                window["-NOTE-"].update("")
                visible_indices = refresh_listbox(window, entries, role_filter)
            except (ValueError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event == "-EDIT-":
            sel_idx = window["-LIST-"].get_indexes()
            if not sel_idx:
                sg.popup("Обери запис у списку.")
                continue
            try:
                real_num = visible_indices[sel_idx[0]]
                role_num = values["-ROLE-"].split(" ")[0]
                core.edit_entry(
                    entries,
                    number=real_num,
                    hero=values["-HERO-"],
                    role=role_num,
                    build=values["-BUILD-"],
                    note=values["-NOTE-"],
                )
                visible_indices = refresh_listbox(window, entries, role_filter)
            except (ValueError, IndexError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event == "-TOGGLE-":
            sel_idx = window["-LIST-"].get_indexes()
            if not sel_idx:
                sg.popup("Обери запис у списку.")
                continue
            try:
                real_num = visible_indices[sel_idx[0]]
                core.toggle_entry(entries, number=real_num)
                visible_indices = refresh_listbox(window, entries, role_filter)
            except (ValueError, IndexError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event == "-DELETE-":
            sel_idx = window["-LIST-"].get_indexes()
            if not sel_idx:
                sg.popup("Обери запис у списку.")
                continue
            try:
                real_num = visible_indices[sel_idx[0]]
                core.delete_entry(entries, number=real_num)
                visible_indices = refresh_listbox(window, entries, role_filter)
            except (ValueError, IndexError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event == "-BACKUP-":
            try:
                path = core.backup_entries()
                sg.popup("Резервну копію створено:", str(path))
            except OSError as exc:
                sg.popup_error(str(exc))

        elif event == "-CLEAR-":
            if sg.popup_yes_no("Очистити весь список?") == "Yes":
                try:
                    core.clear_entries(entries)
                    visible_indices = refresh_listbox(window, entries, role_filter)
                except OSError as exc:
                    sg.popup_error(str(exc))

        elif event == "-PDF-":
            try:
                pdf_path = Printer().export_pdf(entries)
                sg.popup("PDF сформовано та збережено:", str(pdf_path))
            except OSError as exc:
                sg.popup_error(str(exc))

    window.close()


if __name__ == "__main__":
    main()