"""Page Object for the LibraryHub catalog page (Lab 13).

Tests talk to this class in business terms (add a book, borrow it, read the
available copies) and never touch locators directly. If the HTML changes, only
this file needs to be updated.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_TIMEOUT = 5


class CatalogPage:
    TITLE = (By.ID, "title-input")
    ISBN = (By.ID, "isbn-input")
    AUTHOR = (By.ID, "author-input")
    COPIES = (By.ID, "copies-input")
    ADD_BUTTON = (By.ID, "add-btn")
    MEMBER = (By.ID, "member-input")
    MESSAGE = (By.ID, "message")

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout

    # --- navigation ------------------------------------------------------
    def open(self, url):
        self.driver.get(url)
        self._wait().until(EC.presence_of_element_located(self.ADD_BUTTON))
        return self

    # --- actions ---------------------------------------------------------
    def _type(self, locator, value):
        field = self.driver.find_element(*locator)
        field.clear()
        field.send_keys(str(value))

    def add_book(self, title, isbn, author, copies):
        self._type(self.TITLE, title)
        self._type(self.ISBN, isbn)
        self._type(self.AUTHOR, author)
        self._type(self.COPIES, copies)
        self.driver.find_element(*self.ADD_BUTTON).click()

    def set_member(self, member_id):
        self._type(self.MEMBER, member_id)

    def borrow(self, isbn):
        self._wait().until(EC.element_to_be_clickable((By.ID, f"borrow-{isbn}"))).click()

    # --- reading state (every read waits; nothing here uses time.sleep) ---
    def _wait(self, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout)

    def book_row_text(self, isbn):
        row = self._wait().until(EC.presence_of_element_located((By.ID, f"row-{isbn}")))
        return row.text

    def has_book(self, isbn):
        return len(self.driver.find_elements(By.ID, f"row-{isbn}")) == 1

    def get_available_copies_display(self, isbn):
        """Read the available-copies number currently shown in the table."""
        cell = self._wait().until(EC.presence_of_element_located((By.ID, f"copies-{isbn}")))
        return int(cell.text)

    def wait_for_available_copies(self, isbn, expected):
        """Wait until the table shows ``expected`` copies, then return it."""
        locator = (By.ID, f"copies-{isbn}")
        self._wait().until(EC.text_to_be_present_in_element(locator, str(expected)))
        return self.get_available_copies_display(isbn)

    def message_text(self):
        """Wait for a non-empty status message and return its text."""
        def has_text(driver):
            text = driver.find_element(*self.MESSAGE).text
            return text or False
        return self._wait().until(has_text)

    def wait_for_message_containing(self, fragment):
        """Wait until the status message contains ``fragment`` (case-insensitive)."""
        def contains(driver):
            text = driver.find_element(*self.MESSAGE).text
            return text if fragment.lower() in text.lower() else False
        return self._wait().until(contains)

    def message_kind(self):
        return self.driver.find_element(*self.MESSAGE).get_attribute("data-kind")

    def api_call_count(self):
        """How many requests the page has sent to the API since it loaded."""
        return self.driver.execute_script("return window.apiCallCount;")
