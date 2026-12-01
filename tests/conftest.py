import pytest
from src.library import Library, Book


@pytest.fixture(scope="module")
def catalog_data():
    # scope="module": built once per test file. Use it for expensive setup that
    # tests only READ (never modify), like loading data or opening a connection.
    return [
        ("9780132350884", "Clean Code", "R. Martin", 2),
        ("9780135957059", "The Pragmatic Programmer", "D. Thomas", 1),
    ]


@pytest.fixture
def library():
    # scope="function" (the default): a fresh empty Library for every test.
    # Use it for anything tests MUTATE, so tests stay independent of each other.
    return Library()


@pytest.fixture
def populated_library(catalog_data):
    lib = Library()
    for isbn, title, author, copies in catalog_data:
        lib.add_book(Book(isbn, title, author, copies))
    return lib


# --- Lab 12: API test fixtures -------------------------------------------
from src.api.app import create_app  # noqa: E402


@pytest.fixture
def app():
    # A fresh app (and therefore a fresh in-memory Library) for every test.
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


ISBN_1 = "9780132350884"
ISBN_2 = "9780135957059"


def make_book(client, isbn=ISBN_1, title="Clean Code", author="R. Martin", total_copies=1):
    """Helper: create a book through the API and assert it worked."""
    resp = client.post(
        "/books",
        json={"title": title, "isbn": isbn, "author": author, "total_copies": total_copies},
    )
    assert resp.status_code == 201
    return resp


@pytest.fixture
def add_book(client):
    def _add(isbn=ISBN_1, title="Clean Code", author="R. Martin", total_copies=1):
        return make_book(client, isbn, title, author, total_copies)
    return _add


# --- Lab 13: Selenium fixtures -------------------------------------------
import os  # noqa: E402
import threading  # noqa: E402

from werkzeug.serving import make_server  # noqa: E402


def pytest_addoption(parser):
    parser.addoption(
        "--headed", action="store_true", default=False,
        help="Show the browser window (UI tests run headless by default).",
    )


def build_driver(headless=True):
    """Create a WebDriver. BROWSER=chrome (default) or BROWSER=firefox.

    Selenium Manager downloads the matching driver automatically. Optional
    overrides for unusual setups: CHROME_BIN / FIREFOX_BIN (browser binary) and
    GECKODRIVER_PATH / CHROMEDRIVER_PATH (driver binary).
    """
    browser = os.environ.get("BROWSER", "chrome").lower()
    if browser == "firefox":
        from selenium.webdriver.firefox.options import Options
        from selenium.webdriver.firefox.service import Service
        options = Options()
        if headless:
            options.add_argument("-headless")
        if os.environ.get("FIREFOX_BIN"):
            options.binary_location = os.environ["FIREFOX_BIN"]
        from selenium import webdriver
        service = Service(os.environ["GECKODRIVER_PATH"]) if os.environ.get("GECKODRIVER_PATH") else Service()
        return webdriver.Firefox(options=options, service=service)

    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    if os.environ.get("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]
    service = Service(os.environ["CHROMEDRIVER_PATH"]) if os.environ.get("CHROMEDRIVER_PATH") else Service()
    return webdriver.Chrome(options=options, service=service)


@pytest.fixture(scope="session")
def driver(request):
    """One browser for the whole session; skips UI tests if no browser is available."""
    pytest.importorskip("selenium")
    try:
        drv = build_driver(headless=not request.config.getoption("--headed"))
    except Exception as exc:  # no browser/driver installed (e.g. bare CI runner)
        pytest.skip(f"No WebDriver browser available: {exc.__class__.__name__}")
    drv.implicitly_wait(0)  # explicit waits only - never mix the two
    yield drv
    drv.quit()


class LiveServer:
    def __init__(self, app):
        self.app = app
        self._server = make_server("127.0.0.1", 0, app, threaded=True)
        self.url = f"http://127.0.0.1:{self._server.server_port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def start(self):
        self._thread.start()
        return self

    def stop(self):
        self._server.shutdown()
        self._thread.join(timeout=5)


@pytest.fixture
def live_server_factory():
    """Start the real app on a free port. Each call gets a fresh, empty Library."""
    servers = []

    def _start(**config):
        server = LiveServer(create_app({"TESTING": True, **config})).start()
        servers.append(server)
        return server

    yield _start
    for server in servers:
        server.stop()


@pytest.fixture
def live_server(live_server_factory):
    return live_server_factory()


@pytest.fixture
def catalog(driver, live_server):
    from pages.catalog_page import CatalogPage
    return CatalogPage(driver).open(live_server.url)
