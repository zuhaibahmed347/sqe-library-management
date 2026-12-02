"""Lab 12 Task 3 - positive-path API tests (status + Content-Type, shape, content)."""


def test_create_student_returns_201_and_student(client):
    resp = client.post("/students", json={"name": "Ali", "roll_no": 101})
    assert resp.status_code == 201                                  # layer 1
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"name", "roll_no", "average"}              # layer 2
    assert body == {"name": "Ali", "roll_no": 101, "average": 0.0}  # layer 3


def test_get_student_returns_the_stored_student(client, add_student):
    add_student("Ali", 101)
    resp = client.get("/students/101")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    assert resp.get_json() == {"name": "Ali", "roll_no": 101, "average": 0.0}


def test_add_score_returns_201_with_new_average(client, add_student):
    add_student()
    resp = client.post("/students/101/scores", json={"score": 80})
    assert resp.status_code == 201
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"roll_no", "score", "average", "count"}
    assert body == {"roll_no": 101, "score": 80, "average": 80.0, "count": 1}


def test_average_is_mean_of_scores(client, add_student, add_scores):
    # The worked example from the lab handout: 80 and 90 -> 85.
    add_student()
    add_scores(101, 80, 90)
    resp = client.get("/students/101/average")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert set(body) == {"roll_no", "average"}
    assert body == {"roll_no": 101, "average": 85.0}


def test_average_is_rounded_to_two_decimals(client, add_student, add_scores):
    add_student()
    add_scores(101, 70, 80, 80)  # 76.666...
    assert client.get("/students/101/average").get_json()["average"] == 76.67


def test_average_of_student_with_no_scores_is_zero(client, add_student):
    add_student()
    resp = client.get("/students/101/average")
    assert resp.status_code == 200
    assert resp.get_json()["average"] == 0.0


def test_float_scores_are_accepted(client, add_student):
    add_student()
    resp = client.post("/students/101/scores", json={"score": 72.5})
    assert resp.status_code == 201
    assert resp.get_json()["average"] == 72.5


def test_list_students_in_insertion_order_with_averages(client, add_student, add_scores):
    add_student("Ali", 101)
    add_student("Sara", 102)
    add_scores(101, 80, 90)
    resp = client.get("/students")
    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    assert resp.get_json() == [
        {"name": "Ali", "roll_no": 101, "average": 85.0},
        {"name": "Sara", "roll_no": 102, "average": 0.0},
    ]


def test_list_students_is_empty_when_none(client):
    resp = client.get("/students")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_students_have_independent_scores(client, add_student, add_scores):
    add_student("Ali", 101)
    add_student("Sara", 102)
    add_scores(101, 100)
    assert client.get("/students/102/average").get_json()["average"] == 0.0
