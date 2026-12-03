# Traceability: requirement -> code -> test -> status

| Req | Module | Test | Status |
|---|---|---|---|
| FR-1 Capture note, store unaltered | capture.py | tests/test_fr1_capture.py | not started |
| FR-2 Split note per student | split.py | | not started |
| FR-3 Three-state name match | matching.py | | out of scope |
| FR-4 Score + denominator on date | scores.py | | not started |
| FR-5 Growth view | growth.py | | not started |
| FR-6 Cited candidate evidence | evidence.py, tagging.py | | out of scope |
| FR-7 Approval gate | approval.py | | not started |
Gate blocks unconfirmed AI skill tags (changed from provisional name matches, since FR-3 is out)
| NFR-1 Access control (partial) | app.py | | not started |
| NFR-2 No names sent to AI | tagging.py | | not started |
| NFR-4 Evidence traceable | evidence.py | | not started |
| NFR-5 Match + review state visible | app.py | | not started |
| NFR-10 Persist before acknowledging | capture.py | | out of scope |
