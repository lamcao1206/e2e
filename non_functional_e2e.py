import logging
import time
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://school.moodledemo.net"
LOGIN_URL = BASE_URL + "/login/index.php"
MAX_LOGIN_PAGE_LOAD_SECONDS = 5.0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("non_functional_test_run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)
logging.getLogger("webdriver_manager").setLevel(logging.WARNING)


class MoodleNonFunctionalTest(unittest.TestCase):
    def setUp(self):
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 15)

    def test_performance_login_page_load_time(self):
        """Performance: login page should load within the accepted response time."""
        start_time = time.perf_counter()
        self.driver.get(LOGIN_URL)
        self.wait.until(EC.presence_of_element_located((By.ID, "loginbtn")))
        elapsed_seconds = time.perf_counter() - start_time

        logger.info("Login page load time: %.2f seconds", elapsed_seconds)
        self.assertLessEqual(
            elapsed_seconds,
            MAX_LOGIN_PAGE_LOAD_SECONDS,
            f"Login page loaded slower than {MAX_LOGIN_PAGE_LOAD_SECONDS} seconds",
        )

    def test_security_password_field_is_masked(self):
        """Security/usability: password input should hide typed characters."""
        self.driver.get(LOGIN_URL)
        password_field = self.wait.until(EC.presence_of_element_located((By.ID, "password")))

        self.assertEqual(
            password_field.get_attribute("type"),
            "password",
            "Password field should use type='password'",
        )

    def test_security_login_page_uses_https(self):
        """Security: login page should be delivered over HTTPS."""
        self.driver.get(LOGIN_URL)
        self.assertTrue(
            self.driver.current_url.startswith("https://"),
            "Login page should use HTTPS",
        )

    def tearDown(self):
        self.driver.quit()


if __name__ == "__main__":
    unittest.main()
