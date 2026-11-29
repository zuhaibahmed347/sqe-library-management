"""Regression tests for previously reported bugs.

Covers two bug fixes:
1. Book must reject negative, float, and string copy counts.
2. search_by_title must match titles case-insensitively.
"""

import pytest

from src.library import Book, Library


@pytest.fixture
def book_details():
    """Shared valid (isbn, title, author) tuple used across copy-count tests."""
    return ("9780132350884", "Clean Code", "R. Martin")


@pytest.mark.parametrize("copies", [-1, 1.5, "two"])
def test_book_rejects_negative_and_non_integer_copies(book_details, copies):
    """Book raises ValueError for negative, float, or non-numeric copy counts."""
    # Act + Assert: each invalid copy count is rejected at construction time
    with pytest.raises(ValueError):
        Book(*book_details, copies)


@pytest.mark.parametrize("copies", [0, 2])
def test_book_accepts_zero_and_positive_integer_copies(book_details, copies):
    """Book accepts zero and positive integer copy counts without error."""
    # Act: construct a Book with a valid copy count
    book = Book(*book_details, copies)
    # Assert: the stored copy count matches the input
    assert book.copies == copies


@pytest.fixture
def library_with_book():
    """A Library containing a single 'Clean Code' book, paired with the book."""
    library = Library()
    book = Book("9780132350884", "Clean Code", "R. Martin", 2)
    library.add_book(book)
    return library, book


@pytest.mark.parametrize("query", ["clean code", "CLEAN CODE"])
def test_search_by_title_is_case_insensitive(library_with_book, query):
    """search_by_title matches regardless of the query's letter casing."""
    library, book = library_with_book
    # Act + Assert: lowercase and uppercase queries both find the book
    assert library.search_by_title(query) == [book]
