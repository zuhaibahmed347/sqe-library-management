package edu.sqe.libraryhub;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static io.restassured.module.jsv.JsonSchemaValidator.matchesJsonSchemaInClasspath;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;

/** Task 5: layer 2 of API testing - the exact response shape (the contract). */
class SchemaContractTest extends ApiTestBase {

    @Test
    void getBooksMatchesTheBookListSchema() {
        addBook(isbn(1), 2);
        addBook(isbn(2), 1);

        given()
        .when().get("/books")
        .then()
            .statusCode(200)
            .body(matchesJsonSchemaInClasspath("schemas/book-list.schema.json"));
    }

    @Test
    void singleBookResponsesHaveExactlyTheFourContractFields() {
        addBook(isbn(1), 2);

        given().when().get("/books/" + isbn(1))
        .then().statusCode(200)
            .body("keySet()", containsInAnyOrder("title", "isbn", "author", "availableCopies"));

        given().contentType(JSON)
            .body(Map.of("title", "T", "isbn", isbn(2), "author", "A", "totalCopies", 1))
        .when().post("/books")
        .then().statusCode(201)
            .body("keySet()", containsInAnyOrder("title", "isbn", "author", "availableCopies"));
    }

    @Test
    void internalFieldsNeverAppearInBookResponses() {
        addBook(isbn(1), 2);

        given().when().get("/books")
        .then().statusCode(200).body("[0].keySet()", not(hasItem("totalCopies")));
    }

    @Test
    void getBooksRespondsInUnderOneSecond() {
        addBook(isbn(1), 1);

        // Timing assertions on shared machines (CI runners, a busy laptop, a cold JVM) are noisy,
        // so the limit is deliberately generous: it should only catch a gross slowdown, not
        // flake on a scheduling hiccup. A tight limit would turn this into a flaky test.
        given()
        .when().get("/books")
        .then().statusCode(200).time(lessThan(1000L));
    }
}
