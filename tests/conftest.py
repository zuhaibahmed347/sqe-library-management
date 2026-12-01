import pytest
from src.library import Library, Book


@pytest.fixture(scope="module")
def catalog_data():
    # scope="module": built once per test file. Use it for expensive setup that
    # tests only READ (never modify), like loading data or opening a connection.
    return [
        ("9780132350884", "Clean Code", "R. Martin", 2),
        ("9780135957059", "The Pragmatic Programmer", "D. Thomas", 1),
    ]


@pytest.fixture
def library():
    # scope="function" (the default): a fresh empty Library for every test.
    # Use it for anything tests MUTATE, so tests stay independent of each other.
    return Library()


@pytest.fixture
def populated_library(catalog_data):
    lib = Library()
    for isbn, title, author, copies in catalog_data:
        lib.add_book(Book(isbn, title, author, copies))
    return lib


# --- Lab 12: API test fixtures -------------------------------------------
from src.api.app import create_app  # noqa: E402


@pytest.fixture
def app():
    # A fresh app (and therefore a fresh in-memory Library) for every test.
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


ISBN_1 = "9780132350884"
ISBN_2 = "9780135957059"


def make_book(client, isbn=ISBN_1, title="Clean Code", author="R. Martin", total_copies=1):
    """Helper: create a book through the API and assert it worked."""
    resp = client.post(
        "/books",
        json={"title": title, "isbn": isbn, "author": author, "total_copies": total_copies},
    )
    assert resp.status_code == 201
    return resp


@pytest.fixture
def add_book(client):
    def _add(isbn=ISBN_1, title="Clean Code", author="R. Martin", total_copies=1):
        return make_book(client, isbn, title, author, total_copies)
    return _add
