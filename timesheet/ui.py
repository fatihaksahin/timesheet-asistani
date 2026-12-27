"""Web arayüzü: izin, ay önizleme, izleme ve değerlendirme."""
import asyncio
import json
import os
from datetime import date
from pathlib import Path

import streamlit as st

from timesheet import calendar_engine, cli, excel, gates
from timesheet.leaves import Session

st.set_page_config(page_title="Timesheet Asistanı", layout="wide")
st.title("Timesheet Asistanı")
session = Session("data", date.today())


def show_error(error):
    session.trace("error", message=str(error))
    st.error(str(error))


leave_tab, month_tab, trace_tab, eval_tab = st.tabs(["İzin", "Ay önizleme", "İzleme", "Değerlendirme"])

with leave_tab:
    if session.read("pending.json"):
        st.warning("Netleşmemiş bir izin var; çözülene kadar mail gönderilmez.")
        if st.button("Bu isteği iptal et"):
            session.write("pending.json", {})
            st.session_state.pop("open_question", None)
            st.rerun()
    history = st.session_state.setdefault("history", [])
    if os.environ.get("GEMINI_API_KEY"):
        if text := st.chat_input("Örn. 28 aralıkta yarım gün izinliyim"):
            question = st.session_state.get("open_question")
            prompt = f"{question}\nCevabım: {text}" if question else text
            history.append(("user", text))
            try:
                from timesheet import agent
                with st.spinner("İzin işleniyor"):
                    replies = asyncio.run(agent.once(session, prompt))
                history.append(("assistant", "\n\n".join(replies) or "Tamam."))
                st.session_state.open_question = (
                    f"Önceki isteğim: {prompt}\nSorduğun: {' '.join(replies)}" if session.asked else None)
                session.end_turn()
            except Exception as error:
                show_error(error)
            else:
                st.rerun()  # uyarı ve tablo güncel durumla yeniden çizilsin
        for role, message in history:
            st.chat_message(role).write(message)
    else:
        st.info("GEMINI_API_KEY yok: izinleri aşağıdaki formdan girin.")
    with st.form("leave"):
        day = st.date_input("Tarih", session.today)
        amount = st.radio("Süre", [1, 0.5], horizontal=True)
        add, remove = st.columns(2)
        action = "add_leave" if add.form_submit_button("Ekle") else None
        if remove.form_submit_button("Sil"):
            action = "remove_leave"
        if action:
            try:
                session.call(action, {"date": str(day), "amount": amount})
            except ValueError as error:
                st.error(str(error))
    st.dataframe([{"Tarih": k, "Gün": v} for k, v in sorted(session.read("leaves.json").items())],
                 width="stretch")

with month_tab:
    chosen = st.date_input("Ay (o aydan bir gün seçin)", session.today, key="month")
    try:
        holidays = calendar_engine.turkey_holidays(chosen.year, session.read("holiday_overrides.json"))
        leaves = {date.fromisoformat(k): v for k, v in session.read("leaves.json").items()}
        values = calendar_engine.month_values(chosen.year, chosen.month, holidays, leaves)
        st.dataframe([{"Gün": d, "Offshore": "" if off is None else f"{off:g}",
                       "İzin": "" if leave is None else f"{leave:g}"} for d, (off, leave) in values.items()],
                     width="stretch")
        errors = gates.check(chosen.year, chosen.month, values, holidays)
        if errors:
            st.error("Kontrol kapıları geçilmedi: " + "; ".join(errors))
        else:
            st.success("Kontrol kapıları geçildi.")
        if st.button("Demo gönderimi çalıştır (ayın 25'i)"):
            result = cli.run(chosen.replace(day=25), send=False)
            key = f"{chosen:%Y-%m}"
            st.write(f"Sonuç: {result}. Gerçek mail gönderilmedi.")
            st.download_button("Excel'i indir", Path(f"outbox/timesheet-{key}.xlsx").read_bytes(),
                               f"timesheet-{key}.xlsx")
    except Exception as error:
        show_error(error)

with trace_tab:
    path = Path("data/trace.jsonl")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    st.dataframe([{k: str(v) for k, v in row.items()} for row in rows[-100:]], width="stretch")

with eval_tab:
    result = Path("evals/results.md")
    st.markdown(result.read_text(encoding="utf-8") if result.exists()
                else "Henüz ölçüm yok: `uv run --env-file .env python -m evals.run`")
