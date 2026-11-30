"""
Baby Care App - Sign In Automation
App: com.dwork.babycare
Credentials:
  Email: kiranshah9182@gmail.com
  Password: hello@123

Flow:
 1. Grant system permissions via ADB
 2. Launch App
 3. Complete Initial 3-step Onboarding (Continue -> Continue -> Get started)
 4. On Registration screen, scroll down & click 'Log in' link
 5. On 'Welcome back!' Sign In screen, enter Email and Password
 6. Tap 'Sign In ->' button
 7. Verify login success / landing on post-login Dashboard (Planning / Pregnancy / Baby Care / Cycle / Prep / Health / Shop)
"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
import time
import subprocess
import os


# ─── USER CREDENTIALS ─────────────────────────────────────────────────
EMAIL    = "kiranshah9182@gmail.com"
PASSWORD = "hello@123"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(PROJECT_ROOT, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


# ─── SETUP DRIVER ─────────────────────────────────────────────────────
def get_driver():
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.dwork.babycare"
    options.app_activity = "com.dwork.babycare.MainActivity"
    options.no_reset = False
    options.auto_grant_permissions = True
    options.new_command_timeout = 300

    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    driver.implicitly_wait(6)
    return driver


# ─── GRANT PERMISSIONS VIA ADB ────────────────────────────────────────
def grant_permissions():
    """Ensure notification permission is granted so no system popup blocks the flow."""
    print("📌 Pre-granting app permissions...")
    subprocess.run(
        ["adb", "shell", "pm", "grant", "com.dwork.babycare",
         "android.permission.POST_NOTIFICATIONS"],
        capture_output=True
    )
    print("✅ Permissions granted")


# ─── HELPERS ──────────────────────────────────────────────────────────
def tap(driver, x, y):
    """Tap at screen coordinates (1080x2400)."""
    driver.tap([(x, y)])


def screenshot(driver, name):
    """Save screenshot directly into screenshots/ directory."""
    filename = f"{name}.png" if not name.endswith(".png") else name
    path = os.path.join(SCREENSHOTS_DIR, filename)
    driver.save_screenshot(path)
    print(f"📸 Screenshot saved: {path}")


# ─── STEP 1: ONBOARDING ───────────────────────────────────────────────
def complete_onboarding(driver):
    """Pass the initial 3 onboarding walkthrough screens."""
    print("\n📱 Step 1: Navigating through onboarding screens...")
    time.sleep(2)

    # Slide 1: Continue
    tap(driver, 540, 2250)
    print("  ✅ Slide 1 -> Continue")
    time.sleep(2)

    # Slide 2: Continue
    tap(driver, 540, 2250)
    print("  ✅ Slide 2 -> Continue")
    time.sleep(2)

    # Slide 3: Get started
    tap(driver, 540, 2250)
    print("  ✅ Slide 3 -> Get started")
    time.sleep(2)


# ─── STEP 2: NAVIGATE TO SIGN IN ──────────────────────────────────────
def go_to_signin_page(driver):
    """From Signup screen, scroll down and click 'Log in'."""
    print("\n📱 Step 2: Navigating to Sign In page...")
    time.sleep(1.5)

    # Scroll down to reveal bottom link: "Already have an account? Log in"
    driver.swipe(540, 2000, 540, 400, 500)
    time.sleep(1.5)

    # Try accessibility ID first, then fallback to coordinate tap
    try:
        login_elem = driver.find_element(AppiumBy.ACCESSIBILITY_ID, "Log in")
        login_elem.click()
        print("  👉 Clicked 'Log in' via ACCESSIBILITY_ID")
    except Exception:
        print("  👉 Clicking 'Log in' via coordinates (791, 2209)...")
        tap(driver, 791, 2209)

    time.sleep(3)
    screenshot(driver, "01_signin_screen")


# ─── STEP 3: FILL SIGN IN & SUBMIT ────────────────────────────────────
def perform_signin(driver, email, password):
    """Fill email and password, then tap Sign In."""
    print("\n🔑 Step 3: Entering login credentials...")
    time.sleep(1)

    fields = driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
    print(f"  Found {len(fields)} input fields on Sign In screen")

    if len(fields) >= 2:
        # Field 0: Email Address
        fields[0].click()
        time.sleep(0.3)
        fields[0].clear()
        fields[0].send_keys(email)
        print(f"  ✅ Email: {email}")
        time.sleep(0.3)

        # Field 1: Password
        fields[1].click()
        time.sleep(0.3)
        fields[1].clear()
        fields[1].send_keys(password)
        print("  ✅ Password: ***")
        time.sleep(0.3)
    else:
        # Fallback coordinate typing
        print("  ℹ️ Tapping by coordinates...")
        tap(driver, 540, 950)
        time.sleep(0.5)
        driver.execute_script("mobile: shell", {"command": f"input text {email}"})
        tap(driver, 540, 1269)
        time.sleep(0.5)
        driver.execute_script("mobile: shell", {"command": f"input text {password}"})

    # Dismiss keyboard safely
    try:
        if driver.is_keyboard_shown():
            driver.hide_keyboard()
    except Exception:
        pass
    time.sleep(1)

    screenshot(driver, "02_signin_filled")

    # Tap "Sign In" button (content-desc="Sign In", bounds=[54,2045][1026,2218])
    print("\n🚀 Step 4: Clicking 'Sign In' button...")
    try:
        btn = driver.find_element(AppiumBy.ACCESSIBILITY_ID, "Sign In")
        btn.click()
        print("  ✅ Clicked 'Sign In' button via ACCESSIBILITY_ID")
    except Exception:
        tap(driver, 540, 2131)
        print("  ✅ Clicked 'Sign In' button via coordinate tap (540, 2131)")

    time.sleep(4)


# ─── STEP 4: VERIFY LOGIN / DASHBOARD ─────────────────────────────────
def verify_dashboard(driver):
    """Check if app lands on Dashboard after login."""
    print("\n🔍 Step 5: Verifying Dashboard transition...")
    timeout = 20
    start_time = time.time()

    indicators = [
        "planning",
        "pregnancy",
        "baby care",
        "no active phase",
        "no phase selected",
        "cycle",
        "prep",
        "good afternoon",
        "good morning",
        "feed",
        "sleep",
        "diaper",
    ]

    while time.time() - start_time < timeout:
        page_source = driver.page_source.lower()

        # Check if due date screen appeared
        if "when is your due date" in page_source:
            print("  ℹ️ Due date screen detected, navigating back to dashboard...")
            driver.back()
            time.sleep(2)
            continue

        for ind in indicators:
            if ind in page_source:
                print(f"🎉 SUCCESS: Reached Dashboard! Found widget/text: '{ind}'")
                screenshot(driver, "04_dashboard_success")
                return True
        time.sleep(1)

    print("⚠️ Could not confirm dashboard within timeout. Screenshot saved for review.")
    screenshot(driver, "04_login_result")
    return False


# ─── MAIN ─────────────────────────────────────────────────────────────
def main():
    driver = None
    try:
        print("=" * 60)
        print("🚀 BABY CARE APP: SIGN IN AUTOMATION")
        print("=" * 60)

        grant_permissions()

        print("\n📱 Launching Baby Care App...")
        driver = get_driver()
        print("✅ Session active")
        time.sleep(2)

        # 1. Onboarding
        complete_onboarding(driver)

        # 2. Go to Sign In
        go_to_signin_page(driver)

        # 3. Enter credentials and click Sign In
        perform_signin(driver, EMAIL, PASSWORD)

        # 4. Verify result
        success = verify_dashboard(driver)

        print("\n" + "=" * 60)
        if success:
            print("🎉 SIGN IN & DASHBOARD NAVIGATION COMPLETED SUCCESSFULLY!")
        else:
            print("⚠️ SIGN IN FINISHED - PLEASE CHECK SCREENSHOTS")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error during sign in: {e}")
        if driver:
            screenshot(driver, "error_signin")
    finally:
        if driver:
            print("\n🔚 Closing driver session...")
            driver.quit()
            print("✅ Driver closed")


if __name__ == "__main__":
    main()
