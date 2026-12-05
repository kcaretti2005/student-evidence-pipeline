"""The AI tagging step, and NFR-2: no student names are ever sent to the model.

The model is replaced by a fake in these tests, so they run offline with no API key.
The fake records every prompt, which is how NFR-2 is proven: we inspect exactly
what would have been sent.
"""
import sqlite3

import pytest

from evidence_pipeline.capture import capture_note
from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.split import split_note
from evidence_pipeline.tagging import deidentify, parse_skills, tag_entry


class FakeModel:
    def __init__(self, reply):
        self.reply = reply
        self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.reply


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


def first_entry_id(conn, student_id):
    return conn.execute("SELECT id FROM entries WHERE student_id = ?", (student_id,)).fetchone()[0]


def test_no_student_names_reach_the_model(conn):
    ava = add_student(conn, "Ava")
    leo = add_student(conn, "Leo")
    note_id = capture_note(conn, "small group - Ava and Leo mixed up b/d, Ava held pencil better today", "reading")
    split_note(conn, note_id)
    model = FakeModel("letter recognition, fine motor")

    tag_entry(conn, first_entry_id(conn, ava), model=model)

    sent = model.prompts[0]
    assert "Ava" not in sent and "Leo" not in sent
    assert f"S{ava}" in sent and f"S{leo}" in sent


def test_suggested_tags_are_stored_unconfirmed(conn):
    ava = add_student(conn, "Ava")
    split_note(conn, capture_note(conn, "Ava counted to 20", "math"))

    skills = tag_entry(conn, first_entry_id(conn, ava), model=FakeModel("counting"))

    statuses = conn.execute("SELECT skill, status FROM tags").fetchall()
    assert skills == ["counting"]
    assert statuses == [("counting", "unconfirmed")]


def test_skills_outside_the_allowed_list_are_dropped():
    assert parse_skills("Counting, astrophysics, fine motor") == ["counting", "fine motor"]
    assert parse_skills("none") == []


def test_original_note_is_never_changed_by_deidentifying(conn):
    ava = add_student(conn, "Ava")
    note_id = capture_note(conn, "Ava counted to 20", "math")
    split_note(conn, note_id)

    tag_entry(conn, first_entry_id(conn, ava), model=FakeModel("counting"))

    stored = conn.execute("SELECT text FROM notes WHERE id = ?", (note_id,)).fetchone()[0]
    assert stored == "Ava counted to 20"


def test_deidentify_does_not_touch_longer_words():
    assert deidentify("Ava read Avalon", [(1, "Ava")]) == "S1 read Avalon"



@pytest.mark.parametrize("reply", ["Counting.", "**counting**", "Counting\n", "- counting"])
def test_formatting_around_a_skill_does_not_hide_it(reply):
    # Found in live testing: Gemini's reply for "Ava counted to 20" produced zero tags.
    assert parse_skills(reply) == ["counting"]