package edu.sqe.gradebook;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static io.restassured.http.ContentType.TEXT;
import static org.hamcrest.Matchers.*;

import org.junit.jupiter.api.Test;

/** N8 (optional): the API must fail cleanly on bodies it cannot understand. */
class RobustnessApiTest extends ApiTestBase {

    @Test
    void malformedJsonReturns400() {
        given().contentType(JSON).body("{bad json")
        .when().post("/students")
        .then().statusCode(400).contentType(JSON).body("error", notNullValue());
    }

    @Test
    void textPlainBodyReturns415() {
        given().contentType(TEXT).body("{\"studentId\":\"S1001\",\"name\":\"A\"}")
        .when().post("/students")
        .then().statusCode(415).contentType(JSON).body("error", containsString("application/json"));
    }

    @Test
    void scoreSentAsStringReturns400() {
        addStudent("S1001", "Ayesha Khan");
        given().contentType(JSON).body("{\"score\":\"90\"}")
        .when().post("/students/S1001/scores")
        .then().statusCode(400).body("error", containsString("integer"));
    }

    @Test
    void scoreSentAsDecimalReturns400() {
        addStudent("S1001", "Ayesha Khan");
        given().contentType(JSON).body("{\"score\":85.5}")
        .when().post("/students/S1001/scores")
        .then().statusCode(400).body("error", containsString("integer"));
    }
}
