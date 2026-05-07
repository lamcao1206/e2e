import csv
import logging
import unittest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("test_run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

logging.getLogger("webdriver_manager").setLevel(logging.WARNING)


from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://school.moodledemo.net"

class ChangePasswordFailureTest(unittest.TestCase):
   def setUp(self):
       service = Service(ChromeDriverManager().install())
       self.driver = webdriver.Chrome(service=service)
       self.driver.maximize_window()
       self.wait = WebDriverWait(self.driver, 15)


   def login(self, username, password):
       driver = self.driver


       driver.get(BASE_URL + "/login/index.php")


       self.wait.until(
           EC.presence_of_element_located((By.ID, "username"))
       ).clear()
       driver.find_element(By.ID, "username").send_keys(username)


       driver.find_element(By.ID, "password").clear()
       driver.find_element(By.ID, "password").send_keys(password)


       driver.find_element(By.ID, "loginbtn").click()


       self.wait.until(
           EC.presence_of_element_located((By.TAG_NAME, "body"))
       )


   def open_change_password_page(self):
       self.driver.get(BASE_URL + "/login/change_password.php?id=1")


       self.wait.until(
           EC.presence_of_element_located((By.ID, "id_password"))
       )
       self.wait.until(
           EC.presence_of_element_located((By.ID, "id_newpassword1"))
       )
       self.wait.until(
           EC.presence_of_element_located((By.ID, "id_newpassword2"))
       )
       self.assertIn(
           "change_password.php",
           self.driver.current_url
       )
       
   def fill_change_password_form(self, current_password, new_password, confirm_password):
       driver = self.driver

       driver.find_element(By.ID, "id_password").clear()
       driver.find_element(By.ID, "id_password").send_keys(current_password)


       driver.find_element(By.ID, "id_newpassword1").clear()
       driver.find_element(By.ID, "id_newpassword1").send_keys(new_password)


       driver.find_element(By.ID, "id_newpassword2").clear()
       driver.find_element(By.ID, "id_newpassword2").send_keys(confirm_password)


       driver.find_element(By.ID, "id_submitbutton").click()

       self.wait.until(
           EC.presence_of_element_located((By.TAG_NAME, "body"))
       )

   def _run_test_case(self, row):
       logger.info("[START] %s | user=%s | expected=%r", row["test_id"], row["username"], row["expected_text"])
       try:
           self.login(row["username"], row["login_password"])
           self.open_change_password_page()
           self.fill_change_password_form(
               row["current_password"],
               row["new_password"],
               row["confirm_password"]
           )
           page_text = self.driver.find_element(By.TAG_NAME, "body").text
           self.assertIn(
               row["expected_text"],
               page_text,
               "Expected error message was not found for test case: " + row["test_id"]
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


for _row in _load_test_cases("tc_1.csv"):
   setattr(ChangePasswordFailureTest, f"test_{_row['test_id']}", _make_test(_row))


if __name__ == "__main__":
   unittest.main()
