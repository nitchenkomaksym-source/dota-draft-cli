from __future__ import annotations

import os
import time
import FreeSimpleGUI as sg

import core
import functions


def format_entry(idx: int, item: dict) -> str:
    status = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
    role_label = core.ROLES.get(str(item.get("role")), f"Pos {item.get('role')}")
    return f"#{idx} [{status}] {item.get('hero')} ({role_label}) | Білд: {item.get('build')} | {item.get('note')}"


def get_display_list(entries: list[dict], role_filter: str) -> tuple[list[str], list[int]]:
    display: list[str] = []
    real_numbers: list[int] = []

    filter_key = None if role_filter == "Всі" else role_filter.split(" ")[0]

    for idx, item in enumerate(entries, start=1):
        if filter_key is None or str(item.get("role")) == filter_key:
            display.append(format_entry(idx, item))
            real_numbers.append(idx)

    return display, real_numbers


def clear_inputs(window: sg.Window) -> None:
    window["hero"].update(value="")
    window["role"].update(value="1 - Carry (Pos 1)")
    window["build"].update(value="")
    window["note"].update(value="")


def main() -> None:
    sg.theme("DarkGrey13")
    functions.ensure_storage()
    entries = functions.get_entries()

    role_options = [f"{k} - {v}" for k, v in core.ROLES.items()]
    filter_options = ["Всі"] + role_options

    banner_path = os.path.join("assets", "sf_banner.png")
    banner_row = [sg.Image(filename=banner_path)] if os.path.exists(banner_path) else []

    layout = [
        *([banner_row] if banner_row else []),
        [sg.Text(time.strftime("%d.%m.%Y %H:%M:%S"), key="clock", font=("Helvetica", 12))],
        [sg.Text("Герой:", size=(10, 1)), sg.Input(key="hero", size=(35, 1))],
        [
            sg.Text("Роль:", size=(10, 1)),
            sg.Combo(role_options, default_value=role_options[0], key="role", readonly=True, size=(33, 1)),
        ],
        [sg.Text("Білд:", size=(10, 1)), sg.Input(key="build", size=(35, 1))],
        [sg.Text("Замітка:", size=(10, 1)), sg.Input(key="note", size=(35, 1))],
        [
            sg.Button("Додати", key="add"),
            sg.Button("Редагувати", key="edit"),
            sg.Button("Змінити статус", key="toggle"),
            sg.Button("Видалити", key="delete"),
        ],
        [
            sg.Text("Фільтр за роллю:"),
            sg.Combo(filter_options, default_value="Всі", key="filter", readonly=True, enable_events=True),
            sg.Text("Всього: 0", key="count"),
        ],
        [sg.Listbox(values=[], key="list", size=(75, 12), enable_events=True)],
        [
            sg.Button("Резервна копія", key="backup"),
            sg.Button("Очистити все", key="clear"),
            sg.Button("Вихід", key="exit"),
        ],
    ]

    window = sg.Window("Dota 2 Draft Tracker", layout, font=("Helvetica", 12), finalize=True)

    display, real_numbers = get_display_list(entries, "Всі")
    window["list"].update(values=display)
    window["count"].update(value=f"Всього: {core.count_entries(entries)}")

    while True:
        event, values = window.read(timeout=200)
        if event in (sg.WIN_CLOSED, "exit"):
            break

        window["clock"].update(value=time.strftime("%d.%m.%Y %H:%M:%S"))

        if event == "filter":
            display, real_numbers = get_display_list(entries, values["filter"])
            window["list"].update(values=display)

        elif event == "list":
            indexes = window["list"].get_indexes()
            if indexes:
                num = real_numbers[indexes[0]]
                item = entries[num - 1]
                window["hero"].update(value=item.get("hero", ""))
                role_str = f"{item.get('role')} - {core.ROLES.get(str(item.get('role')), '')}"
                window["role"].update(value=role_str)
                window["build"].update(value=item.get("build", ""))
                note_val = "" if item.get("note") == "Без замітки" else item.get("note", "")
                window["note"].update(value=note_val)

        elif event == "add":
            try:
                role_num = values["role"].split(" ")[0]
                core.add_entry(
                    entries,
                    hero=values["hero"],
                    role=role_num,
                    build=values["build"],
                    note=values["note"],
                )
                clear_inputs(window)
            except (ValueError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event in ("edit", "toggle", "delete"):
            indexes = window["list"].get_indexes()
            if not indexes:
                sg.popup_error("Спочатку обери героя зі списку.")
                continue

            num = real_numbers[indexes[0]]
            try:
                if event == "edit":
                    role_num = values["role"].split(" ")[0]
                    core.edit_entry(
                        entries,
                        number=num,
                        hero=values["hero"],
                        role=role_num,
                        build=values["build"],
                        note=values["note"],
                    )
                    clear_inputs(window)
                elif event == "toggle":
                    core.toggle_entry(entries, number=num)
                elif event == "delete":
                    core.delete_entry(entries, number=num)
                    clear_inputs(window)
            except (ValueError, IndexError, OSError) as exc:
                sg.popup_error(str(exc))

        elif event == "backup":
            try:
                path = core.backup_entries()
                sg.popup("Резервну копію створено:", str(path))
            except OSError as exc:
                sg.popup_error(str(exc))

        elif event == "clear":
            if sg.popup_yes_no("Точно очистити весь пул героїв?") == "Yes":
                core.clear_entries(entries)
                clear_inputs(window)

        if event in ("add", "edit", "toggle", "delete", "clear"):
            display, real_numbers = get_display_list(entries, values["filter"])
            window["list"].update(values=display)
            window["count"].update(value=f"Всього: {core.count_entries(entries)}")

    window.close()


if __name__ == "__main__":
    main()