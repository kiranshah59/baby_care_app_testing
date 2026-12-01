"""
test_pregnancy.py - Pytest suite for Baby Care Pregnancy Dashboard (post-login).
"""
import os
import time
from pages.onboarding_page import OnboardingPage
from pages.signin_page import SigninPage
from pages.dashboard_page import DashboardPage
from pages.pregnancy_page import PregnancyPage

EMAIL = os.getenv("BABYCARE_EMAIL", "kiranshah9182@gmail.com")
PASSWORD = os.getenv("BABYCARE_PASSWORD", "hello@123")


class TestBabyCarePregnancy:

    def test_TC006_pregnancy_dashboard_and_navigation(self, driver):
        """
        Test Case ID: TC_BC_006
        Scenario: Sign in, dismiss 'Update App?' if shown, switch to Pregnancy tab,
                  verify dashboard cards, run VITAMIN/SYMPTOM/GALLERY flows, and verify bottom tabs.
        """
        onboarding = OnboardingPage(driver)
        signin = SigninPage(driver)
        dashboard = DashboardPage(driver)
        pregnancy = PregnancyPage(driver)

        # 1. Authenticate to reach post-login dashboard
        onboarding.complete_walkthrough()
        onboarding.navigate_to_signin_from_signup()
        assert signin.is_on_signin_screen(), "Failed to reach Sign In screen!"

        signin.enter_credentials(EMAIL, PASSWORD)
        signin.submit_signin()
        time.sleep(2)
        dashboard.handle_due_date_screen()
        assert dashboard.is_on_dashboard(timeout=20), "Failed to reach Dashboard after sign in!"

        # 2. Switch to Pregnancy phase tab (handles Update dialog & blocking Planning phase)
        pregnancy.select_phase_tab("Pregnancy")
        assert pregnancy.is_on_pregnancy_dashboard(timeout=15), "Pregnancy dashboard not loaded!"
        checks = pregnancy.verify_dashboard_elements()
        assert all(checks.values()), f"Missing Pregnancy dashboard sections: {checks}"
        pregnancy.take_screenshot("TC006_01_pregnancy_dashboard")

        # 3. Verify Quick Actions: VITAMIN, SYMPTOM, GALLERY
        pregnancy.open_vitamin_tracker()
        pregnancy.take_screenshot("TC006_02_vitamin")
        assert pregnancy.return_to_dashboard_home()

        pregnancy.open_symptom_log()
        pregnancy.take_screenshot("TC006_03_symptom")
        assert pregnancy.return_to_dashboard_home()

        pregnancy.open_gallery()
        pregnancy.take_screenshot("TC006_04_gallery")
        assert pregnancy.return_to_dashboard_home()

        # 4. Verify Bottom Navigation tabs and return Home
        for tab in ("Journey", "Health", "Shop", "Home"):
            pregnancy.navigate_bottom_tab(tab)
        pregnancy.take_screenshot("TC006_05_back_home")
        assert pregnancy.is_on_pregnancy_dashboard(timeout=10)
