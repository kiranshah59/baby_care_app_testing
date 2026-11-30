"""
test_signin.py - Pytest test for Baby Care Sign In + Dashboard verification.

Flow: Onboarding (3 slides) → Registration → Tap 'Log in' → Sign In screen
      → Enter email/password → Click 'Sign In →' → Verify Dashboard loaded
"""
import pytest
import time
from pages.onboarding_page import OnboardingPage
from pages.signin_page import SigninPage
from pages.dashboard_page import DashboardPage


class TestBabyCareSignin:

    def test_TC005_signin_with_valid_credentials_and_reach_dashboard(self, driver):
        """
        Test Case ID: TC_BC_005
        Scenario: User signs in with valid credentials and arrives on the Dashboard.
        Expected: App navigates to Dashboard showing Planning/Pregnancy/Baby Care tabs,
                  'No active phase', and bottom nav (Cycle/Prep/Health/Shop).
        """
        onboarding = OnboardingPage(driver)
        signin = SigninPage(driver)
        dashboard = DashboardPage(driver)

        # ── Step 1: Complete onboarding walkthrough (3 slides) ──
        onboarding.complete_walkthrough()
        print("  ✓ Onboarding completed")

        # ── Step 2: Navigate from Registration → Sign In ──
        onboarding.navigate_to_signin_from_signup()

        # ── Step 3: Verify we landed on Sign In screen ──
        signin.take_screenshot("TC005_01_signin_screen")

        if not signin.is_on_signin_screen():
            # Retry: scroll down again and try to tap 'Log in'
            print("  [Retry] First attempt failed, retrying navigation...")
            driver.swipe(540, 2000, 540, 400, 500)
            time.sleep(1.5)
            try:
                login_elem = driver.find_element("accessibility id", "Log in")
                login_elem.click()
                time.sleep(3)
            except Exception:
                driver.tap([(791, 2209)])
                time.sleep(3)

        assert signin.is_on_signin_screen(), \
            "Failed to reach Sign In screen ('Welcome back!')!"
        print("  ✓ On Sign In screen")

        # ── Step 4: Enter credentials and submit ──
        signin.enter_credentials("kiranshah9182@gmail.com", "hello@123")
        signin.take_screenshot("TC005_02_credentials_entered")
        signin.submit_signin()
        print("  ✓ Credentials entered and Sign In clicked")

        # ── Step 5: Verify Dashboard loaded ──
        print("  [Verification] Checking if app transitioned to Dashboard...")
        
        # Handle potential 'due date' screen on first login
        dashboard.handle_due_date_screen()
        
        dashboard_reached = dashboard.is_on_dashboard(timeout=20)
        
        # Take screenshot of the actual dashboard (before driver cleanup)
        time.sleep(1)
        dashboard.take_screenshot("TC005_03_dashboard_result")

        assert dashboard_reached, (
            "FAILED: App did not reach Dashboard after sign in! "
            "Expected: Planning/Pregnancy/Baby Care tabs, 'No active phase', "
            "bottom nav (Cycle/Prep/Health/Shop)."
        )
        print("  🎉 TEST PASSED: Successfully signed in and reached Dashboard!")
