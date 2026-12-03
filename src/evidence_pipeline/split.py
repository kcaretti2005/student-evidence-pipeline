"""FR-2: split one note into one entry per student, each linked to the original note.

Matching is exact, against the roster only (FR-3's fuzzy matching is out of scope).
A note that matches no roster name is "unfiled" so the teacher can see it.
"""
import re


def split_note(conn, note_id):
    text = conn.execute("SELECT text FROM notes WHERE id = ?", (note_id,)).fetchone()[0]
    students = conn.execute("SELECT id, name FROM students").fetchall()

    matched = []
    for student_id, name in students:
        # \b = word boundary, so "Ava" does not match inside "Avalon"
        if re.search(rf"\b{re.escape(name)}\b", text):
            conn.execute(
                "INSERT INTO entries (note_id, student_id) VALUES (?, ?)",
                (note_id, student_id),
            )
            matched.append(student_id)
    conn.commit()
    return matched


def get_entries_for_student(conn, student_id):
    rows = conn.execute(
        """SELECT entries.note_id, notes.text
           FROM entries JOIN notes ON notes.id = entries.note_id
           WHERE entries.student_id = ?
           ORDER BY entries.note_id""",
        (student_id,),
    ).fetchall()
    return [{"note_id": r[0], "text": r[1]} for r in rows]


def get_unfiled_notes(conn):
    rows = conn.execute(
        """SELECT id, text FROM notes
           WHERE id NOT IN (SELECT note_id FROM entries)
           ORDER BY id"""
    ).fetchall()
    return [{"note_id": r[0], "text": r[1]} for r in rows]