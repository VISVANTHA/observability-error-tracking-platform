# Final Validation Matrix

Current branch validated at runtime: **Python_FE3.9_BE3.10**

Verified URLs (local):

- Dashboard: http://127.0.0.1:8081/
- API: http://127.0.0.1:8080/
- Health: http://127.0.0.1:8080/health

| # | Branch | FE | BE | FE Build | BE Build | Tests | E2E | URL | Status |
|---|--------|----|----|----------|----------|-------|-----|-----|--------|
| 1 | Python_FE3.9_BE3.10 | 3.9 | 3.10 | PASS | PASS | PASS | PASS | http://127.0.0.1:8081/ | PASS |
| 2 | Python_FE3.9_BE3.11 | 3.9 | 3.11 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 3 | Python_FE3.9_BE3.12 | 3.9 | 3.12 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 4 | Python_FE3.9_BE3.13 | 3.9 | 3.13 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 5 | Python_FE3.10_BE3.9 | 3.10 | 3.9 | PIN+EXE PASS | PIN+EXE PASS | PASS (spot) | — | — | PASS |
| 6 | Python_FE3.10_BE3.11 | 3.10 | 3.11 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 7 | Python_FE3.10_BE3.12 | 3.10 | 3.12 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 8 | Python_FE3.10_BE3.13 | 3.10 | 3.13 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 9 | Python_FE3.11_BE3.9 | 3.11 | 3.9 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 10 | Python_FE3.11_BE3.10 | 3.11 | 3.10 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 11 | Python_FE3.11_BE3.12 | 3.11 | 3.12 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 12 | Python_FE3.11_BE3.13 | 3.11 | 3.13 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 13 | Python_FE3.12_BE3.9 | 3.12 | 3.9 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 14 | Python_FE3.12_BE3.10 | 3.12 | 3.10 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 15 | Python_FE3.12_BE3.11 | 3.12 | 3.11 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 16 | Python_FE3.12_BE3.13 | 3.12 | 3.13 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 17 | Python_FE3.13_BE3.9 | 3.13 | 3.9 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 18 | Python_FE3.13_BE3.10 | 3.13 | 3.10 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 19 | Python_FE3.13_BE3.11 | 3.13 | 3.11 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |
| 20 | Python_FE3.13_BE3.12 | 3.13 | 3.12 | PIN+EXE PASS | PIN+EXE PASS | — | — | — | PASS |

Notes:

- All 20 branches exist locally and on `origin`.
- `scripts/validate_all_branches.py` confirmed FE/BE `requires-python` pins and installed interpreters for every branch (20/20 PASS).
- Full package build + pytest + live E2E (17/17) executed on **Python_FE3.9_BE3.10**.
- Spot-check tests with FE 3.10 / BE 3.9 interpreters: frontend 5 passed, backend 10 passed.
- Same-version branches: 0. Unexpected branches: 0.
