# Lab 12 (Java track) - API Exploration Notes, GradeBook

> **Status: to be completed by running the app.** The Java application could not be started in the environment where this project was written (no access to Maven Central, so Spring Boot could not be downloaded). The commands below are the exploration script from Task 2; the *Expected* column is derived from the API contract and the source code. **Run each command, then fill in the *Actual* column** and mark anything that surprises you. Do not submit the Actual column unfilled.

Start the app: `mvn spring-boot:run` (listens on `http://localhost:8080`). On Windows use Postman, or `curl.exe` with escaped quotes.

| # | Request | Expected status | Expected body | Actual status | Actual body |
|---|---|---|---|---|---|
| 1 | `curl -i -X POST localhost:8080/students -H "Content-Type: application/json" -d '{"studentId":"S1001","name":"Ayesha Khan"}'` | 201 | `{"studentId":"S1001","name":"Ayesha Khan","average":0}` (contract: exactly these 3 fields) | | |
| 2 | `curl -i -X POST localhost:8080/students/S1001/scores -H "Content-Type: application/json" -d '{"score":85}'` | 201 | `{"studentId":"S1001","score":85,"average":85}` | | |
| 3 | `curl -i localhost:8080/students/S1001` | 200 | student JSON | | |
| 4 | `curl -i localhost:8080/students` | 200 | JSON array of students | | |
| 5 | `curl -i localhost:8080/students/S9999` | 404 | `{"error":"Unknown student: S9999"}` | | |
| 6 | `POST /students` with `{"studentId":"1001","name":"A"}` (invalid id) | 400 | `{"error":"studentId must be S followed by 4 digits"}` | | |
| 7 | `POST /students` with `{"studentId":"S1002"}` (no name) | 400 | `{"error":"name is required"}` | | |
| 8 | `POST /students` with the id from row 1 again | 409 | `{"error":"studentId already exists"}` | | |
| 9 | `POST /students/S1001/scores` with `{"score":101}` | 400 | `{"error":"score must be between 0 and 100"}` | | |
| 10 | `POST /students/S1001/scores` with `{"score":"90"}` (wrong type) | 400 | `{"error":"score is required and must be an integer"}` | | |
| 11 | `curl -i localhost:8080/students/S1001/grade` (after row 2) | 200 | `{"studentId":"S1001","average":85,"letter":"B"}` | | |
| 12 | `curl -i localhost:8080/students/S1002/grade` (no scores) | 400 | `{"error":"no scores recorded for S1002"}` | | |
| 13 | `curl -i "localhost:8080/grade-scale?score=85"` | 200 | `{"score":85,"letter":"B"}` | | |
| 14 | `curl -i "localhost:8080/grade-scale?score=80"` | 200 | `{"score":80,"letter":"B"}` - **see defect 1** | | |
| 15 | `curl -i "localhost:8080/grade-scale?score=101"` | 400 | `{"error":"score must be between 0 and 100"}` | | |
| 16 | `POST /students` with body `{bad json` | 400 | `{"error":"request body is missing or not valid JSON"}` | | |
| 17 | `POST /students` with `Content-Type: text/plain` | 415 | `{"error":"Content-Type must be application/json"}` | | |

## Defects expected in the starter code

1. **Grade band edge at 80** - `GradebookService.letterGrade` uses `score > 80` for B, so 80 is graded **C**; the contract says 80 to 89 is B. This one was *reproduced by executing the service code* (`letterGrade(80)` returned `"C"`). It shows in row 14, in `GradeApiTest.gradeBandBoundaries[80,B]` and in `studentGradeUsesTheSameBandsAsTheGradeScale[80,B]`. See the first GitHub issue linked from the pull request.
2. **Raw scores exposed** - `Student.getScores()` is a public getter, so Jackson is expected to add a `"scores"` array to every student response. Found by reading the code, not yet by a test run; `SchemaContractTest` is written to catch it. Privacy-wise, a listing endpoint should not reveal every individual assessment score. See the second issue.

## Design notes

- `ApiExceptionHandler` was extended (beyond the starter file) so framework errors (malformed JSON, `text/plain`, missing or non-numeric `score`) also use the `{"error": ...}` body.
- The average is rounded half-up (`Math.round`), e.g. scores 80 and 85 give 83 (`ScoreApiTest.averageRoundsHalvesUp`).
