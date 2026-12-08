from __future__ import annotations

import os
import streamlit as st

import core
import functions

st.set_page_config(
    page_title="Dota 2 Draft Tracker",
    page_icon="⚔️",
    layout="wide",
)

functions.ensure_storage()
entries = functions.get_entries()

banner_path = os.path.join("assets", "sf_banner.png")
if os.path.exists(banner_path):
    st.image(banner_path, use_container_width=True)

st.title("Dota 2 Draft Tracker")
st.caption("Вебінтерфейс на Streamlit для керування пулом героїв, ролями та білдами")

total_count = core.count_entries(entries)
tested_count = sum(1 for item in entries if item.get("tested"))
draft_count = total_count - tested_count

col1, col2, col3 = st.columns(3)
col1.metric("Всього героїв", total_count)
col2.metric("Перевірено", tested_count)
col3.metric("У драфті", draft_count)

st.divider()

filter_options = ["Всі"] + [f"{k} - {v}" for k, v in core.ROLES.items()]
selected_filter = st.selectbox("Фільтр за роллю", filter_options, index=0)
role_filter = None if selected_filter == "Всі" else selected_filter.split(" ")[0]

rows = []
for idx, item in enumerate(entries, start=1):
    if role_filter is None or str(item.get("role")) == role_filter:
        role_label = core.ROLES.get(str(item.get("role")), f"Pos {item.get('role')}")
        status = "ПЕРЕВІРЕНО" if item.get("tested") else "У ДРАФТІ"
        rows.append(
            {
                "#": idx,
                "Статус": status,
                "Герой": item.get("hero", ""),
                "Роль": role_label,
                "Білд": item.get("build", ""),
                "Замітка": item.get("note", ""),
            }
        )

if not rows:
    st.info("Записів за обраним фільтром немає.")
else:
    st.dataframe(rows, use_container_width=True, hide_index=True)