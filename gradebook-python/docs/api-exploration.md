# Lab 12 - API Exploration Notes (GradeBook)

Manual exploration done **before** automating (Task 2). Every endpoint was exercised, including deliberately invalid requests (missing field, wrong type, out-of-range score, duplicate, malformed JSON). These notes are the informal test design for `tests/test_api_*.py`.

Start the server from the `gradebook-python/` folder: `python -m src.api.app` (`http://127.0.0.1:5000`). Requests were sent in order against a fresh server, so state carries from one step to the next. They were sent from a script; the equivalent `curl` commands are shown. On Windows PowerShell use `curl.exe` and escape the quotes (or use Postman).

## Summary

| # | Request | Status | Notes |
|---|---|---|---|
| 1 | `POST /students` | 201 | created, average starts at 0.0 |
| 2 | `POST /students` | 400 | missing field -> 400 |
| 3 | `POST /students` | 400 | wrong type -> 400 |
| 4 | `POST /students` | 409 | duplicate -> 409 |
| 5 | `GET /students/101` | 200 |  |
| 6 | `GET /students/999` | 404 | 404 + error body |
| 7 | `POST /students/101/scores` | 201 |  |
| 8 | `POST /students/101/scores` | 201 |  |
| 9 | `POST /students/101/scores` | 400 | wrong type -> 400 |
| 10 | `POST /students/101/scores` | 400 |  |
| 11 | `POST /students/101/scores` | 400 | lower bound |
| 12 | `POST /students/101/scores` | 400 | upper bound |
| 13 | `POST /students/999/scores` | 404 |  |
| 14 | `GET /students/101/average` | 200 |  |
| 15 | `GET /students/999/average` | 404 |  |
| 16 | `GET /students` | 200 |  |
| 17 | `POST /students/101/scores` | 201 | boundary: 6th score is the last allowed |
| 18 | `POST /students/101/scores` | 400 | limit of 6 (Lab 5) |
| 19 | `POST /students` | 400 | non-JSON body -> 400 |

## Request / response pairs

### 1. Create a student (valid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students" -H "Content-Type: application/json" -d '{"name": "Ali", "roll_no": 101}'
```
- **Status:** 201
- **Content-Type:** `application/json`
- **Body:** `{"average": 0.0, "name": "Ali", "roll_no": 101}`

### 2. Create a student - name missing (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students" -H "Content-Type: application/json" -d '{"roll_no": 102}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "name is required"}`

### 3. Create a student - wrong type: roll_no is a string (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students" -H "Content-Type: application/json" -d '{"name": "Sara", "roll_no": "abc"}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "roll_no must be a positive integer"}`

### 4. Create a student - duplicate roll_no

```bash
curl -i -X POST "http://127.0.0.1:5000/students" -H "Content-Type: application/json" -d '{"name": "Ali Again", "roll_no": 101}'
```
- **Status:** 409
- **Content-Type:** `application/json`
- **Body:** `{"error": "Student with roll_no 101 already exists"}`

### 5. Get a student

```bash
curl -i "http://127.0.0.1:5000/students/101"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"average": 0.0, "name": "Ali", "roll_no": 101}`

### 6. Get a student - unknown id

```bash
curl -i "http://127.0.0.1:5000/students/999"
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown student: 999"}`

### 7. Add score 80

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": 80}'
```
- **Status:** 201
- **Content-Type:** `application/json`
- **Body:** `{"average": 80.0, "count": 1, "roll_no": 101, "score": 80}`

### 8. Add score 90

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": 90}'
```
- **Status:** 201
- **Content-Type:** `application/json`
- **Body:** `{"average": 85.0, "count": 2, "roll_no": 101, "score": 90}`

### 9. Add score - wrong type: score is a string (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": "ninety"}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "score is required and must be a number"}`

### 10. Add score - score missing (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "score is required and must be a number"}`

### 11. Add score -1 (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": -1}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "Score must be between 0 and 100"}`

### 12. Add score 101 (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": 101}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "Score must be between 0 and 100"}`

### 13. Add score - unknown student

```bash
curl -i -X POST "http://127.0.0.1:5000/students/999/scores" -H "Content-Type: application/json" -d '{"score": 50}'
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown student: 999"}`

### 14. Average of a student with scores

```bash
curl -i "http://127.0.0.1:5000/students/101/average"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `{"average": 85.0, "roll_no": 101}`

### 15. Average - unknown student

```bash
curl -i "http://127.0.0.1:5000/students/999/average"
```
- **Status:** 404
- **Content-Type:** `application/json`
- **Body:** `{"error": "Unknown student: 999"}`

### 16. List all students

```bash
curl -i "http://127.0.0.1:5000/students"
```
- **Status:** 200
- **Content-Type:** `application/json`
- **Body:** `[{"average": 85.0, "name": "Ali", "roll_no": 101}]`

### 17. Add the 6th score (still allowed)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": 40}'
```
- **Status:** 201
- **Content-Type:** `application/json`
- **Body:** `{"average": 65.0, "count": 6, "roll_no": 101, "score": 40}`

### 18. Add a 7th score (over the limit)

```bash
curl -i -X POST "http://127.0.0.1:5000/students/101/scores" -H "Content-Type: application/json" -d '{"score": 30}'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "limit of 6 scores reached"}`

### 19. Malformed JSON body (invalid)

```bash
curl -i -X POST "http://127.0.0.1:5000/students" -H "Content-Type: application/json" -d '{bad json'
```
- **Status:** 400
- **Content-Type:** `application/json`
- **Body:** `{"error": "request body must be a JSON object"}`

## Observations (things that surprised me)

1. **A real bug in the existing domain code.** `Student.add_score` in `src/gradebook/gradebook.py` had `self.scores.append(...)` indented *inside* the `if ... raise` block, so it was unreachable and **no score was ever stored** (every average would be 0). It was found while wiring the API. It is fixed in this folder (one line moved out of the `if`), and `tests/test_api_positive.py::test_average_is_mean_of_scores` fails without the fix.
2. **`Student` had no `average()` method**, and no limit on the number of scores. `average()` was added to the domain class; the 6-score limit (Lab 5) is enforced in the API layer.
3. **Roll number naming.** The domain class calls the field `student_id` (after the rename PRs); the API contract uses `roll_no`. `student_to_json` is the single place that maps one to the other.
4. **Check order:** an unknown student returns 404 before the body is validated, and a full gradebook (6 scores) is reported before the score range is checked.
5. **A student with no scores has average `0.0`** (200 OK) rather than an error, so `GET /students` can always return a number for every student.
6. **`roll_no` must be a positive integer.** Strings, booleans and `0` are rejected with 400; `/students/abc` is a 404 from Flask's `<int:...>` route.
