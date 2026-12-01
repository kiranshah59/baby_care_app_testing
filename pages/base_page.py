"""
base_page.py - Foundation Page Object class with standard mobile driver actions
and Flutter/UiAutomator2 inspection helpers.
"""
import os
import time
import xml.etree.ElementTree as ET
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.appiumby import AppiumBy


class BasePage:
    ERROR_KEYWORDS = (
        "an error occurred",
        "something went wrong",
        "try again later",
        "failed",
        "error",
        "invalid",
        "required",
        "cannot",
        "unable to",
    )

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)
        self.screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")
        os.makedirs(self.screenshots_dir, exist_ok=True)

    def take_screenshot(self, name):
        """Save screenshot directly into the screenshots/ folder."""
        file_name = f"{name}.png" if not name.endswith(".png") else name
        file_path = os.path.join(self.screenshots_dir, file_name)
        self.driver.save_screenshot(file_path)
        print(f"  [Screenshot] Saved: {file_path}")
        return file_path

    def tap(self, x, y):
        """Tap specific screen coordinate."""
        self.driver.tap([(x, y)])

    def tap_element_center(self, elem):
        """Tap exact center coordinates of a located element (reliable on Flutter GestureDetectors)."""
        rect = elem.rect
        cx = int(rect["x"] + rect["width"] / 2)
        cy = int(rect["y"] + rect["height"] / 2)
        self.tap(cx, cy)

    def swipe(self, start_x, start_y, end_x, end_y, duration_ms=500):
        """Perform directional swipe gesture."""
        self.driver.swipe(start_x, start_y, end_x, end_y, duration_ms)

    def find_element(self, by, locator, timeout=10):
        """Explicitly wait and locate an element."""
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, locator))
        )

    def find_elements(self, by, locator):
        """Find list of matching elements."""
        return self.driver.find_elements(by, locator)

    def is_text_present(self, text, timeout=6):
        """Check if visible text exists in page source or element hierarchy."""
        try:
            xpath = f'//*[contains(@text, "{text}") or contains(@content-desc, "{text}")]'
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((AppiumBy.XPATH, xpath))
            )
            return True
        except Exception:
            return False

    def hide_keyboard(self):
        """Safely dismiss keyboard only when shown (never triggers Back if hidden)."""
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
                time.sleep(0.5)
        except Exception:
            pass

    def click_by_desc_or_contains(self, keyword, timeout=5):
        """Locate an element by ACCESSIBILITY_ID or UiAutomator and tap its center."""
        for by, locator, wait_s in (
            (AppiumBy.ACCESSIBILITY_ID, keyword, 2),
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{keyword}")', timeout),
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{keyword}")', 2),
        ):
            try:
                elem = self.find_element(by, locator, timeout=wait_s)
                self.tap_element_center(elem)
                return True
            except Exception:
                continue
        return False

    def get_all_labels(self):
        """Return ordered unique non-empty content-desc, text, and hint strings on screen."""
        labels = []
        try:
            root = ET.fromstring(self.driver.page_source)
            for elem in root.iter():
                for key in ("content-desc", "text", "hint"):
                    val = (elem.attrib.get(key) or "").strip()
                    if val and val not in labels:
                        labels.append(val)
        except Exception:
            pass
        return labels

    def get_clickable_nodes(self):
        """Parse current UI XML and return metadata dicts for enabled clickable nodes."""
        nodes = []
        try:
            root = ET.fromstring(self.driver.page_source)
            for elem in root.iter():
                if elem.attrib.get("clickable") == "true" and elem.attrib.get("enabled") == "true":
                    desc = (elem.attrib.get("content-desc") or "").strip()
                    text = (elem.attrib.get("text") or "").strip()
                    hint = (elem.attrib.get("hint") or "").strip()
                    nodes.append({
                        "desc": desc,
                        "text": text,
                        "hint": hint,
                        "label": desc or text or hint,
                        "bounds": elem.attrib.get("bounds", ""),
                        "class": elem.attrib.get("class", ""),
                    })
        except Exception:
            pass
        return nodes

    def detect_errors(self, context_label=""):
        """Inspect visible labels for any error banner, toast, or validation warning."""
        found = [
            lbl for lbl in self.get_all_labels()
            if any(err in lbl.lower() for err in self.ERROR_KEYWORDS)
        ]
        tag = f" - {context_label}" if context_label else ""
        if found:
            print(f"  [ERROR DETECTED{tag}]: {found}")
        else:
            print(f"  [Check{tag}] No visible error text detected.")
        return found

    def dismiss_update_dialog_if_present(self):
        """Dismiss 'Update App?' prompt with 'LATER' when present."""
        page = self.driver.page_source.lower()
        if "update app" in page or "later" in page:
            if self.click_by_desc_or_contains("LATER", timeout=3):
                print("  [Dialog] Dismissed 'Update App?' via 'LATER' ✓")
                time.sleep(1.5)
                return True
        return False
