"""LibraryHub REST API (Lab 12) - a thin Flask wrapper around ``src.library``.

Run locally from the repository root:

    python -m src.api.app            # http://127.0.0.1:5000
    flask --app src.api.app run      # same thing via the flask CLI

Status codes: 201 on creation, 200 on successful reads/actions, 404 for an
unknown ISBN or member, 400 for a malformed request body or a business-rule
violation (no copies left, 5-book limit, bad query parameter).
Every error body has the shape ``{"error": "<message>"}``.
"""
import os
import time

from flask import Flask, jsonify, request, send_from_directory

from src.library import Book, Library, Member, fine_tier

WEBAPP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "webapp")


def book_to_json(book):
    """Public representation of a book - exactly four keys (the API contract).

    Built explicitly so internal fields (``copies``, ``times_borrowed``) can
    never leak into a response.
    """
    return {
        "title": book.title,
        "isbn": book.isbn,
        "author": book.author,
        "available_copies": book.available_copies,
    }


def error(message, status):
    return jsonify({"error": message}), status


def create_app(config=None):
    """Application factory. Each app gets its own fresh Library (test isolation)."""
    app = Flask(
        __name__,
        template_folder=os.path.join(WEBAPP_DIR, "templates"),
        static_folder=os.path.join(WEBAPP_DIR, "static"),
    )
    app.config.update(
        # Lab 13 Task 3: artificial latency (seconds) on POST /members/<id>/borrow.
        BORROW_DELAY_SECONDS=float(os.environ.get("BORROW_DELAY_SECONDS", "0")),
    )
    if config:
        app.config.update(config)

    library = Library()
    loans = {}  # member_id -> list of ISBNs currently on loan
    app.library = library
    app.loans = loans

    def json_body():
        """Return the JSON object in the request body, or None if it is unusable."""
        body = request.get_json(silent=True)
        return body if isinstance(body, dict) else None

    # ------------------------------------------------------------------ UI
    @app.get("/")
    def index():
        return send_from_directory(os.path.join(WEBAPP_DIR, "templates"), "index.html")

    # --------------------------------------------------------------- books
    @app.post("/books")
    def add_book():
        body = json_body()
        if body is None:
            return error("request body must be a JSON object", 400)
        for field in ("title", "isbn", "author"):
            value = body.get(field)
            if not isinstance(value, str) or not value.strip():
                return error(f"{field} is required", 400)
        copies = body.get("total_copies")
        if not isinstance(copies, int) or isinstance(copies, bool) or copies < 1:
            return error("total_copies must be an integer >= 1", 400)
        try:
            book = Book(body["isbn"], body["title"], body["author"], copies)
        except ValueError as exc:  # e.g. ISBN is not 13 digits
            return error(str(exc), 400)
        try:
            library.add_book(book)
        except ValueError:
            return error(f"Book with ISBN {book.isbn} already exists", 409)
        return jsonify(book_to_json(book)), 201

    @app.get("/books")
    def list_books():
        return jsonify([book_to_json(b) for b in library.books]), 200

    @app.get("/books/<isbn>")
    def get_book(isbn):
        book = find_book(isbn)
        if book is None:
            return error(f"Unknown ISBN: {isbn}", 404)
        return jsonify(book_to_json(book)), 200

    def find_book(isbn):
        return next((b for b in library.books if b.isbn == isbn), None)

    # ------------------------------------------------------------- members
    @app.post("/members/<member_id>/borrow")
    def borrow(member_id):
        body = json_body()
        isbn = body.get("isbn") if body else None
        if not isinstance(isbn, str) or not isbn.strip():
            return error("isbn is required", 400)
        book = find_book(isbn)
        if book is None:
            return error(f"Unknown ISBN: {isbn}", 404)

        delay = app.config["BORROW_DELAY_SECONDS"]
        if delay:
            time.sleep(delay)  # simulated network latency (Lab 13, Task 3)

        if book.available_copies == 0:
            return error("No copies available", 400)
        try:
            library.borrow_book(member_id, isbn)  # enforces the 5-book limit
        except ValueError as exc:
            return error(str(exc), 400)
        book.available_copies -= 1
        book.times_borrowed += 1
        loans.setdefault(member_id, []).append(isbn)
        library.members.setdefault(member_id, Member(member_id, member_id))
        return jsonify({"isbn": isbn, "available_copies": book.available_copies}), 200

    @app.post("/members/<member_id>/return")
    def return_book(member_id):
        body = json_body()
        isbn = body.get("isbn") if body else None
        if not isinstance(isbn, str) or not isbn.strip():
            return error("isbn is required", 400)
        book = find_book(isbn)
        if book is None:
            return error(f"Unknown ISBN: {isbn}", 404)
        if member_id not in library.members:
            return error(f"Unknown member: {member_id}", 404)
        if isbn not in loans.get(member_id, []):
            return error("Book is not on loan to this member", 400)
        loans[member_id].remove(isbn)
        library.borrowed_counts[member_id] -= 1
        book.available_copies += 1
        return jsonify({"isbn": isbn, "available_copies": book.available_copies}), 200

    @app.get("/members/<member_id>/fines")
    def fines(member_id):
        if member_id not in library.members:
            return error(f"Unknown member: {member_id}", 404)
        raw = request.args.get("days_overdue")
        if raw is None:
            return error("days_overdue is required", 400)
        try:
            days = int(raw)
        except ValueError:
            return error("days_overdue must be an integer", 400)
        try:
            tier = fine_tier(days)
        except ValueError as exc:
            return error(str(exc), 400)
        return jsonify({
            "member_id": member_id,
            "days_overdue": days,
            "tier": tier,
            "amount": library.calculate_fine(days),
        }), 200

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
