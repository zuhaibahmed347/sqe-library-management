"""Regression tests for the ISBN validation bug in Book construction.

Verifies that non-numeric, empty, and wrong-length ISBN strings are
all rejected with ValueError.
"""

import pytest

from src.library import Book


@pytest.fixture
def book_details():
    """A valid (isbn, title, author, copies) tuple; the ISBN is swapped per case."""
    return ("9780132350884", "Clean Code", "R. Martin", 2)


@pytest.mark.parametrize("isbn", ["abc", "", "978013235088"])
def test_book_rejects_invalid_isbn(book_details, isbn):
    """Book raises ValueError for non-numeric, empty, or 12-digit ISBNs."""
    # Act + Assert: each invalid ISBN variant is rejected at construction time
    with pytest.raises(ValueError):
        Book(isbn, *book_details[1:])
