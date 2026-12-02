"""Lab 13 Task 3 - explicit wait vs. fixed sleep vs. no wait.

Starts the app with a 1-second artificial delay on POST /students/<id>/scores,
adds a second score and then checks the displayed average using four different
strategies. Each strategy is tried 5 times.

    python scripts/wait_experiment.py            # headless
    python scripts/wait_experiment.py --headed

Same browser env vars as the test suite (BROWSER, FIREFOX_BIN, GECKODRIVER_PATH...).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pages.student_page import StudentPage  # noqa: E402
from src.api.app import create_app  # noqa: E402
from tests.conftest import LiveServer, build_driver  # noqa: E402

ROLL = 101
DELAY = 1.0
TRIALS = 5
EXPECTED = 85.0


def explicit_wait(page):
    return page.wait_for_average(ROLL, EXPECTED)


def no_wait(page):
    return page.get_average_display(ROLL)


def sleep_0_2(page):
    time.sleep(0.2)
    return page.get_average_display(ROLL)


def sleep_1_0(page):
    time.sleep(1.0)  # "sleep as long as the API delay" - right on the edge
    return page.get_average_display(ROLL)


STRATEGIES = {
    "WebDriverWait (explicit)": explicit_wait,
    "no wait": no_wait,
    "time.sleep(0.2)": sleep_0_2,
    "time.sleep(1.0)": sleep_1_0,
}


def run_trial(driver, read_strategy):
    server = LiveServer(create_app({"TESTING": True, "SCORE_DELAY_SECONDS": DELAY})).start()
    try:
        page = StudentPage(driver).open(server.url)
        page.add_student("Ali", ROLL)
        page.add_score(ROLL, 80)
        page.wait_for_average(ROLL, 80.0)      # setup always waits properly
        page.add_score(ROLL, 90)               # takes ~1 s on the server
        shown = read_strategy(page)            # <- the thing being compared
        return abs(shown - EXPECTED) < 0.005, shown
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
            results[name] = [run_trial(driver, strategy) for _ in range(TRIALS)]
    finally:
        driver.quit()

    print(f"API delay: {DELAY}s, expected displayed average after the 2nd score: {EXPECTED}, trials: {TRIALS}\n")
    print("| Strategy | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Passed |")
    print("|---|---|---|---|---|---|---|")
    for name, outcomes in results.items():
        cells = " | ".join(("PASS" if ok else f"FAIL (saw {shown})") for ok, shown in outcomes)
        print(f"| {name} | {cells} | {sum(ok for ok, _ in outcomes)}/{TRIALS} |")


if __name__ == "__main__":
    main()
