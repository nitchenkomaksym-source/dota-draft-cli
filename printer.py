from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
import qrcode
from fpdf import FPDF

import core


class Printer:
    """Сервіс формування PDF-звіту зі списком героїв/завдань, статусами та QR-кодом."""

    def __init__(self, default_output: str = "data/draft_report.pdf") -> None:
        self.default_output = default_output

    @staticmethod
    def _to_dataframe(entries: list[dict[str, Any]]) -> pd.DataFrame:
        rows = []
        for idx, item in enumerate(entries, start=1):
            role_label = core.ROLES.get(str(item.get("role")), f"Pos {item.get('role')}")
            status = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
            rows.append(
                {
                    "#": idx,
                    "Герой": str(item.get("hero", "")),
                    "Роль": role_label,
                    "Білд": str(item.get("build", "")),
                    "Статус": status,
                    "Замітка": str(item.get("note", "")),
                }
            )
        return pd.DataFrame(rows, columns=["#", "Герой", "Роль", "Білд", "Статус", "Замітка"])

    @staticmethod
    def _find_font() -> str | None:
        candidates = [
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\DejaVuSans.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        return None

    @staticmethod
    def _make_qr(data: str, png_path: Path) -> None:
        qr = qrcode.QRCode(box_size=4, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(png_path)

    def export_pdf(self, entries: list[dict[str, Any]], output_path: str | None = None) -> Path:
        target = Path(output_path or self.default_output)
        target.parent.mkdir(parents=True, exist_ok=True)

        df = self._to_dataframe(entries)

        pdf = FPDF(orientation="L", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)

        font_path = self._find_font()
        font_family = "AppFont" if font_path else "Helvetica"
        if font_path:
            pdf.add_font("AppFont", "", font_path)
            pdf.add_font("AppFont", "B", font_path)

        pdf.add_page()

        # Заголовок сторінки
        pdf.set_font(font_family, "B", 14)
        pdf.cell(0, 10, "Dota 2 Draft Tracker — Звіт зі списку завдань / героїв", ln=True, align="C")
        pdf.ln(3)

        # Шапка таблиці
        col_widths = [12, 42, 48, 65, 32, 68]
        pdf.set_font(font_family, "B", 10)
        pdf.set_fill_color(220, 220, 220)
        for col, width in zip(df.columns, col_widths):
            pdf.cell(width, 9, str(col), border=1, align="C", fill=True)
        pdf.ln()

        # Рядки даних із DataFrame
        pdf.set_font(font_family, "", 9)
        if df.empty:
            pdf.cell(sum(col_widths), 10, "Список порожній.", border=1, align="C")
            pdf.ln()
        else:
            for _, row in df.iterrows():
                vals = [
                    str(row["#"]),
                    str(row["Герой"]),
                    str(row["Роль"]),
                    str(row["Білд"]),
                    str(row["Статус"]),
                    str(row["Замітка"]),
                ]
                for val, width in zip(vals, col_widths):
                    pdf.cell(width, 8, val[:45], border=1)
                pdf.ln()

        total = len(df)
        tested = int((df["Статус"] == "ПЕРЕВІРЕНО").sum()) if not df.empty else 0
        in_draft = total - tested
        summary = f"Всього: {total} | Перевірено: {tested} | У драфті: {in_draft}"

        with tempfile.TemporaryDirectory() as tmp_dir:
            qr_file = Path(tmp_dir) / "qr_code.png"
            self._make_qr(f"{summary} | File: {target.name}", qr_file)

            pdf.ln(6)
            pdf.set_font(font_family, "B", 10)
            pdf.cell(0, 8, summary, ln=True)
            pdf.image(str(qr_file), x=15, y=pdf.get_y() + 2, w=32)

        # Футер із номером сторінки
        pdf.set_y(-15)
        pdf.set_font(font_family, "", 9)
        pdf.cell(0, 10, f"Сторінка {pdf.page_no()}", align="C")

        pdf.output(str(target))
        return target