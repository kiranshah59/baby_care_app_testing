"""
conftest.py - Pytest Fixtures & Hooks for Mobile Automation
Handles:
- Appium Driver lifecycle (setup & teardown)
- Auto-screenshot capture on test failure
- HTML report enrichment
"""
import pytest
import os
import time
import subprocess
from datetime import datetime
from appium import webdriver
from appium.options.android import UiAutomator2Options

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")

def ensure_notifications_granted():
    """Ensure POST_NOTIFICATIONS is allowed to prevent system dialog blocker."""
    try:
        subprocess.run(
            ["adb", "shell", "pm", "grant", "com.dwork.babycare", "android.permission.POST_NOTIFICATIONS"],
            capture_output=True, timeout=5
        )
    except Exception:
        pass

@pytest.fixture(scope="function")
def driver(request):
    """
    Spawns a fresh Appium session for each test function.
    Closes the session cleanly upon test finish.
    """
    ensure_notifications_granted()

    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.dwork.babycare"
    options.app_activity = "com.dwork.babycare.MainActivity"
    options.auto_grant_permissions = True
    options.no_reset = False
    options.new_command_timeout = 180

    appium_url = "http://127.0.0.1:4723"
    driver_instance = webdriver.Remote(appium_url, options=options)
    driver_instance.implicitly_wait(6)

    # Attach driver to request node so pytest hook can capture screenshots
    if request.node:
        request.node.driver = driver_instance

    yield driver_instance

    try:
        driver_instance.quit()
    except Exception:
        pass


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Captures a screenshot automatically if any test step fails.
    """
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        driver = getattr(item, "driver", None)
        if driver:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(SCREENSHOT_DIR, f"FAIL_{item.name}_{timestamp}.png")
            driver.save_screenshot(screenshot_path)
            print(f"\n[EVIDENCE] Screenshot captured on test failure: {screenshot_path}")
