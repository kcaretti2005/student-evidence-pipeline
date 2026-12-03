"""FR-2: a note is split into one entry per student mentioned, each linked to the original note.

Proof (from slice contract): look up a student's name and see every note that applies to them.
Scope decision: a note matching no roster name is marked unfiled (FR-3 is out of scope).
"""
import sqlite3

import pytest

from evidence_pipeline.capture import capture_note
from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.split import get_entries_for_student, get_unfiled_notes, split_note


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


def test_note_splits_into_one_entry_per_student(conn):
    ava = add_student(conn, "Ava")
    leo = add_student(conn, "Leo")
    note_id = capture_note(conn, "small group - Ava and Leo mixed up b/d, Ava held pencil better today", "reading")

    split_note(conn, note_id)

    assert get_entries_for_student(conn, ava)[0]["note_id"] == note_id
    assert get_entries_for_student(conn, leo)[0]["note_id"] == note_id
    # Ava is named twice but gets one entry, not two
    assert len(get_entries_for_student(conn, ava)) == 1


def test_student_lookup_returns_all_their_notes(conn):
    ava = add_student(conn, "Ava")
    first = capture_note(conn, "Ava counted to 20", "math")
    second = capture_note(conn, "Ava wrote her name", "writing")
    split_note(conn, first)
    split_note(conn, second)

    note_ids = [e["note_id"] for e in get_entries_for_student(conn, ava)]

    assert note_ids == [first, second]


def test_name_not_on_roster_leaves_note_unfiled(conn):
    add_student(conn, "Ava")
    note_id = capture_note(conn, "Avah counted to 20", "math")

    matched = split_note(conn, note_id)

    assert matched == []
    assert get_unfiled_notes(conn)[0]["note_id"] == note_id


def test_name_inside_longer_word_does_not_match(conn):
    add_student(conn, "Ava")
    note_id = capture_note(conn, "Read Avalon story to the class", "reading")

    assert split_note(conn, note_id) == []