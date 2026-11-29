"""Tests for Library.total_available_copies.

Covers the empty catalog, a single book, and a multi-book catalog
built from the shared populated_library fixture.
"""

from src.library import Book


def test_total_available_copies_empty_catalog(library):
    """An empty catalog has zero available copies."""
    # Arrange: empty library from fixture. Act + Assert:
    assert library.total_available_copies() == 0


def test_total_available_copies_single_book(library):
    """A single book with 2 copies contributes 2 available copies."""
    # Arrange: add one book with 2 copies
    library.add_book(Book("9780132350884", "Clean Code", "R. Martin", 2))
    # Act + Assert: the total equals the book's copy count
    assert library.total_available_copies() == 2


def test_total_available_copies_multiple_books(populated_library):
    """Available copies are summed across all books in the catalog."""
    # Act + Assert: 2 (Clean Code) + 1 (Pragmatic Programmer) = 3
    assert populated_library.total_available_copies() == 3
