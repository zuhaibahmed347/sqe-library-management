"""Tests for previously uncovered code paths (coverage gap closure).

Covers: duplicate ISBN rejection, empty borrow-count handling, fine
calculation edge cases, Member attribute storage, and non-string ISBN
rejection.
"""

import pytest

from src.library import Book, Library, Member, validate_isbn


def test_add_book_rejects_duplicate_isbn(library):
    """Adding a second book with an existing ISBN raises ValueError."""
    # Arrange: add a book to the catalog
    book = Book("9780132350884", "Clean Code", "R. Martin", 2)
    library.add_book(book)
    # Act + Assert: re-adding the same ISBN (even with different metadata) fails
    with pytest.raises(ValueError, match="already exists"):
        library.add_book(Book(book.isbn, "Another title", "Another author", 1))


def test_get_most_popular_book_returns_none_for_empty_counts(library):
    """An empty borrow-count mapping yields None (no popular book)."""
    # Act + Assert: no data means no result
    assert library.get_most_popular_book({}) is None


def test_get_most_popular_book_returns_isbn_with_highest_count(library):
    """The ISBN with the highest borrow count is returned."""
    # Arrange: two books with different borrow counts
    counts = {"9780132350884": 2, "9780135957059": 5}
    # Act + Assert: the more-borrowed ISBN wins
    assert library.get_most_popular_book(counts) == "9780135957059"


@pytest.mark.parametrize(
    "days_late, expected",
    [(-1, 0.0), (3, 1.5)],
)
def test_calculate_fine_handles_negative_and_positive_days(library, days_late, expected):
    """Negative days yield no fine; positive days yield $0.50/day."""
    # Act + Assert: -1 day (early return) => 0.0; 3 days late => 3 * 0.5 = 1.5
    assert library.calculate_fine(days_late) == expected


def test_member_stores_identity_and_name():
    """Member correctly stores its member_id and name attributes."""
    # Act: create a member
    member = Member("m1", "Ada Lovelace")
    # Assert: both attributes are preserved
    assert member.member_id == "m1"
    assert member.name == "Ada Lovelace"


def test_validate_isbn_rejects_non_string_values():
    """validate_isbn rejects non-string input (e.g., an integer)."""
    # Act + Assert: an int ISBN fails the type check
    with pytest.raises(ValueError, match="must be a string"):
        validate_isbn(9780132350884)
