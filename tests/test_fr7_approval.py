"""FR-7: the approval gate refuses while any AI skill tag is unconfirmed.

Proof (from slice contract, revised): try to approve with an unconfirmed tag and see
it refused with the tag listed; confirm it and approval succeeds, recording who and when.
"""
import sqlite3

import pytest

from evidence_pipeline.approval import (
    ApprovalBlocked,
    approve_student,
    confirm_tag,
    get_unconfirmed_tags,
    reject_tag,
)
from evidence_pipeline.capture import capture_note
from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.split import split_note
from evidence_pipeline.tagging import tag_entry


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


@pytest.fixture
def ava_with_one_tag(conn):
    ava = add_student(conn, "Ava")
    split_note(conn, capture_note(conn, "Ava counted to 20", "math"))
    entry_id = conn.execute("SELECT id FROM entries").fetchone()[0]
    tag_entry(conn, entry_id, model=lambda prompt: "counting")
    tag_id = conn.execute("SELECT id FROM tags").fetchone()[0]
    return ava, tag_id


def test_approval_refused_while_tag_unconfirmed(conn, ava_with_one_tag):
    ava, tag_id = ava_with_one_tag

    with pytest.raises(ApprovalBlocked) as refused:
        approve_student(conn, ava, "Mrs. C")

    assert [t["tag_id"] for t in refused.value.unconfirmed] == [tag_id]
    assert conn.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 0


def test_approval_succeeds_after_confirming_and_records_who_and_when(conn, ava_with_one_tag):
    ava, tag_id = ava_with_one_tag
    confirm_tag(conn, tag_id, "Mrs. C")

    result = approve_student(conn, ava, "Mrs. C")

    assert result["approved_by"] == "Mrs. C"
    assert result["approved_at"] is not None


def test_teacher_can_correct_the_ai_skill_while_confirming(conn, ava_with_one_tag):
    ava, tag_id = ava_with_one_tag

    confirm_tag(conn, tag_id, "Mrs. C", skill="writing")

    row = conn.execute("SELECT skill, status, reviewed_by FROM tags WHERE id = ?", (tag_id,)).fetchone()
    assert row == ("writing", "confirmed", "Mrs. C")


def test_rejected_tag_does_not_block_approval(conn, ava_with_one_tag):
    ava, tag_id = ava_with_one_tag
    reject_tag(conn, tag_id, "Mrs. C")

    assert get_unconfirmed_tags(conn, ava) == []
    approve_student(conn, ava, "Mrs. C")


def test_one_students_tags_do_not_block_another(conn, ava_with_one_tag):
    leo = add_student(conn, "Leo")

    approve_student(conn, leo, "Mrs. C")