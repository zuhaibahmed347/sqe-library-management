package edu.sqe.gradebook;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static io.restassured.module.jsv.JsonSchemaValidator.matchesJsonSchemaInClasspath;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;

/** Task 5: layer 2 of API testing - the exact response shape (the contract). */
class SchemaContractTest extends ApiTestBase {

    @Test
    void getStudentsMatchesTheStudentListSchema() {
        addStudent("S1001", "Ayesha Khan");
        addStudent("S1002", "Bilal Ahmed");
        addScore("S1001", 85);

        given()
        .when().get("/students")
        .then()
            .statusCode(200)
            .body(matchesJsonSchemaInClasspath("schemas/student-list.schema.json"));
    }

    @Test
    void singleStudentResponsesHaveExactlyTheThreeContractFields() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 85);

        given().when().get("/students/S1001")
        .then().statusCode(200)
            .body("keySet()", containsInAnyOrder("studentId", "name", "average"));

        given().contentType(JSON).body(Map.of("studentId", "S1002", "name", "Bilal Ahmed"))
        .when().post("/students")
        .then().statusCode(201)
            .body("keySet()", containsInAnyOrder("studentId", "name", "average"));
    }

    @Test
    void rawScoresAreNeverExposed() {
        // Privacy: a gradebook must not hand out every individual assessment score through a listing.
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 85);

        given().when().get("/students")
        .then().statusCode(200).body("[0].keySet()", not(hasItem("scores")));
    }

    @Test
    void getStudentsRespondsInUnderOneSecond() {
        addStudent("S1001", "Ayesha Khan");

        // Timing assertions on shared machines (CI runners, a busy laptop, a cold JVM) are noisy,
        // so the limit is deliberately generous: it should only catch a gross slowdown, not
        // flake on a scheduling hiccup. A tight limit would turn this into a flaky test.
        given()
        .when().get("/students")
        .then().statusCode(200).time(lessThan(1000L));
    }
}
