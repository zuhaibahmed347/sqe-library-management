"""Lab 13 Task 3 - the explicit-wait version of the slow-borrow test.

The API is slowed by 1 s (BORROW_DELAY_SECONDS) to simulate network latency.
WebDriverWait polls until the UI shows the new value, so the test passes every time.
The broken variants (no wait / time.sleep(0.2)) live in scripts/wait_experiment.py.
"""
import pytest

ISBN = "9780132350884"

pytestmark = pytest.mark.ui


def test_borrow_with_slow_api_passes_with_explicit_wait(driver, live_server_factory):
    from pages.catalog_page import CatalogPage

    server = live_server_factory(BORROW_DELAY_SECONDS=1.0)
    page = CatalogPage(driver, timeout=5).open(server.url)
    page.add_book("Clean Code", ISBN, "R. Martin", 2)
    page.wait_for_available_copies(ISBN, 2)

    page.borrow(ISBN)

    assert page.wait_for_available_copies(ISBN, 1) == 1
