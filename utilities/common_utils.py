"""
common_utils.py - Reusable QA utility functions (Adb, Waits, Reporting helpers)
"""
import subprocess
import os

def grant_app_permissions(package_name="com.dwork.babycare"):
    """Pre-grant runtime permissions via ADB."""
    try:
        subprocess.run(
            ["adb", "shell", "pm", "grant", package_name, "android.permission.POST_NOTIFICATIONS"],
            capture_output=True, timeout=5
        )
    except Exception as e:
        print(f"[Warning] Failed to grant permission via ADB: {e}")

def take_element_screenshot(driver, element, file_path):
    """Save screenshot of a specific element."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    element.screenshot(file_path)
