"""Lab 12 Task 4 - negative and boundary API tests (EP + BVA over HTTP)."""
import pytest


def assert_error(resp, status, contains=None):
    assert resp.status_code == status
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"error"}
    assert isinstance(body["error"], str) and body["error"]
    if contains:
        assert contains.lower() in body["error"].lower()


# ---- unknown student (EP invalid class) ---------------------------------
def test_get_unknown_student_returns_404(client):
    assert_error(client.get("/students/999"), 404, "999")


def test_add_score_to_unknown_student_returns_404(client):
    assert_error(client.post("/students/999/scores", json={"score": 50}), 404)


def test_average_of_unknown_student_returns_404(client):
    assert_error(client.get("/students/999/average"), 404)


# ---- POST /students validation ------------------------------------------
def test_create_student_missing_name_returns_400_naming_the_field(client):
    assert_error(client.post("/students", json={"roll_no": 101}), 400, "name")


@pytest.mark.parametrize("name", ["", "   ", None, 5, ["Ali"]])
def test_create_student_invalid_name_returns_400(client, name):
    assert_error(client.post("/students", json={"name": name, "roll_no": 101}), 400, "name")


def test_create_student_missing_roll_no_returns_400(client):
    assert_error(client.post("/students", json={"name": "Ali"}), 400, "roll_no")


@pytest.mark.parametrize("roll_no", ["abc", "101", 1.5, None, True, [1]])
def test_create_student_roll_no_wrong_type_returns_400(client, roll_no):
    assert_error(client.post("/students", json={"name": "Ali", "roll_no": roll_no}), 400, "roll_no")


@pytest.mark.parametrize("roll_no, status", [(-1, 400), (0, 400), (1, 201), (2, 201)])
def test_create_student_roll_no_boundary(client, roll_no, status):
    assert client.post("/students", json={"name": "Ali", "roll_no": roll_no}).status_code == status


def test_create_duplicate_roll_no_returns_409(client, add_student):
    add_student("Ali", 101)
    assert_error(client.post("/students", json={"name": "Other", "roll_no": 101}), 409, "already exists")
    assert len(client.get("/students").get_json()) == 1


# ---- score range (BVA: -1, 0, 100, 101) ----------------------------------
@pytest.mark.parametrize(
    "score, status",
    [(-1, 400), (0, 201), (1, 201), (99, 201), (100, 201), (101, 400)],
)
def test_score_range_boundaries(client, add_student, score, status):
    add_student()
    assert client.post("/students/101/scores", json={"score": score}).status_code == status


def test_rejected_score_does_not_change_the_average(client, add_student, add_scores):
    add_student()
    add_scores(101, 80)
    assert_error(client.post("/students/101/scores", json={"score": 101}), 400, "between 0 and 100")
    assert client.get("/students/101/average").get_json()["average"] == 80.0


@pytest.mark.parametrize("score", ["ninety", "90", None, True, False, [90], {"v": 90}])
def test_score_wrong_type_returns_400(client, add_student, score):
    add_student()
    assert_error(client.post("/students/101/scores", json={"score": score}), 400, "score")


def test_score_missing_returns_400(client, add_student):
    add_student()
    assert_error(client.post("/students/101/scores", json={}), 400, "score")


# ---- 6-score limit (BVA on the Lab 5 limit) -----------------------------
def test_sixth_score_is_allowed_and_seventh_is_rejected(client, add_student, add_scores):
    add_student()
    add_scores(101, 10, 20, 30, 40, 50)                       # five scores
    resp = client.post("/students/101/scores", json={"score": 60})
    assert resp.status_code == 201 and resp.get_json()["count"] == 6   # boundary: last allowed
    assert_error(client.post("/students/101/scores", json={"score": 70}), 400, "limit")
    assert client.get("/students/101/average").get_json()["average"] == 35.0  # 7th not stored


def test_score_limit_is_per_student(client, add_student, add_scores):
    add_student("Ali", 101)
    add_student("Sara", 102)
    add_scores(101, 1, 2, 3, 4, 5, 6)
    assert client.post("/students/102/scores", json={"score": 50}).status_code == 201


# ---- robustness ----------------------------------------------------------
def test_malformed_json_returns_400(client):
    assert_error(client.post("/students", data="{bad json", content_type="application/json"), 400)


def test_text_plain_body_returns_400(client):
    assert_error(client.post("/students", data='{"name": "Ali"}', content_type="text/plain"), 400)


def test_json_array_body_returns_400(client):
    assert_error(client.post("/students", json=[1, 2]), 400)


def test_score_body_that_is_not_an_object_returns_400(client, add_student):
    add_student()
    assert_error(client.post("/students/101/scores", json=[80]), 400)


def test_non_numeric_student_id_in_url_is_404(client):
    assert client.get("/students/abc").status_code == 404
