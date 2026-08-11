# Observability / Error Tracking Platform

Full-stack observability platform with independent frontend and backend Python modules, HTML dashboard, ingestion/processing/storage, alerts, incidents, shared quality tools 01–14, and exactly **20 FE/BE Python version-combination branches**.

## Architecture

```text
User → HTML Dashboard → Frontend Python → Backend API
  → Errors / Logs / Metrics / Traces / Events
  → Event Processor (normalize → fingerprint → correlate)
  → Storage → Dashboard / Alerts / Incidents
```

See [ARCHITECTURE.txt](ARCHITECTURE.txt) for the full diagram and module map.

## Current branch template

Default template branch: **`Python_FE3.9_BE3.10`**

| Role     | Python |
|----------|--------|
| Frontend | 3.9    |
| Backend  | 3.10   |

Frontend and backend versions are always different. Same-version branches are forbidden.

## Quick start (Windows)

```powershell
# Validate FE/BE interpreters for the current branch
py -3 scripts\version_utils.py

# Build both packages with the correct interpreters
py -3 build_all.py

# Or start services after builds
py -3 run_observability_platform.py
```

Verified local URLs (when running):

- Dashboard: http://127.0.0.1:8081/
- API: http://127.0.0.1:8080/
- Health: http://127.0.0.1:8080/health

## Independent builds

```powershell
# Frontend (use branch FE version, e.g. 3.9)
py -V:3.9 -m build frontend_python

# Backend (use branch BE version, e.g. 3.10)
py -V:3.10 -m build backend_python
```

Artifacts:

- `frontend_python/dist/`
- `backend_python/dist/`

## Tests

```powershell
py -V:3.9  -m pytest frontend_python/tests -q
py -V:3.10 -m pytest backend_python/tests -q
py -3 scripts/e2e_validation.py http://127.0.0.1:8080 http://127.0.0.1:8081
```

## API

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Root info (branch, FE/BE versions) |
| GET | `/health` | Health + version validation |
| GET/POST | `/errors` | Error tracking |
| GET | `/errors/{id}` | Error detail |
| GET/POST | `/logs` | Log observability |
| GET/POST | `/metrics` | Metrics |
| GET/POST | `/traces` | Distributed traces |
| GET/POST | `/events` | Events |
| GET | `/alerts` | Alerts |
| POST | `/alerts/{id}/acknowledge` | Acknowledge alert |
| GET | `/incidents` | Incidents |
| POST | `/incidents/{id}/resolve` | Resolve incident |
| GET | `/projects` | Projects |
| GET | `/overview` | Dashboard overview cards |

## Dashboard

Modern HTML/CSS/JS UI under `frontend_python/src/frontend/web/`:

- Overview, Errors, Logs, Metrics, Traces, Events, Alerts, Incidents, Projects
- Header shows Application Status, Backend Connection, Current Branch, FE/BE Python versions
- Live polling against the backend API

## Quality layer (shared)

Exactly one shared quality root:

```text
quality/tool-01 … quality/tool-14
```

| Folder | Tool |
|--------|------|
| tool-01 | beniget |
| tool-02 | cognitive-ast |
| tool-03 | cosmic-ray |
| tool-04 | coverage.py |
| tool-05 | coverage.py + beniget |
| tool-06 | crosshair |
| tool-07 | jscpd |
| tool-08 | pip-audit |
| tool-09 | pydriller |
| tool-10 | pylint |
| tool-11 | pymcdc |
| tool-12 | radon-lizard |
| tool-13 | semgrep-bandit |
| tool-14 | testmon |

Do **not** duplicate quality tools under `frontend_python/` or `backend_python/`.

## 20-branch FE/BE matrix

| # | Branch | Frontend | Backend |
|---|--------|----------|---------|
| 1 | Python_FE3.9_BE3.10 | 3.9 | 3.10 |
| 2 | Python_FE3.9_BE3.11 | 3.9 | 3.11 |
| 3 | Python_FE3.9_BE3.12 | 3.9 | 3.12 |
| 4 | Python_FE3.9_BE3.13 | 3.9 | 3.13 |
| 5 | Python_FE3.10_BE3.9 | 3.10 | 3.9 |
| 6 | Python_FE3.10_BE3.11 | 3.10 | 3.11 |
| 7 | Python_FE3.10_BE3.12 | 3.10 | 3.12 |
| 8 | Python_FE3.10_BE3.13 | 3.10 | 3.13 |
| 9 | Python_FE3.11_BE3.9 | 3.11 | 3.9 |
| 10 | Python_FE3.11_BE3.10 | 3.11 | 3.10 |
| 11 | Python_FE3.11_BE3.12 | 3.11 | 3.12 |
| 12 | Python_FE3.11_BE3.13 | 3.11 | 3.13 |
| 13 | Python_FE3.12_BE3.9 | 3.12 | 3.9 |
| 14 | Python_FE3.12_BE3.10 | 3.12 | 3.10 |
| 15 | Python_FE3.12_BE3.11 | 3.12 | 3.11 |
| 16 | Python_FE3.12_BE3.13 | 3.12 | 3.13 |
| 17 | Python_FE3.13_BE3.9 | 3.13 | 3.9 |
| 18 | Python_FE3.13_BE3.10 | 3.13 | 3.10 |
| 19 | Python_FE3.13_BE3.11 | 3.13 | 3.11 |
| 20 | Python_FE3.13_BE3.12 | 3.13 | 3.12 |

Create/update all branches:

```powershell
py -3 scripts\create_version_branches.py
```

## Runtime version validation

Startup and `build_all.py` fail fast when the actual FE/BE interpreters do not match the branch assignment.

## Docker

`docker-compose.yml` runs FE and BE in separate images (`python:3.9-slim` / `python:3.10-slim` for the template branch). Docker does not bypass version requirements.

## Project layout

```text
frontend_python/   # HTML dashboard + FE package
backend_python/    # API + managers
ingestion/ processing/ storage/ alerts/ incidents/ collectors/
fixtures/ configs/ projects/ scripts/ quality/
build_all.py
run_observability_platform.py
```
