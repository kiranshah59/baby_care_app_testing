"""
dashboard_page.py - Page Object for Baby Care Dashboard (post-login screen).

The dashboard after login shows:
  - Top tabs: Planning | Pregnancy | Baby Care
  - "No active phase" dropdown
  - "No phase selected. Please select an active phase first."
  - Bottom nav: Cycle | Prep | Health | Shop

It may also show:
  - "When is your due date?" screen (first-time login)
  - "Good afternoon, kiran shah" greeting
  - Quick actions: VITAMIN, SYMPTOM, GALLERY
"""
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pages.base_page import BasePage
except ModuleNotFoundError:
    from base_page import BasePage

from appium.webdriver.common.appiumby import AppiumBy


class DashboardPage(BasePage):
    """
    Verifies the user has successfully logged in and reached the Dashboard.
    """

    def is_on_dashboard(self, timeout=20):
        """
        Checks if the app successfully transitioned to the post-login Dashboard.
        
        Looks for dashboard-specific text in the page source that would NOT
        appear on the Sign In or Registration screens.
        """
        dashboard_indicators = [
            # From the user's screenshot
            "planning",
            "pregnancy",
            "baby care",
            "no active phase",
            "no phase selected",
            "cycle",
            "prep",
            # Other possible dashboard elements
            "good afternoon",
            "good morning",
            "good evening",
            "vitamin",
            "symptom",
            "gallery",
            "today's summary",
            "when is your due date",
            "build my pregnancy timeline",
            # Bottom navigation
            "home",
            "journey",
            "shop",
        ]

        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                page_text = self.driver.page_source.lower()
                
                # Must NOT still be on sign in or registration screens
                if "welcome" in page_text and "back" in page_text:
                    print("  [Dashboard] Still on Sign In screen, waiting...")
                    time.sleep(2)
                    continue
                if "create your" in page_text and "nurturing" in page_text:
                    print("  [Dashboard] Still on Registration screen, waiting...")
                    time.sleep(2)
                    continue

                for indicator in dashboard_indicators:
                    if indicator in page_text:
                        print(f"  [Dashboard] ✓ Confirmed dashboard element: '{indicator}'")
                        return True
            except Exception as e:
                print(f"  [Dashboard] Error checking page source: {e}")
            
            time.sleep(1)

        print("  [Dashboard] ✗ Dashboard not detected within timeout")
        return False

    def handle_due_date_screen(self):
        """
        If 'When is your due date?' screen appears after first login,
        press back to go to main dashboard.
        """
        try:
            page = self.driver.page_source.lower()
            if "when is your due date" in page:
                print("  [Dashboard] Due date screen detected, pressing back...")
                self.driver.back()
                time.sleep(2)
                return True
        except Exception:
            pass
        return False
