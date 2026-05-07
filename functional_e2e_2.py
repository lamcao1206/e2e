import csv
import logging
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("test_run_level_2.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)
logging.getLogger("webdriver_manager").setLevel(logging.WARNING)


LOCATOR_TYPES = {
    "id": By.ID,
    "name": By.NAME,
    "css": By.CSS_SELECTOR,
    "xpath": By.XPATH,
    "tag": By.TAG_NAME,
    "class": By.CLASS_NAME,
    "link_text": By.LINK_TEXT,
    "partial_link_text": By.PARTIAL_LINK_TEXT,
}


class ChangePasswordFailureLevel2Test(unittest.TestCase):
    def setUp(self):
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 15)

    def locator(self, row, prefix):
        locator_type = row[f"{prefix}_by"].strip().lower()
        locator_value = row[f"{prefix}_locator"].strip()

        if locator_type not in LOCATOR_TYPES:
            raise ValueError(f"Unsupported locator type: {locator_type}")

        return LOCATOR_TYPES[locator_type], locator_value

    def find(self, row, prefix):
        return self.driver.find_element(*self.locator(row, prefix))

    def wait_for(self, row, prefix):
        return self.wait.until(EC.presence_of_element_located(self.locator(row, prefix)))

    def login(self, row):
        driver = self.driver
        driver.get(row["base_url"] + row["login_path"])

        username_field = self.wait_for(row, "login_username")
        username_field.clear()
        username_field.send_keys(row["username"])

        password_field = self.find(row, "login_password")
        password_field.clear()
        password_field.send_keys(row["login_password"])

        self.find(row, "login_button").click()
        self.wait_for(row, "body")

    def open_change_password_page(self, row):
        self.driver.get(row["base_url"] + row["change_password_path"])

        self.wait_for(row, "current_password")
        self.wait_for(row, "new_password")
        self.wait_for(row, "confirm_password")
        self.assertIn("change_password.php", self.driver.current_url)

    def fill_change_password_form(self, row):
        current_password = self.find(row, "current_password")
        current_password.clear()
        current_password.send_keys(row["current_password"])

        new_password = self.find(row, "new_password")
        new_password.clear()
        new_password.send_keys(row["new_password"])

        confirm_password = self.find(row, "confirm_password")
        confirm_password.clear()
        confirm_password.send_keys(row["confirm_password"])

        self.find(row, "submit_button").click()
        self.wait_for(row, "body")

    def _run_test_case(self, row):
        logger.info(
            "[START] %s | user=%s | expected=%r",
            row["test_id"],
            row["username"],
            row["expected_text"],
        )

        try:
            self.login(row)
            self.open_change_password_page(row)
            self.fill_change_password_form(row)

            page_text = self.find(row, "body").text
            self.assertIn(
                row["expected_text"],
                page_text,
                "Expected error message was not found for test case: " + row["test_id"],
            )
            logger.info("[PASS]  %s", row["test_id"])
        except Exception as e:
            logger.error("[FAIL]  %s | %s", row["test_id"], e)
            raise

    def tearDown(self):
        self.driver.quit()


def _load_test_cases(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _make_test(row):
    def test_method(self):
        self._run_test_case(row)

    test_method.__name__ = f"test_{row['test_id']}"
    return test_method


for _row in _load_test_cases("tc_2.csv"):
    setattr(ChangePasswordFailureLevel2Test, f"test_{_row['test_id']}", _make_test(_row))


if __name__ == "__main__":
    unittest.main()
