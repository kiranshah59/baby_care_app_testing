"""
pregnancy.py - Exhaustive Step-by-Step Pregnancy Automation & Test Case Runner.

Clicks every interactive button, fills requested form values, uploads a real sample
photo in Gallery / Health Report, audits Shop controls, and outputs structured
Test Case pass/fail/bug results.
"""
import os
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from appium import webdriver
from appium.options.android import UiAutomator2Options

from pages.onboarding_page import OnboardingPage
from pages.signin_page import SigninPage
from pages.dashboard_page import DashboardPage
from pages.pregnancy_page import PregnancyPage
from utilities.common_utils import grant_app_permissions

EMAIL = os.getenv("BABYCARE_EMAIL", "kiranshah9182@gmail.com")
PASSWORD = os.getenv("BABYCARE_PASSWORD", "hello@123")


def get_driver(no_reset=False):
    """Create Appium driver targeting Baby Care app."""
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.dwork.babycare"
    options.app_activity = "com.dwork.babycare.MainActivity"
    options.no_reset = no_reset
    options.auto_grant_permissions = True
    options.new_command_timeout = 300

    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    # Keep implicit wait tiny so explicit WebDriverWait polls cleanly without multi-second stalls
    driver.implicitly_wait(0.5)
    return driver


def ensure_logged_in(driver):
    """Authenticate cleanly via Onboarding -> Sign In if not already logged in."""
    time.sleep(2)
    page = driver.page_source.lower()

    if any(kw in page for kw in ("planning", "pregnancy", "baby care", "today's summary", "update app")):
        print("  ✅ App is already logged in on Dashboard")
        return

    onboarding = OnboardingPage(driver)
    signin = SigninPage(driver)
    dashboard = DashboardPage(driver)

    if "calm in the chaos" in page or "continue" in page or "get started" in page:
        onboarding.complete_walkthrough()
        onboarding.navigate_to_signin_from_signup()
    elif "create your" in page and "nurturing" in page:
        onboarding.navigate_to_signin_from_signup()

    if signin.is_on_signin_screen():
        signin.enter_credentials(EMAIL, PASSWORD)
        signin.submit_signin()
        time.sleep(2)
        dashboard.handle_due_date_screen()
        assert dashboard.is_on_dashboard(timeout=20), "Failed to reach dashboard after sign in!"


def run_pregnancy_automation():
    driver = None
    findings = {}
    try:
        print("=" * 70)
        print("🤰 BABY CARE APP: EXHAUSTIVE PREGNANCY AUTOMATION & TEST DISCOVERY")
        print("=" * 70)

        grant_app_permissions("com.dwork.babycare")
        driver = get_driver(no_reset=False)
        print("✅ Appium session active (fresh login)")

        ensure_logged_in(driver)
        pregnancy = PregnancyPage(driver)

        # Step 1: Switch to Pregnancy & verify Dashboard + top controls + Community Post
        print("\n📌 Step 1: Pregnancy Dashboard, Settings, Phase Sheet & Community Post...")
        pregnancy.select_phase_tab("Pregnancy")
        assert pregnancy.is_on_pregnancy_dashboard(timeout=15), "Pregnancy dashboard did not load!"
        findings["dashboard_checks"] = pregnancy.verify_dashboard_elements()
        pregnancy.take_screenshot("preg_ex_00_dashboard")
        findings["dashboard_controls"] = pregnancy.audit_dashboard_controls()

        # Step 2: VITAMIN (Add custom vitamin + Dates + Toggle + Log + Occasional + Reminders)
        print("\n💊 Step 2: Exhaustive VITAMIN flow...")
        findings["vitamin"] = pregnancy.run_exhaustive_vitamin_flow()

        # Step 3: SYMPTOM (Weight + BP + Mood + Kicks + Custom Symptom + Save Log)
        print("\n🩺 Step 3: Exhaustive SYMPTOM flow...")
        findings["symptom"] = pregnancy.run_exhaustive_symptom_flow()

        # Step 4: GALLERY (Photo upload + Caption + New Tag + Save + Viewer)
        print("\n🖼️ Step 4: Exhaustive GALLERY & Photo Upload flow...")
        findings["gallery"] = pregnancy.run_exhaustive_gallery_flow()

        # Step 5: Bottom Tabs (Journey, Health Quick Log + Attach + Retry, Shop All Controls, Home)
        print("\n🧭 Step 5: Exhaustive Bottom Tabs (Journey -> Health -> Shop -> Home)...")
        findings["bottom_tabs"] = pregnancy.run_exhaustive_bottom_tabs()

        # Print Complete Results Summary
        print("\n" + "=" * 70)
        print("📋 EXHAUSTIVE PREGNANCY QA REPORT")
        print("=" * 70)
        print(f"• Dashboard Checks  : {findings['dashboard_checks']}")
        print(f"• Settings / Phase  : settings={findings['dashboard_controls']['settings_gear']['changed_ui']}, phase_dd={findings['dashboard_controls']['phase_dropdown']['clicked']}, ultrasound={findings['dashboard_controls']['ultrasound_card']}")
        print(f"• Community JOIN/+  : {findings['dashboard_controls']['community']}")
        print(f"• VITAMIN Flow      : {findings['vitamin']}")
        print(f"• SYMPTOM Flow      : {findings['symptom']}")
        print(f"• GALLERY Flow      : {findings['gallery']}")
        print(f"• Journey Typo Bug  : Comming soon={findings['bottom_tabs']['journey']['typo_comming_soon']}")
        print(f"• Health Quick Log  : {findings['bottom_tabs']['health']}")
        print("• Shop Controls     :")
        for item in findings["bottom_tabs"]["shop"]:
            status = "✅ Works" if item["changed_ui"] and not item["errors"] else "⚠️ No UI change / Issue"
            print(f"   - {item['item']}: {status} (errors={item['errors']})")
        print(f"• Final Summary     : returned_home={findings['bottom_tabs']['returned_home']}, summary={findings['bottom_tabs']['final_summary_labels']}")
        print("=" * 70)

    except Exception as exc:
        print(f"\n❌ Pregnancy automation encountered exception: {exc}")
        if driver:
            try:
                PregnancyPage(driver).take_screenshot("preg_ex_fatal_error")
            except Exception:
                pass
        raise
    finally:
        if driver:
            print("\n🔚 Closing driver session...")
            try:
                driver.quit()
            except Exception:
                pass
            print("✅ Driver closed")


if __name__ == "__main__":
    run_pregnancy_automation()
