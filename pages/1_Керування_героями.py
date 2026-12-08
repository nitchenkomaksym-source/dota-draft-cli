from __future__ import annotations

import streamlit as st

import core
import functions

st.set_page_config(page_title="Керування героями", page_icon="🛠️", layout="wide")
st.title("Керування героями")

functions.ensure_storage()
entries = functions.get_entries()
role_options = [f"{k} - {v}" for k, v in core.ROLES.items()]

tab_add, tab_manage = st.tabs(["➕ Додати героя", "✏️ Редагувати / Статус / Видалити"])

with tab_add:
    with st.form("add_hero_form", clear_on_submit=True):
        hero = st.text_input("Назва героя *")
        role_choice = st.selectbox("Роль *", role_options, index=0)
        build = st.text_input("Білд *")
        note = st.text_input("Замітка (необов'язково)")
        submitted = st.form_submit_button("Додати до пулу")

        if submitted:
            if not hero.strip():
                st.error("Вкажи назву героя.")
            elif not build.strip():
                st.error("Вкажи білд.")
            else:
                try:
                    role_num = role_choice.split(" ")[0]
                    number, created = core.add_entry(
                        entries,
                        hero=hero,
                        role=role_num,
                        build=build,
                        note=note,
                    )
                    st.success(f"Додано #{number}: {created['hero']}")
                    st.rerun()
                except (ValueError, OSError) as exc:
                    st.error(str(exc))

with tab_manage:
    if not entries:
        st.info("Список порожній. Спочатку додай героя у вкладці «Додати героя».")
    else:
        options_map = {
            idx: f"#{idx} — {item.get('hero')} ({core.ROLES.get(str(item.get('role')), item.get('role'))}) [{'ПЕРЕВІРЕНО' if item.get('tested') else 'У ДРАФТІ'}]"
            for idx, item in enumerate(entries, start=1)
        }
        selected_num = st.selectbox(
            "Обери запис",
            options=list(options_map.keys()),
            format_func=lambda n: options_map[n],
        )
        current_item = entries[selected_num - 1]

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 Перемкнути статус", use_container_width=True):
                try:
                    updated = core.toggle_entry(entries, number=selected_num)
                    state = "ПЕРЕВІРЕНО" if updated.get("tested") else "У ДРАФТІ"
                    st.success(f"#{selected_num} ({updated['hero']}) тепер має статус: {state}")
                    st.rerun()
                except (ValueError, IndexError, OSError) as exc:
                    st.error(str(exc))

        with col_b:
            if st.button("🗑️ Видалити запис", use_container_width=True):
                try:
                    removed = core.delete_entry(entries, number=selected_num)
                    st.success(f"Видалено #{selected_num}: {removed.get('hero')}")
                    st.rerun()
                except (ValueError, IndexError, OSError) as exc:
                    st.error(str(exc))

        st.subheader("Редагування даних запису")
        current_role_str = f"{current_item.get('role')} - {core.ROLES.get(str(current_item.get('role')), '')}"
        default_role_idx = role_options.index(current_role_str) if current_role_str in role_options else 0

        with st.form("edit_hero_form"):
            new_hero = st.text_input("Нова назва героя *", value=str(current_item.get("hero", "")))
            new_role_choice = st.selectbox("Нова роль *", role_options, index=default_role_idx)
            new_build = st.text_input("Новий білд *", value=str(current_item.get("build", "")))
            raw_note = str(current_item.get("note", ""))
            new_note = st.text_input("Нова замітка", value="" if raw_note == "Без замітки" else raw_note)
            save_edit = st.form_submit_button("Зберегти зміни")

            if save_edit:
                if not new_hero.strip():
                    st.error("Назва героя не може бути порожньою.")
                elif not new_build.strip():
                    st.error("Білд не може бути порожнім.")
                else:
                    try:
                        role_num = new_role_choice.split(" ")[0]
                        updated = core.edit_entry(
                            entries,
                            number=selected_num,
                            hero=new_hero,
                            role=role_num,
                            build=new_build,
                            note=new_note,
                        )
                        st.success(f"Оновлено #{selected_num}: {updated['hero']}")
                        st.rerun()
                    except (ValueError, IndexError, OSError) as exc:
                        st.error(str(exc))