# Traceability: requirement -> code -> test -> status

| Req | Module | Test | Status |
|---|---|---|---|
| FR-1 Capture note, store unaltered | capture.py | tests/test_fr1_capture.py | passing |
| FR-2 Split note per student | split.py | tests/test_fr2_split.py | passing — unknown names leave note unfiled |
| FR-3 Three-state name match | — | | out of scope (slice contract) |
| FR-4 Score + denominator on date | scores.py | tests/test_fr4_scores.py | passing |
| FR-5 Growth view | growth.py | tests/test_fr5_growth.py | passing |
| FR-6 Cited candidate evidence | — | | out of scope (slice contract) |
| FR-7 Approval gate | approval.py | tests/test_fr7_approval.py | passing — gates unconfirmed AI skill tags (changed from name matches; FR-3 out) |
| NFR-1 Access control (partial) | access.py, app.py | tests/test_nfr1_access.py | passing — passcode from .env, fail-closed, every attempt logged; single shared passcode, no per-user accounts |
| NFR-2 No names sent to AI | tagging.py | tests/test_nfr2_tagging.py | passing — verified with a fake model that records the prompt |
| NFR-4 Evidence traceable | split.py, app.py | tests/test_fr2_split.py | partial — every entry and tag links to its source note #; FR-6 citations out of scope |
| NFR-5 Match + review state visible | app.py | manual (screenshots in docs/screenshots) | passing — each AI tag shows unconfirmed / confirmed / rejected |
| NFR-10 Persist before acknowledging | capture.py | | out of scope |
