from __future__ import annotations

from pathlib import Path
import streamlit as st

import functions
from printer import Printer

st.set_page_config(page_title="Експорт у PDF", page_icon="📄", layout="wide")
st.title("Експорт списку у PDF (з QR-кодом)")

functions.ensure_storage()
entries = functions.get_entries()

out_name = st.text_input("Шлях до файлу PDF", value="data/draft_report.pdf")

if st.button("Сформувати PDF"):
    try:
        saved_path: Path = Printer().export_pdf(entries, output_path=out_name)
        st.success(f"PDF-файл успішно збережено: `{saved_path}`")
        st.download_button(
            label="⬇️ Завантажити PDF",
            data=saved_path.read_bytes(),
            file_name=saved_path.name,
            mime="application/pdf",
        )
    except OSError as exc:
        st.error(str(exc))