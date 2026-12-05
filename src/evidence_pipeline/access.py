"""NFR-1 (partial): passcode access control and an access log.

The passcode comes from the APP_PASSCODE environment variable, never from the code.
If no passcode is configured, nobody gets in (fail closed).
"""
import hmac
from datetime import datetime, timezone


def check_passcode(conn, attempt, expected):
    allowed = bool(expected) and hmac.compare_digest(attempt.encode(), expected.encode())
    conn.execute(
        "INSERT INTO access_log (attempted_at, allowed) VALUES (?, ?)",
        (datetime.now(timezone.utc).isoformat(), int(allowed)),
    )
    conn.commit()
    return allowed


def get_access_log(conn):
    rows = conn.execute("SELECT attempted_at, allowed FROM access_log ORDER BY id").fetchall()
    return [{"attempted_at": r[0], "allowed": bool(r[1])} for r in rows]