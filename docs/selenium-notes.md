# Lab 13 - Selenium Notes (LibraryHub)

## Setup used

- Front-end: `src/webapp/templates/index.html` served by Flask at `/`, talking to the Lab 12 API with `fetch()`.
- Page Object: `pages/catalog_page.py` (`CatalogPage`). Tests never use raw locators.
- Tests: `tests/test_ui_journeys.py` (4 journeys + 1 server-side rejection test), `tests/test_ui_explicit_wait.py`.
- Fixtures live in `tests/conftest.py`: a real Flask server on a free port per test (fresh empty Library each time) and one shared browser per session.
- Run: `pytest tests/test_ui_journeys.py` (headless, default) or `pytest tests/test_ui_journeys.py --headed` (visible window).
  Set `BROWSER=firefox` to use Firefox instead of Chrome. Without a browser the UI tests **skip** instead of failing, so the normal `pytest` run still works on machines/CI without one.

## Explicit wait vs. sleep() experiment (Task 3)

**Method.** The API is started with `BORROW_DELAY_SECONDS=1.0`, so `POST /members/<id>/borrow` takes 1 second. The test adds a book with 2 copies, clicks *Borrow*, then reads the displayed available copies. Expected value: **1**. Only the *reading* step differs between strategies; the setup always waits properly. Each strategy was run 5 times (`python scripts/wait_experiment.py`).

| Strategy | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Passed |
|---|---|---|---|---|---|---|
| WebDriverWait (explicit) | PASS | PASS | PASS | PASS | PASS | 5/5 |
| no wait | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | 0/5 |
| time.sleep(0.2) | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | FAIL (saw 2) | 0/5 |
| time.sleep(1.0) | PASS | PASS | PASS | PASS | PASS | 5/5 |

**What happened and why.**

- **WebDriverWait (explicit): 5/5.** It polls until the cell shows `1` (up to 5 s), so it adapts to however long the API really takes.
- **No wait: 0/5.** The click returns immediately, the `fetch()` is still in flight, and the table still shows the old value (`2`).
- **time.sleep(0.2): 0/5.** 0.2 s is shorter than the 1 s latency, so it reads the stale value every time.
- **time.sleep(1.0): 5/5 in this run.** It passed only because 1.0 s happens to be slightly longer than the API's 1 s delay plus browser overhead. It has no safety margin: a slightly slower response or a busier machine would make it fail, and on a fast API it wastes a full second per click. I did not see it fail in these 5 runs, so I am not claiming it is flaky here, only that it is fragile by construction.

**Honest note on "fails intermittently".** The lab text predicts the no-wait / `sleep(0.2)` versions fail *intermittently*. With a fixed 1 s delay they failed *every* time on this machine, which is a deterministic failure rather than a flaky one. Intermittent behaviour appears when the sleep is close to the real latency (exactly the `sleep(1.0)` case) or when latency varies from run to run.

**Conclusion.** Use `WebDriverWait` with `expected_conditions`; it is both faster in the normal case and reliable in the slow case. Never size a `sleep()` to "probably enough".

## Headless execution (Task 5)

- Chrome: `Options().add_argument("--headless=new")`; Firefox: `-headless`. Both are configured in `build_driver()` in `tests/conftest.py`; headless is the default and `--headed` turns the window on.
- All 4 journeys (plus the explicit-wait test and the server-side rejection test) passed both headed (under a virtual display) and headless. Headless was repeated 3 more times with no failures.
- These runs used **Firefox 161 with geckodriver 0.37.1** on Linux. The lab suggests Chrome, which is the default in `build_driver()`; it uses the same Selenium API, but I have not been able to run Chrome itself, so please run it once on your Windows machine.

## Design notes

- The page counts every API request in `window.apiCallCount`. Journey 3 uses it to prove that the empty-title validation really did not call the API; Journey 4 uses it to prove the "no copies available" message was produced in the UI.
- Journey 4 blocks the second borrow in the UI because the table already shows 0 copies. `test_server_side_rejection_is_shown_to_the_user` covers the other path: the UI still shows 1 copy, the API answers 400, and the error is displayed.
- Member ID defaults to `m1` in the UI so a single user can borrow up to the Lab 5 limit of 5 books.
