from __future__ import annotations

import click

import commands
import functions


@click.group()
def cli() -> None:
    """Dota 2 Draft CLI на базі click."""
    functions.ensure_storage()


@cli.command("print")
@click.option("-o", "--output", default=None, help="Шлях до вихідного PDF-файлу.")
def print_cmd(output: str | None) -> None:
    """Сформувати PDF-файл зі списком та QR-кодом."""
    entries = functions.get_entries()
    commands.do_print(entries, output_path=output)


if __name__ == "__main__":
    cli()