package edu.sqe.gradebook;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class ScoreApiTest extends ApiTestBase {

    // ---------------- Task 3: positive path (the worked example) ----------------
    @Test
    void recordingSecondScoreUpdatesAverage() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 80);

        given().contentType(JSON).body(Map.of("score", 90))
        .when().post("/students/S1001/scores")
        .then()
            .statusCode(201)                          // layer 1: status
            .contentType(JSON)                        // layer 1: header
            .body("size()", equalTo(3))               // layer 2: shape
            .body("studentId", instanceOf(String.class))
            .body("score", instanceOf(Integer.class))
            .body("average", instanceOf(Integer.class))
            .body("studentId", equalTo("S1001"))      // layer 3: content
            .body("score", equalTo(90))
            .body("average", equalTo(85));            // (80 + 90) / 2
    }

    @Test
    void averageRoundsHalvesUp() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 80);

        given().contentType(JSON).body(Map.of("score", 85))   // mean 82.5 -> 83
        .when().post("/students/S1001/scores")
        .then().statusCode(201).body("average", equalTo(83));
    }

    // ---------------- Task 4 ----------------

    @ParameterizedTest   // N5: BVA on the score range
    @CsvSource({"-1,400", "0,201", "100,201", "101,400"})
    void scoreBoundaries(int score, int expectedStatus) {
        addStudent("S1001", "Ayesha Khan");
        given().contentType(JSON).body(Map.of("score", score))
        .when().post("/students/S1001/scores")
        .then().statusCode(expectedStatus);
    }

    @Test
    void rejectedScoreIsNotStored() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 80);

        given().contentType(JSON).body(Map.of("score", 101))
        .when().post("/students/S1001/scores")
        .then().statusCode(400).contentType(JSON).body("error", containsString("between 0 and 100"));

        given().when().get("/students/S1001").then().body("average", equalTo(80));
    }

    @Test   // N6: BVA on the limit of 5 scores
    void sixthScoreIsRejected() {
        addStudent("S1001", "Ayesha Khan");
        for (int i = 1; i <= 5; i++) {
            given().contentType(JSON).body(Map.of("score", 50 + i))
            .when().post("/students/S1001/scores")
            .then().statusCode(201);                          // 1st..5th: allowed
        }

        given().contentType(JSON).body(Map.of("score", 99))
        .when().post("/students/S1001/scores")
        .then()
            .statusCode(400)                                  // 6th: over the limit
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("limit"));

        given().when().get("/students/S1001").then().body("average", equalTo(53));   // (51+..+55)/5, 6th not stored
    }

    @Test
    void scoreLimitIsPerStudent() {
        addStudent("S1001", "Ayesha Khan");
        addStudent("S1002", "Bilal Ahmed");
        for (int i = 0; i < 5; i++) addScore("S1001", 70);

        given().contentType(JSON).body(Map.of("score", 70))
        .when().post("/students/S1002/scores")
        .then().statusCode(201);
    }

    @Test
    void scoreForUnknownStudentReturns404() {
        given().contentType(JSON).body(Map.of("score", 70))
        .when().post("/students/S9999/scores")
        .then().statusCode(404).contentType(JSON).body("error", containsString("S9999"));
    }

    @Test
    void missingScoreReturns400() {
        addStudent("S1001", "Ayesha Khan");
        given().contentType(JSON).body(Map.of())
        .when().post("/students/S1001/scores")
        .then().statusCode(400).body("error", containsString("score"));
    }
}
