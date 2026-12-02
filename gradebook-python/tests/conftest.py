import pytest

from src.api.app import create_app


@pytest.fixture
def app():
    """A fresh app (and therefore a fresh in-memory gradebook) for every test."""
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


def make_student(client, name="Ali", roll_no=101):
    resp = client.post("/students", json={"name": name, "roll_no": roll_no})
    assert resp.status_code == 201
    return resp


@pytest.fixture
def add_student(client):
    def _add(name="Ali", roll_no=101):
        return make_student(client, name, roll_no)
    return _add


@pytest.fixture
def add_scores(client):
    def _add(roll_no, *scores):
        for score in scores:
            assert client.post(f"/students/{roll_no}/scores", json={"score": score}).status_code == 201
    return _add
