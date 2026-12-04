"""FR-4: a score is stored with the denominator in effect on its date.

Proof (from slice contract): look up a specific date and see the scores recorded that day.
"""
import sqlite3

import pytest

from evidence_pipeline.db import add_student, init_db
from evidence_pipeline.scores import get_scores_on_date, record_score


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


def test_lookup_by_date_returns_that_days_scores(conn):
    ava = add_student(conn, "Ava")
    record_score(conn, ava, "counting", 12, 20, "2026-09-15")
    record_score(conn, ava, "letter recognition", 8, 26, "2026-09-15")
    record_score(conn, ava, "counting", 18, 20, "2026-10-20")

    scores = get_scores_on_date(conn, ava, "2026-09-15")

    assert [(s["skill"], s["score"], s["denominator"]) for s in scores] == [
        ("counting", 12, 20),
        ("letter recognition", 8, 26),
    ]


def test_each_score_keeps_its_own_denominator(conn):
    ava = add_student(conn, "Ava")
    record_score(conn, ava, "counting", 20, 20, "2026-09-15")   # fall goal: count to 20
    record_score(conn, ava, "counting", 45, 100, "2027-01-10")  # spring goal: count to 100

    assert get_scores_on_date(conn, ava, "2026-09-15")[0]["denominator"] == 20
    assert get_scores_on_date(conn, ava, "2027-01-10")[0]["denominator"] == 100


@pytest.mark.parametrize(
    "score, denominator, day",
    [
        (25, 20, "2026-09-15"),   # score above denominator
        (-1, 20, "2026-09-15"),   # negative score
        (5, 0, "2026-09-15"),     # zero denominator
        (5, 20, "9/15/2026"),     # not an ISO date
    ],
)
def test_invalid_scores_are_rejected(conn, score, denominator, day):
    ava = add_student(conn, "Ava")

    with pytest.raises(ValueError):
        record_score(conn, ava, "counting", score, denominator, day)

    assert get_scores_on_date(conn, ava, "2026-09-15") == []