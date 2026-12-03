"""
baby_care.py - Exhaustive Step-by-Step Automation & QA Runner for Baby Care Flow.

Flow:
  1. Fresh Login -> Dismiss 'Update App?' -> Switch to 'Baby Care' tab
  2. Test Home controls: Settings gear, '+ Add Child' validation, TODAY'S SUMMARY, Tips article
  3. Test FEED: Breastfeed timer & Left/Right side + Bottle feed input & Save
  4. Test SLEEP: Bed/Wake time pickers, Sleep Quality (Restless/Normal/Peaceful), Observations & Save
  5. Test DIAPER: Wet/Dirty/Both, Stool Color, Notes & Save
  6. Test Bottom Tab 'Baby': Switcher, Edit pencil, Milestone, + Add Measurement, View Chart, Recent Logs
  7. Test Bottom Tab 'Health': Overdue badge mismatch check, Book Visit, View Schedule, Scroll check
  8. Test Bottom Tab 'Shop' & return 'Home': verify final TODAY'S SUMMARY counters
"""
import os
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

from pages.onboarding_page import OnboardingPage
from pages.signin_page import SigninPage
from pages.dashboard_page import DashboardPage
from pages.baby_care_page import BabyCarePage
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
    driver.implicitly_wait(6)
    return driver


def _navigate_to_signin_safely(driver, signin):
    """Scroll down the Registration screen until the 'Log in' button is visible and tap it."""
    driver.implicitly_wait(0.5)
    try:
        for _ in range(4):
            page = driver.page_source
            if ("Welcome" in page and "back" in page) or "Enter your password" in page:
                return
            if "choose an account" in page.lower():
                driver.back()
                time.sleep(1)
            btns = driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "Log in")
            if not btns:
                btns = driver.find_elements(
                    AppiumBy.XPATH,
                    '//*[contains(@content-desc, "Log in") or contains(@text, "Log in")]',
                )
            for b in btns:
                try:
                    if b.is_displayed():
                        r = b.rect
                        cx, cy = r["x"] + r["width"] // 2, r["y"] + r["height"] // 2
                        driver.tap([(cx, cy)], 150)
                        time.sleep(1.5)
                        if signin.is_on_signin_screen():
                            return
                except Exception:
                    pass
            driver.swipe(540, 1900, 540, 450, 500)
            time.sleep(0.8)
    finally:
        driver.implicitly_wait(6)


def ensure_logged_in(driver):
    """Wait past splash screen and authenticate cleanly via Onboarding -> Sign In if needed."""
    for _ in range(12):
        page = driver.page_source.lower()
        if any(kw in page for kw in ("calm in the chaos", "create your", "welcome", "planning", "pregnancy", "baby care", "update app")):
            break
        time.sleep(1)

    page = driver.page_source.lower()
    if any(kw in page for kw in ("planning", "pregnancy", "baby care", "today's summary", "update app")):
        print("  ✅ App is already logged in on Dashboard")
        return

    onboarding = OnboardingPage(driver)
    signin = SigninPage(driver)
    dashboard = DashboardPage(driver)

    if "calm in the chaos" in page or "continue" in page or "get started" in page:
        onboarding.complete_walkthrough()
        time.sleep(1.5)

    if not signin.is_on_signin_screen():
        _navigate_to_signin_safely(driver, signin)

    assert signin.is_on_signin_screen(), "Failed to reach Sign In screen!"
    signin.enter_credentials(EMAIL, PASSWORD)
    signin.submit_signin()
    time.sleep(2)
    dashboard.handle_due_date_screen()
    assert dashboard.is_on_dashboard(timeout=20), "Failed to reach dashboard after sign in!"
    driver.implicitly_wait(0.5)


def run_baby_care_automation():
    driver = None
    findings = {}
    try:
        print("=" * 70)
        print("👶 BABY CARE APP: EXHAUSTIVE BABY CARE AUTOMATION & BUG AUDIT")
        print("=" * 70)

        grant_app_permissions("com.dwork.babycare")
        driver = get_driver(no_reset=False)
        print("✅ Appium session active (fresh login)")

        ensure_logged_in(driver)
        try:
            driver.update_settings({"waitForIdleTimeout": 500})
        except Exception:
            pass
        bc = BabyCarePage(driver)

        # Step 1: Switch to Baby Care tab & verify dashboard + home controls
        print("\n📌 Step 1: Switching to 'Baby Care' tab & testing Home controls...")
        bc.select_baby_care_tab()
        findings["dashboard_checks"] = bc.verify_dashboard_elements()
        bc.take_screenshot("bc_00_dashboard")
        findings["home_controls"] = bc.audit_home_controls()

        # Step 2: FEED
        print("\n🍼 Step 2: Testing FEED flow (Breastfeed & Bottle)...")
        findings["feed"] = bc.run_feed_flow()

        # Step 3: SLEEP
        print("\n😴 Step 3: Testing SLEEP flow (Restful Night)...")
        findings["sleep"] = bc.run_sleep_flow()

        # Step 4: DIAPER
        print("\n🧷 Step 4: Testing DIAPER flow...")
        findings["diaper"] = bc.run_diaper_flow()

        # Step 5: Bottom Tab -> Baby
        print("\n👶 Step 5: Auditing Bottom Tab 'Baby' (Edit, Milestone, Measurement, Chart)...")
        findings["baby_tab"] = bc.audit_baby_tab()

        # Step 6: Bottom Tab -> Health
        print("\n🩺 Step 6: Auditing Bottom Tab 'Health' (Book Visit, View Schedule)...")
        findings["health_tab"] = bc.audit_health_tab()

        # Step 7: Bottom Tab -> Shop & Return Home
        print("\n🛍️ Step 7: Auditing Bottom Tab 'Shop' & returning Home...")
        findings["shop_and_home"] = bc.audit_shop_and_return_home()

        # Final Summary Report
        print("\n" + "=" * 70)
        print("📋 EXHAUSTIVE BABY CARE QA REPORT")
        print("=" * 70)
        print(f"• Dashboard Checks  : {findings['dashboard_checks']}")
        print(f"• Home Controls     : {findings['home_controls']}")
        print(f"• FEED Flow         : {findings['feed']}")
        print(f"• SLEEP Flow        : {findings['sleep']}")
        print(f"• DIAPER Flow       : {findings['diaper']}")
        print(f"• Baby Tab Audit    : {findings['baby_tab']}")
        print(f"• Health Tab Audit  : {findings['health_tab']}")
        print("• Shop Controls     :")
        for item in findings["shop_and_home"]["shop"]:
            status = "✅ Works" if item["changed_ui"] and not item["errors"] else "⚠️ No UI change / Issue"
            print(f"   - {item['item']}: {status} (errors={item['errors']})")
        print(f"• Final Summary     : returned_home={findings['shop_and_home']['returned_home']}, summary={findings['shop_and_home']['final_summary']}")
        print("=" * 70)

    except Exception as exc:
        print(f"\n❌ Baby Care automation encountered exception: {exc}")
        if driver:
            try:
                BabyCarePage(driver).take_screenshot("bc_fatal_error")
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
    run_baby_care_automation()
