"""
signin_page.py - Page Object for Baby Care Sign In screen ('Welcome back! 👋').

Sign In screen elements (from uiautomator dump):
  - Title:         content-desc="Welcome\nback! 👋"
  - Email field:   EditText, hint="example@mail.com"
  - Password field: EditText, hint="Enter your password", password=true
  - Sign In button: Button, content-desc="Sign In"
  - Forgot password: content-desc="Forgot password?"
"""
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pages.base_page import BasePage
except ModuleNotFoundError:
    from base_page import BasePage

from appium.webdriver.common.appiumby import AppiumBy


class SigninPage(BasePage):
    # Element locators
    EDIT_TEXT_CLASS = "android.widget.EditText"

    def is_on_signin_screen(self):
        """
        Verify presence on 'Welcome back!' Sign In screen.
        Uses multiple detection methods for reliability.
        """
        # Method 1: Check page_source for Flutter content-desc text
        try:
            page = self.driver.page_source
            if "Welcome" in page and "back" in page:
                print("  [SigninPage] Detected 'Welcome back' in page source ✓")
                return True
        except Exception:
            pass

        # Method 2: Check by accessibility_id
        try:
            self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, "Sign In")
            print("  [SigninPage] Found 'Sign In' button via ACCESSIBILITY_ID ✓")
            return True
        except Exception:
            pass

        # Method 3: Check for email hint
        try:
            page = self.driver.page_source
            if "example@mail.com" in page and "Enter your password" in page:
                print("  [SigninPage] Found email/password hints in page source ✓")
                return True
        except Exception:
            pass

        # Method 4: Check for content-desc via page source
        try:
            page = self.driver.page_source
            if "EMAIL ADDRESS" in page and "PASSWORD" in page and "Sign In" in page:
                return True
        except Exception:
            pass

        print("  [SigninPage] ✗ Could not confirm Sign In screen")
        return False

    def enter_credentials(self, email, password):
        """
        Fill in Email and Password fields on the Sign In screen.
        
        From UI dump:
          - Email:    EditText, hint="example@mail.com", bounds=[54,863][1026,1037]
          - Password: EditText, hint="Enter your password", bounds=[54,1182][1026,1356]
        """
        time.sleep(1)
        fields = self.find_elements(AppiumBy.CLASS_NAME, self.EDIT_TEXT_CLASS)
        print(f"  [SigninPage] Found {len(fields)} EditText fields")

        if len(fields) >= 2:
            # Field 0: Email Address
            print(f"  [SigninPage] Entering email: {email}")
            fields[0].click()
            time.sleep(0.3)
            fields[0].clear()
            fields[0].send_keys(email)
            time.sleep(0.5)

            # Field 1: Password
            print(f"  [SigninPage] Entering password: ***")
            fields[1].click()
            time.sleep(0.3)
            fields[1].clear()
            fields[1].send_keys(password)
        else:
            # Fallback: tap coordinates from UI dump
            print("  [SigninPage] Falling back to coordinate-based input")
            # Email field center: (540, 950)
            self.tap(540, 950)
            time.sleep(0.5)
            self.driver.execute_script("mobile: shell", {"command": f"input text {email}"})
            # Password field center: (540, 1269)
            self.tap(540, 1269)
            time.sleep(0.5)
            self.driver.execute_script("mobile: shell", {"command": f"input text {password}"})

        # Dismiss keyboard safely (avoid back() which may navigate away)
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except Exception:
            pass  # Keyboard may not be shown
        time.sleep(1)

    def submit_signin(self):
        """
        Click the 'Sign In →' button.
        
        From UI dump: Button, content-desc="Sign In", bounds=[54,2045][1026,2218]
        """
        # Strategy 1: Find button by accessibility_id
        try:
            signin_btn = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, "Sign In")
            signin_btn.click()
            print("  [SigninPage] Clicked 'Sign In' button via ACCESSIBILITY_ID ✓")
        except Exception:
            # Strategy 2: Coordinate tap - button center at (540, 2131)
            print("  [SigninPage] Clicking 'Sign In' via coordinate tap (540, 2131)...")
            self.tap(540, 2131)

        time.sleep(5)  # Wait for login API call + screen transition
