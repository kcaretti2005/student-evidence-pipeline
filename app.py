"""Streamlit interface. Run with:  streamlit run app.py

NFR-1: passcode gate + access log.  NFR-5: every tag shows its review state.
"""
import os
import sqlite3
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()  # reads APP_PASSCODE and GEMINI_API_KEY from .env
sys.path.insert(0, str(Path(__file__).parent / "src"))  # so `streamlit run app.py` finds the package

from evidence_pipeline.access import check_passcode
from evidence_pipeline.approval import ApprovalBlocked, approve_student, confirm_tag, reject_tag
from evidence_pipeline.capture import capture_note
from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.growth import get_growth
from evidence_pipeline.scores import record_score
from evidence_pipeline.split import get_entries_for_student, get_unfiled_notes, split_note
from evidence_pipeline.tagging import SKILLS, tag_entry

DB_PATH = os.environ.get("EVIDENCE_DB", "evidence.db")
TEACHER = "teacher"


@st.cache_resource
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    init_db(conn)
    return conn


conn = get_conn()
st.set_page_config(page_title="Student Evidence", layout="wide")
st.title("Student Evidence")

# ---- NFR-1: nothing below this point renders without the passcode ----
if not st.session_state.get("signed_in"):
    attempt = st.text_input("Passcode", type="password")
    if st.button("Sign in"):
        if check_passcode(conn, attempt, os.environ.get("APP_PASSCODE", "")):
            st.session_state.signed_in = True
            st.rerun()
        else:
            st.error("Wrong passcode. This attempt was logged.")
    st.stop()

students = conn.execute("SELECT id, name FROM students ORDER BY name").fetchall()
names = {name: sid for sid, name in students}

with st.sidebar:
    st.header("Class roster")
    for _, name in students:
        st.write(name)
    new_name = st.text_input("Add student")
    if st.button("Add") and new_name.strip():
        add_student(conn, new_name.strip())
        st.rerun()

capture_tab, scores_tab, student_tab = st.tabs(["Capture note", "Record score", "Student view"])

with capture_tab:
    text = st.text_area("Note")
    context = st.text_input("Context", value="reading")
    use_ai = st.checkbox("Suggest skill tags with AI", value=bool(os.environ.get("GEMINI_API_KEY")))
    if st.button("Save note") and text.strip():
        note_id = capture_note(conn, text, context)
        matched = split_note(conn, note_id)
        st.success(f"Saved note #{note_id}.")
        if not matched:
            st.warning("No roster name found. This note is unfiled.")
        if use_ai:
            entry_ids = [r[0] for r in conn.execute("SELECT id FROM entries WHERE note_id = ?", (note_id,))]
            try:
                total = sum(len(tag_entry(conn, entry_id)) for entry_id in entry_ids)
                if total:
                    st.info(f"AI suggested {total} tag(s). Review them in Student view before approving.")
                else:
                    st.warning("AI suggested no skill tags for this note.")
            except Exception as err:  # the note is already saved; only tagging failed
                st.error(f"AI tagging failed, note still saved: {err}")
    unfiled = get_unfiled_notes(conn)
    if unfiled:
        st.subheader("Unfiled notes")
        for note in unfiled:
            st.write(f"#{note['note_id']}: {note['text']}")

with scores_tab:
    if not students:
        st.info("Add a student first.")
    else:
        who = st.selectbox("Student", list(names), key="score_student")
        skill = st.selectbox("Skill", SKILLS)
        col1, col2 = st.columns(2)
        score = col1.number_input("Score", min_value=0, step=1)
        denominator = col2.number_input("Out of", min_value=1, step=1, value=20)
        day = st.date_input("Date")
        if st.button("Save score"):
            try:
                record_score(conn, names[who], skill, int(score), int(denominator), day.isoformat())
                st.success("Score saved.")
            except ValueError as err:
                st.error(str(err))

with student_tab:
    if not students:
        st.info("Add a student first.")
    else:
        who = st.selectbox("Student", list(names), key="view_student")
        sid = names[who]

        st.subheader("Growth (baseline → current)")
        growth = get_growth(conn, sid)
        if growth:
            st.table([
                {
                    "Skill": s,
                    "Baseline": f"{g['baseline']['score']}/{g['baseline']['denominator']} ({g['baseline']['recorded_on']})",
                    "Current": f"{g['current']['score']}/{g['current']['denominator']} ({g['current']['recorded_on']})",
                }
                for s, g in growth.items()
            ])
        else:
            st.write("No scores yet.")

        st.subheader("Notes and AI tags")
        for entry in get_entries_for_student(conn, sid):
            st.markdown(f"**Note #{entry['note_id']}**: {entry['text']}")
            tags = conn.execute(
                """SELECT tags.id, tags.skill, tags.status FROM tags
                   JOIN entries ON entries.id = tags.entry_id
                   WHERE entries.student_id = ? AND entries.note_id = ?""",
                (sid, entry["note_id"]),
            ).fetchall()
            for tag_id, skill, status in tags:
                col1, col2, col3 = st.columns([3, 1, 1])
                col1.write(f"{skill} — *{status}*")
                if status == "unconfirmed":
                    if col2.button("Confirm", key=f"c{tag_id}"):
                        confirm_tag(conn, tag_id, TEACHER)
                        st.rerun()
                    if col3.button("Reject", key=f"r{tag_id}"):
                        reject_tag(conn, tag_id, TEACHER)
                        st.rerun()

        if st.button("Approve evidence"):
            try:
                result = approve_student(conn, sid, TEACHER)
                st.success(f"Approved by {result['approved_by']} at {result['approved_at']}.")
            except ApprovalBlocked as blocked:
                st.error(f"Approval refused: {blocked}")
                for tag in blocked.unconfirmed:
                    st.write(f"- '{tag['skill']}' on note #{tag['note_id']}")