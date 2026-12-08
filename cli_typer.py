from __future__ import annotations

import typer

import commands
import functions

app = typer.Typer(help="Dota 2 Draft CLI на базі typer.")


@app.callback()
def main_callback() -> None:
    """Dota 2 Draft CLI на базі typer."""
    functions.ensure_storage()


@app.command("print")
def print_cmd(
    output: str | None = typer.Option(None, "-o", "--output", help="Шлях до вихідного PDF-файлу."),
) -> None:
    """Сформувати PDF-файл зі списком та QR-кодом."""
    entries = functions.get_entries()
    commands.do_print(entries, output_path=output)


if __name__ == "__main__":
    app()