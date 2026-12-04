"""SQLite connection and schema."""


def init_db(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS notes (
            id          INTEGER PRIMARY KEY,
            text        TEXT NOT NULL,
            context     TEXT NOT NULL,
            created_at  TEXT NOT NULL
        );

        -- The class roster. A student's id is the reference ID used instead of the name (NFR-2).
        CREATE TABLE IF NOT EXISTS students (
            id    INTEGER PRIMARY KEY,
            name  TEXT NOT NULL UNIQUE
        );

        -- One row per student mentioned in a note. note_id links back to the original (NFR-4).
        CREATE TABLE IF NOT EXISTS entries (
            id          INTEGER PRIMARY KEY,
            note_id     INTEGER NOT NULL REFERENCES notes(id),
            student_id  INTEGER NOT NULL REFERENCES students(id)
        );
        
        -- FR-4: each score keeps the denominator that was in effect on its date
        -- (e.g. "count to 20" in fall, "count to 100" in spring).
        CREATE TABLE IF NOT EXISTS scores (
            id           INTEGER PRIMARY KEY,
            student_id   INTEGER NOT NULL REFERENCES students(id),
            skill        TEXT NOT NULL,
            score        INTEGER NOT NULL,
            denominator  INTEGER NOT NULL,
            recorded_on  TEXT NOT NULL   -- ISO date, e.g. "2026-09-15"
        );
    """)


def add_student(conn, name):
    cursor = conn.execute("INSERT INTO students (name) VALUES (?)", (name,))
    conn.commit()
    return cursor.lastrowid