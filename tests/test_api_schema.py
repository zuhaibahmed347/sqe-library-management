"""Lab 12 Task 5 - schema / contract assertions.

Layer 2 (shape) is asserted in full: exactly these keys with exactly these types,
so a leaked internal field (``copies``, ``times_borrowed``...) fails the build.
"""
from tests.conftest import ISBN_1, ISBN_2

BOOK_SCHEMA = {"title": str, "isbn": str, "author": str, "available_copies": int}


def assert_matches_schema(obj, schema):
    assert isinstance(obj, dict), f"expected an object, got {type(obj).__name__}"
    assert set(obj) == set(schema), f"unexpected/missing keys: {set(obj) ^ set(schema)}"
    for key, expected_type in schema.items():
        value = obj[key]
        assert isinstance(value, expected_type) and not isinstance(value, bool), (
            f"{key!r} should be {expected_type.__name__}, got {type(value).__name__}"
        )


def test_get_books_matches_full_json_schema(client, add_book):
    add_book(ISBN_1, "Clean Code", "R. Martin", 2)
    add_book(ISBN_2, "The Pragmatic Programmer", "D. Thomas", 1)
    client.post("/members/501/borrow", json={"isbn": ISBN_2})

    resp = client.get("/books")

    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert isinstance(body, list) and len(body) == 2
    for book in body:
        assert_matches_schema(book, BOOK_SCHEMA)
        assert book["available_copies"] >= 0


def test_internal_fields_never_leak_from_any_book_endpoint(client, add_book):
    add_book(total_copies=3)
    responses = [
        client.get("/books").get_json()[0],
        client.get(f"/books/{ISBN_1}").get_json(),
        client.post(
            "/books",
            json={"title": "T", "isbn": ISBN_2, "author": "A", "total_copies": 1},
        ).get_json(),
    ]
    for body in responses:
        assert_matches_schema(body, BOOK_SCHEMA)
        assert "copies" not in body and "times_borrowed" not in body


def test_borrow_and_return_responses_match_schema(client, add_book):
    add_book(total_copies=2)
    schema = {"isbn": str, "available_copies": int}
    assert_matches_schema(client.post("/members/501/borrow", json={"isbn": ISBN_1}).get_json(), schema)
    assert_matches_schema(client.post("/members/501/return", json={"isbn": ISBN_1}).get_json(), schema)


def test_fines_response_matches_schema(client, add_book):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    body = client.get("/members/501/fines?days_overdue=3").get_json()
    assert set(body) == {"member_id", "days_overdue", "tier", "amount"}
    assert isinstance(body["member_id"], str)
    assert isinstance(body["days_overdue"], int)
    assert isinstance(body["tier"], str)
    assert isinstance(body["amount"], float)


def test_apps_do_not_share_state(app):
    # Isolation guarantee the whole suite relies on: each create_app() gets a new Library.
    from src.api.app import create_app
    other = create_app({"TESTING": True})
    app.test_client().post(
        "/books", json={"title": "T", "isbn": ISBN_1, "author": "A", "total_copies": 1}
    )
    assert other.test_client().get("/books").get_json() == []
