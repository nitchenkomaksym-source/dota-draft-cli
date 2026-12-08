from __future__ import annotations

import streamlit as st

import core
import functions

st.set_page_config(page_title="Сервіс та бекапи", page_icon="💾", layout="wide")
st.title("Сервіс та резервні копії")

functions.ensure_storage()
entries = functions.get_entries()

st.subheader("Резервна копія")
st.write("Створює копію файлу даних у папці `data/` з міткою часу.")
if st.button("Створити резервну копію"):
    try:
        backup_path = core.backup_entries()
        st.success(f"Резервну копію створено: `{backup_path}`")
    except OSError as exc:
        st.error(str(exc))

st.divider()

st.subheader("Очищення списку")
st.warning("Ця дія видалить усі записи з поточного списку героїв.")
confirm_clear = st.checkbox("Підтверджую очищення всього пулу героїв")

if st.button("Очистити список", disabled=not confirm_clear):
    try:
        core.clear_entries(entries)
        st.success("Список очищено.")
        st.rerun()
    except OSError as exc:
        st.error(str(exc))