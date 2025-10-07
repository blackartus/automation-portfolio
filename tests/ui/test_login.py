from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pytest


@pytest.fixture
def driver():
	"""
	Driver declaration
	"""
	options = webdriver.ChromeOptions()
	options.add_argument("--headless=new")
	driver =webdriver.Chrome(options=options)
	yield driver
	driver.quit()


def test_01_login_success(driver):
	"""
	Positive test: Login using correct login credentials.
	We check that we were correctly redirected to a secure page.
	"""
	driver.get("https://the-internet.herokuapp.com/login")
	driver.find_element(By.NAME, 'username').send_keys('tomsmith')
	driver.find_element(By.NAME, 'password').send_keys('SuperSecretPassword!')
	driver.find_element(By.CLASS_NAME, 'radius').click()
	# waiting for response
	WebDriverWait(driver, 10).until(
		EC.presence_of_element_located((By.TAG_NAME, 'h2'))
	)
	assert "Secure Area" in driver.page_source


def test_02_negative(driver):
	"""
	Negative test: Correctly checks that login failed
	when incorrect data is provided. We check the specific error message
	and make sure we weren't redirected to /secure.
	"""
	driver.get("https://the-internet.herokuapp.com/login")
	driver.find_element(By.NAME, 'username').send_keys('wrongname')
	driver.find_element(By.NAME, 'password').send_keys('wrongpassword')
	driver.find_element(By.CLASS_NAME, 'radius').click()
	# waiting
	flash= WebDriverWait(driver, 10).until(
		EC.presence_of_element_located((By.ID, 'flash'))
	)
	# we check the content of the message (the specific assertion is the key - it prevents false positives)
	assert "Your username is invalid!" in flash.text or "Your password is invalid!" in flash.text

	# additional assertion: we make sure that the URL has not changed to /secure
	assert "/secure" not in driver.current_url


def test_03_false_positive(driver):
	"""
	Example of a FALSE POSITIVE test—a test that would pass even if the login FAILED.
	This shows what to avoid: assertions that are too general (e.g., only the presence of a h2 tag)
	that appear on both the login page and the success page.
	"""
	driver.get("https://the-internet.herokuapp.com/login")
	driver.find_element(By.NAME, 'username').send_keys('wrongname')
	driver.find_element(By.NAME, 'password').send_keys('wrongpassword')
	driver.find_element(By.CLASS_NAME, 'radius').click()

	# We are waiting for the h2 tag to be present - this tag also appears on the login page!
	WebDriverWait(driver, 10).until(
		EC.presence_of_element_located((By.TAG_NAME, 'h2')))
	# ERROR: this assertion is too general - it will probably pass even if login failed
	assert driver.find_element(By.TAG_NAME, "h2") is not None

