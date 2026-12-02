package edu.sqe.libraryhub;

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
        .when().post("/books")
        .then().statusCode(400).contentType(JSON).body("error", notNullValue());
    }

    @Test
    void missingBodyReturns400() {
        given().contentType(JSON)
        .when().post("/books")
        .then().statusCode(400).contentType(JSON).body("error", notNullValue());
    }

    @Test
    void textPlainBodyReturns415() {
        given().contentType(TEXT).body("{\"title\":\"T\"}")
        .when().post("/books")
        .then().statusCode(415).contentType(JSON).body("error", containsString("application/json"));
    }

    @Test
    void jsonArrayBodyReturns400() {
        given().contentType(JSON).body("[1, 2, 3]")
        .when().post("/books")
        .then().statusCode(400);
    }
}
