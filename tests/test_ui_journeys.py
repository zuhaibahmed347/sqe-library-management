"""Lab 13 Task 4 - critical user journeys, driven through the CatalogPage Page Object.

Run headless (default):   pytest tests/test_ui_journeys.py
Run with a visible window: pytest tests/test_ui_journeys.py --headed
Use Firefox instead:       BROWSER=firefox pytest tests/test_ui_journeys.py
"""
import pytest

ISBN = "9780132350884"

pytestmark = pytest.mark.ui


def test_journey_1_add_book_appears_in_table(catalog):
    catalog.add_book("Clean Code", ISBN, "R. Martin", 2)

    row = catalog.book_row_text(ISBN)

    assert "Clean Code" in row
    assert ISBN in row
    assert "R. Martin" in row
    assert catalog.get_available_copies_display(ISBN) == 2
    assert "Added" in catalog.wait_for_message_containing("Added")


def test_journey_2_borrow_decreases_available_copies(catalog):
    catalog.add_book("Clean Code", ISBN, "R. Martin", 3)
    assert catalog.wait_for_available_copies(ISBN, 3) == 3

    catalog.borrow(ISBN)
    assert catalog.wait_for_available_copies(ISBN, 2) == 2

    catalog.borrow(ISBN)
    assert catalog.wait_for_available_copies(ISBN, 1) == 1
    assert catalog.message_kind() == "success"


def test_journey_3_empty_title_shows_validation_error_and_skips_api(catalog):
    calls_before = catalog.api_call_count()  # the initial GET /books on page load

    catalog.add_book("", ISBN, "R. Martin", 2)

    assert "title is required" in catalog.wait_for_message_containing("title").lower()
    assert catalog.message_kind() == "error"
    assert catalog.api_call_count() == calls_before, "validation must block the API call"
    assert not catalog.has_book(ISBN)


def test_journey_4_cannot_borrow_when_no_copies_left(catalog):
    catalog.add_book("Clean Code", ISBN, "R. Martin", 1)
    catalog.wait_for_available_copies(ISBN, 1)

    catalog.borrow(ISBN)  # takes the last copy
    assert catalog.wait_for_available_copies(ISBN, 0) == 0
    calls_after_first_borrow = catalog.api_call_count()

    catalog.borrow(ISBN)  # nothing left: the UI must refuse

    message = catalog.wait_for_message_containing("no copies available")
    assert "no copies available" in message.lower()
    assert catalog.message_kind() == "error"
    assert catalog.get_available_copies_display(ISBN) == 0
    assert catalog.api_call_count() == calls_after_first_borrow, "blocked in the UI, no API call"


def test_server_side_rejection_is_shown_to_the_user(catalog, live_server):
    """Same page, but another member already took the last copy behind the UI's back."""
    import requests
    catalog.add_book("Clean Code", ISBN, "R. Martin", 1)
    catalog.wait_for_available_copies(ISBN, 1)
    requests.post(f"{live_server.url}/members/other/borrow", json={"isbn": ISBN}, timeout=5)

    catalog.borrow(ISBN)  # UI still shows 1, so it calls the API, which answers 400

    assert "no copies available" in catalog.wait_for_message_containing("no copies").lower()
    assert catalog.message_kind() == "error"
