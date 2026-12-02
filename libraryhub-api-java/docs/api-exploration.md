# Lab 12 (Java track) - API Exploration Notes, LibraryHub

> **Status: to be completed by running the app.** The Java application could not be started in the environment where this project was written (no access to Maven Central, so Spring Boot could not be downloaded). The commands below are the exploration script from Task 2; the *Expected* column is derived from the API contract and the source code. **Run each command, then fill in the *Actual* column** and mark anything that surprises you. Do not submit the Actual column unfilled.

Start the app: `mvn spring-boot:run` (listens on `http://localhost:8080`). On Windows use Postman, or `curl.exe` with escaped quotes.

| # | Request | Expected status | Expected body | Actual status | Actual body |
|---|---|---|---|---|---|
| 1 | `curl -i -X POST localhost:8080/books -H "Content-Type: application/json" -d '{"title":"Clean Code","isbn":"9780132350884","author":"R. Martin","totalCopies":1}'` | 201 | book JSON (contract: exactly `title, isbn, author, availableCopies`) | | |
| 2 | `curl -i -X POST localhost:8080/members/501/borrow -H "Content-Type: application/json" -d '{"isbn":"9780132350884"}'` | 200 | `{"isbn":"9780132350884","availableCopies":0}` | | |
| 3 | `curl -i localhost:8080/books/9780132350884` | 200 | book JSON | | |
| 4 | `curl -i localhost:8080/books` | 200 | JSON array of books | | |
| 5 | `curl -i localhost:8080/books/0000000000000` | 404 | `{"error":"Unknown ISBN: 0000000000000"}` | | |
| 6 | borrow the same book as member 502 | 400 | `{"error":"No copies available"}` | | |
| 7 | `POST /books` with the `title` field missing | 400 | `{"error":"title is required"}` | | |
| 8 | `POST /books` with `"totalCopies":"two"` (wrong type) | 400 | `{"error":"totalCopies must be an integer >= 1"}` | | |
| 9 | `POST /books` with `"totalCopies":0` | 400 | same message as row 8 | | |
| 10 | `POST /books` with the ISBN from row 1 again | 409 | `{"error":"ISBN already exists"}` | | |
| 11 | `POST /members/501/return` with `{"isbn":"9780132350884"}` | 200 | `{"isbn":"9780132350884","availableCopies":1}` | | |
| 12 | the same return again | 400 | `{"error":"Book is not on loan to this member"}` | | |
| 13 | `curl -i "localhost:8080/members/7/fines?daysOverdue=15"` | 200 | `{"memberId":7,"daysOverdue":15,"tier":"High"}` | | |
| 14 | `curl -i "localhost:8080/members/7/fines?daysOverdue=-1"` | 400 | `{"error":"daysOverdue cannot be negative"}` | | |
| 15 | `curl -i "localhost:8080/members/7/fines"` | 400 | `{"error":"daysOverdue is required"}` | | |
| 16 | `POST /books` with body `{bad json` | 400 | `{"error":"request body is missing or not valid JSON"}` | | |
| 17 | `POST /books` with `Content-Type: text/plain` | 415 | `{"error":"Content-Type must be application/json"}` | | |

## What to look for (Task 5 defect)

Reading the starter code, `Book` has a public `getTotalCopies()` getter and Jackson serialises every public getter, so rows 1, 3 and 4 are expected to contain an extra `"totalCopies"` field that the contract does not allow. `SchemaContractTest` is written to catch this. See the GitHub issue linked from the pull request.

## Design notes

- `ApiExceptionHandler` was extended (beyond the starter file) so that framework errors (malformed JSON, `text/plain` body, missing or non-numeric `daysOverdue`) also use the `{"error": ...}` body. Without it Spring's default error body would be returned and the N8 tests could not assert on a consistent shape.
- `POST /books` follows the handout and only checks that `title`, `isbn` and `author` are non-blank strings; it does not validate the ISBN format.
