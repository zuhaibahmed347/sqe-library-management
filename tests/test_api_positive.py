"""Lab 12 Task 3 - positive-path API tests.

Every test asserts all three layers: (1) status code + Content-Type,
(2) response shape, (3) response content.
"""
from tests.conftest import ISBN_1


def test_add_book_returns_201_and_book(client):
    resp = client.post(
        "/books",
        json={"title": "Clean Code", "isbn": ISBN_1, "author": "R. Martin", "total_copies": 2},
    )
    assert resp.status_code == 201                                   # layer 1
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"title", "isbn", "author", "available_copies"}  # layer 2
    assert body == {                                                 # layer 3
        "title": "Clean Code",
        "isbn": ISBN_1,
        "author": "R. Martin",
        "available_copies": 2,
    }


def test_get_book_returns_the_stored_book(client, add_book):
    add_book(total_copies=3)
    resp = client.get(f"/books/{ISBN_1}")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"title", "isbn", "author", "available_copies"}
    assert body == {"title": "Clean Code", "isbn": ISBN_1, "author": "R. Martin", "available_copies": 3}


def test_list_books_returns_all_books_in_insertion_order(client, add_book):
    add_book(ISBN_1, "Clean Code")
    add_book("9780135957059", "The Pragmatic Programmer", "D. Thomas", 2)
    resp = client.get("/books")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert isinstance(body, list) and len(body) == 2
    assert [b["isbn"] for b in body] == [ISBN_1, "9780135957059"]
    assert [b["title"] for b in body] == ["Clean Code", "The Pragmatic Programmer"]


def test_list_books_is_empty_list_when_no_books(client):
    resp = client.get("/books")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_borrow_book_when_available(client, add_book):
    # The worked example from the lab handout.
    add_book(total_copies=1)
    resp = client.post("/members/501/borrow", json={"isbn": ISBN_1})
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"isbn", "available_copies"}
    assert body == {"isbn": ISBN_1, "available_copies": 0}


def test_borrow_is_reflected_in_get_book(client, add_book):
    add_book(total_copies=2)
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    assert client.get(f"/books/{ISBN_1}").get_json()["available_copies"] == 1


def test_return_book_restores_available_copy(client, add_book):
    add_book(total_copies=1)
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    resp = client.post("/members/501/return", json={"isbn": ISBN_1})
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"isbn", "available_copies"}
    assert body == {"isbn": ISBN_1, "available_copies": 1}


def test_fines_endpoint_returns_tier_and_amount(client, add_book):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    resp = client.get("/members/501/fines?days_overdue=15")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"member_id", "days_overdue", "tier", "amount"}
    assert body == {"member_id": "501", "days_overdue": 15, "tier": "High", "amount": 7.5}
