"""Lab 12 Task 4 - negative and boundary API tests (Labs 5-6 thinking applied to HTTP)."""
import pytest

from tests.conftest import ISBN_1, ISBN_2


def assert_error(resp, status, contains=None):
    assert resp.status_code == status
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"error"}
    assert isinstance(body["error"], str) and body["error"]
    if contains:
        assert contains.lower() in body["error"].lower()


# ---- N1: unknown ISBN (EP invalid class) --------------------------------
def test_get_unknown_isbn_returns_404(client):
    assert_error(client.get("/books/0000000000000"), 404, "0000000000000")


def test_borrow_unknown_isbn_returns_404(client):
    assert_error(client.post("/members/501/borrow", json={"isbn": "0000000000000"}), 404)


def test_return_unknown_isbn_returns_404(client):
    assert_error(client.post("/members/501/return", json={"isbn": "0000000000000"}), 404)


# ---- N2: zero available copies (state-based) ----------------------------
def test_borrow_with_zero_available_copies_returns_400(client, add_book):
    add_book(total_copies=1)
    client.post("/members/501/borrow", json={"isbn": ISBN_1})  # takes the last copy
    assert_error(client.post("/members/502/borrow", json={"isbn": ISBN_1}), 400, "no copies")


# ---- N3: missing / invalid fields on POST /books (EP) -------------------
@pytest.mark.parametrize("missing", ["title", "isbn", "author"])
def test_add_book_missing_field_returns_400_naming_the_field(client, missing):
    payload = {"title": "Clean Code", "isbn": ISBN_1, "author": "R. Martin", "total_copies": 1}
    del payload[missing]
    assert_error(client.post("/books", json=payload), 400, missing)


def test_add_book_blank_title_returns_400(client):
    resp = client.post("/books", json={"title": "  ", "isbn": ISBN_1, "author": "A", "total_copies": 1})
    assert_error(resp, 400, "title")


@pytest.mark.parametrize("bad_isbn", ["123", "97801323508ab", "", "97801323508841"])
def test_add_book_invalid_isbn_returns_400(client, bad_isbn):
    resp = client.post("/books", json={"title": "T", "isbn": bad_isbn, "author": "A", "total_copies": 1})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


# ---- N4: total_copies lower boundary (BVA) ------------------------------
@pytest.mark.parametrize(
    "copies, status",
    [(-1, 400), (0, 400), (1, 201), (2, 201)],
)
def test_add_book_total_copies_boundary(client, copies, status):
    resp = client.post(
        "/books", json={"title": "T", "isbn": ISBN_1, "author": "A", "total_copies": copies}
    )
    assert resp.status_code == status


@pytest.mark.parametrize("bad", ["two", 1.5, None, True, [1]])
def test_add_book_total_copies_wrong_type_returns_400(client, bad):
    resp = client.post(
        "/books", json={"title": "T", "isbn": ISBN_1, "author": "A", "total_copies": bad}
    )
    assert_error(resp, 400, "total_copies")


# ---- N5: duplicate ISBN (conflict) --------------------------------------
def test_add_duplicate_isbn_returns_409(client, add_book):
    add_book()
    resp = client.post(
        "/books", json={"title": "Other", "isbn": ISBN_1, "author": "X", "total_copies": 1}
    )
    assert_error(resp, 409, "already exists")


# ---- N6: 5-book borrow limit (BVA on the Lab 5 limit) -------------------
def test_sixth_borrow_for_member_at_limit_returns_400(client, add_book):
    isbns = [f"97800000000{n:02d}" for n in range(6)]
    for n, isbn in enumerate(isbns):
        add_book(isbn, f"Book {n}", "Author", 1)
    for isbn in isbns[:5]:
        assert client.post("/members/m1/borrow", json={"isbn": isbn}).status_code == 200
    assert_error(client.post("/members/m1/borrow", json={"isbn": isbns[5]}), 400, "limit")
    # the rejected borrow must not consume a copy
    assert client.get(f"/books/{isbns[5]}").get_json()["available_copies"] == 1


