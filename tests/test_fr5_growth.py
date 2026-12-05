"""FR-5: the growth view shows baseline vs. current for each skill.

Proof (from slice contract): look up a student and check the baseline vs. current
view matches what actually happened to their scores.
"""
import sqlite3

import pytest

from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.growth import get_growth
from evidence_pipeline.scores import record_score


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


def test_baseline_is_earliest_and_current_is_latest(conn):
    ava = add_student(conn, "Ava")
    # recorded out of order on purpose: the view must sort by date, not by entry order
    record_score(conn, ava, "counting", 18, 20, "2026-10-20")
    record_score(conn, ava, "counting", 12, 20, "2026-09-15")
    record_score(conn, ava, "counting", 15, 20, "2026-09-30")

    counting = get_growth(conn, ava)["counting"]

    assert (counting["baseline"]["score"], counting["baseline"]["recorded_on"]) == (12, "2026-09-15")
    assert (counting["current"]["score"], counting["current"]["recorded_on"]) == (18, "2026-10-20")


def test_each_side_keeps_its_own_denominator(conn):
    ava = add_student(conn, "Ava")
    record_score(conn, ava, "counting", 20, 20, "2026-09-15")
    record_score(conn, ava, "counting", 45, 100, "2027-01-10")

    counting = get_growth(conn, ava)["counting"]

    assert counting["baseline"]["denominator"] == 20
    assert counting["current"]["denominator"] == 100


def test_skills_are_tracked_separately(conn):
    ava = add_student(conn, "Ava")
    record_score(conn, ava, "counting", 12, 20, "2026-09-15")
    record_score(conn, ava, "letter recognition", 8, 26, "2026-09-15")

    assert set(get_growth(conn, ava)) == {"counting", "letter recognition"}


def test_single_score_is_both_baseline_and_current(conn):
    ava = add_student(conn, "Ava")
    record_score(conn, ava, "counting", 12, 20, "2026-09-15")

    counting = get_growth(conn, ava)["counting"]

    assert counting["baseline"] == counting["current"]


def test_student_with_no_scores_gets_empty_view(conn):
    leo = add_student(conn, "Leo")

    assert get_growth(conn, leo) == {}


def test_other_students_scores_do_not_leak_in(conn):
    ava = add_student(conn, "Ava")
    leo = add_student(conn, "Leo")
    record_score(conn, leo, "counting", 5, 20, "2026-09-15")

    assert get_growth(conn, ava) == {}