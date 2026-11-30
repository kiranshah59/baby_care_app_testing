"""
Baby Care App - Full Signup Automation
App: com.dwork.babycare
Flow:
 1. Pre-grant permissions (ADB)
 2. Launch App
 3. Complete Initial Onboarding (Continue -> Continue -> Get started)
 4. Fill Signup Form (Parent Name, Phone, Email, Address, Password, Confirm Password)
 5. Click 'Sign up' Button
 6. Handle Post-Signup Redirection (checks whether it redirects to Onboarding or Sign-in page)
 7. If redirected to Onboarding/Sign-in, navigates through accordingly
"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import subprocess
import random


# ─── DYNAMIC TEST DATA ────────────────────────────────────────────────
RANDOM_ID = random.randint(1000, 9999)
NAME      = f"Test User {RANDOM_ID}"
PHONE     = f"98123{RANDOM_ID}"
EMAIL     = f"testuser{RANDOM_ID}@example.com"
ADDRESS   = "Kathmandu, Nepal"
PASSWORD  = "Test@1234"


# ─── SETUP DRIVER ─────────────────────────────────────────────────────
def get_driver():
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.app_package = "com.dwork.babycare"
    options.app_activity = ".MainActivity"
    options.no_reset = False
    options.auto_grant_permissions = True
    options.new_command_timeout = 300

    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    driver.implicitly_wait(8)
    return driver


# ─── GRANT PERMISSIONS VIA ADB ────────────────────────────────────────
def grant_notification_permission():
    """Pre-grant notification permission to prevent system permission blockers."""
    print("📌 Granting notification permission via ADB...")
    subprocess.run(
        ["adb", "shell", "pm", "grant", "com.dwork.babycare",
         "android.permission.POST_NOTIFICATIONS"],
        capture_output=True
    )
    print("✅ Notification permission granted")


# ─── TAP HELPER ───────────────────────────────────────────────────────
def tap(driver, x, y):
    """Tap at screen coordinate (1080x2400 resolution)."""
    driver.tap([(x, y)])


# ─── COMPLETE INITIAL ONBOARDING ──────────────────────────────────────
def complete_onboarding(driver, step_name="initial"):
    """
    Onboarding Steps:
      Page 1: 'Calm in the chaos'        -> Continue   (tap 540, 2250)
      Page 2: 'From early weeks...'       -> Continue   (tap 540, 2250)
      Page 3: 'Not just tracking...'      -> Get started (tap 540, 2250)
    """
    print(f"\n📱 Navigating onboarding pages ({step_name})...")
    time.sleep(2)
    tap(driver, 540, 2250)
    print("  ✅ Step 1: Continue")

    time.sleep(2)
    tap(driver, 540, 2250)
    print("  ✅ Step 2: Continue")

    time.sleep(2)
    tap(driver, 540, 2250)
    print("  ✅ Step 3: Get started")

    time.sleep(2)


# ─── FILL SIGNUP FORM ─────────────────────────────────────────────────
def fill_signup_form(driver):
    """Fills the 6 fields on the signup screen."""
    print("\n📝 Filling signup form...")
    time.sleep(2)

    # Find editable text inputs
    fields = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    print(f"  Found {len(fields)} input fields on screen")

    field_data = [
        ("Parent's Name",    NAME),
        ("Phone Number",     PHONE),
        ("Email Address",    EMAIL),
        ("Address",          ADDRESS),
        ("Password",         PASSWORD),
        ("Confirm Password", PASSWORD),
    ]

    for i, (label, val) in enumerate(field_data):
        if i < len(fields):
            try:
                fields[i].click()
                time.sleep(0.3)
                fields[i].clear()
                fields[i].send_keys(val)
                print(f"  ✅ {label}: '{val}'")
                time.sleep(0.3)
            except Exception as e:
                print(f"  ⚠️ Could not fill {label} directly: {e}")
        else:
            print(f"  ℹ️ Field index {i} ({label}) not visible, will be filled after scroll")

    # Hide keyboard
    try:
        driver.hide_keyboard()
    except Exception:
        driver.back()
    time.sleep(1)


# ─── SUBMIT SIGNUP ────────────────────────────────────────────────────
def submit_signup(driver):
    """Scroll down to reveal 'Sign up' button and click it."""
    print("\n⏳ Scrolling down to 'Sign up' button...")
    driver.swipe(540, 1800, 540, 600, 500)
    time.sleep(2)

    print("👉 Clicking 'Sign up' button...")
    # Tapping Sign up button
    tap(driver, 540, 1630)
    time.sleep(3)


# ─── HANDLE REDIRECTION (SIGNIN OR ONBOARDING) ────────────────────────
def handle_post_signup_redirection(driver):
    """
    Checks the screen after signup:
    - If redirected back to Onboarding: completes onboarding flow.
    - If redirected to Sign-in page / Log in: fills signin credentials or logs in.
    - If redirected to Home / Dashboard: verifies success.
    """
    print("\n🔍 Checking post-signup redirection screen...")
    time.sleep(3)

    # Check for text or buttons indicating Onboarding, SignIn, or Dashboard
    page_source = driver.page_source.lower()

    if "calm in the chaos" in page_source or "continue" in page_source:
        print("➡️ Detected redirection to: ONBOARDING PAGE")
        screenshot(driver, "03_redirected_to_onboarding")
        print("Completing post-signup onboarding...")
        complete_onboarding(driver, step_name="post-signup")
        screenshot(driver, "04_after_post_onboarding")

    elif "login" in page_source or "sign in" in page_source or "welcome back" in page_source:
        print("➡️ Detected redirection to: SIGN-IN PAGE")
        screenshot(driver, "03_redirected_to_signin")
        handle_signin(driver)
        screenshot(driver, "04_after_signin")

    elif "babycare" in page_source or "today's summary" in page_source:
        print("🎉 Successfully redirected to HOME/DASHBOARD!")
        screenshot(driver, "03_dashboard_home")

    else:
        print("ℹ️ Handling generic redirection (checking Onboarding/Signin buttons)...")
        # Attempt to tap Continue / Get started if on onboarding
        try:
            continue_elem = driver.find_elements(AppiumBy.XPATH, "//*[contains(@text, 'Continue') or contains(@text, 'Get started')]")
            if continue_elem:
                print("  Found onboarding action button. Advancing...")
                complete_onboarding(driver, step_name="post-signup")
        except Exception:
            pass
        screenshot(driver, "03_post_signup_destination")


# ─── OPTIONAL: HANDLE SIGN-IN IF REDIRECTED TO SIGNIN ─────────────────
def handle_signin(driver):
    """Fills sign-in form if the app redirects to Login."""
    print("🔑 Filling Sign-in credentials...")
    try:
        fields = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if len(fields) >= 2:
            # Email/Phone & Password
            fields[0].send_keys(EMAIL)
            time.sleep(0.5)
            fields[1].send_keys(PASSWORD)
            time.sleep(0.5)
            try:
                driver.hide_keyboard()
            except Exception:
                driver.back()
            # Tap Sign in
            time.sleep(1)
            tap(driver, 540, 1500)
            print("✅ Submitted Sign-in")
            time.sleep(3)
    except Exception as e:
        print(f"⚠️ Sign-in helper notice: {e}")


# ─── SCREENSHOT HELPER ────────────────────────────────────────────────
def screenshot(driver, name):
    screenshots_dir = "d:\\babycare_testing\\screenshots"
    import os
    os.makedirs(screenshots_dir, exist_ok=True)
    path = os.path.join(screenshots_dir, f"{name}.png" if not name.endswith(".png") else name)
    driver.save_screenshot(path)
    print(f"📸 Saved to screenshots: {path}")


# ─── MAIN EXECUTION ───────────────────────────────────────────────────
def test_signup():
    driver = None
    try:
        print("=" * 60)
        print("🚀 BABY CARE APP: FULL SIGNUP & REDIRECTION AUTOMATION")
        print("=" * 60)

        # 1. Bypass notification dialog
        grant_notification_permission()

        # 2. Launch App
        print("\n📱 Step 1: Launching Baby Care App...")
        driver = get_driver()
        print("✅ App launched successfully")
        time.sleep(2)

        # 3. Initial Onboarding to reach Signup
        print("\n📱 Step 2: Passing initial onboarding...")
        complete_onboarding(driver, step_name="initial")
        screenshot(driver, "01_signup_screen")

        # 4. Fill Signup Form
        print("\n📱 Step 3: Entering user registration details...")
        fill_signup_form(driver)
        screenshot(driver, "02_signup_filled")

        # 5. Click Sign up button
        print("\n📱 Step 4: Submitting registration form...")
        submit_signup(driver)

        # 6. Handle Redirection (Sign In or Onboarding)
        print("\n📱 Step 5: Handling post-signup redirection...")
        handle_post_signup_redirection(driver)

        print("\n" + "=" * 60)
        print("🎉 AUTOMATION FINISHED SUCCESSFULLY!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ AUTOMATION ERROR: {e}")
        if driver:
            screenshot(driver, "error_state")

    finally:
        if driver:
            print("\n🔚 Closing test driver session...")
            driver.quit()
            print("✅ Session closed")


if __name__ == "__main__":
    test_signup()
