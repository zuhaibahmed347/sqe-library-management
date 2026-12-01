# Lab 12 - API Exploration Notes (LibraryHub)

Manual exploration done **before** automating (Task 2). Every endpoint was exercised at least once, including deliberately invalid requests (missing field, wrong type, bad ISBN, negative value, malformed JSON). These notes are the informal test design for `tests/test_api_*.py`.

Start the server from the repo root: `python -m src.api.app` (listens on `http://127.0.0.1:5000`). Requests below were sent in order against a fresh server, so state carries from one step to the next. On Windows PowerShell use `curl.exe` and escape the quotes (or use Postman).

## Summary

| # | Request | Status | Notes |
|---|---|---|---|
| 1 | `POST /books` | 201 | created |
| 2 | `POST /books` | 400 | missing field -> 400 with field name |
| 3 | `POST /books` | 400 | wrong type -> 400 |
| 4 | `POST /books` | 400 | Library validation reused |
| 5 | `POST /books` | 409 | duplicate -> 409 |
| 6 | `GET /books/9780132350884` | 200 |  |
| 7 | `GET /books/0000000000000` | 404 | 404 + error body |
| 8 | `GET /books` | 200 |  |
| 9 | `POST /members/501/borrow` | 200 |  |
| 10 | `POST /members/502/borrow` | 400 | state-based 400 |
| 11 | `POST /members/501/borrow` | 400 | missing field |
| 12 | `POST /members/501/borrow` | 404 | 404 beats availability check |
| 13 | `POST /members/501/return` | 200 |  |
| 14 | `POST /members/501/return` | 400 | member known, book not on loan |
| 15 | `GET /members/501/fines?days_overdue=15` | 200 | 0.5 per day = 7.5 |
| 16 | `GET /members/501/fines?days_overdue=-1` | 400 | negative -> 400 |
| 17 | `GET /members/501/fines?days_overdue=abc` | 400 | non-integer -> 400 |
| 18 | `GET /members/501/fines` | 400 | missing param -> 400 |
| 19 | `GET /members/999/fines?days_overdue=3` | 404 | member never borrowed -> 404 |
| 20 | `POST /books` | 400 | non-JSON body -> 400 |

## Request / response pairs

### 1. Add a book (valid)

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{"title": "Clean Code", "isbn": "9780132350884", "author": "R. Martin", "total_copies": 1}'
```
- **Status:** 201
- **Content-Type:** `application/json`
- **Body:** `{"author": "R. Martin", "available_copies": 1, "isbn": "9780132350884", "title": "Clean Code"}`

### 2. Add a book - missing title (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{"isbn": "9780135957059", "author": "D. Thomas", "total_copies": 2}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "title is required"}`

### 3. Add a book - wrong type: total_copies is a string (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{"title": "X", "isbn": "9780135957059", "author": "D. Thomas", "total_copies": "two"}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "total_copies must be an integer >= 1"}`

### 4. Add a book - ISBN is not 13 digits (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{"title": "X", "isbn": "123", "author": "A", "total_copies": 1}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "ISBN must be exactly 13 digits"}`

### 5. Add a book - duplicate ISBN

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{"title": "Clean Code", "isbn": "9780132350884", "author": "R. Martin", "total_copies": 1}'
```
- **Status:** 409
- **Content-Type:** `application/json`
- **Body:** `{"error": "Book with ISBN 9780132350884 already exists"}`

### 6. Get a book

```bash
curl -i "http://127.0.0.1:5000/books/9780132350884"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"author": "R. Martin", "available_copies": 1, "isbn": "9780132350884", "title": "Clean Code"}`

### 7. Get a book - unknown ISBN

```bash
curl -i "http://127.0.0.1:5000/books/0000000000000"
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown ISBN: 0000000000000"}`

### 8. List all books

```bash
curl -i "http://127.0.0.1:5000/books"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `[{"author": "R. Martin", "available_copies": 1, "isbn": "9780132350884", "title": "Clean Code"}]`

### 9. Borrow - copy available

```bash
curl -i -X POST "http://127.0.0.1:5000/members/501/borrow" -H "Content-Type: application/json" -d '{"isbn": "9780132350884"}'
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"available_copies": 0, "isbn": "9780132350884"}`

### 10. Borrow - no copies left

```bash
curl -i -X POST "http://127.0.0.1:5000/members/502/borrow" -H "Content-Type: application/json" -d '{"isbn": "9780132350884"}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "No copies available"}`

### 11. Borrow - isbn missing (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/members/501/borrow" -H "Content-Type: application/json" -d '{}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "isbn is required"}`

### 12. Borrow - unknown ISBN

```bash
curl -i -X POST "http://127.0.0.1:5000/members/501/borrow" -H "Content-Type: application/json" -d '{"isbn": "0000000000000"}'
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown ISBN: 0000000000000"}`

### 13. Return a borrowed book

```bash
curl -i -X POST "http://127.0.0.1:5000/members/501/return" -H "Content-Type: application/json" -d '{"isbn": "9780132350884"}'
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"available_copies": 1, "isbn": "9780132350884"}`

### 14. Return a book that is not on loan

```bash
curl -i -X POST "http://127.0.0.1:5000/members/501/return" -H "Content-Type: application/json" -d '{"isbn": "9780132350884"}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "Book is not on loan to this member"}`

### 15. Fines - 15 days overdue

```bash
curl -i "http://127.0.0.1:5000/members/501/fines?days_overdue=15"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"amount": 7.5, "days_overdue": 15, "member_id": "501", "tier": "High"}`

### 16. Fines - negative days (invalid)

```bash
curl -i "http://127.0.0.1:5000/members/501/fines?days_overdue=-1"
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "days_overdue cannot be negative"}`

### 17. Fines - wrong type: days_overdue=abc (invalid)

```bash
curl -i "http://127.0.0.1:5000/members/501/fines?days_overdue=abc"
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "days_overdue must be an integer"}`

### 18. Fines - days_overdue missing (invalid)

```bash
curl -i "http://127.0.0.1:5000/members/501/fines"
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "days_overdue is required"}`

### 19. Fines - unknown member

```bash
curl -i "http://127.0.0.1:5000/members/999/fines?days_overdue=3"
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown member: 999"}`

### 20. Malformed JSON body (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/books" -H "Content-Type: application/json" -d '{bad json'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "request body must be a JSON object"}`

## Observations (things that surprised me)

1. **`Library.borrow_book` is not enough on its own.** It only counts loans per member: it never checks that the ISBN exists, never checks `available_copies`, and never decrements stock. The API layer therefore performs the 404 (unknown ISBN) and 400 (no copies) checks itself, calls `borrow_book` for the 5-book rule, then decrements `available_copies`. Worth a follow-up in the domain model - for example, a `Library.borrow_book` that owns these rules - so the domain layer cannot be bypassed by other callers.
2. **Check order matters.** An unknown ISBN returns 404 even if the member is also at the loan limit (step 12): resource existence is checked before business rules.
3. **Members are created implicitly on first borrow.** `GET /members/<id>/fines` and `POST /members/<id>/return` return 404 for a member who has never borrowed (step 19). Documented design choice; the lab text only says "404 for an unknown ISBN or member".
4. **Error messages from the domain layer leak through** (e.g. `ISBN must be exactly 13 digits`). That is fine for a client-facing 400, but the wording is now part of the contract if tests assert on it.
5. **`total_copies` of 0 is rejected by the API (400)** even though `Book(...)` itself accepts 0. The API contract is stricter than the domain model on purpose.
