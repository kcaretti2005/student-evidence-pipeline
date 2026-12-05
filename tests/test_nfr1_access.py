"""NFR-1 (partial): a wrong passcode is refused, and every attempt is logged.

Proof (from slice contract): someone without the passcode tries to get in and is blocked.
"""
import sqlite3

import pytest

from evidence_pipeline.access import check_passcode, get_access_log
from evidence_pipeline.db import init_db


@pytest.fixture
def conn():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    return conn


def test_wrong_passcode_is_refused_and_logged(conn):
    assert check_passcode(conn, "guess", "correct-horse") is False
    assert get_access_log(conn)[0]["allowed"] is False


def test_right_passcode_is_allowed_and_logged(conn):
    assert check_passcode(conn, "correct-horse", "correct-horse") is True
    assert get_access_log(conn)[0]["allowed"] is True


def test_no_configured_passcode_lets_nobody_in(conn):
    assert check_passcode(conn, "", "") is False
    assert check_passcode(conn, "anything", "") is False