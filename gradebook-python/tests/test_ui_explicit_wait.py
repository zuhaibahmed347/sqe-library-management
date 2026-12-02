"""Lab 13 Task 3 - the explicit-wait version of the slow-API test.

The API is slowed by 1 s (SCORE_DELAY_SECONDS) to simulate network latency;
WebDriverWait polls until the UI shows the new average, so the test passes every time.
The broken variants (no wait / time.sleep(0.2)) live in scripts/wait_experiment.py.
"""
import pytest

pytestmark = pytest.mark.ui


def test_add_score_with_slow_api_passes_with_explicit_wait(driver, live_server_factory):
    from pages.student_page import StudentPage

    server = live_server_factory(SCORE_DELAY_SECONDS=1.0)
    page = StudentPage(driver, timeout=5).open(server.url)
    page.add_student("Ali", 101)
    page.add_score(101, 80)
    page.wait_for_average(101, 80.0)

    page.add_score(101, 90)

    assert page.wait_for_average(101, 85.0) == 85.0
