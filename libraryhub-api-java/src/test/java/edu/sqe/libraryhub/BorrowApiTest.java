package edu.sqe.libraryhub;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;

class BorrowApiTest extends ApiTestBase {

    // ---------------- Task 3: positive path (the worked example) ----------------
    @Test
    void borrowBookWhenAvailable() {
        addBook("9780132350884", 1);

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/501/borrow")
        .then()
            .statusCode(200)                           // layer 1: status
            .contentType(JSON)                         // layer 1: header
            .body("isbn", instanceOf(String.class))    // layer 2: shape
            .body("availableCopies", instanceOf(Integer.class))
            .body("size()", equalTo(2))
            .body("isbn", equalTo("9780132350884"))    // layer 3: content
            .body("availableCopies", equalTo(0));
    }

    @Test
    void borrowingIsReflectedInGetBook() {
        addBook("9780132350884", 2);
        borrow(501, "9780132350884");

        given().when().get("/books/9780132350884")
        .then().statusCode(200).body("availableCopies", equalTo(1));
    }

    // ---------------- Task 4 ----------------

    @Test   // N2: state-based - no copies left
    void borrowWhenNoCopiesAvailableReturns400() {
        addBook("9780132350884", 1);
        borrow(501, "9780132350884");   // takes the last copy

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/502/borrow")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("no copies"));
    }

    @Test
    void borrowUnknownIsbnReturns404() {
        given().contentType(JSON).body(Map.of("isbn", "0000000000000"))
        .when().post("/members/501/borrow")
        .then().statusCode(404).contentType(JSON).body("error", containsString("0000000000000"));
    }

    @Test
    void borrowWithoutIsbnReturns400() {
        given().contentType(JSON).body(Map.of())
        .when().post("/members/501/borrow")
        .then().statusCode(400).body("error", containsString("isbn"));
    }

    @Test   // N6: BVA on the loan limit of 5
    void sixthBorrowByTheSameMemberIsRejected() {
        for (int i = 1; i <= 6; i++) addBook(isbn(i), 1);

        for (int i = 1; i <= 5; i++) {
            given().contentType(JSON).body(Map.of("isbn", isbn(i)))
            .when().post("/members/501/borrow")
            .then().statusCode(200);                      // 1st..5th: allowed
        }

        given().contentType(JSON).body(Map.of("isbn", isbn(6)))
        .when().post("/members/501/borrow")
        .then()
            .statusCode(400)                              // 6th: over the limit
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("limit"));

        given().when().get("/books/" + isbn(6))           // the rejected borrow must not use up the copy
        .then().body("availableCopies", equalTo(1));
    }

    @Test
    void loanLimitIsPerMember() {
        for (int i = 1; i <= 6; i++) addBook(isbn(i), 2);
        for (int i = 1; i <= 5; i++) borrow(501, isbn(i));

        given().contentType(JSON).body(Map.of("isbn", isbn(6)))
        .when().post("/members/502/borrow")
        .then().statusCode(200);
    }
}
