"""Page Object for the GradeBook page (Lab 13).

Tests describe what the user does (add a student, add a score, read the average);
locators live only in this file. Every read waits; nothing here uses time.sleep.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_TIMEOUT = 5


class StudentPage:
    NAME = (By.ID, "name-input")
    ROLL_NO = (By.ID, "rollno-input")
    ADD_BUTTON = (By.ID, "add-btn")
    MESSAGE = (By.ID, "message")

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout

    def _wait(self):
        return WebDriverWait(self.driver, self.timeout)

    def open(self, url):
        self.driver.get(url)
        self._wait().until(EC.presence_of_element_located(self.ADD_BUTTON))
        return self

    # --- actions ---------------------------------------------------------
    def _type(self, locator, value):
        field = self.driver.find_element(*locator)
        field.clear()
        field.send_keys(str(value))

    def add_student(self, name, roll_no):
        self._type(self.NAME, name)
        self._type(self.ROLL_NO, roll_no)
        self.driver.find_element(*self.ADD_BUTTON).click()

    def add_score(self, roll_no, score):
        self._wait().until(EC.presence_of_element_located((By.ID, f"score-input-{roll_no}")))
        self._type((By.ID, f"score-input-{roll_no}"), score)
        self._wait().until(EC.element_to_be_clickable((By.ID, f"score-btn-{roll_no}"))).click()

    # --- reading state ---------------------------------------------------
    def student_row_text(self, roll_no):
        row = self._wait().until(EC.presence_of_element_located((By.ID, f"row-{roll_no}")))
        return row.text

    def has_student(self, roll_no):
        return len(self.driver.find_elements(By.ID, f"row-{roll_no}")) == 1

    def get_average_display(self, roll_no):
        """The average currently shown (no waiting for it to change)."""
        cell = self._wait().until(EC.presence_of_element_located((By.ID, f"average-{roll_no}")))
        return float(cell.text)

    def wait_for_average(self, roll_no, expected):
        """Wait until the table shows ``expected`` as the average, then return it."""
        locator = (By.ID, f"average-{roll_no}")

        def shows_expected(driver):
            text = driver.find_element(*locator).text
            return text != "" and abs(float(text) - expected) < 0.005

        self._wait().until(shows_expected)
        return self.get_average_display(roll_no)

    def wait_for_message_containing(self, fragment):
        def contains(driver):
            text = driver.find_element(*self.MESSAGE).text
            return text if fragment.lower() in text.lower() else False
        return self._wait().until(contains)

    def message_kind(self):
        return self.driver.find_element(*self.MESSAGE).get_attribute("data-kind")

    def api_call_count(self):
        return self.driver.execute_script("return window.apiCallCount;")
