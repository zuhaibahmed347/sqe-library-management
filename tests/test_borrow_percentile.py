"""Tests for the borrow_percentile function.

Covers ranking behavior (top/bottom/middle borrowers), input flexibility
(Member object vs. raw ID), edge cases (single member, missing counts,
tied scores), and error handling (empty library, unknown member,
invalid member type).
"""

import pytest

from src.library import Library, Member, borrow_percentile


def _make_library_with_counts(counts):
    """Helper: build a Library with one Member per key and the given borrow counts."""
    library = Library()
    for member_id in counts:
        library.members[member_id] = Member(member_id, member_id)
    library.borrowed_counts.update(counts)
    return library


def test_borrow_percentile_places_top_borrower_at_100_percent():
    """The member with the highest borrow count ranks at the 100th percentile."""
    # Arrange: three members with distinct borrow counts (1, 3, 5)
    library = _make_library_with_counts({"m1": 1, "m2": 3, "m3": 5})
    # Act + Assert: the top borrower (m3) is at the maximum percentile
    assert borrow_percentile("m3", library) == 100.0


def test_borrow_percentile_low_borrower_is_not_top():
    """The member with the lowest borrow count ranks at the 0th percentile."""
    # Arrange: three members with distinct borrow counts (1, 3, 5)
    library = _make_library_with_counts({"m1": 1, "m2": 3, "m3": 5})
    # Act + Assert: the bottom borrower (m1) is at the minimum percentile
    assert borrow_percentile("m1", library) == 0.0


def test_borrow_percentile_accepts_member_object():
    """The function accepts a Member object, not just a raw member ID string."""
    # Arrange: three members with distinct borrow counts (1, 3, 5)
    library = _make_library_with_counts({"m1": 1, "m2": 3, "m3": 5})
    # Act + Assert: passing the Member object for m2 (middle count) yields 50.0
    assert borrow_percentile(library.members["m2"], library) == 50.0


def test_borrow_percentile_single_member_is_top():
    """A library with only one member always ranks that member at 100."""
    # Arrange: a single registered member with no borrow count
    library = Library()
    library.members["m1"] = Member("m1", "One")
    # Act + Assert: the sole member is trivially the top borrower
    assert borrow_percentile("m1", library) == 100.0


def test_borrow_percentile_empty_library_raises():
    """Computing a percentile on a library with no members raises ValueError."""
    # Act + Assert: an empty library cannot produce a meaningful percentile
    with pytest.raises(ValueError, match="no registered members"):
        borrow_percentile("m1", Library())


def test_borrow_percentile_unknown_member_raises():
    """Looking up a member ID that is not registered raises ValueError."""
    # Arrange: only m1 is registered
    library = Library()
    library.members["m1"] = Member("m1", "One")
    # Act + Assert: querying an unregistered member fails
    with pytest.raises(ValueError, match="Member not found"):
        borrow_percentile("missing", library)


def test_borrow_percentile_invalid_member_type_raises():
    """Passing a non-string, non-Member value (e.g., an int) raises ValueError."""
    # Arrange: a library with one registered member
    library = Library()
    library.members["m1"] = Member("m1", "One")
    # Act + Assert: an integer is neither a Member nor a member ID string
    with pytest.raises(ValueError, match="member ID"):
        borrow_percentile(123, library)


def test_borrow_percentile_members_with_no_count_are_zero():
    """Members absent from borrowed_counts are treated as having 0 borrows."""
    # Arrange: three members, but only m3 has a recorded borrow count
    library = Library()
    for member_id in ("m1", "m2", "m3"):
        library.members[member_id] = Member(member_id, member_id)
    library.borrowed_counts["m3"] = 2
    # Act + Assert: m1 (count 0) is tied for the lowest and ranks at 0.0
    assert borrow_percentile("m1", library) == 0.0


def test_borrow_percentile_equal_scores_rank_against_lower_scores():
    """Tied scores rank above strictly lower scores (strict < comparison)."""
    # Arrange: m1 has 1 borrow; m2 and m3 are tied with 3 each
    library = Library()
    for member_id in ("m1", "m2", "m3"):
        library.members[member_id] = Member(member_id, member_id)
    library.borrowed_counts.update({"m1": 1, "m2": 3, "m3": 3})
    # Act + Assert: m2 ranks above m1 (1 lower count) but not above m3 (tied),
    # giving rank_index=1 of (3-1) members => 50.0
    assert borrow_percentile("m2", library) == 50.0
