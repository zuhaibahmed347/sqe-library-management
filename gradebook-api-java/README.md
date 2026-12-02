# GradeBook API (Java track, Lab 12)

Spring Boot 3 REST API for GradeBook plus API-level tests written with JUnit 5 and REST Assured.

## Requirements

JDK 17+ and Maven 3.9+ (`java -version`, `mvn -version`).

## Run

```bash
cd gradebook-api-java
mvn spring-boot:run      # http://localhost:8080
mvn test                 # starts the app on a random port and runs all API tests
```

## Layout

| Path | Purpose |
|---|---|
| `src/main/java/edu/sqe/gradebook/` | `Student`, `GradebookService`, `GradebookController` (6 endpoints), `ApiException` + handler |
| `src/test/java/edu/sqe/gradebook/ApiTestBase.java` | random-port server + state reset before every test |
| `StudentsApiTest`, `ScoreApiTest`, `GradeApiTest` | positive (Task 3) and negative/boundary (Task 4) tests |
| `RobustnessApiTest` | N8: malformed JSON, `text/plain`, non-integer scores |
| `SchemaContractTest` + `src/test/resources/schemas/student-list.schema.json` | exact response shape and timing (Task 5) |
| `docs/api-exploration.md` | manual exploration script and results |

The Python/Flask version of this lab lives in `../gradebook-python/`.
