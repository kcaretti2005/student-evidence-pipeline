"""FR-4: store a score with the denominator in effect on its date."""
from datetime import date


def record_score(conn, student_id, skill, score, denominator, recorded_on):
    if denominator <= 0:
        raise ValueError("denominator must be greater than 0")
    if not 0 <= score <= denominator:
        raise ValueError(f"score {score} is outside 0..{denominator}")
    date.fromisoformat(recorded_on)  # raises ValueError on a bad date like "9/15"

    cursor = conn.execute(
        """INSERT INTO scores (student_id, skill, score, denominator, recorded_on)
           VALUES (?, ?, ?, ?, ?)""",
        (student_id, skill, score, denominator, recorded_on),
    )
    conn.commit()
    return cursor.lastrowid


def get_scores_on_date(conn, student_id, recorded_on):
    rows = conn.execute(
        """SELECT skill, score, denominator, recorded_on FROM scores
           WHERE student_id = ? AND recorded_on = ?
           ORDER BY skill""",
        (student_id, recorded_on),
    ).fetchall()
    return [
        {"skill": r[0], "score": r[1], "denominator": r[2], "recorded_on": r[3]}
        for r in rows
    ]