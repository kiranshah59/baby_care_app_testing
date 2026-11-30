"""
signup_page.py - Page Object for Baby Care Registration Screen.
"""
import sys
import os
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pages.base_page import BasePage
except ModuleNotFoundError:
    from base_page import BasePage

from appium.webdriver.common.appiumby import AppiumBy

class SignupPage(BasePage):
    # Form Field Elements
    EDIT_TEXT_CLASS = "android.widget.EditText"

    # Coordinates
    SIGN_UP_BTN_X = 540
    SIGN_UP_BTN_Y = 1630

    def is_on_signup_screen(self):
        """Verifies if user is on the Registration / Create your nurturing space screen."""
        return self.is_text_present("Create your") or self.is_text_present("PARENT'S NAME")

    def fill_registration_form(self, name, phone, email, address, password, confirm_password):
        """
        Fills the 6 input fields on the registration form:
        Index 0: Parent's Name
        Index 1: Phone Number
        Index 2: Email Address
        Index 3: Address
        Index 4: Password
        Index 5: Confirm Password
        """
        time.sleep(2)
        fields = self.find_elements(AppiumBy.CLASS_NAME, self.EDIT_TEXT_CLASS)

        values = [name, phone, email, address, password, confirm_password]
        labels = ["Parent's Name", "Phone Number", "Email Address", "Address", "Password", "Confirm Password"]

        for i, val in enumerate(values):
            if i < len(fields) and val is not None:
                try:
                    fields[i].click()
                    time.sleep(0.3)
                    fields[i].clear()
                    if val != "":
                        fields[i].send_keys(val)
                    time.sleep(0.3)
                except Exception as e:
                    print(f"    [Warning] Could not fill {labels[i]}: {e}")

        self.hide_keyboard()
        time.sleep(1)

    def submit_signup(self):
        """Scrolls down to the Sign up button and clicks it."""
        print("  [SignupPage] Scrolling down to reveal 'Sign up' action button...")
        self.swipe(540, 1800, 540, 600, 500)
        time.sleep(1.5)
        print("  [SignupPage] Tapping 'Sign up'...")
        self.tap(self.SIGN_UP_BTN_X, self.SIGN_UP_BTN_Y)
        time.sleep(3)
