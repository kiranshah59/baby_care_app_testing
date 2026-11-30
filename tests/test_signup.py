"""
test_signup.py - Test Suite for Baby Care Registration & Onboarding.
"""
import pytest
import time
from pages.onboarding_page import OnboardingPage
from pages.signup_page import SignupPage
from test_data.signup_data import get_random_valid_user, INVALID_EMPTY_DATA, INVALID_MISMATCH_PASSWORDS

class TestBabyCareSignup:

    def test_TC001_complete_onboarding_and_reach_signup(self, driver):
        """
        Test Case ID: TC_BC_001
        Scenario: User completes the 3 onboarding screens and arrives at the Registration page.
        """
        onboarding = OnboardingPage(driver)
        signup = SignupPage(driver)

        # Complete initial 3 onboarding steps
        onboarding.complete_walkthrough()
        onboarding.take_screenshot("TC001_signup_screen_reached")

        # Assertion: Verify we landed on Signup page
        assert signup.is_on_signup_screen(), "Expected to be on Signup screen after completing onboarding!"

    def test_TC002_signup_with_valid_credentials(self, driver):
        """
        Test Case ID: TC_BC_002
        Scenario: User registers with a newly generated valid dataset.
        Expected: App accepts registration and progresses to post-registration screen.
        """
        onboarding = OnboardingPage(driver)
        signup = SignupPage(driver)
        user_data = get_random_valid_user()

        print(f"\n[Test Data] Testing with user: {user_data['email']}")

        # 1. Onboarding
        onboarding.complete_walkthrough()
        assert signup.is_on_signup_screen()

        # 2. Fill Form
        signup.fill_registration_form(
            name=user_data["name"],
            phone=user_data["phone"],
            email=user_data["email"],
            address=user_data["address"],
            password=user_data["password"],
            confirm_password=user_data["confirm_password"]
        )
        signup.take_screenshot("TC002_form_filled")

        # 3. Submit
        signup.submit_signup()
        signup.take_screenshot("TC002_after_submission")

        # 4. Verification Assertion
        time.sleep(3)
        page_source = driver.page_source.lower()
        has_navigated = ("calm in the chaos" in page_source or 
                         "login" in page_source or 
                         "sign in" in page_source or 
                         "babycare" in page_source)
        assert has_navigated, "Application did not navigate after submitting valid registration form!"
