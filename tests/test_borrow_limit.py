"""Boundary tests for the 5-book borrow limit in Library.borrow_book.

Covers the three key boundary conditions:
- 4 books borrowed: the 5th borrow is still allowed.
- 5 books borrowed: the limit is reached, further borrows are blocked.
- 6 books borrowed: over the limit, further borrows are blocked.
"""

import pytest


def test_borrow_at_four_books_succeeds(library):
    """A member with 4 borrowed books can still borrow a 5th."""
    # Arrange: member has already borrowed 4 books (one slot remaining)
    library.borrowed_counts["m1"] = 4
    # Act + Assert: the 5th borrow succeeds and the count reaches the limit
    assert library.borrow_book("m1", "1234567890123") is True
    assert library.borrowed_counts["m1"] == 5


def test_borrow_at_five_books_blocked(library):
    """A member who has reached the 5-book limit cannot borrow more."""
    # Arrange: member is exactly at the limit
    library.borrowed_counts["m1"] = 5
    # Act + Assert: the borrow is rejected with ValueError
    with pytest.raises(ValueError):
        library.borrow_book("m1", "1234567890123")


def test_borrow_at_six_books_blocked(library):
    """A member already over the limit cannot borrow more."""
    # Arrange: member is past the limit (e.g., limit was raised mid-session)
    library.borrowed_counts["m1"] = 6
    # Act + Assert: the borrow is rejected with ValueError
    with pytest.raises(ValueError):
        library.borrow_book("m1", "1234567890123")
