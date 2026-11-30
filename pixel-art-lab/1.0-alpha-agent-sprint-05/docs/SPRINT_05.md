# Sprint 05 — Regression and Schema Repairs

Date: 2026-11-30. Spend: $0.

- CR-005 DONE + INTEGRATED: Antigravity added `normalize_schema` for legacy `pallab/asset@1`, `pallab/object@2`, `pallab/environment-asset@1`; 9/9 tests, regression clean, independent review PASS. Merge conflict in `pallab/pal.py` resolved by keeping the normalized implementation.
- CR-016 IN PROGRESS: Aider added `tests/test_regression_smoke.py`; Kilo added `foundation/tests/test_regression_negative.py` with invalid-schema, missing-asset and unsupported-type cases. Both files pass 4/4 targeted tests. Independent review still FAIL because coverage is not comprehensive.
- CR-019 IN PROGRESS: Goose added `cache_stats`; placeholder damage repaired; 9/9 tests.
- CR-021 DONE + INTEGRATED: Antigravity effect parameter defaults.
- CR-034 DONE + INTEGRATED: Copilot legacy path override.
- Main tests: 9/9 pass.
- Remaining blockers: broad geometry/animation/PAL/Studio work is not attempted in this sprint; requires dedicated implementation and visual review.
