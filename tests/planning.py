"""
planning.py - Automation & Exploratory QA Audit for Baby Care Planning Flow.

Covers User Flow:
  1. Start cleanly & log in (Onboarding -> Sign In with kiranshah9182@gmail.com / hello@123)
  2. Click 'Planning' top tab (backing out of initial Pregnancy setup if prompted on fresh login)
  3. Add a phase named 'third baby' and click 'Add Phase' / 'Save Phase'
  4. Handle Conceive & Pre-conception milestones -> 'Continue' (and detect if wrong route opened)
  5. Click 'Prep' bottom tab -> 'Add Period' -> select start & end date -> 'Add Log' + check errors
  6. Go to 'Shop' bottom tab -> click controls & products and report what works vs what does not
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
from pages.planning_page import PlanningPage
from utilities.common_utils import grant_app_permissions

EMAIL = os.getenv("BABYCARE_EMAIL", "kiranshah9182@gmail.com")
PASSWORD = os.getenv("BABYCARE_PASSWORD", "hello@123")


def get_driver(no_reset=False):
    """Connect to Appium server targeting Baby Care app."""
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


def ensure_logged_in(driver):
    """Log in via Onboarding -> Sign In if needed, then verify landing on tabbed Dashboard."""
    time.sleep(2)
    page = driver.page_source.lower()

    if any(kw in page for kw in ("planning", "pregnancy", "baby care", "add a phase")):
        print("  ✅ App is already logged in")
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


def recover_if_error_or_modal(driver, planning):
    """Recover cleanly if an error screen or blocking dialog is left open."""
    page = driver.page_source.lower()
    if "an error occurred" in page:
        print("  ⚠️ Error screen detected — capturing evidence and relaunching app...")
        planning.take_screenshot("planning_error_before_recover")
        driver.terminate_app("com.dwork.babycare")
        time.sleep(1)
        driver.activate_app("com.dwork.babycare")
        time.sleep(3)
    elif "select date" in page and "cancel" in page:
        planning._click_by_desc_or_contains("CANCEL", timeout=2)
        time.sleep(1)


def run_planning_automation():
    driver = None
    all_findings = {
        "phase_errors": [],
        "conceive_report": None,
        "prep_report": None,
        "shop_results": [],
    }

    try:
        print("=" * 65)
        print("🍼 BABY CARE APP: PLANNING + PREP + SHOP AUTOMATION")
        print("=" * 65)

        grant_app_permissions("com.dwork.babycare")
        driver = get_driver(no_reset=False)
        print("✅ Appium session active (fresh login)")

        ensure_logged_in(driver)
        planning = PlanningPage(driver)

        # ── Step 1: Click Planning ──
        print("\n📌 Step 1: Opening Planning tab...")
        planning.open_planning_tab()
        planning.take_screenshot("planning_01_tab")

        # Note if clicking Planning opened Pregnancy's 'Add a phase' instead of Planning's
        page_after_planning = driver.page_source.lower()
        if "my first pregnancy phase" in page_after_planning:
            msg = "Clicking 'Planning' after fresh login showed 'e.g. My first pregnancy phase' (Pregnancy prompt) instead of Planning!"
            print(f"  ⚠️ [QA Observation] {msg}")
            all_findings["phase_errors"].append(msg)

        # ── Step 2: Add phase 'third baby' & click Add Phase ──
        print("\n📌 Step 2: Creating phase 'third baby'...")
        try:
            planning.open_add_phase_screen()
            all_findings["phase_errors"].extend(planning.create_phase("third baby"))
            planning.take_screenshot("planning_02_after_add_phase")
        except Exception as exc:
            all_findings["phase_errors"].append(f"Exception in Add Phase: {exc}")
            planning.take_screenshot("planning_02_add_phase_error")
            print(f"  ⚠️ Add Phase step hit issue: {exc}")

        # ── Step 3: Conceive + Pre-conception milestones + Continue ──
        print("\n📌 Step 3: Completing Conceive & Pre-conception milestones...")
        try:
            conceive_report = planning.complete_conceive_and_milestones()
            all_findings["conceive_report"] = conceive_report
            planning.take_screenshot("planning_02b_after_conceive")
        except Exception as exc:
            all_findings["conceive_report"] = {"errors": [str(exc)]}
            planning.take_screenshot("planning_02b_conceive_error")
            print(f"  ⚠️ Conceive/Milestones step hit issue: {exc}")

        recover_if_error_or_modal(driver, planning)

        # ── Step 4: Prep -> Add Period -> Dates -> Add Log + check errors ──
        print("\n📌 Step 4: Opening Prep & logging period...")
        prep_report = planning.open_prep_and_log_period()
        all_findings["prep_report"] = prep_report

        recover_if_error_or_modal(driver, planning)

        # ── Step 5: Shop tab interactive audit ──
        print("\n🛍️ Step 5: Auditing Shop tab controls...")
        shop_results = planning.audit_shop_tab()
        all_findings["shop_results"] = shop_results

        # ── Final QA Findings Summary ──
        print("\n" + "=" * 65)
        print("📋 PLANNING / PREP / SHOP QA SUMMARY")
        print("=" * 65)
        print(f"• Add Phase findings      : {all_findings['phase_errors']}")
        print(f"• Conceive / Milestones   : {all_findings['conceive_report']}")
        print(f"• Prep / Period Log       : {all_findings['prep_report']}")
        print("• Shop Interactive Results:")
        for item in all_findings["shop_results"]:
            status = "✅ Works (UI changed)" if item["changed_ui"] and not item["errors"] else "⚠️ No UI change / Error"
            print(f"   - {item['item']}: {status} (errors={item['errors']})")
        print("=" * 65)

    except Exception as exc:
        print(f"\n❌ Planning automation encountered exception: {exc}")
        if driver:
            try:
                PlanningPage(driver).take_screenshot("planning_fatal_error")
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
    run_planning_automation()
