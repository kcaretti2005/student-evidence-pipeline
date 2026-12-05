"""FR-5: baseline vs. current growth view per student.

Baseline = a skill's earliest score; current = its latest. Each side keeps its own
denominator and date (FR-4), so a changed goal never rewrites the baseline.
"""


def get_growth(conn, student_id):
    rows = conn.execute(
        """SELECT skill, score, denominator, recorded_on FROM scores
           WHERE student_id = ?
           ORDER BY skill, recorded_on, id""",
        (student_id,),
    ).fetchall()

    growth = {}
    for skill, score, denominator, recorded_on in rows:
        point = {"score": score, "denominator": denominator, "recorded_on": recorded_on}
        if skill not in growth:
            growth[skill] = {"baseline": point, "current": point}
        else:
            growth[skill]["current"] = point  # rows are date-ordered, so the last one wins
    return growth