package edu.sqe.libraryhub;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.*;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static io.restassured.http.ContentType.JSON;

class FinesApiTest extends ApiTestBase {

    // ---------------- Task 3: positive path ----------------
    @Test
    void finesEndpointReturnsMemberDaysAndTier() {
        given().queryParam("daysOverdue", 15)
        .when().get("/members/7/fines")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("memberId", instanceOf(Integer.class))
            .body("daysOverdue", instanceOf(Integer.class))
            .body("tier", instanceOf(String.class))
            .body("size()", equalTo(3))
            .body("memberId", equalTo(7))
            .body("daysOverdue", equalTo(15))
            .body("tier", equalTo("High"));
    }

    // ---------------- Task 4 ----------------

    @ParameterizedTest   // N9: BVA on the Lab 6 tiers
    @CsvSource({"0,None", "1,Low", "7,Low", "8,Medium", "14,Medium",
                "15,High", "30,High", "31,Severe"})
    void fineTierBoundaries(int days, String tier) {
        given().queryParam("daysOverdue", days)
        .when().get("/members/7/fines")
        .then().statusCode(200).body("tier", equalTo(tier));
    }

    @ParameterizedTest   // N9: -1 is the invalid class just below 0
    @ValueSource(ints = {-1, -30})
    void negativeDaysOverdueReturns400(int days) {
        given().queryParam("daysOverdue", days)
        .when().get("/members/7/fines")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("negative"));
    }

    @Test
    void missingDaysOverdueReturns400() {
        given()
        .when().get("/members/7/fines")
        .then().statusCode(400).contentType(JSON).body("error", containsString("daysOverdue"));
    }

    @Test
    void nonNumericDaysOverdueReturns400() {
        given().queryParam("daysOverdue", "abc")
        .when().get("/members/7/fines")
        .then().statusCode(400).contentType(JSON).body("error", containsString("daysOverdue"));
    }
}
