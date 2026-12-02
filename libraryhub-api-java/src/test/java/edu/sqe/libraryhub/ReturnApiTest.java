package edu.sqe.libraryhub;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;

class ReturnApiTest extends ApiTestBase {

    // ---------------- Task 3: positive path ----------------
    @Test
    void returnBookRestoresAvailableCopy() {
        addBook("9780132350884", 1);
        borrow(501, "9780132350884");

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/501/return")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("isbn", instanceOf(String.class))
            .body("availableCopies", instanceOf(Integer.class))
            .body("size()", equalTo(2))
            .body("isbn", equalTo("9780132350884"))
            .body("availableCopies", equalTo(1));
    }

    @Test
    void returningFreesASlotUnderTheLoanLimit() {
        for (int i = 1; i <= 6; i++) addBook(isbn(i), 1);
        for (int i = 1; i <= 5; i++) borrow(501, isbn(i));

        given().contentType(JSON).body(Map.of("isbn", isbn(1)))
        .when().post("/members/501/return").then().statusCode(200);

        given().contentType(JSON).body(Map.of("isbn", isbn(6)))
        .when().post("/members/501/borrow").then().statusCode(200);
    }

    // ---------------- Task 4 ----------------

    @Test   // N7: negative - not on loan to this member
    void returnBookNotOnLoanReturns400() {
        addBook("9780132350884", 1);

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/501/return")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsStringIgnoringCase("not on loan"));
    }

    @Test
    void returnBookBorrowedByAnotherMemberReturns400() {
        addBook("9780132350884", 1);
        borrow(501, "9780132350884");

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/502/return")
        .then().statusCode(400);

        given().when().get("/books/9780132350884")      // stock untouched
        .then().body("availableCopies", equalTo(0));
    }

    @Test
    void returningTwiceDoesNotInflateStock() {
        addBook("9780132350884", 1);
        borrow(501, "9780132350884");
        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/501/return").then().statusCode(200);

        given().contentType(JSON).body(Map.of("isbn", "9780132350884"))
        .when().post("/members/501/return").then().statusCode(400);

        given().when().get("/books/9780132350884").then().body("availableCopies", equalTo(1));
    }

    @Test
    void returnUnknownIsbnReturns404() {
        given().contentType(JSON).body(Map.of("isbn", "0000000000000"))
        .when().post("/members/501/return")
        .then().statusCode(404).contentType(JSON).body("error", containsString("0000000000000"));
    }

    @Test
    void returnWithoutIsbnReturns400() {
        given().contentType(JSON).body(Map.of())
        .when().post("/members/501/return")
        .then().statusCode(400).body("error", containsString("isbn"));
    }
}
