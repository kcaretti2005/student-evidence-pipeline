"""SQLite connection and schema."""
def init_db(conn):
    conn.execute("""
      CREATE TABLE IF NOT EXISTS notes (
        id          INTEGER PRIMARY KEY,
        text        TEXT NOT NULL,
        context     TEXT NOT NULL,
        created_at  TEXT NOT NULL
      )
""")
