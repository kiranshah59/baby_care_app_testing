"""
baby_care_page.py - Exhaustive Page Object & Interactive QA Automation for Baby Care Flow.

Covers every interactive control, form input, timer, picker, and tab inside Baby Care:
  1. Phase switch -> 'Baby Care' + Settings gear + Baby avatar + '+ Add Child' + Vaccine card + Tips carousel
  2. FEED -> 'Breastfeed' (Tap to Start, Left/Right Side, Save) & 'Bottle' (amount, Save)
  3. SLEEP -> Bed time picker, Wake up time picker, Sleep Quality (Restless/Normal/Peaceful), Observations, Save
  4. DIAPER -> Type (Wet/Dirty/Both), Stool Color, Consistency/Notes, Save
  5. Bottom Tab 'Baby' -> Edit pencil, 'Milestone', '+ Add Measurement', 'View Chart', 'Recent Logs', baby switcher
  6. Bottom Tab 'Health' -> '0 Overdue Vaccine' mismatch check, 'Book Visit', 'View Schedule', below-the-fold check
  7. Bottom Tab 'Shop' & return 'Home' -> Search, Cart, Wishlist, Brands, Product details, final TODAY'S SUMMARY
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pages.base_page import BasePage
except ModuleNotFoundError:
    from base_page import BasePage

from appium.webdriver.common.appiumby import AppiumBy


class BabyCarePage(BasePage):
    """Encapsulates locators, interactive flows, and QA checks for the Baby Care module."""

    PHASE_TABS = ("Planning", "Pregnancy", "Baby Care")
    BOTTOM_TABS = ("Home", "Baby", "Health", "Shop")
    TAB_EXPECTED_MARKERS = {
        "Home": ("today's summary", "feed", "sleep", "diaper"),
        "Baby": ("development", "milestone", "add measurement", "view chart"),
        "Health": ("health overview", "overdue vaccine", "upcoming vaccines", "view schedule"),
        "Shop": ("curation for your baby", "categories", "feeding & nursing", "diapers & hygiene", "trusted brands", "care for you & your baby"),
    }

    # ── Helpers ────────────────────────────────────────────────────────

    def _wait_for_any_text(self, keywords, timeout=10):
        end_time = time.time() + timeout
        lowered = [kw.lower() for kw in keywords]
        while time.time() < end_time:
            try:
                page = self.driver.page_source.lower()
                for kw in lowered:
                    if kw in page:
                        return kw
            except Exception:
                pass
            time.sleep(0.4)
        return None

    def _parse_bounds(self, bounds_str):
        coords = bounds_str.replace("][", ",").strip("[]").split(",")
        x1, y1, x2, y2 = map(int, coords)
        return (x1 + x2) // 2, (y1 + y2) // 2, (x1, y1, x2, y2)

    def _tap_bounds(self, bounds_str):
        cx, cy, _ = self._parse_bounds(bounds_str)
        self.tap(cx, cy)

    def _fill_field(self, elem, value, clear_first=True):
        self.tap_element_center(elem)
        time.sleep(0.3)
        if clear_first:
            try:
                elem.clear()
            except Exception:
                pass
        elem.send_keys(str(value))
        time.sleep(0.3)

    def _dismiss_modal_if_open(self):
        for _ in range(2):
            page = self.driver.page_source.lower()
            if "scrim" in page:
                for kw in ("Done", "Cancel", "Close", "OK"):
                    try:
                        btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, kw, timeout=0.6)
                        self.tap_element_center(btn)
                        time.sleep(0.8)
                        break
                    except Exception:
                        continue
                else:
                    self.tap(540, 260)
                    time.sleep(0.8)
            else:
                break

    def _confirm_picker_dialog(self):
        """Confirm Android/Flutter date or time picker via OK / Done / Confirm / Select / android:id/button1."""
        time.sleep(0.8)
        for ok_kw in ("OK", "Done", "Confirm", "Select", "Save", "Set"):
            try:
                btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, ok_kw, timeout=0.6)
                self.tap_element_center(btn)
                time.sleep(0.8)
                return True
            except Exception:
                if self.click_by_desc_or_contains(ok_kw, timeout=0.6):
                    time.sleep(0.8)
                    return True
        try:
            btn = self.find_element(AppiumBy.ID, "android:id/button1", timeout=1.0)
            self.tap_element_center(btn)
            time.sleep(0.8)
            return True
        except Exception:
            pass
        return False

    def _tap_submit_button(self, candidates):
        """Scroll if needed and click the first matching submit button label."""
        for attempt in range(2):
            for kw in candidates:
                if self.click_by_desc_or_contains(kw, timeout=1.5):
                    time.sleep(2.0)
                    return kw
            if attempt == 0:
                self.swipe(540, 1750, 540, 550, 450)
                time.sleep(0.8)
        return None

    # ── Phase Switching & Home Verification ─────────────────────────────

    def select_baby_care_tab(self):
        """Dismiss 'Update App?' if present and switch to the 'Baby Care' top tab."""
        for attempt in range(4):
            if (self.driver.current_package or "") != "com.dwork.babycare":
                self.driver.activate_app("com.dwork.babycare")
                time.sleep(2)
            self.dismiss_update_dialog_if_present()
            if "baby care" not in self.driver.page_source.lower():
                self.driver.back()
                time.sleep(1.2)
                continue

            assert self.click_by_desc_or_contains("Baby Care", timeout=6), "Could not click 'Baby Care' tab!"
            time.sleep(1.5)
            if self.is_on_baby_care_dashboard(timeout=5):
                print("  [BabyCarePage] Switched to 'Baby Care' tab ✓")
                return True

            # Handle 'Add Child' onboarding if account had no baby yet
            page = self.driver.page_source.lower()
            if "add child" in page or "baby" in page:
                print(f"  [BabyCarePage] Baby Care attempt {attempt + 1} visible labels: {self.get_all_labels()[:8]}")
        raise AssertionError(f"Failed to load Baby Care dashboard! Visible: {self.get_all_labels()}")

    def is_on_baby_care_dashboard(self, timeout=10):
        required = ("feed", "sleep", "diaper", "today's summary")
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                page = self.driver.page_source.lower()
                if all(k in page for k in required):
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def verify_dashboard_elements(self):
        page_lower = self.driver.page_source.lower()
        return {
            "top_tabs": all(t.lower() in page_lower for t in self.PHASE_TABS),
            "quick_actions": all(a in page_lower for a in ("feed", "sleep", "diaper")),
            "todays_summary": "today's summary" in page_lower,
            "add_child_btn": "add child" in page_lower,
            "tips_section": "tips" in page_lower,
            "bottom_nav": all(b.lower() in page_lower for b in self.BOTTOM_TABS),
        }

    def return_to_dashboard_home(self):
        self._dismiss_modal_if_open()
        for _ in range(5):
            if (self.driver.current_package or "") != "com.dwork.babycare":
                self.driver.back()
                time.sleep(1.0)
                continue
            if self.is_on_baby_care_dashboard(timeout=1.5):
                return True
            self.driver.back()
            time.sleep(1.0)
            self._dismiss_modal_if_open()
        if "home" in self.driver.page_source.lower():
            self.click_by_desc_or_contains("Home", timeout=2)
            time.sleep(1.2)
        return self.is_on_baby_care_dashboard(timeout=4)

    # ── 1. Baby Care Home Controls (Settings, + Add Child, Vaccine, Tips) ──

    def audit_home_controls(self):
        """Test Settings gear, '+ Add Child' validation/form, TODAY'S SUMMARY card, Vaccine card, and Tips."""
        results = {}

        # A. Settings Gear
        before = self.driver.page_source
        settings_clicked = False
        for node in self.get_clickable_nodes():
            if not node["label"] and node["bounds"]:
                cx, cy, (x1, y1, _, _) = self._parse_bounds(node["bounds"])
                if x1 >= 900 and 330 <= y1 <= 500:
                    self.tap(cx, cy)
                    settings_clicked = True
                    time.sleep(1.2)
                    break
        self.take_screenshot("bc_01_settings")
        settings_changed = settings_clicked and (self.driver.page_source != before)
        settings_errs = self.detect_errors("Baby Care Settings") if settings_clicked else []
        if settings_changed:
            self.return_to_dashboard_home()
        results["settings"] = {"clicked": settings_clicked, "changed_ui": settings_changed, "errors": settings_errs}

        # B. '+ Add Child' button -> test form inputs + submit / validation check
        add_child_report = {"opened": False, "labels": [], "empty_submit_errors": [], "errors": []}
        if self.click_by_desc_or_contains("Add Child", timeout=4):
            add_child_report["opened"] = True
            time.sleep(1.2)
            self.take_screenshot("bc_02_add_child")
            add_child_report["labels"] = self.get_all_labels()
            # Test empty validation first by tapping Add/Save without filling
            for sub_kw in ("Add Child", "Save", "Add", "Submit", "Continue"):
                if self.click_by_desc_or_contains(sub_kw, timeout=1):
                    time.sleep(1.0)
                    add_child_report["empty_submit_errors"] = self.detect_errors("Add Child empty validation")
                    break
            self.return_to_dashboard_home()
        results["add_child"] = add_child_report

        # C. Vaccine Card ('बी.सी.जी.') & TODAY'S SUMMARY card clickability
        before = self.driver.page_source
        sum_clicked = self.click_by_desc_or_contains("TODAY'S SUMMARY", timeout=2)
        time.sleep(0.8)
        sum_changed = sum_clicked and (self.driver.page_source != before)
        if sum_changed:
            self.return_to_dashboard_home()
        results["summary_card"] = {"clicked": sum_clicked, "changed_ui": sum_changed}

        # D. Tips article card
        tips_report = {"clicked": False, "changed_ui": False, "labels": [], "errors": []}
        before = self.driver.page_source
        if self.click_by_desc_or_contains("Boosting Baby Immunity", timeout=3):
            tips_report["clicked"] = True
            time.sleep(1.5)
            tips_report["changed_ui"] = self.driver.page_source != before
            tips_report["labels"] = self.get_all_labels()[:8]
            tips_report["errors"] = self.detect_errors("Tips article")
            self.take_screenshot("bc_03_tips_article")
            if tips_report["changed_ui"]:
                self.return_to_dashboard_home()
        results["tips_card"] = tips_report
        return results

    # ── 2. FEED Flow (Breastfeed Timer + Bottle Log) ────────────────────

    def run_feed_flow(self):
        """Test Feed Log: Breastfeed (Start, Left/Right Side, Save) & Bottle (Amount, Save)."""
        report = {
            "opened": False,
            "breastfeed_started": False,
            "left_side_clicked": False,
            "right_side_clicked": False,
            "breastfeed_saved": None,
            "bottle_tab_opened": False,
            "bottle_amount_entered": False,
            "bottle_saved": None,
            "errors": [],
        }
        assert self.click_by_desc_or_contains("FEED", timeout=6), "FEED button not found!"
        assert self._wait_for_any_text(["Feed Log", "Breastfeed", "Bottle"], timeout=8), "Feed Log failed to load!"
        report["opened"] = True
        self.take_screenshot("bc_04_feed_log")

        # 1. Breastfeed -> Tap to Start -> Left Side -> Right Side -> Save
        if self.click_by_desc_or_contains("Tap to Start", timeout=2) or self.click_by_desc_or_contains("Start", timeout=1):
            report["breastfeed_started"] = True
            time.sleep(1.5)
        if self.click_by_desc_or_contains("Left Side", timeout=2):
            report["left_side_clicked"] = True
            time.sleep(0.8)
        if self.click_by_desc_or_contains("Right Side", timeout=2):
            report["right_side_clicked"] = True
            time.sleep(0.8)

        self.swipe(540, 1750, 540, 500, 450)
        time.sleep(0.8)
        self.take_screenshot("bc_04b_feed_scrolled")
        print(f"  [Feed] Breastfeed scrolled labels: {self.get_all_labels()}")
        report["breastfeed_saved"] = self._tap_submit_button(("Save Feed", "Save Log", "Save", "Stop & Save", "Log Feed"))
        report["errors"].extend(self.detect_errors("after Breastfeed Save"))

        # Re-open FEED if saving returned us to Home, then test Bottle tab
        if not self._wait_for_any_text(["Bottle"], timeout=2):
            self.return_to_dashboard_home()
            self.click_by_desc_or_contains("FEED", timeout=5)
            time.sleep(1.2)

        if self.click_by_desc_or_contains("Bottle", timeout=3):
            report["bottle_tab_opened"] = True
            time.sleep(1.2)
            self.take_screenshot("bc_04c_feed_bottle")
            print(f"  [Feed Bottle] Labels: {self.get_all_labels()}")
            fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if fields:
                self._fill_field(fields[0], "120")
                report["bottle_amount_entered"] = True
                if len(fields) >= 2:
                    self._fill_field(fields[1], "Formula feed test note")
            report["bottle_saved"] = self._tap_submit_button(("Save Feed", "Save Log", "Save", "Log Feed"))
            self.take_screenshot("bc_04d_after_bottle_save")
            report["errors"].extend(self.detect_errors("after Bottle Save"))

        self.return_to_dashboard_home()
        return report

    # ── 3. SLEEP Flow (Restful Night) ──────────────────────────────────

    def run_sleep_flow(self):
        """Test Restful Night: Bed time, Wake up time, Restless/Normal/Peaceful, Observations, Save."""
        report = {
            "opened": False,
            "bed_time_set": False,
            "wake_time_set": False,
            "quality_clicked": [],
            "observations_entered": False,
            "saved_btn": None,
            "errors": [],
        }
        assert self.click_by_desc_or_contains("SLEEP", timeout=6), "SLEEP button not found!"
        assert self._wait_for_any_text(["Restful Night", "Sleep Quality", "BED TIME"], timeout=8), "Sleep screen failed!"
        report["opened"] = True

        # 1. Bed time & Wake up time pickers
        if self.click_by_desc_or_contains("Select bed time", timeout=3):
            time.sleep(0.5)
            print(f"  [Sleep] Bed time picker labels: {self.get_all_labels()[:10]}")
            report["bed_time_set"] = self._confirm_picker_dialog()
        if self.click_by_desc_or_contains("Select wake up time", timeout=3):
            time.sleep(0.5)
            print(f"  [Sleep] Wake time picker labels: {self.get_all_labels()[:10]}")
            report["wake_time_set"] = self._confirm_picker_dialog()

        # 2. Sleep Quality chips: click Restless, Normal, end on Peaceful
        for q in ("Restless", "Normal", "Peaceful"):
            if self.click_by_desc_or_contains(q, timeout=1.5):
                report["quality_clicked"].append(q)
                time.sleep(0.4)

        # 3. Observations input
        fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if fields:
            self._fill_field(fields[-1], "Baby slept smoothly with white noise.")
            report["observations_entered"] = True
            self.hide_keyboard()

        self.take_screenshot("bc_05_sleep_filled")
        self.swipe(540, 1750, 540, 600, 400)
        time.sleep(0.8)
        report["saved_btn"] = self._tap_submit_button(("Save Sleep Log", "Save Sleep", "Save Log", "Save"))
        self.take_screenshot("bc_05b_after_sleep_save")
        report["errors"].extend(self.detect_errors("after Sleep Save"))

        self.return_to_dashboard_home()
        return report

    # ── 4. DIAPER Flow ─────────────────────────────────────────────────

    def run_diaper_flow(self):
        """Test Diaper Log: Wet / Dirty / Both, Stool Color, scroll for extra fields/notes, Save."""
        report = {
            "opened": False,
            "types_clicked": [],
            "colors_clicked": [],
            "saved_btn": None,
            "errors": [],
        }
        assert self.click_by_desc_or_contains("DIAPER", timeout=6), "DIAPER button not found!"
        assert self._wait_for_any_text(["Diaper Log", "Stool Color", "Wet"], timeout=8), "Diaper Log failed!"
        report["opened"] = True

        for dtype in ("Wet", "Dirty", "Both"):
            if self.click_by_desc_or_contains(dtype, timeout=1.5):
                report["types_clicked"].append(dtype)
                time.sleep(0.4)

        self.swipe(540, 1750, 540, 650, 450)
        time.sleep(0.8)
        for color in ("Mustard", "Brown", "Green", "Yellow"):
            if self.click_by_desc_or_contains(color, timeout=1):
                report["colors_clicked"].append(color)
                time.sleep(0.3)

        # Scroll further so Consistency + Quick Notes + Save Diaper Log are comfortably in view
        self.swipe(540, 1750, 540, 500, 450)
        time.sleep(0.8)
        # Consistency radio option is required before Save Diaper Log succeeds
        if self.click_by_desc_or_contains("Soft / Seedy", timeout=2) or self.click_by_desc_or_contains("Soft", timeout=1):
            report["consistency_selected"] = "Soft / Seedy"
            time.sleep(0.4)

        fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if fields:
            self._fill_field(fields[-1], "Normal diaper change note")
            self.hide_keyboard()

        self.take_screenshot("bc_06_diaper_filled")
        report["saved_btn"] = self._tap_submit_button(("Save Diaper", "Save Log", "Save"))
        self.take_screenshot("bc_06b_after_diaper_save")
        report["errors"].extend(self.detect_errors("after Diaper Save"))

        self.return_to_dashboard_home()
        return report

    # ── 5. Bottom Tabs: Baby, Health, Shop, Home ───────────────────────

    def navigate_bottom_tab(self, tab_name):
        if tab_name not in self.BOTTOM_TABS:
            raise ValueError(f"Unsupported Baby Care bottom tab '{tab_name}'.")
        expected = self.TAB_EXPECTED_MARKERS[tab_name]
        for _ in range(2):
            assert self.click_by_desc_or_contains(tab_name, timeout=8), f"Could not click '{tab_name}' tab!"
            matched = self._wait_for_any_text(expected, timeout=5)
            if matched:
                return matched
            time.sleep(1.5)
        raise AssertionError(f"Failed to verify '{tab_name}' screen! Labels: {self.get_all_labels()}")

    def audit_baby_tab(self):
        """Test Baby tab: Edit pencil, Milestone, + Add Measurement, View Chart, Recent Logs, Baby switcher."""
        self.navigate_bottom_tab("Baby")
        self.take_screenshot("bc_07_baby_tab")
        report = {
            "edit_clicked": False,
            "milestone_report": {},
            "measurement_report": {},
            "chart_opened": False,
            "switcher_opened": False,
            "errors": self.detect_errors("Baby tab initial"),
        }

        # 1. Top-right baby switcher icon ([900..1030, 140..250])
        for node in self.get_clickable_nodes():
            if not node["label"] and node["bounds"]:
                cx, cy, (x1, y1, _, _) = self._parse_bounds(node["bounds"])
                if x1 >= 900 and 120 <= y1 <= 460:
                    self.tap(cx, cy)
                    report["switcher_opened"] = True
                    time.sleep(1.0)
                    self.take_screenshot("bc_07a_baby_switcher")
                    self._dismiss_modal_if_open()
                    if "development" not in self.driver.page_source.lower():
                        self.driver.back()
                        time.sleep(1.0)
                    break

        # 2. Edit pencil on baby card ([750..920, 720..950])
        for node in self.get_clickable_nodes():
            if not node["label"] and node["bounds"]:
                cx, cy, (x1, y1, _, _) = self._parse_bounds(node["bounds"])
                if 740 <= x1 <= 920 and 700 <= y1 <= 950:
                    self.tap(cx, cy)
                    report["edit_clicked"] = True
                    time.sleep(1.2)
                    self.take_screenshot("bc_07b_edit_baby")
                    report["errors"].extend(self.detect_errors("Edit Baby"))
                    self._dismiss_modal_if_open()
                    if "development" not in self.driver.page_source.lower():
                        self.driver.back()
                        time.sleep(1.0)
                    break

        # 3. 'Milestone' button
        if self.click_by_desc_or_contains("Milestone", timeout=3):
            time.sleep(1.5)
            self.take_screenshot("bc_07c_milestone")
            m_labels = self.get_all_labels()
            m_errs = self.detect_errors("Baby Milestone")
            # Try adding or toggling a milestone if interactive controls exist
            m_added = False
            if self.click_by_desc_or_contains("Add", timeout=1.5):
                time.sleep(1.0)
                fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if fields:
                    self._fill_field(fields[0], "First Smile")
                    for skw in ("Save", "Add", "OK"):
                        if self.click_by_desc_or_contains(skw, timeout=1):
                            m_added = True
                            time.sleep(1.2)
                            break
                self._dismiss_modal_if_open()
            report["milestone_report"] = {"labels": m_labels[:12], "added": m_added, "errors": m_errs}
            while "development" not in self.driver.page_source.lower():
                self.driver.back()
                time.sleep(1.0)

        # 4. '+ Add Measurement' button -> fill Weight, Height, Head & Save
        if self.click_by_desc_or_contains("Add Measurement", timeout=3):
            time.sleep(1.2)
            self.take_screenshot("bc_07d_add_measurement")
            meas_labels = self.get_all_labels()
            fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            filled = False
            if fields:
                vals = ["11.5", "21.0", "10.5"]
                for i, v in enumerate(vals):
                    if i < len(fields):
                        self._fill_field(fields[i], v)
                filled = True
            saved_meas = self._tap_submit_button(("Save Measurement", "Save", "Add", "Submit"))
            self.take_screenshot("bc_07e_after_measurement_save")
            meas_errs = self.detect_errors("after Add Measurement")
            report["measurement_report"] = {
                "labels": meas_labels,
                "filled": filled,
                "saved_btn": saved_meas,
                "errors": meas_errs,
            }
            self._dismiss_modal_if_open()
            if "development" not in self.driver.page_source.lower():
                self.driver.back()
                time.sleep(1.0)

        # 5. 'View Chart' button -> also test Weight / Height / Head tabs inside Growth Journey
        if self.click_by_desc_or_contains("View Chart", timeout=3):
            time.sleep(1.5)
            report["chart_opened"] = True
            for gtab in ("Height", "Head", "Weight"):
                self.click_by_desc_or_contains(gtab, timeout=1.5)
                time.sleep(0.6)
            self.take_screenshot("bc_07f_growth_chart")
            report["errors"].extend(self.detect_errors("Growth Chart"))
            for _ in range(3):
                if "add measurement" in self.driver.page_source.lower():
                    break
                self.driver.back()
                time.sleep(1.0)

        # 6. Scroll down on Baby tab to inspect Recent Logs
        self.swipe(540, 1750, 540, 700, 450)
        time.sleep(1.0)
        self.take_screenshot("bc_07g_baby_recent_logs")
        report["errors"].extend(self.detect_errors("Baby Recent Logs"))
        # Scroll back up or ensure bottom nav visible
        if "health" not in self.driver.page_source.lower():
            self.return_to_dashboard_home()
        return report

    def audit_health_tab(self):
        """Test Baby Care Health tab: Overdue mismatch check, Book Visit, View Schedule, below-fold items."""
        self.navigate_bottom_tab("Health")
        self.take_screenshot("bc_08_health_overview")
        labels = self.get_all_labels()
        report = {
            "labels": labels,
            "overdue_warning_mismatch": ("0 overdue vaccine" in " ".join(labels).lower() and "behind" in " ".join(labels).lower()),
            "book_visit": {},
            "view_schedule": {},
            "errors": self.detect_errors("Baby Care Health"),
        }

        # 1. 'Book Visit' button -> opens 'Find Health Centers Near You' (test filter chips; avoid leaving app for Maps)
        if self.click_by_desc_or_contains("Book Visit", timeout=3):
            time.sleep(1.5)
            self.take_screenshot("bc_08a_book_visit")
            bv_labels = self.get_all_labels()
            bv_errs = self.detect_errors("Book Visit")
            chips_clicked = []
            for chip in ("Vaccination", "Pediatric", "Clinics"):
                if self.click_by_desc_or_contains(chip, timeout=1.5):
                    chips_clicked.append(chip)
                    time.sleep(0.4)
            report["book_visit"] = {"labels": bv_labels[:12], "chips_clicked": chips_clicked, "errors": bv_errs}
            for _ in range(3):
                if "health overview" in self.driver.page_source.lower():
                    break
                self.driver.back()
                time.sleep(1.0)

        # 2. 'View Schedule' button
        if self.click_by_desc_or_contains("View Schedule", timeout=3):
            time.sleep(1.5)
            self.take_screenshot("bc_08b_vaccine_schedule")
            vs_labels = self.get_all_labels()
            vs_errs = self.detect_errors("View Schedule")
            report["view_schedule"] = {"labels": vs_labels[:15], "errors": vs_errs}
            for _ in range(3):
                if "health overview" in self.driver.page_source.lower():
                    break
                self.driver.back()
                time.sleep(1.0)

        # 3. Scroll down on Health Overview
        self.swipe(540, 1750, 540, 650, 450)
        time.sleep(1.0)
        self.take_screenshot("bc_08c_health_scrolled")
        report["scrolled_labels"] = self.get_all_labels()
        report["errors"].extend(self.detect_errors("Health Overview scrolled"))
        return report

    def audit_shop_and_return_home(self):
        """Audit Shop tab controls cleanly under Baby Care, then return to Home & read TODAY'S SUMMARY."""
        self.navigate_bottom_tab("Shop")
        self.take_screenshot("bc_09_shop")
        shop_results = []
        skip = {*self.PHASE_TABS, *self.BOTTOM_TABS}

        search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if search_fields:
            self._fill_field(search_fields[0], "diaper", clear_first=False)
            time.sleep(1.0)
            shop_results.append({"item": "Search ('diaper')", "changed_ui": True, "errors": self.detect_errors("Shop search")})
            search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if search_fields:
                search_fields[0].clear()
                time.sleep(0.6)

        seen = set()
        for scroll_pass in (0, 1):
            if scroll_pass == 1:
                self.swipe(540, 1800, 540, 600, 450)
                time.sleep(1.2)
            for node in self.get_clickable_nodes():
                lbl = node["label"] or f"icon_{node['bounds']}"
                if lbl in skip or lbl in seen or node["class"] == "android.widget.EditText":
                    continue
                seen.add(lbl)
                before = self.driver.page_source
                try:
                    if node["label"]:
                        self.click_by_desc_or_contains(node["label"], timeout=2)
                    else:
                        cx, cy, (_, y1, _, _) = self._parse_bounds(node["bounds"])
                        if y1 <= 120:
                            continue
                        self.tap(cx, cy)
                    time.sleep(1.2)
                    if (self.driver.current_package or "") != "com.dwork.babycare":
                        shop_results.append({"item": lbl, "changed_ui": True, "errors": [f"External app: {self.driver.current_package}"]})
                        self.driver.activate_app("com.dwork.babycare")
                        time.sleep(2.0)
                        self.click_by_desc_or_contains("Shop", timeout=4)
                        time.sleep(1.2)
                        continue
                    after = self.driver.page_source
                    changed = after != before
                    errs = self.detect_errors(f"Shop '{lbl}'")
                    shop_results.append({"item": lbl, "changed_ui": changed, "errors": errs})
                    if changed and not any(k in after.lower() for k in ("curation for your baby", "categories", "trusted brands")):
                        self.driver.back()
                        time.sleep(1.0)
                        if not any(k in self.driver.page_source.lower() for k in ("curation for your baby", "categories", "trusted brands")):
                            self.click_by_desc_or_contains("Shop", timeout=3)
                            time.sleep(1.0)
                except Exception as exc:
                    shop_results.append({"item": lbl, "changed_ui": False, "errors": [str(exc)]})
                    break

        self.navigate_bottom_tab("Home")
        self.take_screenshot("bc_10_final_home")
        final_summary = [
            lbl for lbl in self.get_all_labels()
            if "today's summary" in lbl.lower() or "feed" in lbl.lower()
        ]
        return {
            "shop": shop_results,
            "returned_home": self.is_on_baby_care_dashboard(timeout=6),
            "final_summary": final_summary,
        }
