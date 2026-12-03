"""FR-1: capture a note and store it unaltered with timestamp and context."""
from datetime import datetime, timezone

def capture_note(conn, text, context):
    created_at = datetime.now(timezone.utc).isoformat()
    cursor = conn.execute(
        "INSERT INTO notes (text, context, created_at) VALUES (?, ?, ?)",
        (text, context, created_at),
    )
    conn.commit()
    return cursor.lastrowid
def get_note(conn, note_id):
    row = conn.execute(
        "SELECT text, context, created_at FROM notes WHERE id = ?",
        (note_id,),
    ).fetchone()
    return {"text": row[0], "context": row[1], "created_at": row[2]}
