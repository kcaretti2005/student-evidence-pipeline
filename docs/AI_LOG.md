# AI assistance log

| Date | What I asked for | What the AI produced | Accepted / changed / rejected (and why) | How I verified it |
|---|---|---|---|---|
| 2026-11-22 | Repo skeleton (folders, README outline, license, stubs) | Empty structure with TODOs | Accepted structure; wrote all content myself | Checked every file against the Final Project brief's repo requirements |
| 2026-12-03 | Help building FR-1 (note capture) test-first | Step-by-step coaching; I wrote the test myself. AI supplied the `notes` table SQL and `capture_note`, and I filled in `get_note` from a template | Accepted; switched f-string idea to `?` placeholders after learning about SQL injection | Committed failing test first, then implementation; pytest 1 passed |
| 2026-12-03 | Draft FR-2 (split note per student) to save time before deadline | `split.py`, roster and entries tables in `db.py`, 4 tests | Accepted; changed scope rule so unknown names leave the note "unfiled" (FR-3 out of scope) | pytest 5 passed; explained the unfiled query back in my own words before committing |
| 2026-12-03 | Draft FR-4 (scores with denominators) | `scores.py`, scores table in `db.py`, 3 tests (one runs 4 invalid inputs) | Accepted as drafted | pytest 11 passed; explained why each score stores its own denominator (goal changes over the year) |
| 2026-12-05 | Draft FR-5 (growth view) | `growth.py`, 6 tests incl. out-of-order entry and cross-student leak | Accepted as drafted | pytest 17 passed |
| 2026-12-05 | Draft AI tagging step, NFR-2, FR-7 approval gate | `tagging.py`, `approval.py`, tags + approvals tables, 10 tests | Accepted; tests use a fake model so no API key or real student data is needed. Live Claude call not yet run | pytest 27 passed |