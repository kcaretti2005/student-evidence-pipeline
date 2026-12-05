"""The one AI step: suggest skill tags for one entry.

NFR-2: the model never sees a student name. Every roster name in the note is replaced
with a reference ID (e.g. "S1") before anything leaves the machine.
Every tag the model suggests is stored as 'unconfirmed' until the teacher reviews it (FR-7).
"""
import os
import re

SKILLS = [
    "counting",
    "letter recognition",
    "phonics",
    "writing",
    "fine motor",
    "social-emotional",
]


def deidentify(text, students):
    """Replace every roster name with its reference ID, e.g. 'Ava' -> 'S1'."""
    for student_id, name in students:
        text = re.sub(rf"\b{re.escape(name)}\b", f"S{student_id}", text)
    return text


def build_prompt(note_text, student_ref):
    return (
        "You tag kindergarten classroom notes with skills.\n"
        f"Allowed skills: {', '.join(SKILLS)}.\n"
        f"Which allowed skills does this note show evidence of for student {student_ref}?\n"
        "Reply with a comma-separated list of allowed skills only, or 'none'.\n\n"
        f"Note: {note_text}"
    )


def parse_skills(reply):
    """Keep only skills from the allowed list; anything else the model says is dropped.

    Matches whole phrases anywhere in the reply, so "Counting." or "**counting**" still count.
    """
    reply = reply.lower()
    return [skill for skill in SKILLS if re.search(rf"\b{re.escape(skill)}\b", reply)]


def call_gemini(prompt):
    from google import genai  # imported here so tests never need an API key
    from google.genai import types

    client = genai.Client(http_options=types.HttpOptions(timeout=30_000))  # 30 s, in ms
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        contents=prompt,
    )
    return response.text or ""


def tag_entry(conn, entry_id, model=call_gemini):
    note_text, student_id = conn.execute(
        """SELECT notes.text, entries.student_id
           FROM entries JOIN notes ON notes.id = entries.note_id
           WHERE entries.id = ?""",
        (entry_id,),
    ).fetchone()
    students = conn.execute("SELECT id, name FROM students").fetchall()

    prompt = build_prompt(deidentify(note_text, students), f"S{student_id}")
    skills = parse_skills(model(prompt))

    for skill in skills:
        conn.execute("INSERT INTO tags (entry_id, skill) VALUES (?, ?)", (entry_id, skill))
    conn.commit()
    return skills