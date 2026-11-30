"""
onboarding_page.py - Page Object for Initial 3-Step Walkthrough.
Handles the 3 onboarding slides and navigation to the Sign In screen.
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


class OnboardingPage(BasePage):
    # "Continue" / "Get started" button coordinate (1080x2400 screen)
    ACTION_BTN_X = 540
    ACTION_BTN_Y = 2250

    def complete_walkthrough(self):
        """Advances through the 3 onboarding slides to reach the Registration screen."""
        print("\n  [Onboarding] Navigating Slide 1 -> Continue")
        time.sleep(2)
        self.tap(self.ACTION_BTN_X, self.ACTION_BTN_Y)

        print("  [Onboarding] Navigating Slide 2 -> Continue")
        time.sleep(2)
        self.tap(self.ACTION_BTN_X, self.ACTION_BTN_Y)

        print("  [Onboarding] Navigating Slide 3 -> Get started")
        time.sleep(2)
        self.tap(self.ACTION_BTN_X, self.ACTION_BTN_Y)
        time.sleep(2)

    def navigate_to_signin_from_signup(self):
        """
        From the Registration screen, scrolls down and taps 'Log in' link
        to reach the Sign In screen.
        
        Uses accessibility_id locator (content-desc="Log in") which is reliable.
        Falls back to UiScrollable + coordinate tap if needed.
        """
        print("  [Navigation] Scrolling to bottom of Registration screen...")

        # Strategy 1: Scroll down to make "Log in" visible, then find by accessibility_id
        self.swipe(540, 2000, 540, 400, 500)
        time.sleep(1.5)

        try:
            # The "Log in" link has content-desc="Log in" in the Flutter UI hierarchy
            login_elem = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, "Log in")
            login_elem.click()
            print("  [Navigation] Clicked 'Log in' via ACCESSIBILITY_ID ✓")
            time.sleep(3)
            return
        except Exception as e:
            print(f"  [Navigation] ACCESSIBILITY_ID 'Log in' not found: {e}")

        # Strategy 2: Try UiAutomator2 content-desc selector
        try:
            login_elem = self.driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().descriptionContains("Log in")'
            )
            login_elem.click()
            print("  [Navigation] Clicked 'Log in' via UiAutomator ✓")
            time.sleep(3)
            return
        except Exception as e:
            print(f"  [Navigation] UiAutomator 'Log in' not found: {e}")

        # Strategy 3: Coordinate tap as last resort
        # From UI dump: "Log in" bounds="[732,2179][851,2240]" (after scroll)
        print("  [Navigation] Falling back to coordinate tap (791, 2209)...")
        self.tap(791, 2209)
        time.sleep(3)
