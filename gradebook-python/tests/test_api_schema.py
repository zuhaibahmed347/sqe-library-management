"""Lab 12 Task 5 - schema / contract assertions (exact keys, exact types)."""

STUDENT_SCHEMA = {"name": str, "roll_no": int, "average": float}


def assert_matches_schema(obj, schema):
    assert isinstance(obj, dict), f"expected an object, got {type(obj).__name__}"
    assert set(obj) == set(schema), f"unexpected/missing keys: {set(obj) ^ set(schema)}"
    for key, expected in schema.items():
        value = obj[key]
        assert isinstance(value, expected) and not isinstance(value, bool), (
            f"{key!r} should be {expected.__name__}, got {type(value).__name__}"
        )


def test_get_students_matches_full_json_schema(client, add_student, add_scores):
    add_student("Ali", 101)
    add_student("Sara", 102)
    add_scores(101, 80, 90)

    resp = client.get("/students")

    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert isinstance(body, list) and len(body) == 2
    for student in body:
        assert_matches_schema(student, STUDENT_SCHEMA)
        assert 0 <= student["average"] <= 100


def test_raw_scores_never_leak_from_any_student_endpoint(client, add_student, add_scores):
    add_student()
    add_scores(101, 80, 90)
    bodies = [
        client.get("/students").get_json()[0],
        client.get("/students/101").get_json(),
        client.post("/students", json={"name": "Sara", "roll_no": 102}).get_json(),
    ]
    for body in bodies:
        assert_matches_schema(body, STUDENT_SCHEMA)
        assert "scores" not in body and "student_id" not in body


def test_add_score_response_matches_schema(client, add_student):
    add_student()
    body = client.post("/students/101/scores", json={"score": 80}).get_json()
    assert set(body) == {"roll_no", "score", "average", "count"}
    assert isinstance(body["roll_no"], int)
    assert isinstance(body["score"], int)
    assert isinstance(body["average"], float)
    assert isinstance(body["count"], int)


def test_average_response_matches_schema(client, add_student):
    add_student()
    body = client.get("/students/101/average").get_json()
    assert set(body) == {"roll_no", "average"}
    assert isinstance(body["roll_no"], int) and isinstance(body["average"], float)


def test_apps_do_not_share_state(app):
    from src.api.app import create_app
    other = create_app({"TESTING": True})
    app.test_client().post("/students", json={"name": "Ali", "roll_no": 101})
    assert other.test_client().get("/students").get_json() == []
