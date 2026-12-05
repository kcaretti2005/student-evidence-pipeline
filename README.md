# Student Evidence Pipeline

A tool that lets a kindergarten teacher jot one classroom note and have it filed to every child it mentions, tagged to a skill by AI, and held for her review, so that report-card evidence is already assembled when she needs it.

![Approval gate refusing an unconfirmed AI tag](docs/screenshots/approval-refused.png)

## 1. The problem and the stakeholder

A kindergarten teacher with 18 students keeps each child's evidence in four places: a paper clipboard sheet, a Google Doc per child, a Google Sheet of skill scores, and the district gradebook. Every observation is written twice, and at report-card and conference time she rebuilds each child's picture by hand. By her own estimate that is about **30 minutes per child per marking period** and **20 minutes per child per conference**, roughly 42 hours a year.

The stakeholder is a practicing kindergarten teacher (the author's mother), interviewed in October 2026.

## 2. What this prototype demonstrates (and what it does not)

| In the prototype | Out of scope (and why) |
|---|---|
| Capture a note and store it unaltered (FR-1) | FR-3 fuzzy name matching: unknown names leave the note **unfiled** instead |
| Split a note into one entry per student (FR-2) | FR-6 cited evidence write-ups |
| Scores keep the denominator in effect on their date (FR-4) | NFR-10 persist-before-acknowledge |
| Growth view, baseline vs. current per skill (FR-5) | Per-user accounts (one shared passcode) |
| AI skill tagging with no student names sent (NFR-2) | Integration with the district gradebook |
| Approval gate that refuses while any AI tag is unconfirmed (FR-7) | |
| Passcode access with an access log (NFR-1, partial) | |

Every requirement is traced to its code and test in [`docs/TRACEABILITY.md`](docs/TRACEABILITY.md).

## 3. Architecture

```mermaid
flowchart LR
    A[Teacher types note] --> B[capture.py<br/>store unaltered]
    B --> C[split.py<br/>exact roster match]
    C -->|no match| U[Unfiled list]
    C --> D[tagging.py<br/>replace names with S1, S2]
    D -->|de-identified text only| G[(Gemini)]
    G --> E[Tags stored as<br/>unconfirmed]
    E --> F{Teacher reviews}
    F -->|confirm / correct / reject| H[approval.py<br/>gate]
    H -->|any unconfirmed| X[Refused, tags listed]
    H -->|all reviewed| Y[Approved: who + when]
    S[Scores with denominators] --> GV[growth.py<br/>baseline vs. current]
```

- **One AI step.** The model only suggests skill tags. It never decides anything and never sees a name: `tagging.py` swaps every roster name for a reference ID (`Ava` → `S1`) before the prompt is built.
- **Human authority.** Every AI tag starts `unconfirmed`. Approval is refused until the teacher confirms, corrects, or rejects each one.
- **Derived, not stored.** "Unfiled" is not a column; it is any note no student entry points to, so it cannot drift out of sync.
- **Provider isolated.** The model call lives in one function (`call_gemini`). Tests swap in a fake model, so they run offline with no API key.

## 4. Prerequisites

- Python 3.11+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/) (only needed for live AI tagging; the app and tests run without it)

## 5. Setup

```bash
git clone https://github.com/kcaretti2005/student-evidence-pipeline.git
cd student-evidence-pipeline
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

Open `.env` and fill in:

| Setting | What it is |
|---|---|
| `APP_PASSCODE` | Passcode for the app. If blank, nobody can sign in (fail closed). |
| `GEMINI_API_KEY` | Your own key. Leave blank to run without AI tagging. |
| `GEMINI_MODEL` | Gemini model name. Change it if your key does not have the default. |

`.env` is in `.gitignore`. Never commit it, and never put real values in `.env.example`.

## 6. Run

```bash
streamlit run app.py
```

**Demo path (about 3 minutes):**

1. Sign in with a wrong passcode: refused and logged. Sign in with the right one.
2. In the sidebar, add students **Ava** and **Leo**.
3. **Capture note:** `small group - Ava and Leo mixed up b/d, Ava held pencil better today`, context `reading`, AI on. The note is filed to both children and tagged.
4. **Capture note:** `Avah counted to 20`. No roster match, so it appears under **Unfiled notes**.
5. **Student view → Ava → Approve evidence** with tags still unconfirmed: **refused**, with each tag listed.
6. Confirm or reject each tag, then **Approve evidence** again: **approved**, recording who and when.

![AI tags confirmed and evidence approved](docs/screenshots/ai-tags-approved.png)

## 7. Test

```bash
pytest
```

34 tests, all offline. Each test file is named for the requirement it proves:

| Test file | Proves |
|---|---|
| `test_fr1_capture.py` | Note stored character-for-character with timestamp and context |
| `test_fr2_split.py` | One entry per student; "Ava" does not match "Avalon"; unknown names leave the note unfiled |
| `test_fr4_scores.py` | Each score keeps its own denominator; invalid scores and dates rejected |
| `test_fr5_growth.py` | Baseline is the earliest score by date, not by entry order; no data leaks between students |
| `test_nfr2_tagging.py` | Inspects the exact prompt sent and asserts no student names appear; malformed model replies handled |
| `test_fr7_approval.py` | Approval refused while any tag is unconfirmed; succeeds after review; records who and when |
| `test_nfr1_access.py` | Wrong passcode refused; blank passcode lets nobody in; every attempt logged |

## 8. Sample data

Only made-up students (Ava, Leo) are used. No real student data belongs in this repository. The database (`evidence.db`) is created locally on first run and is gitignored.

## 9. Known limitations

- **Exact name matching only.** A misspelled name ("Avah") is not matched; the note is flagged unfiled for the teacher instead.
- **Single shared passcode.** No per-user accounts, and the access log records attempts but not who made them.
- **AI tags can be wrong or missing.** That is why every tag needs teacher review. A note can receive zero tags; the app warns when this happens.
- **Note text still goes to the model.** Names are replaced, but other details in a note are sent to Gemini.
- **Local only.** Not deployed; runs on the teacher's machine.

## 10. AI assistance

All material AI assistance, what was changed or rejected, and how it was verified is recorded in [`docs/AI_LOG.md`](docs/AI_LOG.md).

## 11. Repository

https://github.com/kcaretti2005/student-evidence-pipeline