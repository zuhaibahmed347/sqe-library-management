package edu.sqe.libraryhub;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class BooksApiTest extends ApiTestBase {

    // ---------------- Task 3: positive paths (POST /books, GET /books, GET /books/{isbn}) ----------------

    @Test
    void addBookReturns201AndTheBook() {
        given().contentType(JSON)
            .body(Map.of("title", "Clean Code", "isbn", "9780132350884",
                         "author", "R. Martin", "totalCopies", 2))
        .when().post("/books")
        .then()
            .statusCode(201)                                   // layer 1: status
            .contentType(JSON)                                 // layer 1: header
            .body("title", instanceOf(String.class))           // layer 2: shape (names + types;
            .body("isbn", instanceOf(String.class))            //          the *exact* key set is
            .body("author", instanceOf(String.class))          //          checked in SchemaContractTest)
            .body("availableCopies", instanceOf(Integer.class))
            .body("title", equalTo("Clean Code"))              // layer 3: content
            .body("isbn", equalTo("9780132350884"))
            .body("author", equalTo("R. Martin"))
            .body("availableCopies", equalTo(2));
    }

    @Test
    void getBookReturnsTheStoredBook() {
        addBook("9780132350884", 3);

        given()
        .when().get("/books/9780132350884")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("title", instanceOf(String.class))
            .body("availableCopies", instanceOf(Integer.class))
            .body("isbn", equalTo("9780132350884"))
            .body("title", equalTo("Clean Code"))
            .body("author", equalTo("R. Martin"))
            .body("availableCopies", equalTo(3));
    }

    @Test
    void listBooksReturnsAllBooksInInsertionOrder() {
        addBook(isbn(1), 1);
        addBook(isbn(2), 2);

        given()
        .when().get("/books")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("size()", equalTo(2))
            .body("isbn", contains(isbn(1), isbn(2)))
            .body("availableCopies", contains(1, 2));
    }

    @Test
    void listBooksIsEmptyWhenThereAreNoBooks() {
        given()
        .when().get("/books")
        .then().statusCode(200).body("size()", equalTo(0));
    }

    // ---------------- Task 4: negative and boundary tests ----------------

    @Test   // N1: unknown ISBN (EP invalid class)
    void getUnknownIsbnReturns404() {
        given()
        .when().get("/books/0000000000000")
        .then()
            .statusCode(404)
            .contentType(JSON)
            .body("error", containsString("0000000000000"));
    }

    @Test   // N3: required field missing (EP invalid class)
    void addBookWithoutTitleReturns400NamingTheField() {
        given().contentType(JSON)
            .body(Map.of("isbn", "9780132350884", "author", "R. Martin", "totalCopies", 1))
        .when().post("/books")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsString("title"));
    }

    @ParameterizedTest   // the same EP class for the other required text fields
    @CsvSource({"isbn", "author"})
    void addBookWithoutRequiredTextFieldReturns400(String missing) {
        var body = new java.util.HashMap<String, Object>(Map.of(
                "title", "Clean Code", "isbn", "9780132350884",
                "author", "R. Martin", "totalCopies", 1));
        body.remove(missing);

        given().contentType(JSON).body(body)
        .when().post("/books")
        .then().statusCode(400).body("error", containsString(missing));
    }

    @Test   // N4: lower boundary of totalCopies
    void totalCopiesZeroIsRejectedAndOneIsAccepted() {
        given().contentType(JSON)
            .body(Map.of("title", "T", "isbn", "9780132350884", "author", "A", "totalCopies", 0))
        .when().post("/books")
        .then().statusCode(400).body("error", containsString("totalCopies"));

        given().contentType(JSON)
            .body(Map.of("title", "T", "isbn", "9780132350884", "author", "A", "totalCopies", 1))
        .when().post("/books")
        .then().statusCode(201);
    }

    @ParameterizedTest
    @CsvSource({"-1", "-100"})
    void negativeTotalCopiesReturns400(int copies) {
        given().contentType(JSON)
            .body(Map.of("title", "T", "isbn", "9780132350884", "author", "A", "totalCopies", copies))
        .when().post("/books")
        .then().statusCode(400);
    }

    @Test
    void totalCopiesOfWrongTypeReturns400() {
        given().contentType(JSON)
            .body(Map.of("title", "T", "isbn", "9780132350884", "author", "A", "totalCopies", "two"))
        .when().post("/books")
        .then().statusCode(400).body("error", containsString("totalCopies"));
    }

    @Test   // N5: conflict
    void addingTheSameIsbnTwiceReturns409() {
        addBook("9780132350884", 1);

        given().contentType(JSON)
            .body(Map.of("title", "Other", "isbn", "9780132350884", "author", "X", "totalCopies", 1))
        .when().post("/books")
        .then()
            .statusCode(409)
            .contentType(JSON)
            .body("error", containsString("already exists"));

        given().when().get("/books").then().body("size()", equalTo(1));   // the duplicate was not stored
    }
}