def test_returning_a_book_frees_a_slot_under_the_limit(client, add_book):
    isbns = [f"97800000000{n:02d}" for n in range(6)]
    for n, isbn in enumerate(isbns):
        add_book(isbn, f"Book {n}", "Author", 1)
    for isbn in isbns[:5]:
        client.post("/members/m1/borrow", json={"isbn": isbn})
    client.post("/members/m1/return", json={"isbn": isbns[0]})
    assert client.post("/members/m1/borrow", json={"isbn": isbns[5]}).status_code == 200


def test_loan_limit_is_per_member(client, add_book):
    isbns = [f"97800000000{n:02d}" for n in range(6)]
    for n, isbn in enumerate(isbns):
        add_book(isbn, f"Book {n}", "Author", 2)
    for isbn in isbns[:5]:
        client.post("/members/m1/borrow", json={"isbn": isbn})
    assert client.post("/members/m2/borrow", json={"isbn": isbns[0]}).status_code == 200


# ---- N7: return something that is not on loan ---------------------------
def test_return_book_not_on_loan_returns_400(client, add_book):
    add_book(ISBN_1)
    add_book(ISBN_2, "Other", "X", 1)
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    assert_error(client.post("/members/501/return", json={"isbn": ISBN_2}), 400, "not on loan")


def test_return_by_member_who_never_borrowed_returns_404(client, add_book):
    add_book()
    assert_error(client.post("/members/ghost/return", json={"isbn": ISBN_1}), 404, "member")


def test_double_return_returns_400_and_does_not_inflate_stock(client, add_book):
    add_book(total_copies=1)
    client.post("/members/501/borrow", json={"isbn": ISBN_1})
    client.post("/members/501/return", json={"isbn": ISBN_1})
    assert client.post("/members/501/return", json={"isbn": ISBN_1}).status_code == 400
    assert client.get(f"/books/{ISBN_1}").get_json()["available_copies"] == 1


# ---- N8: robustness ------------------------------------------------------
def test_malformed_json_returns_400(client):
    resp = client.post("/books", data="{bad json", content_type="application/json")
    assert_error(resp, 400)


def test_text_plain_body_is_rejected_with_400(client):
    resp = client.post("/books", data='{"title": "T"}', content_type="text/plain")
    assert_error(resp, 400)


def test_json_array_body_is_rejected_with_400(client):
    assert_error(client.post("/books", json=[1, 2, 3]), 400)


@pytest.mark.parametrize("payload", [{}, {"isbn": ""}, {"isbn": "   "}, {"isbn": 123}])
def test_borrow_and_return_require_a_valid_isbn(client, payload):
    assert_error(client.post("/members/501/borrow", json=payload), 400, "isbn")
    assert_error(client.post("/members/501/return", json=payload), 400, "isbn")


# ---- N9: fine tier boundaries (BVA, Lab 6 tiers) ------------------------
@pytest.fixture
def known_member(client, add_book):
    add_book()
    client.post("/members/7/borrow", json={"isbn": ISBN_1})


@pytest.mark.parametrize(
    "days, tier",
    [(0, "None"), (1, "Low"), (7, "Low"), (8, "Medium"), (14, "Medium"),
     (15, "High"), (30, "High"), (31, "Severe")],
)
def test_fine_tier_boundaries(client, known_member, days, tier):
    resp = client.get(f"/members/7/fines?days_overdue={days}")
    assert resp.status_code == 200
    assert resp.get_json()["tier"] == tier
    assert resp.get_json()["amount"] == days * 0.5


@pytest.mark.parametrize("raw", ["-1", "abc", "1.5", ""])
def test_fines_with_invalid_days_returns_400(client, known_member, raw):
    assert_error(client.get(f"/members/7/fines?days_overdue={raw}"), 400, "days_overdue")


def test_fines_without_days_param_returns_400(client, known_member):
    assert_error(client.get("/members/7/fines"), 400, "days_overdue")


def test_fines_for_unknown_member_returns_404(client):
    assert_error(client.get("/members/nobody/fines?days_overdue=3"), 404, "member")
