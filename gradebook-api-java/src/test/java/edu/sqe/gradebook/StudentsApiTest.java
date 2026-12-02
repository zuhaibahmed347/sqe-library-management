package edu.sqe.gradebook;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.*;

import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class StudentsApiTest extends ApiTestBase {

    // ---------------- Task 3: positive paths ----------------

    @Test
    void addStudentReturns201AndTheStudent() {
        given().contentType(JSON).body(Map.of("studentId", "S1001", "name", "Ayesha Khan"))
        .when().post("/students")
        .then()
            .statusCode(201)                              // layer 1: status
            .contentType(JSON)                            // layer 1: header
            .body("studentId", instanceOf(String.class))  // layer 2: shape (names + types; the exact
            .body("name", instanceOf(String.class))       //          key set is checked in SchemaContractTest)
            .body("average", instanceOf(Integer.class))
            .body("studentId", equalTo("S1001"))          // layer 3: content
            .body("name", equalTo("Ayesha Khan"))
            .body("average", equalTo(0));                 // no scores yet -> 0
    }

    @Test
    void getStudentReturnsTheStoredStudent() {
        addStudent("S1001", "Ayesha Khan");
        addScore("S1001", 80);
        addScore("S1001", 90);

        given()
        .when().get("/students/S1001")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("studentId", instanceOf(String.class))
            .body("average", instanceOf(Integer.class))
            .body("studentId", equalTo("S1001"))
            .body("name", equalTo("Ayesha Khan"))
            .body("average", equalTo(85));
    }

    @Test
    void listStudentsReturnsAllStudentsInInsertionOrder() {
        addStudent("S1001", "Ayesha Khan");
        addStudent("S1002", "Bilal Ahmed");
        addScore("S1001", 70);

        given()
        .when().get("/students")
        .then()
            .statusCode(200)
            .contentType(JSON)
            .body("size()", equalTo(2))
            .body("studentId", contains("S1001", "S1002"))
            .body("name", contains("Ayesha Khan", "Bilal Ahmed"))
            .body("average", contains(70, 0));
    }

    @Test
    void listStudentsIsEmptyWhenThereAreNone() {
        given().when().get("/students")
        .then().statusCode(200).body("size()", equalTo(0));
    }

    // ---------------- Task 4: negative and boundary tests ----------------

    @Test   // N1: unknown student (EP invalid class)
    void getUnknownStudentReturns404() {
        given()
        .when().get("/students/S9999")
        .then()
            .statusCode(404)
            .contentType(JSON)
            .body("error", containsString("S9999"));
    }

    @ParameterizedTest   // N2: EP + BVA on the studentId format (S + exactly 4 digits)
    @ValueSource(strings = {"1001", "S100", "S10000", "s1001", "S10a1", ""})
    void invalidStudentIdReturns400(String id) {
        given().contentType(JSON).body(Map.of("studentId", id, "name", "Ayesha Khan"))
        .when().post("/students")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsString("studentId"));
    }

    @Test
    void studentIdOfWrongTypeReturns400() {
        given().contentType(JSON).body(Map.of("studentId", 1001, "name", "Ayesha Khan"))
        .when().post("/students")
        .then().statusCode(400).body("error", containsString("studentId"));
    }

    @Test
    void missingStudentIdReturns400() {
        given().contentType(JSON).body(Map.of("name", "Ayesha Khan"))
        .when().post("/students")
        .then().statusCode(400).body("error", containsString("studentId"));
    }

    @Test   // N3: required field missing
    void addStudentWithoutNameReturns400NamingTheField() {
        given().contentType(JSON).body(Map.of("studentId", "S1001"))
        .when().post("/students")
        .then()
            .statusCode(400)
            .contentType(JSON)
            .body("error", containsString("name"));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "   "})
    void blankNameReturns400(String name) {
        given().contentType(JSON).body(Map.of("studentId", "S1001", "name", name))
        .when().post("/students")
        .then().statusCode(400).body("error", containsString("name"));
    }

    @Test   // N4: conflict
    void addingTheSameStudentIdTwiceReturns409() {
        addStudent("S1001", "Ayesha Khan");

        given().contentType(JSON).body(Map.of("studentId", "S1001", "name", "Someone Else"))
        .when().post("/students")
        .then()
            .statusCode(409)
            .contentType(JSON)
            .body("error", containsString("already exists"));

        given().when().get("/students").then().body("size()", equalTo(1));   // duplicate not stored
    }
}
