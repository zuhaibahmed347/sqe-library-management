"""Lab 13 Task 4 - critical user journeys, driven through the StudentPage Page Object.

Run headless (default):    pytest tests/test_ui_journeys.py
Run with a visible window: pytest tests/test_ui_journeys.py --headed
Use Firefox instead:       BROWSER=firefox pytest tests/test_ui_journeys.py
"""
import pytest

pytestmark = pytest.mark.ui


def test_journey_1_add_student_appears_in_table(gradebook):
    gradebook.add_student("Ali", 101)

    row = gradebook.student_row_text(101)

    assert "Ali" in row
    assert "101" in row
    assert gradebook.get_average_display(101) == 0.0
    assert "Added" in gradebook.wait_for_message_containing("Added")


def test_journey_2_average_updates_as_scores_are_added(gradebook):
    gradebook.add_student("Ali", 101)
    gradebook.student_row_text(101)

    gradebook.add_score(101, 80)
    assert gradebook.wait_for_average(101, 80.0) == 80.0

    gradebook.add_score(101, 90)
    assert gradebook.wait_for_average(101, 85.0) == 85.0
    assert gradebook.message_kind() == "success"


def test_journey_3_empty_name_shows_validation_error_and_skips_api(gradebook):
    calls_before = gradebook.api_call_count()  # the initial GET /students on page load

    gradebook.add_student("", 101)

    assert "name is required" in gradebook.wait_for_message_containing("name").lower()
    assert gradebook.message_kind() == "error"
    assert gradebook.api_call_count() == calls_before, "validation must block the API call"
    assert not gradebook.has_student(101)


def test_journey_4_seventh_score_is_blocked_with_a_visible_message(gradebook):
    gradebook.add_student("Ali", 101)
    gradebook.student_row_text(101)
    for n, score in enumerate([10, 20, 30, 40, 50, 60], start=1):
        gradebook.add_score(101, score)
        gradebook.wait_for_message_containing(f"Added score {score}")
    assert gradebook.wait_for_average(101, 35.0) == 35.0
    calls_after_six = gradebook.api_call_count()

    gradebook.add_score(101, 70)  # one too many

    message = gradebook.wait_for_message_containing("limit reached")
    assert "limit reached" in message.lower()
    assert gradebook.message_kind() == "error"
    assert gradebook.get_average_display(101) == 35.0
    assert gradebook.api_call_count() == calls_after_six, "blocked in the UI, no API call"


def test_out_of_range_score_is_rejected_by_the_ui(gradebook):
    gradebook.add_student("Ali", 101)
    gradebook.student_row_text(101)
    calls_before = gradebook.api_call_count()

    gradebook.add_score(101, 101)

    assert "between 0 and 100" in gradebook.wait_for_message_containing("between 0 and 100")
    assert gradebook.api_call_count() == calls_before
    assert gradebook.get_average_display(101) == 0.0


def test_server_side_rejection_is_shown_to_the_user(gradebook, live_server):
    """The UI thinks there is room, but the server already holds 6 scores: it answers 400."""
    import requests
    gradebook.add_student("Ali", 101)
    gradebook.student_row_text(101)
    for score in (10, 20, 30, 40, 50, 60):
        requests.post(f"{live_server.url}/students/101/scores", json={"score": score}, timeout=5)

    gradebook.add_score(101, 70)

    assert "limit" in gradebook.wait_for_message_containing("limit").lower()
    assert gradebook.message_kind() == "error"
