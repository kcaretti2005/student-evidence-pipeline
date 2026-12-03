"""FR-1: a captured note is stored unaltered, with timestamp and context.

Your proof from the slice contract:
  Input:  the note "small group - Ava and Leo mixed up b/d, Ava held pencil better today",
          context "reading"
  Expected: retrieving it returns the text character-for-character identical,
          with a timestamp and context "reading".
"""
import pytest
from evidence_pipeline.db import init_db
import sqlite3
from evidence_pipeline.capture import capture_note, get_note

def test_note_is_stored_unaltered():
    # Arrange: ???
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    # Act:     ???
    note_id = capture_note(conn, "small group - Ava and Leo mixed up b/d, Ava held pencil better today", "reading")
    note = get_note(conn, note_id)
    # Assert:  ???
    assert note["text"] == "small group - Ava and Leo mixed up b/d, Ava held pencil better today"
    assert note["context"] == "reading"
    assert note["created_at"] is not None
