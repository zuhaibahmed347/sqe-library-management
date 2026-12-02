import pytest

from src.api.app import create_app


@pytest.fixture
def app():
    """A fresh app (and therefore a fresh in-memory gradebook) for every test."""
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


def make_student(client, name="Ali", roll_no=101):
    resp = client.post("/students", json={"name": name, "roll_no": roll_no})
    assert resp.status_code == 201
    return resp


@pytest.fixture
def add_student(client):
    def _add(name="Ali", roll_no=101):
        return make_student(client, name, roll_no)
    return _add


@pytest.fixture
def add_scores(client):
    def _add(roll_no, *scores):
        for score in scores:
            assert client.post(f"/students/{roll_no}/scores", json={"score": score}).status_code == 201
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
def gradebook(driver, live_server):
    from pages.student_page import StudentPage
    return StudentPage(driver).open(live_server.url)
