package edu.sqe.gradebook;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class GradeApiTest extends ApiTestBase {

    // ---------------- Task 3: positive paths ----------------

    @Test
    void gradeEndpointReturnsLetterForAverage() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 80);
        addScore("S1001", 90);

        given()
        .when().get("/students/S1001/grade")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("size()", equalTo(3))
            .body("studentId", instanceOf(String.class))
            .body("average", instanceOf(Integer.class))
            .body("letter", instanceOf(String.class))
            .body("studentId", equalTo("S1001"))
            .body("average", equalTo(85))
            .body("letter", equalTo("B"));
    }

    @Test
    void gradeScaleReturnsLetterForScore() {
        given().queryParam("score", 85)
        .when().get("/grade-scale")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("size()", equalTo(2))
            .body("score", instanceOf(Integer.class))
            .body("letter", instanceOf(String.class))
            .body("score", equalTo(85))
            .body("letter", equalTo("B"));
    }

    // ---------------- Task 4 ----------------

    @Test   // N7: state-based - no scores yet
    void gradeForStudentWithNoScoresReturns400() {
        addStudent("S1001", "Ayesha Khan");

        given()
        .when().get("/students/S1001/grade")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("no scores"));
    }

    @Test
    void gradeForUnknownStudentReturns404() {
        given().when().get("/students/S9999/grade")
        .then().statusCode(404).contentType(JSON).body("error", containsString("S9999"));
    }

    @ParameterizedTest   // N9: BVA on the grade bands (every edge: 59/60, 69/70, 79/80, 89/90)
    @CsvSource({"0,F", "59,F", "60,D", "69,D", "70,C", "79,C",
                "80,B", "89,B", "90,A", "100,A"})
    void gradeBandBoundaries(int score, String letter) {
        given().queryParam("score", score)
        .when().get("/grade-scale")
        .then().statusCode(200).body("letter", equalTo(letter));
    }

    @ParameterizedTest   // N9: just outside the valid range
    @ValueSource(ints = {-1, 101})
    void gradeScaleOutsideRangeReturns400(int score) {
        given().queryParam("score", score)
        .when().get("/grade-scale")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsString("between 0 and 100"));
    }

    @Test
    void gradeScaleWithoutScoreReturns400() {
        given().when().get("/grade-scale")
        .then().statusCode(400).contentType(JSON).body("error", containsString("score"));
    }

    @Test
    void gradeScaleWithNonNumericScoreReturns400() {
        given().queryParam("score", "abc")
        .when().get("/grade-scale")
        .then().statusCode(400).contentType(JSON).body("error", containsString("score"));
    }

    @ParameterizedTest   // the same band edges, but through a student's average
    @CsvSource({"59,F", "60,D", "79,C", "80,B", "89,B", "90,A"})
    void studentGradeUsesTheSameBandsAsTheGradeScale(int score, String letter) {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", score);

        given().when().get("/students/S1001/grade")
        .then().statusCode(200).body("average", equalTo(score)).body("letter", equalTo(letter));
    }
}
