"""Lab 13 Task 3 - explicit wait vs. fixed sleep vs. no wait.

Starts the app with a 1-second artificial delay on POST /members/<id>/borrow,
clicks "Borrow" and then checks the displayed available-copies count using
four different strategies. Each strategy is tried 5 times.

    python scripts/wait_experiment.py            # headless
    python scripts/wait_experiment.py --headed

Same browser env vars as the test-suite (BROWSER, FIREFOX_BIN, GECKODRIVER_PATH...).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pages.catalog_page import CatalogPage  # noqa: E402
from tests.conftest import LiveServer, build_driver  # noqa: E402
from src.api.app import create_app  # noqa: E402

ISBN = "9780132350884"
DELAY = 1.0
TRIALS = 5


def explicit_wait(page):
    return page.wait_for_available_copies(ISBN, 1)


def no_wait(page):
    return page.get_available_copies_display(ISBN)


def sleep_0_2(page):
    time.sleep(0.2)
    return page.get_available_copies_display(ISBN)


def sleep_1_0(page):
    time.sleep(1.0)  # "just sleep as long as the API delay" - sits right on the edge
    return page.get_available_copies_display(ISBN)


STRATEGIES = {
    "WebDriverWait (explicit)": explicit_wait,
    "no wait": no_wait,
    "time.sleep(0.2)": sleep_0_2,
    "time.sleep(1.0)": sleep_1_0,
}


def run_trial(driver, read_strategy):
    server = LiveServer(create_app({"TESTING": True, "BORROW_DELAY_SECONDS": DELAY})).start()
    try:
        page = CatalogPage(driver).open(server.url)
        page.add_book("Clean Code", ISBN, "R. Martin", 2)
        page.wait_for_available_copies(ISBN, 2)       # setup always waits properly
        page.borrow(ISBN)
        shown = read_strategy(page)                   # <- the thing being compared
        return shown == 1, shown
    finally:
        server.stop()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()

    driver = build_driver(headless=not args.headed)
    driver.implicitly_wait(0)
    results = {}
    try:
        for name, strategy in STRATEGIES.items():
            outcomes = []
            for _ in range(TRIALS):
                ok, shown = run_trial(driver, strategy)
                outcomes.append((ok, shown))
            results[name] = outcomes
    finally:
        driver.quit()

    print(f"API delay: {DELAY}s, expected displayed copies after borrow: 1, trials: {TRIALS}\n")
    print("| Strategy | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Passed |")
    print("|---|---|---|---|---|---|---|")
    for name, outcomes in results.items():
        cells = " | ".join(("PASS" if ok else f"FAIL (saw {shown})") for ok, shown in outcomes)
        print(f"| {name} | {cells} | {sum(ok for ok, _ in outcomes)}/{TRIALS} |")


if __name__ == "__main__":
    main()
