"""GradeBook REST API (Lab 12) - a thin Flask wrapper around ``src.gradebook``.

Run from the repository root:

    python -m src.api.app            # http://127.0.0.1:5000

Status codes: 201 on creation, 200 on successful reads, 404 for an unknown
student, 409 for a duplicate roll number, 400 for a malformed body or an invalid
score. Every error body has the shape ``{"error": "<message>"}``.
"""
import os
import time

from flask import Flask, jsonify, request, send_from_directory

from src.gradebook.gradebook import Student

MAX_SCORES = 6  # the Lab 5 limit
WEBAPP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "webapp")


def student_to_json(student):
    """Public representation - exactly name, roll_no, average (no internal fields)."""
    return {
        "name": student.name,
        "roll_no": student.student_id,
        "average": student.average(),
    }


def error(message, status):
    return jsonify({"error": message}), status


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def create_app(config=None):
    """Application factory: every app gets its own empty in-memory gradebook."""
    app = Flask(
        __name__,
        template_folder=os.path.join(WEBAPP_DIR, "templates"),
        static_folder=os.path.join(WEBAPP_DIR, "static"),
    )
    app.config.update(
        # Lab 13 Task 3: artificial latency (seconds) on POST /students/<id>/scores.
        SCORE_DELAY_SECONDS=float(os.environ.get("SCORE_DELAY_SECONDS", "0")),
    )
    if config:
        app.config.update(config)

    students = {}  # roll_no -> Student
    app.students = students

    def json_body():
        body = request.get_json(silent=True)
        return body if isinstance(body, dict) else None

    @app.get("/")
    def index():
        return send_from_directory(os.path.join(WEBAPP_DIR, "templates"), "index.html")

    @app.post("/students")
    def create_student():
        body = json_body()
        if body is None:
            return error("request body must be a JSON object", 400)
        name = body.get("name")
        if not isinstance(name, str) or not name.strip():
            return error("name is required", 400)
        roll_no = body.get("roll_no")
        if not is_int(roll_no) or roll_no < 1:
            return error("roll_no must be a positive integer", 400)
        if roll_no in students:
            return error(f"Student with roll_no {roll_no} already exists", 409)
        student = Student(name.strip(), roll_no, [])
        students[roll_no] = student
        return jsonify(student_to_json(student)), 201

    @app.get("/students")
    def list_students():
        return jsonify([student_to_json(s) for s in students.values()]), 200

    @app.get("/students/<int:roll_no>")
    def get_student(roll_no):
        student = students.get(roll_no)
        if student is None:
            return error(f"Unknown student: {roll_no}", 404)
        return jsonify(student_to_json(student)), 200

    @app.post("/students/<int:roll_no>/scores")
    def add_score(roll_no):
        student = students.get(roll_no)
        if student is None:
            return error(f"Unknown student: {roll_no}", 404)
        body = json_body()
        if body is None:
            return error("request body must be a JSON object", 400)
        score = body.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            return error("score is required and must be a number", 400)

        delay = app.config["SCORE_DELAY_SECONDS"]
        if delay:
            time.sleep(delay)  # simulated network latency (Lab 13, Task 3)

        if len(student.scores) >= MAX_SCORES:
            return error(f"limit of {MAX_SCORES} scores reached", 400)
        try:
            student.add_score(score)  # enforces 0 <= score <= 100
        except ValueError as exc:
            return error(str(exc), 400)
        return jsonify({
            "roll_no": roll_no,
            "score": score,
            "average": student.average(),
            "count": len(student.scores),
        }), 201

    @app.get("/students/<int:roll_no>/average")
    def get_average(roll_no):
        student = students.get(roll_no)
        if student is None:
            return error(f"Unknown student: {roll_no}", 404)
        return jsonify({"roll_no": roll_no, "average": student.average()}), 200

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
