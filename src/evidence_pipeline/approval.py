"""FR-7: approval gate.

Approve refuses while any of the student's AI skill tags is still unconfirmed.
The teacher confirms (optionally correcting the skill) or rejects each tag first.
Every review and approval records who did it and when.
"""
from datetime import datetime, timezone


class ApprovalBlocked(Exception):
    def __init__(self, unconfirmed):
        self.unconfirmed = unconfirmed
        super().__init__(f"{len(unconfirmed)} AI tag(s) still need review")


def _now():
    return datetime.now(timezone.utc).isoformat()


def _review(conn, tag_id, status, teacher, skill=None):
    if skill is None:
        conn.execute(
            "UPDATE tags SET status = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ?",
            (status, teacher, _now(), tag_id),
        )
    else:
        conn.execute(
            "UPDATE tags SET status = ?, skill = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ?",
            (status, skill, teacher, _now(), tag_id),
        )
    conn.commit()


def confirm_tag(conn, tag_id, teacher, skill=None):
    """Confirm an AI tag. Pass skill= to correct it while confirming."""
    _review(conn, tag_id, "confirmed", teacher, skill)


def reject_tag(conn, tag_id, teacher):
    _review(conn, tag_id, "rejected", teacher)


def get_unconfirmed_tags(conn, student_id):
    rows = conn.execute(
        """SELECT tags.id, tags.skill, entries.note_id
           FROM tags JOIN entries ON entries.id = tags.entry_id
           WHERE entries.student_id = ? AND tags.status = 'unconfirmed'
           ORDER BY tags.id""",
        (student_id,),
    ).fetchall()
    return [{"tag_id": r[0], "skill": r[1], "note_id": r[2]} for r in rows]


def approve_student(conn, student_id, teacher):
    unconfirmed = get_unconfirmed_tags(conn, student_id)
    if unconfirmed:
        raise ApprovalBlocked(unconfirmed)

    approved_at = _now()
    conn.execute(
        "INSERT INTO approvals (student_id, approved_by, approved_at) VALUES (?, ?, ?)",
        (student_id, teacher, approved_at),
    )
    conn.commit()
    return {"approved_by": teacher, "approved_at": approved_at}