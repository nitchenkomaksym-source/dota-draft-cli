from __future__ import annotations

import argparse
import sys

import commands
import functions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python cli.py",
        description="Dota 2 Draft CLI на базі argparse.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_show = sub.add_parser("show", help="Показати пул героїв або відфільтрувати за роллю.")
    p_show.add_argument("--role", default=None, help="Фільтр за роллю (1-5).")

    p_add = sub.add_parser("add", help="Додати героя та білд.")
    p_add.add_argument("--hero", required=True, help="Назва героя.")
    p_add.add_argument("--role", required=True, help="Роль (1-5).")
    p_add.add_argument("--build", required=True, help="Білд.")
    p_add.add_argument("--note", default="", help="Замітка (необов'язково).")

    p_edit = sub.add_parser("edit", help="Змінити дані запису за номером.")
    p_edit.add_argument("number", type=int, help="Номер запису (1..n).")
    p_edit.add_argument("--hero", default=None, help="Новий герой.")
    p_edit.add_argument("--role", default=None, help="Нова роль (1-5).")
    p_edit.add_argument("--build", default=None, help="Новий білд.")
    p_edit.add_argument("--note", default=None, help="Нова замітка.")

    p_toggle = sub.add_parser("toggle", help="Перемкнути статус (У ДРАФТІ / ПЕРЕВІРЕНО).")
    p_toggle.add_argument("number", type=int, help="Номер запису (1..n).")

    p_delete = sub.add_parser("delete", help="Видалити запис за номером.")
    p_delete.add_argument("number", type=int, help="Номер запису (1..n).")

    p_print = sub.add_parser("print", help="Сформувати PDF-файл зі списком та QR-кодом.")
    p_print.add_argument("-o", "--output", default=None, help="Шлях до вихідного PDF-файлу.")

    sub.add_parser("count", help="Порахувати кількість записів.")
    sub.add_parser("clear", help="Очистити список.")
    sub.add_parser("backup", help="Створити резервну копію файлу даних.")
    sub.add_parser("repl", help="Запустити інтерактивний діалог.")

    return parser


def _ask_int(prompt: str) -> int:
    raw = input(prompt).strip()
    if not raw.isdigit():
        raise ValueError("Введи ціле число.")
    return int(raw)


def repl() -> None:
    entries = functions.get_entries()
    while True:
        print("\nКоманди: show, filter, add, edit, toggle, delete, count, clear, backup, print, exit")
        action = input("> ").strip().lower()

        try:
            if action == "exit":
                break
            if action == "show":
                commands.do_show(entries)
            elif action == "filter":
                role = input("Роль (1-5): ").strip()
                commands.do_show(entries, role=role)
            elif action == "add":
                hero = input("Герой: ")
                role = input("Роль (1-5): ")
                build = input("Білд: ")
                note = input("Замітка (можна порожньо): ")
                commands.do_add(entries, hero=hero, role=role, build=build, note=note)
            elif action == "edit":
                number = _ask_int("Номер (#): ")
                print("Залиш порожнім, щоб не змінювати:")
                hero_in = input("Новий герой: ").strip()
                role_in = input("Нова роль (1-5): ").strip()
                build_in = input("Новий білд: ").strip()
                note_in = input("Нова замітка: ").strip()
                commands.do_edit(
                    entries,
                    number=number,
                    hero=hero_in if hero_in else None,
                    role=role_in if role_in else None,
                    build=build_in if build_in else None,
                    note=note_in if note_in else None,
                )
            elif action == "toggle":
                number = _ask_int("Номер (#): ")
                commands.do_toggle(entries, number=number)
            elif action == "delete":
                number = _ask_int("Номер (#): ")
                commands.do_delete(entries, number=number)
            elif action == "count":
                commands.do_count(entries)
            elif action == "clear":
                commands.do_clear(entries)
            elif action == "backup":
                commands.do_backup(entries)
            elif action == "print":
                out = input("Шлях до PDF (Enter для data/draft_report.pdf): ").strip()
                commands.do_print(entries, output_path=out if out else None)
            else:
                print("Невідома команда.")
        except (ValueError, IndexError, OSError) as exc:
            print(f"[Помилка]: {exc}")


def run_from_args(args: argparse.Namespace) -> int:
    if args.command == "repl":
        repl()
        return 0

    entries = functions.get_entries()

    try:
        if args.command == "show":
            commands.do_show(entries, role=args.role)
        elif args.command == "add":
            commands.do_add(
                entries,
                hero=args.hero,
                role=args.role,
                build=args.build,
                note=args.note,
            )
        elif args.command == "edit":
            commands.do_edit(
                entries,
                number=args.number,
                hero=args.hero,
                role=args.role,
                build=args.build,
                note=args.note,
            )
        elif args.command == "toggle":
            commands.do_toggle(entries, number=args.number)
        elif args.command == "delete":
            commands.do_delete(entries, number=args.number)
        elif args.command == "count":
            commands.do_count(entries)
        elif args.command == "clear":
            commands.do_clear(entries)
        elif args.command == "backup":
            commands.do_backup(entries)
        elif args.command == "print":
            commands.do_print(entries, output_path=args.output)
        return 0
    except (ValueError, IndexError, OSError) as exc:
        print(f"[Помилка]: {exc}", file=sys.stderr)
        return 1


def main() -> None:
    functions.ensure_storage()
    if len(sys.argv) == 1:
        repl()
        return

    parser = build_parser()
    args = parser.parse_args()
    code = run_from_args(args)
    if code != 0:
        sys.exit(code)


if __name__ == "__main__":
    main()