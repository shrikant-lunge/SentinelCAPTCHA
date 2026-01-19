"""
Human Behavior Simulator using Selenium
Simulates natural human-like interactions to test false positive rate
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import time
import random


class HumanSimulator:
    """Simulates realistic human behavior patterns"""

    def __init__(self, url="http://localhost:8000/index.html"):
        self.url = url
        self.driver = None

    def setup_driver(self):
        """Initialize Chrome WebDriver"""
        print("Initializing Chrome WebDriver...")
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')

        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
        print("✓ WebDriver initialized")

    def human_delay(self, min_sec=0.1, max_sec=0.5):
        """Add random human-like delay"""
        time.sleep(random.uniform(min_sec, max_sec))

    def type_like_human(self, element, text):
        """Type with human-like variable speed and occasional mistakes"""
        for char in text:
            element.send_keys(char)

            # Variable typing speed
            delay = random.uniform(0.05, 0.25)

            # Occasionally pause (thinking)
            if random.random() < 0.1:
                delay += random.uniform(0.3, 0.8)

            time.sleep(delay)

        # Occasionally make a typo and correct it
        if random.random() < 0.2:
            time.sleep(random.uniform(0.2, 0.5))
            element.send_keys(Keys.BACKSPACE)
            time.sleep(random.uniform(0.1, 0.3))
            element.send_keys(text[-1])

    def move_mouse_naturally(self, element):
        """Move mouse to element with curved path (human-like)"""
        actions = ActionChains(self.driver)

        # Get element location
        location = element.location

        # Move with some randomness
        for _ in range(random.randint(3, 8)):
            offset_x = random.randint(-50, 50)
            offset_y = random.randint(-50, 50)
            actions.move_by_offset(offset_x, offset_y)
            time.sleep(random.uniform(0.01, 0.05))

        # Move to element
        actions.move_to_element(element)
        actions.perform()

    def simulate_human_behavior_1(self):
        """
        Human Pattern 1: Natural form filling with mouse movement
        Characteristics: Variable timing, mouse movements, thinking pauses
        """
        print("\n" + "=" * 60)
        print("HUMAN PATTERN 1: Natural Form Filling")
        print("=" * 60)

        try:
            print("Loading page...")
            self.driver.get(self.url)

            # Read the page (human behavior)
            print("Reading page content (human behavior)...")
            self.human_delay(2.0, 4.0)

            # Scroll a bit
            self.driver.execute_script("window.scrollBy(0, 200)")
            self.human_delay(0.5, 1.0)

            # Move mouse around naturally
            print("Moving mouse naturally...")
            for _ in range(random.randint(10, 20)):
                x_offset = random.randint(-100, 100)
                y_offset = random.randint(-100, 100)
                self.driver.execute_script(
                    f"document.dispatchEvent(new MouseEvent('mousemove', {{clientX: {500 + x_offset}, clientY: {300 + y_offset}}}))"
                )
                time.sleep(random.uniform(0.05, 0.15))

            # Fill username
            print("Filling username field...")
            username_field = self.driver.find_element(By.ID, "username")
            self.move_mouse_naturally(username_field)
            self.human_delay(0.3, 0.7)
            username_field.click()
            self.human_delay(0.2, 0.5)
            self.type_like_human(username_field, "john_doe")

            # Pause (thinking)
            self.human_delay(0.5, 1.5)

            # Fill email
            print("Filling email field...")
            email_field = self.driver.find_element(By.ID, "email")
            self.move_mouse_naturally(email_field)
            self.human_delay(0.2, 0.5)
            email_field.click()
            self.human_delay(0.2, 0.4)
            self.type_like_human(email_field, "john.doe@example.com")

            # Pause again
            self.human_delay(0.8, 2.0)

            # Fill message
            print("Filling message field...")
            message_field = self.driver.find_element(By.ID, "message")
            self.move_mouse_naturally(message_field)
            self.human_delay(0.3, 0.6)
            message_field.click()
            self.human_delay(0.3, 0.7)
            self.type_like_human(message_field, "This is a test message written by a human user.")

            # Review before submitting (human behavior)
            print("Reviewing form...")
            self.human_delay(1.0, 2.5)

            # Scroll to button
            submit_btn = self.driver.find_element(By.ID, "submitBtn")
            self.driver.execute_script("arguments[0].scrollIntoView();", submit_btn)
            self.human_delay(0.5, 1.0)

            # Submit
            print("Submitting form...")
            self.move_mouse_naturally(submit_btn)
            self.human_delay(0.3, 0.7)
            submit_btn.click()

            # Wait for result
            print("Waiting for verification...")
            time.sleep(4)

            self.check_result()

        except Exception as e:
            print(f"✗ Error: {e}")

    def simulate_human_behavior_2(self):
        """
        Human Pattern 2: Fast but natural typing
        Characteristics: Quick but still human variance
        """
        print("\n" + "=" * 60)
        print("HUMAN PATTERN 2: Fast Human Typing")
        print("=" * 60)

        try:
            self.driver.get(self.url)

            # Quick read
            self.human_delay(1.0, 2.0)

            # Some mouse movement
            for _ in range(5):
                x = random.randint(100, 800)
                y = random.randint(100, 600)
                self.driver.execute_script(
                    f"document.dispatchEvent(new MouseEvent('mousemove', {{clientX: {x}, clientY: {y}}}))"
                )
                time.sleep(random.uniform(0.05, 0.1))

            # Fill form quickly but naturally
            username_field = self.driver.find_element(By.ID, "username")
            username_field.click()
            self.human_delay(0.1, 0.3)

            for char in "speedy_user":
                username_field.send_keys(char)
                time.sleep(random.uniform(0.08, 0.15))  # Fast but varied

            self.human_delay(0.3, 0.6)

            email_field = self.driver.find_element(By.ID, "email")
            email_field.click()
            self.human_delay(0.1, 0.2)

            for char in "speedy@fast.com":
                email_field.send_keys(char)
                time.sleep(random.uniform(0.06, 0.12))

            self.human_delay(0.4, 0.8)

            message_field = self.driver.find_element(By.ID, "message")
            message_field.click()
            self.human_delay(0.1, 0.3)
            message_field.send_keys("Quick message from a fast human typist!")

            self.human_delay(0.5, 1.0)

            submit_btn = self.driver.find_element(By.ID, "submitBtn")
            submit_btn.click()

            time.sleep(4)
            self.check_result()

        except Exception as e:
            print(f"✗ Error: {e}")

    def check_result(self):
        """Check and display verification result"""
        try:
            result_card = self.driver.find_element(By.ID, "resultCard")

            if result_card.is_displayed():
                result_title = self.driver.find_element(By.ID, "resultTitle").text
                result_message = self.driver.find_element(By.ID, "resultMessage").text

                print("\n" + "-" * 60)
                print("VERIFICATION RESULT:")
                print("-" * 60)
                print(f"Title: {result_title}")
                print(f"Message: {result_message}")
                print("-" * 60)

                # Check if human was correctly identified
                if "Success" in result_title or "human" in result_title.lower():
                    print("✓ SUCCESS: Human behavior was correctly recognized!")
                else:
                    print("✗ WARNING: Human was detected as bot (false positive)")
            else:
                print("✗ Result not displayed")

        except Exception as e:
            print(f"Could not read result: {e}")

    def run_all_tests(self):
        """Run all human simulation tests"""
        print("=" * 60)
        print("HUMAN BEHAVIOR SIMULATION TEST SUITE")
        print("=" * 60)
        print("\nThis will test if the CAPTCHA allows natural human behavior")
        print("Expected: All tests should be verified as HUMAN")

        self.setup_driver()

        try:
            # Test 1
            self.simulate_human_behavior_1()
            time.sleep(2)

            # Test 2
            self.simulate_human_behavior_2()
            time.sleep(2)

        finally:
            print("\n" + "=" * 60)
            print("Tests completed. Press Enter to close browser...")
            input()
            self.driver.quit()


def main():
    print("\nNOTE: Make sure the frontend is served at:")
    print("  http://localhost:8000/index.html")
    print("\nYou can use: python -m http.server 8000")
    print("\nPress Enter to start human simulation...")
    input()

    simulator = HumanSimulator()
    simulator.run_all_tests()


if __name__ == "__main__":
    main()