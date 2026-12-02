# SQE Library Management System (LibraryHub)

A small library-management module built for the **Software Quality Engineering (SQE)** course at Sukkur IBA University. The focus of the project is not the feature count but how the code is tested and documented: equivalence partitioning, boundary value analysis, unit tests, coverage, code review, API testing and browser (UI) automation.

## What it does

**Domain module (`src/library.py`)**
- Add books with validation: 13-digit numeric ISBN, non-negative integer copies, duplicate ISBNs rejected
- Case-insensitive search by title
- Fines: `calculate_fine` (0.50 per day, rounded to 2 decimals) and `fine_tier` (None / Low / Medium / High / Severe)
- Borrowing with a 5-book per-member limit
- Most-popular-book lookup, books ranked by popularity, member borrowing percentile
- Catalog export to a file (with a dedicated `LibraryIOError`)

**REST API (`src/api/app.py`)** - Flask wrapper around the module (Lab 12)

| Method | Path | Success | Errors |
|---|---|---|---|
| POST | `/books` | 201 + book | 400 invalid/missing field, 409 duplicate ISBN |
| GET | `/books` | 200 + list of books | - |
| GET | `/books/<isbn>` | 200 + book | 404 unknown ISBN |
| POST | `/members/<id>/borrow` | 200 `{isbn, available_copies}` | 400 no copies / 5-book limit / missing isbn, 404 unknown ISBN |
| POST | `/members/<id>/return` | 200 `{isbn, available_copies}` | 400 not on loan, 404 unknown ISBN or member |
| GET | `/members/<id>/fines?days_overdue=n` | 200 `{member_id, days_overdue, tier, amount}` | 400 negative/missing/non-integer, 404 unknown member |

A book is always exactly `{title, isbn, author, available_copies}`; every error body is `{"error": "<message>"}`. Members are created implicitly on their first borrow.

**Web UI (`src/webapp/templates/index.html`)** - one page served at `/` (Lab 13): add a book, see the catalog table, borrow a copy. It validates input in the browser before calling the API.

## Getting started

```bash
git clone https://github.com/zuhaibahmed347/sqe-library-management
cd sqe-library-management
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Run the app (API + UI) from the repository root, then open http://127.0.0.1:5000:

```bash
python -m src.api.app
```

## Running the tests

```bash
pytest                                   # everything (UI tests run headless; skipped if no browser)
pytest tests/test_api_*.py               # API tests only
pytest tests/test_ui_journeys.py --headed   # UI tests with a visible browser window
```

- `pytest.ini` enforces **85% branch coverage** (`--cov-fail-under=85`); the suite currently sits at about 98%.
- UI tests use Chrome by default. Selenium Manager downloads the driver automatically. Use `BROWSER=firefox` for Firefox (on Windows PowerShell: `$env:BROWSER="firefox"`).
- With no browser installed the 6 UI tests are skipped rather than failed.

## Test strategy

| Layer | Where | What it covers |
|---|---|---|
| Unit (black-box: EP + BVA) | `tests/test_validate_isbn.py`, `test_fine_tier*.py`, `test_borrow_limit.py`, `test_borrow_book_parametrized.py`, `test_library_catalog.py`, ... | ISBN and copies validation, fine tiers at every boundary, 5-book limit |
| Unit (features / bug fixes) | `test_rank_books.py`, `test_borrow_percentile.py`, `test_export_catalog.py`, `test_bug_fixes.py`, `test_isbn_bug.py` | Popularity ranking, borrowing percentile, catalog export, regression tests for fixed issues |
| Coverage gaps | `tests/test_coverage_gaps.py` | Tests added to close gaps found in the coverage report (Lab 11) |
| API | `tests/test_api_positive.py`, `test_api_negative.py`, `test_api_schema.py` | Status code + header, response shape and content for all endpoints; negative and boundary cases; full JSON-schema contract for `GET /books` |
| UI (Selenium, Page Object Model) | `tests/test_ui_journeys.py`, `test_ui_explicit_wait.py`, `pages/catalog_page.py` | Four critical user journeys, explicit waits, headed and headless |

`scripts/wait_experiment.py` reproduces the explicit-wait vs `time.sleep()` experiment (results in `docs/selenium-notes.md`).

## Project structure

```
src/
  library.py              domain module (Book, Library, Member, fine_tier, ...)
  api/app.py              Flask REST API (create_app factory)
  webapp/templates/       index.html - the catalog front-end
pages/catalog_page.py     Selenium Page Object for the catalog page
tests/                    pytest suite (unit, API, UI) + shared fixtures in conftest.py
scripts/                  wait_experiment.py (explicit wait vs sleep experiment)
docs/                     course documentation (below)
requirements.txt          flask, requests, selenium, pytest, pytest-cov
pytest.ini                test paths, markers, coverage gate
```

## Documentation (`docs/`)

| File | Purpose |
|---|---|
| `test-plan.md` | IEEE 829-style test plan |
| `test-cases.md` | Test case catalogue (TC-001 ...) |
| `rtm.md` | Requirements traceability matrix and gap analysis |
| `ep-analysis.md`, `bva-analysis.md` | Equivalence partitioning and boundary value analysis |
| `triage-log.md` | Bug triage: severity, priority and fix order |
| `code-review-checklist.md` | Checklist used for pull-request reviews |
| `coverage-notes.md` | Baseline coverage and the gap tests added |
| `implementation-report.md` | Implementation and commit audit report |
| `api-exploration.md` | Manual API exploration (request/response pairs) and observations (Lab 12) |
| `selenium-notes.md` | Selenium setup, wait experiment results, headless notes (Lab 13) |

## Workflow

Work is done on feature branches and merged through pull requests (`feature/...`, `fix/...`). A GitHub Actions workflow is not set up yet; running `pytest` locally is the current quality gate.

## GradeBook labs (`gradebook-python/`, `gradebook-api-java/`)

The same Lab 12 / Lab 13 work was also done for GradeBook: a Flask API with pytest tests and Selenium UI tests in `gradebook-python/`, and a Spring Boot + REST Assured API in `gradebook-api-java/`. Each folder has its own README and is run on its own (`cd` into it first).

## Known limitations

- `Library.borrow_book` only counts loans per member: it does not check that the ISBN exists, does not check available copies, and does not decrement stock. The API layer performs these checks itself (see `docs/api-exploration.md`).
- Data is held in memory only; restarting the app resets the catalog.
- The API has no authentication.

## License

See [LICENSE](LICENSE).
