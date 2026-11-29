"""Tests for rank_books_by_popularity.

Covers the empty catalog, a single book, descending order by borrow
count, and alphabetical (case-insensitive) tie-breaking.
"""

from src.library import Book, Library, rank_books_by_popularity


def make_book(title, times_borrowed):
    """Helper: build a Book with a deterministic ISBN derived from its title.

    The ISBN is generated from the sum of the title's character codes so
    that each distinct title always produces a unique, valid 13-digit ISBN.
    """
    isbn = f"978{sum(map(ord, title)):010d}"
    book = Book(isbn, title, "Author", 1)
    book.times_borrowed = times_borrowed
    return book


def library_with(*books):
    """Helper: build a Library containing the given books."""
    library = Library()
    for book in books:
        library.add_book(book)
    return library


def test_rank_books_empty_catalog_returns_empty_list():
    """An empty catalog ranks to an empty list."""
    # Arrange: a library with no books
    library = Library()
    # Act + Assert: no books means no ranking
    assert rank_books_by_popularity(library) == []


def test_rank_books_single_book_returns_that_book():
    """A catalog with one book returns that book as the sole entry."""
    # Arrange: a library with a single book
    library = Library()
    book = Book("9780132350884", "Clean Code", "R. Martin", 2)
    library.add_book(book)
    # Act + Assert: the ranking contains only that book
    assert rank_books_by_popularity(library) == [book]


def test_rank_books_orders_by_borrow_count_descending():
    """Books are ordered from most-borrowed to least-borrowed."""
    # Arrange: three books with distinct borrow counts (1, 9, 4)
    library = Library()
    low = Book("9780000000001", "Low", "A. Author", 1)
    high = Book("9780000000002", "High", "B. Author", 1)
    mid = Book("9780000000003", "Mid", "C. Author", 1)
    low.times_borrowed = 1
    high.times_borrowed = 9
    mid.times_borrowed = 4
    for book in (low, high, mid):
        library.add_book(book)
    # Act + Assert: descending order by times_borrowed
    assert rank_books_by_popularity(library) == [high, mid, low]


def test_rank_books_tie_broken_alphabetically_by_title():
    """Books with equal borrow counts are ordered alphabetically by title."""
    # Arrange: two books tied at 5 borrows, titles 'Zebra' and 'Apple'
    zebra = make_book("Zebra", 5)
    apple = make_book("Apple", 5)
    # Act + Assert: 'Apple' sorts before 'Zebra'
    assert rank_books_by_popularity(library_with(zebra, apple)) == [apple, zebra]


def test_rank_books_tie_break_is_case_insensitive():
    """Alphabetical tie-breaking ignores letter casing."""
    # Arrange: two books tied at 5 borrows, titles 'alpha' and 'Beta'
    lower = make_book("alpha", 5)
    upper = make_book("Beta", 5)
    # Act + Assert: casefold comparison puts 'alpha' before 'Beta'
    assert rank_books_by_popularity(library_with(lower, upper)) == [lower, upper]
