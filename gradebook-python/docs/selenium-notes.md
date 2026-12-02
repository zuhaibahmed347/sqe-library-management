# Lab 13 - Selenium Notes (GradeBook)

## Setup used

- Front-end: `src/webapp/templates/index.html` served by Flask at `/`, talking to the Lab 12 API with `fetch()` (add a student, add scores per row, see the average).
- Page Object: `pages/student_page.py` (`StudentPage`). Tests never use raw locators.
- Tests: `tests/test_ui_journeys.py` (4 journeys + 2 extra), `tests/test_ui_explicit_wait.py`.
- Fixtures are in `tests/conftest.py`: a real Flask server on a free port per test (fresh gradebook each time) and one shared browser per session.
- Run: `pytest tests/test_ui_journeys.py` (headless, default) or `pytest tests/test_ui_journeys.py --headed`. Set `BROWSER=firefox` for Firefox instead of Chrome. With no browser installed the UI tests **skip** instead of failing.

## Explicit wait vs. sleep() experiment (Task 3)

**Method.** The API runs with `SCORE_DELAY_SECONDS=1.0`, so `POST /students/<id>/scores` takes 1 second. The test adds a student, adds a score of 80 (waiting properly), then adds 90 and reads the displayed average. Expected: **85.00**. Only the *reading* step differs between strategies. Each strategy was run 5 times (`python scripts/wait_experiment.py`).

| Strategy | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Passed |
|---|---|---|---|---|---|---|
| WebDriverWait (explicit) | PASS | PASS | PASS | PASS | PASS | 5/5 |
| no wait | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | 0/5 |
| time.sleep(0.2) | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | FAIL (saw 80.0) | 0/5 |
| time.sleep(1.0) | PASS | PASS | PASS | PASS | PASS | 5/5 |

**What happened and why.**

- **WebDriverWait (explicit): 5/5.** It polls until the cell shows 85, so it adapts to however long the API takes.
- **No wait: 0/5.** The click returns immediately while the request is still in flight, so the table still shows the previous average (80).
- **time.sleep(0.2): 0/5.** Shorter than the 1 s latency, so it reads the stale value every time.
- **time.sleep(1.0): 5/5 in this run.** It passed only because 1.0 s is marginally longer than the API delay plus browser overhead. It has no safety margin: a slightly slower response would fail it, and with a fast API it wastes a second per step. I did not see it fail in 5 runs, so I am not claiming it is flaky here, only fragile by construction.

**Honest note on "fails intermittently".** With a fixed 1 s delay the no-wait and `sleep(0.2)` versions failed *every* time here, which is deterministic rather than intermittent. Intermittent failures show up when the sleep is close to the real latency (the `sleep(1.0)` case) or when latency varies between runs.

**Conclusion.** Use `WebDriverWait`; it is faster in the normal case and reliable in the slow case. Never size a `sleep()` to "probably enough".

## A bug found on the way

The first run of the UI tests failed 3 of 7 tests. Cause: the API returns `80.0`, but JavaScript prints that number as `80`, so a wait for the text `"80.0"` never matched. Fixes: the UI now always shows two decimals (`80.00`) and `StudentPage.wait_for_average` compares numbers instead of text. After that all 7 UI tests passed.

## Headless execution (Task 5)

- Chrome uses `--headless=new`, Firefox uses `-headless`; both are set in `build_driver()` in `tests/conftest.py`. Headless is the default and `--headed` shows the window.
- All 7 UI tests passed headed (under a virtual display) and headless.
- These runs used **Firefox 161 with geckodriver 0.37.1** on Linux. Chrome is the default driver and uses the same Selenium API, but I could not run Chrome itself; please run it once on your Windows machine.

## Design notes

- The page counts every API request in `window.apiCallCount`. Journey 3 uses it to prove that the empty-name validation did not call the API; Journey 4 uses it to prove the 7th-score block happened in the UI.
- The UI tracks how many scores each row holds (`data-count`), updated from the API response. The extra test `test_server_side_rejection_is_shown_to_the_user` covers the other path: the UI thinks there is room, the server answers 400, and the error is displayed.
