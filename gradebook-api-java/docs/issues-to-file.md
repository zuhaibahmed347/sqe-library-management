# GitHub issues to file for the Java GradeBook API (Lab 12, Tasks 4 and 5)

File these two issues on the repository before opening the pull request, then link them from the PR (the fixing commit already contains the changes).

---

## Issue 1

**Title:** Grade 80 is returned as C instead of B (off-by-one at the B/C band edge)

**Summary:** `GradebookService.letterGrade(80)` returns `"C"`. The grade bands (Labs 5/6) say 80 to 89 is B. This affects `GET /grade-scale?score=80` and `GET /students/{id}/grade` for any student whose average is exactly 80.

**Steps to reproduce:**
1. Call `GradebookService.letterGrade(80)` (reproduced by executing the service code), or start the API (`mvn spring-boot:run`) and send `curl "localhost:8080/grade-scale?score=80"`.
2. Or run `mvn test -Dtest=GradeApiTest`: cases `gradeBandBoundaries[80,B]` and `studentGradeUsesTheSameBandsAsTheGradeScale[80,B]` fail on the starter code.

**Expected:** `{"score":80,"letter":"B"}`

**Actual:** `letterGrade(80)` returns `"C"`. The B branch is written as `score > 80`, so 80 falls through to C. 81 to 89 are correct; only the edge value is wrong.

**Severity: Medium** - wrong result with no error, affecting every student whose average is exactly 80 (a very common value); it moves a student's reported grade by a full band. Easy to fix but easy to miss without a boundary test.

**Fix:** change `score > 80` to `score >= 80`.

---

## Issue 2

**Title:** Student JSON exposes internal field `scores` (violates API contract, privacy)

**Summary:** Student responses (`GET /students`, `GET /students/{id}`, `POST /students`) are expected to include a `scores` array besides `studentId`, `name` and `average`. The contract says a student has exactly three fields.

**Note on evidence:** found by reading the starter code; confirm it by running `mvn test` on the commit *before* the fix (`SchemaContractTest.getStudentsMatchesTheStudentListSchema` should fail and the validator message should name `scores`).

**Steps to reproduce:**
1. `curl -X POST localhost:8080/students -H "Content-Type: application/json" -d '{"studentId":"S1001","name":"Ayesha Khan"}'`
2. `curl -X POST localhost:8080/students/S1001/scores -H "Content-Type: application/json" -d '{"score":85}'`
3. `curl localhost:8080/students`
(or `mvn test -Dtest=SchemaContractTest`)

**Expected:** `[{"studentId":"S1001","name":"Ayesha Khan","average":85}]`

**Actual (from the code):** `Student.getScores()` is a public getter, so Jackson adds it: `[{"studentId":"S1001","name":"Ayesha Khan","scores":[85],"average":85}]`; the schema (`additionalProperties: false`) rejects `scores`.

**Severity: Medium** - no crash, but it breaks the documented contract and discloses every individual assessment score through a listing any client can call; in a real gradebook that is a privacy problem.

**Fix:** annotate `Student.getScores()` with `@JsonIgnore`.
