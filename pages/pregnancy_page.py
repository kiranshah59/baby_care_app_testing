"""
pregnancy_page.py - Exhaustive Page Object & Interactive QA Automation for Baby Care Pregnancy Flow.

Automates every interactive button, form input, date picker, photo upload, and navigation
across the Pregnancy section and records step-by-step Pass/Fail/Bug results:
  1. Phase switching -> 'Pregnancy' + Settings gear + Active Phase dropdown + Milestone card + Community JOIN & '+' Create Post
  2. VITAMIN -> Add custom vitamin (Name, Dosage, Frequency, Start/End dates, Active toggle, Save), Log, More options, Log Occasional, Reminders Add
  3. SYMPTOM -> WEIGHT, BLOOD PRESSURE, MOOD, KICKS TODAY (+), Symptoms Add/custom, Save Log
  4. GALLERY -> Pick photo from Gallery, Caption, Tags (+ New / Vaccination), Save, Top-right Gallery viewer
  5. Bottom Tabs -> Journey, Health (Quick Log + Date + Clinic + Reminder + Attach report + Save Entry + Server Error Retry + Roadmap), Shop (Search, Wishlist, Cart, View All, Brands, Product Details, Heart & Quick-Add Cart), Home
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


class PregnancyPage(BasePage):
    """Encapsulates exhaustive locators, form inputs, photo uploads, and QA audits for Pregnancy."""

    PHASE_TABS = ("Planning", "Pregnancy", "Baby Care")
    BOTTOM_TABS = ("Home", "Journey", "Health", "Shop")
    TAB_EXPECTED_MARKERS = {
        "Home": ("today's summary", "vitamin", "symptom", "gallery"),
        "Journey": ("comming soon", "coming soon"),
        "Health": ("journey progress", "quick log"),
        "Shop": ("care for you & your baby", "trusted brands"),
    }

    # ── Shared Helpers ──────────────────────────────────────────────────

    def _wait_for_any_text(self, keywords, timeout=10):
        """Poll page_source until any lowercase keyword appears, returning the matched keyword."""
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

    def _parse_bounds_center(self, bounds_str):
        """Convert '[x1,y1][x2,y2]' bounds string to (cx, cy)."""
        coords = bounds_str.replace("][", ",").strip("[]").split(",")
        x1, y1, x2, y2 = map(int, coords)
        return (x1 + x2) // 2, (y1 + y2) // 2, (x1, y1, x2, y2)

    def _tap_bounds(self, bounds_str):
        """Tap center of '[x1,y1][x2,y2]' bounds string."""
        cx, cy, _ = self._parse_bounds_center(bounds_str)
        self.tap(cx, cy)

    def _fill_field(self, elem, value, clear_first=True):
        """Click an EditText, optionally clear it, and send_keys."""
        self.tap_element_center(elem)
        time.sleep(0.3)
        if clear_first:
            try:
                elem.clear()
            except Exception:
                pass
        elem.send_keys(str(value))
        time.sleep(0.3)

    def _pick_calendar_date(self, prefer_index=0):
        """Pick a day inside a calendar/date modal and confirm with OK/Done."""
        time.sleep(0.8)
        for node in self.get_clickable_nodes():
            lbl = node["label"]
            if lbl and ("," in lbl or lbl.isdigit()) and lbl.upper() not in ("OK", "CANCEL", "DISMISS"):
                if prefer_index > 0:
                    prefer_index -= 1
                    continue
                self._tap_bounds(node["bounds"])
                time.sleep(0.5)
                break
        for ok_kw in ("OK", "Done", "Confirm", "Select"):
            if self.click_by_desc_or_contains(ok_kw, timeout=1.5):
                time.sleep(0.8)
                return True
        return False

    def _pick_photo_from_system_picker(self):
        """
        Handle Android system Photo Picker / DocumentsUI / Gallery picker.
        Handles permission dialogs if prompted and picks the first available image thumbnail.
        """
        time.sleep(2.0)
        for _ in range(2):
            pkg = ""
            try:
                pkg = self.driver.current_package or ""
            except Exception:
                pass

            # Grant runtime permission dialog if Android prompts
            if "permissioncontroller" in pkg.lower():
                for allow_kw in ("Allow all", "Allow", "While using the app"):
                    if self.click_by_desc_or_contains(allow_kw, timeout=2):
                        time.sleep(1.5)
                        break

        self.take_screenshot("pregnancy_media_picker")
        try:
            # Dismiss 'Choose a cloud media app' banner if it covers top area
            self.click_by_desc_or_contains("Dismiss", timeout=1)
            time.sleep(0.5)

            # In Android Photo Picker ('Photos' tab), thumbnails are clickable items below y >= 900
            picked = False
            for node in self.get_clickable_nodes():
                if not node["bounds"]:
                    continue
                cx, cy, (x1, y1, x2, y2) = self._parse_bounds_center(node["bounds"])
                if y1 >= 900 and (x2 - x1) >= 180 and (y2 - y1) >= 180:
                    self.tap(cx, cy)
                    picked = True
                    time.sleep(1.2)
                    break

            if not picked:
                # Direct grid coordinate fallback for first photo thumbnail in Android Photo Picker
                self.tap(180, 1280)
                time.sleep(1.2)

            # Confirm selection if multi-select picker shows 'Add' / 'Done' / 'OK'
            for confirm_kw in ("Add", "Done", "Select", "OK", "Crop"):
                if self.click_by_desc_or_contains(confirm_kw, timeout=1):
                    time.sleep(1.0)
                    break

            if (self.driver.current_package or "") == "com.dwork.babycare":
                return True
        except Exception as exc:
            print(f"  [MediaPicker] Picker interaction error: {exc}")

        # Ensure we return back into BabyCare if picker stayed open
        for _ in range(3):
            if (self.driver.current_package or "") == "com.dwork.babycare":
                break
            self.driver.back()
            time.sleep(1.0)
        return False

    def _dismiss_modal_if_open(self):
        """Close any leftover Scrim bottom sheet or popup dialog cleanly using exact button IDs."""
        for _ in range(2):
            page = self.driver.page_source.lower()
            if "scrim" in page:
                # If 'Your Phases' sheet is open, tap the top scrim directly so we don't select a phase row
                if "your phases" in page:
                    self.tap(540, 260)
                    time.sleep(0.8)
                    continue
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

    # ── Phase Switching & Setup ─────────────────────────────────────────

    def _close_active_blocking_phase(self):
        """Open active phase chip and tap 'Close selected phase' -> 'Close Phase'."""
        print("  [PregnancyPage] Closing active blocking phase...")
        for node in self.get_clickable_nodes():
            b = node["bounds"]
            if not b or node["label"] in (*self.PHASE_TABS, "VITAMIN", "SYMPTOM", "GALLERY"):
                continue
            try:
                cx, cy, (x1, y1, _, _) = self._parse_bounds_center(b)
                if x1 < 450 and 300 <= y1 <= 720:
                    self.tap(cx, cy)
                    time.sleep(1.2)
                    break
            except Exception:
                pass

        try:
            close_btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, "Close selected phase", timeout=4)
            self.tap_element_center(close_btn)
            time.sleep(1.2)
            for confirm_kw in ("Close Phase", "Confirm", "Close", "Yes", "OK"):
                try:
                    btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, confirm_kw, timeout=1)
                    self.tap_element_center(btn)
                    time.sleep(1.8)
                    break
                except Exception:
                    continue
            return True
        except Exception:
            self._dismiss_modal_if_open()
        return False

    def _handle_pregnancy_phase_setup_if_needed(self):
        """Handle 'No active phase', 'Add a phase', or 'When is your due date?' if prompted."""
        for _ in range(4):
            page = self.driver.page_source.lower()
            if all(k in page for k in ("today's summary", "vitamin", "symptom", "gallery")):
                return True

            if "no phase selected" in page or "no active phase" in page:
                self.click_by_desc_or_contains("No active phase", timeout=4)
                time.sleep(1.2)
                clicked_existing = False
                for node in self.get_clickable_nodes():
                    lbl = node["label"]
                    if lbl and ("my first baby" in lbl.lower() or "second" in lbl.lower() or "pregnancy" in lbl.lower()):
                        self.tap_element_center(self.find_element(AppiumBy.ACCESSIBILITY_ID, lbl, timeout=2))
                        time.sleep(2)
                        clicked_existing = True
                        break
                if not clicked_existing:
                    self.click_by_desc_or_contains("Add Phase", timeout=4)
                    time.sleep(1.2)
                continue

            if ("add a phase" in page and "phase name" in page) or "save phase" in page:
                fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if fields:
                    self._fill_field(fields[0], "my pregnancy")
                    if "save phase" in self.driver.page_source.lower():
                        self.click_by_desc_or_contains("Save Phase", timeout=4)
                    else:
                        self.swipe(540, 1100, 540, 450, 400)
                        time.sleep(0.6)
                        self.click_by_desc_or_contains("Add Phase", timeout=4)
                    time.sleep(2.5)
                continue

            if "when is your due date" in page:
                self.click_by_desc_or_contains("Select due date", timeout=4)
                self._pick_calendar_date()
                self.click_by_desc_or_contains("Build my pregnancy timeline", timeout=5)
                time.sleep(2.5)
                continue

            time.sleep(0.8)

        return self.is_on_pregnancy_dashboard(timeout=6)

    def select_phase_tab(self, tab_name="Pregnancy"):
        """Switch top phase selector cleanly, handling Update dialog & phase-switch blockades."""
        if tab_name not in self.PHASE_TABS:
            raise ValueError(f"Unsupported phase tab '{tab_name}'. Choose from {self.PHASE_TABS}.")

        for attempt in range(5):
            self.dismiss_update_dialog_if_present()
            page = self.driver.page_source.lower()
            if tab_name.lower() not in page:
                self.driver.back()
                time.sleep(1.2)
                continue

            if not self.click_by_desc_or_contains(tab_name, timeout=6):
                raise AssertionError(f"Could not locate top phase tab '{tab_name}'!")
            time.sleep(1.0)

            after = self.driver.page_source.lower()
            if "continue this phase" in after or "phase transition" in after:
                print("  [PregnancyPage] Handling 'Continue this phase?' transition dialog -> Continue")
                self.click_by_desc_or_contains("Continue", timeout=4)
                time.sleep(2.0)
                if self._handle_pregnancy_phase_setup_if_needed():
                    print("  [PregnancyPage] Switched to 'Pregnancy' tab ✓")
                    return True
                continue
            if "before switching to pregnancy" in after or "complete your planning phase" in after:
                self._close_active_blocking_phase()
                continue

            time.sleep(1.2)
            after = self.driver.page_source.lower()
            if tab_name == "Pregnancy":
                if any(k in after for k in ("vitamin", "today's summary", "when is your due date", "add a phase", "no active phase")):
                    print("  [PregnancyPage] Switched to 'Pregnancy' tab ✓")
                    self._handle_pregnancy_phase_setup_if_needed()
                    return True
                if attempt >= 1 and ("cycle day" in after or "prep" in after):
                    self._close_active_blocking_phase()
                    continue
            else:
                return True

        raise AssertionError(f"Failed to switch to '{tab_name}' tab! Visible: {self.get_all_labels()}")

    def is_on_pregnancy_dashboard(self, timeout=12):
        """Verify Pregnancy Home Dashboard cards and navigation bar are visible."""
        required_markers = ("today's summary", "vitamin", "symptom", "gallery")
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                page = self.driver.page_source.lower()
                if all(marker in page for marker in required_markers):
                    return True
            except Exception:
                pass
            time.sleep(0.6)
        return False

    def verify_dashboard_elements(self):
        """Verify key dashboard sections and return a summary dict."""
        page_lower = self.driver.page_source.lower()
        return {
            "top_tabs": all(tab.lower() in page_lower for tab in self.PHASE_TABS),
            "quick_actions": all(action.lower() in page_lower for action in ("vitamin", "symptom", "gallery")),
            "todays_summary": "today's summary" in page_lower,
            "community_join": "moms this week" in page_lower and "join" in page_lower,
            "bottom_nav": all(nav.lower() in page_lower for nav in self.BOTTOM_TABS),
        }

    def return_to_dashboard_home(self):
        """Dismiss modals / navigate back cleanly until on Pregnancy Home."""
        self._dismiss_modal_if_open()
        for _ in range(6):
            if (self.driver.current_package or "") != "com.dwork.babycare":
                self.driver.back()
                time.sleep(1.0)
                continue
            page = self.driver.page_source.lower()
            if all(m in page for m in ("today's summary", "vitamin", "symptom", "gallery")):
                return True
            self.driver.back()
            time.sleep(1.0)
            self._dismiss_modal_if_open()
        if "home" in self.driver.page_source.lower():
            self.click_by_desc_or_contains("Home", timeout=2)
            time.sleep(1.2)
        return self.is_on_pregnancy_dashboard(timeout=4)

    # ── 1. Dashboard Interactive Controls (Settings, Phase Dropdown, Checkup, Community) ──

    def audit_dashboard_controls(self):
        """Click Settings gear, Phase dropdown, First Ultrasound card, and Community JOIN + '+' post."""
        results = {}

        # A. Settings Gear icon (top-right near [966,344][1032,410])
        before = self.driver.page_source
        settings_clicked = False
        for node in self.get_clickable_nodes():
            if not node["label"] and node["bounds"]:
                cx, cy, (x1, y1, _, _) = self._parse_bounds_center(node["bounds"])
                if x1 >= 900 and 300 <= y1 <= 460:
                    self.tap(cx, cy)
                    settings_clicked = True
                    time.sleep(1.5)
                    break
        settings_labels = self.get_all_labels() if settings_clicked else []
        settings_errs = self.detect_errors("Settings") if settings_clicked else []
        self.take_screenshot("preg_ex_01_settings")
        # Try clicking Profile/Settings controls inside Settings if navigated
        settings_changed = settings_clicked and (self.driver.page_source != before)
        if settings_changed:
            self.return_to_dashboard_home()
        results["settings_gear"] = {
            "clicked": settings_clicked,
            "changed_ui": settings_changed,
            "labels": settings_labels[:10],
            "errors": settings_errs,
        }

        # B. Active phase dropdown sheet
        phase_chip_clicked = False
        for node in self.get_clickable_nodes():
            if node["bounds"] and node["label"] not in (*self.PHASE_TABS, "VITAMIN", "SYMPTOM", "GALLERY"):
                cx, cy, (x1, y1, _, _) = self._parse_bounds_center(node["bounds"])
                if x1 < 450 and 450 <= y1 <= 720:
                    self.tap(cx, cy)
                    phase_chip_clicked = True
                    time.sleep(1.2)
                    break
        phase_sheet_labels = self.get_all_labels() if phase_chip_clicked else []
        self.take_screenshot("preg_ex_02_phase_dropdown")
        self._dismiss_modal_if_open()
        results["phase_dropdown"] = {
            "clicked": phase_chip_clicked,
            "sheet_labels": phase_sheet_labels,
            "errors": [],
        }

        # C. First Ultrasound card click check
        before = self.driver.page_source
        ultra_clicked = self.click_by_desc_or_contains("First Ultrasound", timeout=2)
        time.sleep(1.0)
        ultra_changed = ultra_clicked and (self.driver.page_source != before)
        if ultra_changed:
            self.return_to_dashboard_home()
        results["ultrasound_card"] = {"clicked": ultra_clicked, "changed_ui": ultra_changed}

        # D. Moms this week -> JOIN -> Parenting Forum -> '+' Create Post
        join_report = {"join_clicked": False, "create_post_clicked": False, "post_submitted": False, "errors": []}
        if self.click_by_desc_or_contains("JOIN", timeout=4):
            join_report["join_clicked"] = True
            time.sleep(1.5)
            self.take_screenshot("preg_ex_03_community")
            join_report["forum_labels"] = self.get_all_labels()[:8]
            join_report["errors"].extend(self.detect_errors("Community Forum"))

            # Tap '+' FAB at bottom-right (y > 1950, x > 800)
            for node in self.get_clickable_nodes():
                if not node["label"] and node["bounds"]:
                    cx, cy, (x1, y1, _, _) = self._parse_bounds_center(node["bounds"])
                    if x1 >= 800 and 1950 <= y1 <= 2280:
                        self.tap(cx, cy)
                        join_report["create_post_clicked"] = True
                        time.sleep(1.5)
                        break

            if join_report["create_post_clicked"]:
                self.take_screenshot("preg_ex_03b_create_post")
                post_labels = self.get_all_labels()
                print(f"  [Community] Create Post labels: {post_labels}")
                fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if fields:
                    self._fill_field(fields[0], "Week 8 Checkup Tip")
                    if len(fields) >= 2:
                        self._fill_field(fields[1], "Staying hydrated and taking prenatal vitamins daily!")
                    # Try attaching image if photo button exists inside Create Post
                    for pic_kw in ("Photo", "Image", "Gallery", "Attach"):
                        if self.click_by_desc_or_contains(pic_kw, timeout=1):
                            self._pick_photo_from_system_picker()
                            break
                    for pub_kw in ("Post", "Publish", "Submit", "Create", "Save"):
                        if self.click_by_desc_or_contains(pub_kw, timeout=2):
                            join_report["post_submitted"] = True
                            time.sleep(2.0)
                            break
                join_report["errors"].extend(self.detect_errors("after Community Post"))

            self.return_to_dashboard_home()
        results["community"] = join_report
        return results

    # ── 2. VITAMIN Exhaustive Flow ─────────────────────────────────────

    def open_vitamin_tracker(self):
        assert self.click_by_desc_or_contains("VITAMIN", timeout=6), "VITAMIN button not found!"
        matched = self._wait_for_any_text(["Today's Checklist", "Today's Goal", "Add custom vitamin"], timeout=10)
        assert matched, "Vitamin Tracker failed to load!"
        self._wait_for_any_text(["Vitamin D", "Log", "No vitamins yet"], timeout=3)

    def run_exhaustive_vitamin_flow(self):
        """Fill Add custom vitamin (with dates & toggle), Log checklist item, More options, Log Occasional, Reminders Add."""
        report = {
            "opened": False,
            "add_custom_submitted": False,
            "logged_checklist_item": False,
            "more_options_clicked": False,
            "log_occasional_tested": False,
            "reminders_add_tested": False,
            "errors": [],
        }
        self.open_vitamin_tracker()
        report["opened"] = True
        self.take_screenshot("preg_ex_04_vitamin")

        # 1. Add custom vitamin: fill Name, Dosage, Frequency, Start/End dates, Active toggle, Save
        if self.click_by_desc_or_contains("Add custom vitamin", timeout=4):
            time.sleep(1.2)
            fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if len(fields) >= 1:
                self._fill_field(fields[0], "Prenatal Iron")
            if len(fields) >= 2:
                self._fill_field(fields[1], "65mg")
            if len(fields) >= 3:
                self._fill_field(fields[2], "Once Daily")

            # Start date & End date selectors inside Add custom vitamin sheet
            if self.click_by_desc_or_contains("Select", timeout=1.5):
                self._pick_calendar_date(prefer_index=0)
            # After Start date is populated, the remaining 'Select' belongs to End date
            if self.click_by_desc_or_contains("Select", timeout=1.5):
                self._pick_calendar_date(prefer_index=5)

            # Toggle 'Active' switch off and back on to test interactive toggle
            switches = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.Switch")
            if switches:
                self.tap_element_center(switches[0])
                time.sleep(0.4)
                self.tap_element_center(switches[0])
                time.sleep(0.4)

            self.take_screenshot("preg_ex_04b_custom_vitamin_filled")
            if self.click_by_desc_or_contains("Save", timeout=3):
                report["add_custom_submitted"] = True
                time.sleep(2.0)
            self._dismiss_modal_if_open()
            report["errors"].extend(self.detect_errors("after Add custom vitamin"))

        # 2. Click 'Log' button on checklist item (now should exist for newly added vitamin or existing)
        try:
            log_btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, "Log", timeout=3)
            self.tap_element_center(log_btn)
            report["logged_checklist_item"] = True
            time.sleep(1.5)
        except Exception:
            pass

        # 3. Click 'More options' button if present on a checklist card
        try:
            more_btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, "More options", timeout=2)
            self.tap_element_center(more_btn)
            report["more_options_clicked"] = True
            time.sleep(1.0)
            self.take_screenshot("preg_ex_04c_vitamin_more_options")
            self._dismiss_modal_if_open()
            if "more options" not in self.driver.page_source.lower():
                self.driver.back()
                time.sleep(0.8)
        except Exception:
            pass

        # 4. Click 'Log Occasional' button & test form
        if self.click_by_desc_or_contains("Log Occasional", timeout=3):
            time.sleep(1.2)
            self.take_screenshot("preg_ex_04d_log_occasional")
            occ_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if occ_fields:
                self._fill_field(occ_fields[0], "Calcium 500mg")
                if len(occ_fields) >= 2:
                    self._fill_field(occ_fields[1], "500mg")
                for sub_kw in ("Log", "Save", "Add", "Submit"):
                    if self.click_by_desc_or_contains(sub_kw, timeout=1.5):
                        time.sleep(1.5)
                        break
            report["log_occasional_tested"] = True
            self._dismiss_modal_if_open()
            report["errors"].extend(self.detect_errors("after Log Occasional"))

        # 5. Scroll down to Reminders -> tap 'Add' if visible
        self.swipe(540, 1750, 540, 600, 450)
        time.sleep(1.0)
        if self.click_by_desc_or_contains("Add", timeout=2):
            time.sleep(1.2)
            self.take_screenshot("preg_ex_04e_vitamin_reminder")
            report["reminders_add_tested"] = True
            for save_kw in ("Save", "OK", "Done"):
                if self.click_by_desc_or_contains(save_kw, timeout=1):
                    time.sleep(1.0)
                    break
            self._dismiss_modal_if_open()
            report["errors"].extend(self.detect_errors("after Vitamin Reminder"))

        self.return_to_dashboard_home()
        return report

    # ── 3. SYMPTOM Exhaustive Flow ─────────────────────────────────────

    def open_symptom_log(self):
        assert self.click_by_desc_or_contains("SYMPTOM", timeout=6), "SYMPTOM button not found!"
        matched = self._wait_for_any_text(["Symptom Log", "KICKS TODAY", "Save Log"], timeout=10)
        assert matched, "Symptom Log failed to load!"

    def _enter_metric_card_value(self, card_prefix, value_list, report_dict, key):
        """Tap WEIGHT / BLOOD PRESSURE / MOOD card, enter inputs or pick option, save/confirm."""
        try:
            card = self.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().descriptionContains("{card_prefix}")',
                timeout=3,
            )
            self.tap_element_center(card)
            time.sleep(1.2)

            fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if value_list and fields:
                for idx, val in enumerate(value_list):
                    if idx < len(fields):
                        self._fill_field(fields[idx], val)
                for ok_kw in ("Save", "Done", "OK", "Confirm", "Add"):
                    if self.click_by_desc_or_contains(ok_kw, timeout=1.5):
                        report_dict[key] = True
                        time.sleep(1.0)
                        break
            else:
                # For selection modals like MOOD, tap a mood chip ('Happy' or first chip) then tap 'Done'
                if card_prefix.upper() == "MOOD" and self.click_by_desc_or_contains("Happy", timeout=2):
                    report_dict[key] = True
                    time.sleep(0.6)
                else:
                    for node in self.get_clickable_nodes():
                        lbl = node["label"]
                        if lbl and lbl.lower() not in ("save", "done", "ok", "cancel", "scrim"):
                            self._tap_bounds(node["bounds"])
                            report_dict[key] = True
                            time.sleep(0.8)
                            break
                for ok_kw in ("Done", "Save", "OK", "Confirm"):
                    if self.click_by_desc_or_contains(ok_kw, timeout=1.5):
                        time.sleep(0.8)
                        break
            self._dismiss_modal_if_open()
        except Exception as exc:
            report_dict["errors"].append(f"{card_prefix}: {exc}")

    def run_exhaustive_symptom_flow(self):
        """Fill WEIGHT, BLOOD PRESSURE, MOOD, KICKS TODAY (+), Add custom symptom, and Save Log."""
        report = {
            "opened": False,
            "weight_set": False,
            "bp_set": False,
            "mood_set": False,
            "kicks_incremented": False,
            "symptom_added": False,
            "save_log_clicked": False,
            "errors": [],
        }
        self.open_symptom_log()
        report["opened"] = True

        # 1. WEIGHT
        self._enter_metric_card_value("WEIGHT", ["62.5"], report, "weight_set")
        # 2. BLOOD PRESSURE
        self._enter_metric_card_value("BLOOD PRESSURE", ["118", "76"], report, "bp_set")
        # 3. MOOD
        self._enter_metric_card_value("MOOD", [], report, "mood_set")

        # 4. KICKS TODAY '+' (tap twice)
        try:
            kicks_card = self.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().descriptionContains("KICKS TODAY")',
                timeout=4,
            )
            children = kicks_card.find_elements(AppiumBy.CLASS_NAME, "android.view.View")
            target = children[0] if children else kicks_card
            self.tap_element_center(target)
            time.sleep(0.5)
            self.tap_element_center(target)
            report["kicks_incremented"] = True
            time.sleep(0.8)
        except Exception as exc:
            report["errors"].append(f"KICKS TODAY: {exc}")

        # 5. Symptoms -> Add -> Add custom symptom -> Done
        if self.click_by_desc_or_contains("Add", timeout=3):
            time.sleep(1.2)
            if self.click_by_desc_or_contains("Add custom symptom", timeout=2):
                time.sleep(1.0)
                fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if fields:
                    self._fill_field(fields[-1], "Mild Backache")
                    for sub_kw in ("Save", "Add", "OK"):
                        if self.click_by_desc_or_contains(sub_kw, timeout=1.5):
                            report["symptom_added"] = True
                            time.sleep(1.0)
                            break
            # Select any visible symptom chip if not auto-selected, then tap Done
            self.click_by_desc_or_contains("Done", timeout=2)
            time.sleep(1.0)
            self._dismiss_modal_if_open()

        self.take_screenshot("preg_ex_05_symptom_filled")

        # 6. Click Save Log
        if self.click_by_desc_or_contains("Save Log", timeout=4):
            report["save_log_clicked"] = True
            time.sleep(2.5)
            self.take_screenshot("preg_ex_05b_after_save_log")
            report["errors"].extend(self.detect_errors("after Symptom Save Log"))

        self.return_to_dashboard_home()
        return report

    # ── 4. GALLERY Exhaustive Flow (Photo Upload + Caption + Tag + Save + Viewer) ──

    def open_gallery(self):
        assert self.click_by_desc_or_contains("GALLERY", timeout=6), "GALLERY button not found!"
        matched = self._wait_for_any_text(["Add a memory", "Camera", "Caption (Optional)"], timeout=10)
        assert matched, "Gallery screen failed to load!"

    def run_exhaustive_gallery_flow(self):
        """Upload photo via Gallery picker, add caption + new tag, Save, and inspect Gallery viewer."""
        report = {
            "opened": False,
            "photo_picked": False,
            "caption_entered": False,
            "new_tag_created": False,
            "tag_selected": False,
            "saved": False,
            "viewer_opened": False,
            "errors": [],
        }
        self.open_gallery()
        report["opened"] = True

        # 1. Pick photo from 'Gallery' card (large card in middle y ~ 550..1050, x > 520)
        for node in self.get_clickable_nodes():
            if node["label"] == "Gallery" and node["bounds"]:
                _, cy, (_, y1, _, y2) = self._parse_bounds_center(node["bounds"])
                if y1 > 500:
                    self._tap_bounds(node["bounds"])
                    report["photo_picked"] = self._pick_photo_from_system_picker()
                    break

        self.take_screenshot("preg_ex_06_gallery_with_photo")

        # 2. Enter Caption
        fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if fields:
            self._fill_field(fields[0], "Automated Week 8 ultrasound photo")
            report["caption_entered"] = True

        # 3. Tap '+ New' tag to test creating a custom tag
        if self.click_by_desc_or_contains("+ New", timeout=2) or self.click_by_desc_or_contains("New", timeout=1):
            time.sleep(1.0)
            tag_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            if tag_fields:
                self._fill_field(tag_fields[-1], "Ultrasound")
                for ok_kw in ("Add", "Save", "Create", "OK"):
                    if self.click_by_desc_or_contains(ok_kw, timeout=1.5):
                        report["new_tag_created"] = True
                        time.sleep(1.0)
                        break
            self._dismiss_modal_if_open()

        # 4. Select 'Vaccination' tag
        if self.click_by_desc_or_contains("Vaccination", timeout=2):
            report["tag_selected"] = True

        # 5. Click 'Save'
        if self.click_by_desc_or_contains("Save", timeout=3):
            report["saved"] = True
            time.sleep(2.5)
            self.take_screenshot("preg_ex_06b_gallery_after_save")
            report["errors"].extend(self.detect_errors("after Gallery Save"))

        # 6. Click top-right 'Gallery' viewer pill (y < 520) if still on Add a memory
        for node in self.get_clickable_nodes():
            if node["label"] == "Gallery" and node["bounds"]:
                _, _, (_, y1, _, _) = self._parse_bounds_center(node["bounds"])
                if y1 < 520:
                    self._tap_bounds(node["bounds"])
                    time.sleep(1.8)
                    report["viewer_opened"] = True
                    self.take_screenshot("preg_ex_06c_gallery_viewer")
                    report["errors"].extend(self.detect_errors("Gallery Viewer"))
                    break

        self.return_to_dashboard_home()
        return report

    # ── 5. Bottom Tabs (Journey, Health Quick Log + Attach + Retry, Shop All Controls, Home) ──

    def navigate_bottom_tab(self, tab_name):
        """Tap bottom tab, retrying once if a bottom snackbar (e.g. 'Memory attached!') temporarily overlaps."""
        if tab_name not in self.BOTTOM_TABS:
            raise ValueError(f"Unsupported bottom tab '{tab_name}'. Choose from {self.BOTTOM_TABS}.")
        expected = self.TAB_EXPECTED_MARKERS[tab_name]
        for _ in range(2):
            assert self.click_by_desc_or_contains(tab_name, timeout=8), f"Could not click '{tab_name}' tab!"
            matched = self._wait_for_any_text(expected, timeout=5)
            if matched:
                return matched
            time.sleep(1.5)
        raise AssertionError(f"Failed to verify '{tab_name}' screen! Expected one of {expected}.")

    def run_exhaustive_bottom_tabs(self):
        """Test Journey, Health (fill Quick Log + date + attach report + Save Entry + Retry), Shop (all controls), Home."""
        summary = {"journey": {}, "health": {}, "shop": [], "returned_home": False}

        # ── A. Journey ──
        matched = self.navigate_bottom_tab("Journey")
        self.take_screenshot("preg_ex_07_journey")
        summary["journey"] = {
            "labels": self.get_all_labels(),
            "typo_comming_soon": matched == "comming soon",
            "errors": self.detect_errors("Journey tab"),
        }

        # ── B. Health ──
        self.navigate_bottom_tab("Health")
        health_report = {
            "filled_form": False,
            "date_selected": False,
            "reminder_toggled": False,
            "attach_report_picked": False,
            "save_entry_clicked": False,
            "retry_clicked": False,
            "roadmap_clicked": False,
            "errors": [],
        }
        fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if fields:
            self._fill_field(fields[0], "First Ultrasound Checkup")
            if len(fields) >= 2:
                self._fill_field(fields[1], "Patan Maternity Clinic")
            health_report["filled_form"] = True

        # Select date (BS)
        if self.click_by_desc_or_contains("Select date", timeout=3):
            health_report["date_selected"] = self._pick_calendar_date()

        # Set reminder + Attach report + Save Entry
        if self.click_by_desc_or_contains("Set reminder", timeout=2):
            health_report["reminder_toggled"] = True

        if self.click_by_desc_or_contains("Attach report", timeout=2):
            time.sleep(1.0)
            if self.click_by_desc_or_contains("Gallery (multiple)", timeout=2) or self.click_by_desc_or_contains("Gallery", timeout=1):
                health_report["attach_report_picked"] = self._pick_photo_from_system_picker()
            self._dismiss_modal_if_open()

        self.swipe(540, 1700, 540, 750, 400)
        time.sleep(0.8)
        if self.click_by_desc_or_contains("Save Entry", timeout=3):
            health_report["save_entry_clicked"] = True
            time.sleep(2.0)

        self.take_screenshot("preg_ex_08_health_after_save")
        health_report["errors"].extend(self.detect_errors("Health after Save Entry"))

        # Test 'Retry' button under Quick Logs Server Error if present
        if self.click_by_desc_or_contains("Retry", timeout=2):
            health_report["retry_clicked"] = True
            time.sleep(2.0)
            self.take_screenshot("preg_ex_08b_health_after_retry")
            health_report["errors"].extend(self.detect_errors("Health after Retry"))

        # Test clicking 'First Ultrasound' under Current Roadmap
        if self.click_by_desc_or_contains("First Ultrasound", timeout=2):
            health_report["roadmap_clicked"] = True
            time.sleep(1.0)
            self._dismiss_modal_if_open()

        # Dismiss any bottom sheet before switching to Shop tab
        self._dismiss_modal_if_open()
        summary["health"] = health_report

        # ── C. Shop (Search + Top Icons + Carousel + Brands + Below-fold Products + Cart/Heart) ──
        self.navigate_bottom_tab("Shop")
        self.take_screenshot("preg_ex_09_shop_top")
        shop_results = []

        # Search input
        search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if search_fields:
            try:
                self._fill_field(search_fields[0], "Cerelac", clear_first=False)
                time.sleep(1.2)
                self.take_screenshot("preg_ex_09b_shop_search")
                shop_results.append({
                    "item": "Search input ('Cerelac')",
                    "changed_ui": True,
                    "errors": self.detect_errors("Shop Search"),
                })
                search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if search_fields:
                    search_fields[0].clear()
                    time.sleep(0.8)
            except Exception as exc:
                shop_results.append({"item": "Search input", "changed_ui": False, "errors": [str(exc)]})

        seen = set()
        for scroll_pass in (0, 1):
            if scroll_pass == 1:
                self.swipe(540, 1800, 540, 600, 450)
                time.sleep(1.2)
                self.take_screenshot("preg_ex_09c_shop_scrolled")

            self._audit_shop_nodes(shop_results, seen)

        summary["shop"] = shop_results

        # ── D. Home ──
        self.navigate_bottom_tab("Home")
        self.take_screenshot("preg_ex_10_final_home")
        summary["returned_home"] = self.is_on_pregnancy_dashboard(timeout=10)
        summary["final_summary_labels"] = [
            lbl for lbl in self.get_all_labels()
            if any(k in lbl.lower() for k in ("vitamin:", "symptom:", "kick count:", "today's summary"))
        ]
        return summary

    def _audit_shop_nodes(self, results, seen):
        """Click each visible Shop button/card once, test Cart/Product detail if opened, and return."""
        skip = {*self.PHASE_TABS, *self.BOTTOM_TABS}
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
                    cx, cy, (_, y1, _, _) = self._parse_bounds_center(node["bounds"])
                    if y1 <= 120:
                        continue
                    self.tap(cx, cy)

                time.sleep(1.3)
                if (self.driver.current_package or "") != "com.dwork.babycare":
                    results.append({"item": lbl, "changed_ui": True, "errors": [f"External app: {self.driver.current_package}"]})
                    self.driver.activate_app("com.dwork.babycare")
                    time.sleep(2)
                    self.click_by_desc_or_contains("Shop", timeout=4)
                    time.sleep(1.2)
                    continue

                after = self.driver.page_source
                changed = after != before
                errs = self.detect_errors(f"Shop '{lbl}'")

                # If a Product Detail page opened, also test Add to Cart button inside it!
                if changed and ("add to cart" in after.lower() or "buy now" in after.lower()):
                    if self.click_by_desc_or_contains("Add to Cart", timeout=1.5):
                        time.sleep(1.0)
                        errs.extend(self.detect_errors(f"Shop Detail Add to Cart ({lbl})"))

                results.append({"item": lbl, "changed_ui": changed, "errors": errs})

                if changed and "trusted brands" not in after.lower():
                    self.driver.back()
                    time.sleep(1.2)
                    if "trusted brands" not in self.driver.page_source.lower():
                        self.click_by_desc_or_contains("Shop", timeout=3)
                        time.sleep(1.2)
            except Exception as exc:
                results.append({"item": lbl, "changed_ui": False, "errors": [str(exc)]})
                break
