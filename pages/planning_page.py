"""
planning_page.py - Page Object & Exploratory QA Helpers for Baby Care Planning Flow.

Covers:
  1. Selecting 'Planning' top phase tab (ensuring bottom nav shows Cycle | Prep | Health | Shop)
  2. Opening 'Add a phase' / 'Add New Phase', entering 'third baby', clicking 'Add Phase' / 'Save Phase'
  3. Conceive goal & Pre-conception milestones setup + 'Continue'
  4. 'Prep' bottom tab -> 'Add Period' -> start/end date selection -> 'Add Log' + error detection
  5. 'Shop' bottom tab -> interactive audit of Shop controls (search, cart, wishlist, View All, brands, products)
"""
import os
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pages.base_page import BasePage
except ModuleNotFoundError:
    from base_page import BasePage

from appium.webdriver.common.appiumby import AppiumBy


class PlanningPage(BasePage):
    """Encapsulates Planning phase setup, Prep period logging, and Shop audit helpers."""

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

    # ── Shared XML / Page Inspection Helpers ───────────────────────────

    def _get_clickable_nodes(self):
        """Parse current UI hierarchy and return list of dicts for clickable elements."""
        nodes = []
        try:
            root = ET.fromstring(self.driver.page_source)
            for elem in root.iter():
                if elem.attrib.get("clickable") == "true" and elem.attrib.get("enabled") == "true":
                    desc = (elem.attrib.get("content-desc") or "").strip()
                    text = (elem.attrib.get("text") or "").strip()
                    hint = (elem.attrib.get("hint") or "").strip()
                    bounds = elem.attrib.get("bounds", "")
                    cls = elem.attrib.get("class", "")
                    nodes.append({
                        "desc": desc,
                        "text": text,
                        "hint": hint,
                        "label": desc or text or hint,
                        "bounds": bounds,
                        "class": cls,
                    })
        except Exception as exc:
            print(f"  [PlanningPage] Warning parsing XML: {exc}")
        return nodes

    def _get_all_labels(self):
        """Return list of all non-empty content-desc/text/hint labels visible on screen."""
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

    def detect_errors(self, context_label=""):
        """Inspect visible labels for any error banner, dialog, or validation message."""
        labels = self._get_all_labels()
        found = []
        for lbl in labels:
            low = lbl.lower()
            if any(err in low for err in self.ERROR_KEYWORDS):
                found.append(lbl)
        if found:
            print(f"  [ERROR DETECTED{' - ' + context_label if context_label else ''}]: {found}")
        else:
            print(f"  [Check{' - ' + context_label if context_label else ''}] No visible error text detected.")
        return found

    def _tap_element_center(self, elem):
        """Tap exact screen center of a located element (reliable for Flutter GestureDetector Views)."""
        rect = elem.rect
        cx = int(rect["x"] + rect["width"] / 2)
        cy = int(rect["y"] + rect["height"] / 2)
        self.tap(cx, cy)

    def _click_by_desc_or_contains(self, keyword, timeout=6):
        """Locate element by ACCESSIBILITY_ID or UiAutomator and tap its center coordinates."""
        for by, locator, wait_s in (
            (AppiumBy.ACCESSIBILITY_ID, keyword, 2),
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{keyword}")', timeout),
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{keyword}")', 2),
        ):
            try:
                elem = self.find_element(by, locator, timeout=wait_s)
                self._tap_element_center(elem)
                return True
            except Exception:
                continue
        return False

    def _close_keyboard_safely(self):
        """Close soft keyboard using IME done (never sends Back, which pops Flutter modals/routes)."""
        try:
            self.driver.execute_script("mobile: performEditorAction", {"action": "done"})
            time.sleep(0.6)
        except Exception:
            pass

    # ── Step 1 & 2: Planning Tab + Add Phase ('third baby') ────────────

    def _complete_active_pregnancy_phase(self):
        """
        Open the active phase chip on Pregnancy home and tap 'Close selected phase'
        so the app allows switching to the Planning tab.
        """
        print("  [PlanningPage] Closing active pregnancy phase before switching to Planning...")
        for node in self._get_clickable_nodes():
            b = node["bounds"]
            if not b or node["label"] in ("Planning", "Pregnancy", "Baby Care", "VITAMIN", "SYMPTOM", "GALLERY"):
                continue
            try:
                coords = b.replace("][", ",").strip("[]").split(",")
                x1, y1, x2, y2 = map(int, coords)
                if x1 < 450 and 450 <= y1 <= 720:
                    self.tap((x1 + x2) // 2, (y1 + y2) // 2)
                    print(f"  [PlanningPage] Opened active phase sheet via '{node['label']}'")
                    time.sleep(1.5)
                    break
            except Exception:
                pass

        sheet_labels = self._get_all_labels()
        print(f"  [PlanningPage] Active phase sheet labels: {sheet_labels}")
        self.take_screenshot("planning_00_phase_sheet")

        # Exact match first so we NEVER tap a past 'Completed' phase card
        try:
            close_btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, "Close selected phase", timeout=4)
            self._tap_element_center(close_btn)
            print("  [PlanningPage] Clicked 'Close selected phase' ✓")
            time.sleep(1.5)

            # Handle confirmation dialog if shown (e.g. Confirm / Close / Yes)
            for confirm_kw in ("Confirm", "Close Phase", "Close", "Yes", "OK"):
                try:
                    btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, confirm_kw, timeout=1)
                    self._tap_element_center(btn)
                    print(f"  [PlanningPage] Confirmed phase close with '{confirm_kw}' ✓")
                    time.sleep(2)
                    break
                except Exception:
                    continue
            return True
        except Exception as exc:
            print(f"  [PlanningPage] 'Close selected phase' button not found: {exc}")
            # Dismiss sheet if stuck open
            if "scrim" in self.driver.page_source.lower():
                self.tap(540, 400)
                time.sleep(1)
        return False

    def dismiss_update_dialog_if_present(self):
        """Dismiss 'Update App?' modal by tapping 'LATER' if it appears after login."""
        page = self.driver.page_source.lower()
        if "update app" in page or "later" in page:
            if self._click_by_desc_or_contains("LATER", timeout=3):
                print("  [PlanningPage] Dismissed 'Update App?' dialog via 'LATER' ✓")
                time.sleep(1.5)
                return True
        return False

    def open_planning_tab(self):
        """Ensure top 'Planning' phase tab is clicked and active (closing active Pregnancy phase if blocked)."""
        for attempt in range(5):
            self.dismiss_update_dialog_if_present()
            page = self.driver.page_source.lower()
            if "planning" not in page:
                self.driver.back()
                time.sleep(1.5)
                continue

            clicked = self._click_by_desc_or_contains("Planning", timeout=6)
            if not clicked:
                self.tap(218, 226)
            # Check shortly after tap so temporary Flutter snackbar is captured before auto-dismiss
            time.sleep(1.0)

            after = self.driver.page_source.lower()
            if "complete your pregnancy phase before switching to planning" in after:
                self._complete_active_pregnancy_phase()
                time.sleep(1.5)
                continue

            time.sleep(1.5)
            after = self.driver.page_source.lower()
            if ("prep" in after and "cycle" in after) or "add a phase" in after or "no active phase" in after:
                print("  [PlanningPage] 'Planning' tab is active ✓")
                return True

            # Even without reading snackbar, if still on Pregnancy after 2 attempts, check/close active phase
            if attempt >= 1 and "good morning" in after and "no active phase" not in after:
                self._complete_active_pregnancy_phase()
                continue

            print(f"  [PlanningPage] Waiting for Planning tab switch (attempt {attempt + 1})...")

        raise AssertionError(f"Could not switch to 'Planning' tab! Visible: {self._get_all_labels()}")

    def open_add_phase_screen(self):
        """
        Navigate to 'Add a phase' or 'Add New Phase' from the Planning tab.
        Logs hint text so we can catch if Pregnancy 'Add a phase' opened instead of Planning.
        """
        page = self.driver.page_source.lower()
        if ("add a phase" in page and "phase name" in page) or "save phase" in page:
            print(f"  [PlanningPage] Already on Add Phase screen (labels: {self._get_all_labels()[:6]})")
            return True

        # Open phase selector dropdown ('No active phase' or current phase chip near top-left)
        print("  [PlanningPage] Opening phase selector dropdown...")
        opened = self._click_by_desc_or_contains("No active phase", timeout=3)
        if not opened:
            for node in self._get_clickable_nodes():
                b = node["bounds"]
                if not b or node["label"] in ("Planning", "Pregnancy", "Baby Care"):
                    continue
                try:
                    coords = b.replace("][", ",").strip("[]").split(",")
                    x1, y1, x2, y2 = map(int, coords)
                    if x1 < 450 and 300 <= y1 <= 700:
                        self.tap((x1 + x2) // 2, (y1 + y2) // 2)
                        opened = True
                        print(f"  [PlanningPage] Tapped phase chip '{node['label']}'")
                        break
                except Exception:
                    pass

        time.sleep(1.5)
        if "your phases" in self.driver.page_source.lower() or "add phase" in self.driver.page_source.lower():
            clicked_add = self._click_by_desc_or_contains("Add Phase", timeout=6)
            assert clicked_add, "Failed to click 'Add Phase' in Your Phases sheet!"
            print("  [PlanningPage] Clicked 'Add Phase' button in sheet ✓")
            time.sleep(2)

        page_lower = self.driver.page_source.lower()
        assert ("add a phase" in page_lower or "add new phase" in page_lower or "save phase" in page_lower), (
            f"Did not reach 'Add a phase' / 'Add New Phase' screen! Labels: {self._get_all_labels()}"
        )
        return True

    def create_phase(self, phase_name="third baby"):
        """Enter phase_name and submit 'Save Phase' (sheet) or 'Add Phase' (full page)."""
        labels_before = self._get_all_labels()
        print(f"  [PlanningPage] Add Phase screen labels: {labels_before}")

        fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        assert fields, "No EditText found on 'Add Phase' screen!"

        fields[0].click()
        time.sleep(0.5)
        fields[0].clear()
        fields[0].send_keys(phase_name)
        print(f"  [PlanningPage] Entered phase name: '{phase_name}' ✓")
        time.sleep(0.8)

        page_lower = self.driver.page_source.lower()
        if "save phase" in page_lower:
            clicked = self._click_by_desc_or_contains("Save Phase", timeout=6)
            btn_name = "Save Phase"
        else:
            # Tap empty header label or scroll upper half instead of IME 'done' (which can append 'done')
            self.swipe(540, 1100, 540, 450, 400)
            time.sleep(1)
            clicked = self._click_by_desc_or_contains("Add Phase", timeout=6)
            btn_name = "Add Phase"

        assert clicked, f"Failed to click '{btn_name}' submit button! Visible: {self._get_all_labels()}"
        print(f"  [PlanningPage] Submitted '{btn_name}' ✓")
        time.sleep(3)
        return self.detect_errors(f"after {btn_name}")

    # ── Step 3: Conceive Goal & Pre-Conception Milestones ──────────────

    def complete_conceive_and_milestones(self):
        """
        Handle the Planning onboarding screen after Add Phase:
          - 'When/What would you love to conceive?' -> select one
          - Scroll down -> 'Pre-conception milestones' -> select one
          - Tap 'Continue'
        Also detects if the app mistakenly opened Pregnancy's 'When is your due date?' screen.
        """
        labels = self._get_all_labels()
        report = {
            "screen_labels": labels,
            "conceive_selected": None,
            "milestone_selected": None,
            "continue_clicked": False,
            "wrong_route_due_date": False,
            "errors": [],
        }
        print(f"  [PlanningPage] Post-Add-Phase labels: {labels}")

        errors = self.detect_errors("before Conceive setup")
        if errors:
            report["errors"].extend(errors)
            return report

        if any("when is your due date" in lbl.lower() for lbl in labels):
            report["wrong_route_due_date"] = True
            report["errors"].append(
                "App navigated to Pregnancy 'When is your due date?' instead of Planning 'Conceive / Milestones'!"
            )
            print("  [BUG DETECTED] App opened 'When is your due date?' after Add Phase under Planning!")
            return report

        if any(
            k in lbl.lower()
            for lbl in labels
            for k in ("today's summary", "cycle day", "no phase selected", "add period logs first")
        ):
            print("  [PlanningPage] On Planning Cycle dashboard (Conceive/Milestones may be under Prep tab).")
            return report

        clickable = self._get_clickable_nodes()
        print(f"  [PlanningPage] Conceive clickable items: {[n['label'] for n in clickable if n['label']]}")

        skip = {
            "babycare", "continue", "skip", "back", "done", "ok", "cancel",
            "planning", "pregnancy", "baby care", "cycle", "prep", "health", "shop", "home",
        }
        for node in clickable:
            lbl = node["label"]
            if not lbl or lbl.lower() in skip:
                continue
            if node["class"] != "android.widget.Button":
                self._click_by_desc_or_contains(lbl, timeout=3)
                report["conceive_selected"] = lbl
                print(f"  [PlanningPage] Selected conceive option: '{lbl}' ✓")
                time.sleep(1)
                break

        print("  [PlanningPage] Scrolling down to Pre-conception milestones...")
        self.swipe(540, 1750, 540, 500, 500)
        time.sleep(1.5)
        self.take_screenshot("planning_02a_milestones_scrolled")

        after_scroll = self._get_clickable_nodes()
        print(f"  [PlanningPage] After scroll clickable items: {[n['label'] for n in after_scroll if n['label']]}")

        for node in after_scroll:
            lbl = node["label"]
            low = lbl.lower()
            if not lbl or low in skip or lbl == report["conceive_selected"]:
                continue
            if any(k in low for k in ("folic", "vitamin", "checkup", "track", "ovulation", "milestone", "pre", "health", "weight")):
                self._click_by_desc_or_contains(lbl, timeout=3)
                report["milestone_selected"] = lbl
                print(f"  [PlanningPage] Selected milestone: '{lbl}' ✓")
                time.sleep(1)
                break

        if not report["milestone_selected"]:
            for node in after_scroll:
                lbl = node["label"]
                if lbl and lbl.lower() not in skip and lbl != report["conceive_selected"] and node["class"] != "android.widget.Button":
                    self._click_by_desc_or_contains(lbl, timeout=3)
                    report["milestone_selected"] = lbl
                    print(f"  [PlanningPage] Selected fallback milestone item: '{lbl}' ✓")
                    time.sleep(1)
                    break

        if self._click_by_desc_or_contains("Continue", timeout=5):
            report["continue_clicked"] = True
            print("  [PlanningPage] Clicked 'Continue' ✓")
            time.sleep(3)
        else:
            print("  [PlanningPage] 'Continue' button not found on screen")

        report["errors"].extend(self.detect_errors("after Continue"))
        return report

    # ── Step 4: Prep Tab -> Add Period -> Start/End Date -> Add Log ────

    def ensure_planning_bottom_nav(self):
        """Make sure we are on the Planning tab so 'Cycle | Prep | Health | Shop' is visible."""
        for _ in range(3):
            page = self.driver.page_source.lower()
            if "prep" in page and "cycle" in page:
                return True
            if "planning" in page:
                if not self._click_by_desc_or_contains("Planning", timeout=3):
                    self.tap(218, 226)
                time.sleep(1.5)
                if "complete your pregnancy phase before switching to planning" in self.driver.page_source.lower():
                    self._complete_active_pregnancy_phase()
                    continue
                time.sleep(1.0)
                if "prep" in self.driver.page_source.lower():
                    return True
            else:
                self.driver.back()
                time.sleep(1.5)
        return "prep" in self.driver.page_source.lower()

    def open_prep_and_log_period(self):
        """
        Ensure 'Planning' tab is active, tap bottom 'Prep' tab, tap 'Add Period',
        select start & end dates, tap 'Add Log', and capture any errors.
        """
        report = {
            "prep_opened": False,
            "add_period_clicked": False,
            "start_date_selected": False,
            "end_date_selected": False,
            "add_log_clicked": False,
            "errors": [],
            "labels_seen": [],
        }

        if not self.ensure_planning_bottom_nav():
            report["errors"].append(f"'Prep' tab unavailable; visible labels: {self._get_all_labels()}")
            return report

        assert self._click_by_desc_or_contains("Prep", timeout=6), "Failed to click 'Prep' tab!"
        report["prep_opened"] = True
        print("  [PlanningPage] Clicked 'Prep' bottom tab ✓")
        time.sleep(2)
        self.take_screenshot("planning_03_prep_screen")
        report["labels_seen"] = self._get_all_labels()
        print(f"  [PlanningPage] Prep labels: {report['labels_seen']}")
        report["errors"].extend(self.detect_errors("Prep screen"))

        # Check if Conceive / Pre-conception milestones wizard appears inside Prep
        prep_lower = " ".join(report["labels_seen"]).lower()
        if "conceive" in prep_lower or "milestone" in prep_lower:
            print("  [PlanningPage] Conceive / Pre-conception milestones found on Prep tab!")
            report["conceive_inside_prep"] = self.complete_conceive_and_milestones()
            self.take_screenshot("planning_03b_prep_after_conceive")
            report["labels_seen"] = self._get_all_labels()

        # Scroll slightly or search for Add Period / Log Period
        for attempt in range(2):
            for kw in ("Add Period", "Add period", "Log Period"):
                if self._click_by_desc_or_contains(kw, timeout=3):
                    report["add_period_clicked"] = True
                    print(f"  [PlanningPage] Clicked '{kw}' ✓")
                    time.sleep(2)
                    break
            if report["add_period_clicked"]:
                break
            self.swipe(540, 1700, 540, 700, 400)
            time.sleep(1)

        if not report["add_period_clicked"]:
            report["errors"].append(f"'Add Period' button not found on Prep screen. Visible: {report['labels_seen']}")
            return report

        self.take_screenshot("planning_04_add_period_modal")
        modal_labels = self._get_all_labels()
        print(f"  [PlanningPage] Add Period modal labels: {modal_labels}")

        # Select Start Date
        for kw in ("Start Date", "Start", "Select start"):
            if self._click_by_desc_or_contains(kw, timeout=2):
                print(f"  [PlanningPage] Clicked start date '{kw}'")
                time.sleep(1.5)
                report["start_date_selected"] = self._pick_date_from_calendar(day_offset=0)
                break

        # Select End Date
        for kw in ("End Date", "End", "Select end"):
            if self._click_by_desc_or_contains(kw, timeout=2):
                print(f"  [PlanningPage] Clicked end date '{kw}'")
                time.sleep(1.5)
                report["end_date_selected"] = self._pick_date_from_calendar(day_offset=2)
                break

        # Click Add period submit button (bottom android.widget.Button, lowercase 'p' vs 'Add Period' title)
        try:
            submit_btn = self.find_element(AppiumBy.ACCESSIBILITY_ID, "Add period", timeout=4)
            self._tap_element_center(submit_btn)
            report["add_log_clicked"] = True
            print("  [PlanningPage] Clicked 'Add period' submit button ✓")
            time.sleep(3)
        except Exception:
            for kw in ("Add Log", "Save Log", "Save", "Submit"):
                if self._click_by_desc_or_contains(kw, timeout=2):
                    report["add_log_clicked"] = True
                    print(f"  [PlanningPage] Clicked '{kw}' ✓")
                    time.sleep(3)
                    break

        self.take_screenshot("planning_05_after_add_log")
        report["errors"].extend(self.detect_errors("after Add period"))

        # Dismiss modal scrim if Add Period sheet remained open (e.g. due to error)
        if "scrim" in self.driver.page_source.lower():
            report["errors"].append("Add Period modal stayed open after clicking 'Add period'")
            self.tap(540, 300)
            time.sleep(1.5)

        # Scroll down on Prep screen to check Pre-conception Essentials / Milestones section
        self.swipe(540, 1800, 540, 400, 500)
        time.sleep(1.5)
        self.take_screenshot("planning_05b_prep_scrolled")
        scrolled_labels = self._get_all_labels()
        print(f"  [PlanningPage] Prep scrolled labels: {scrolled_labels}")
        if any(k in " ".join(scrolled_labels).lower() for k in ("conceive", "pre-conception", "milestone", "continue")):
            print("  [PlanningPage] Found Pre-conception Essentials / Milestones below Prep — completing...")
            report["conceive_below_prep"] = self.complete_conceive_and_milestones()
            self.take_screenshot("planning_05c_after_prep_conceive")

        return report

    def _pick_date_from_calendar(self, day_offset=0):
        """Pick a date inside the Material/Nepali date picker and confirm with OK."""
        try:
            clickable = self._get_clickable_nodes()
            day_buttons = [
                n for n in clickable
                if n["label"] and ("," in n["label"] or n["label"].isdigit())
                and n["label"].upper() not in ("OK", "CANCEL", "DISMISS")
            ]
            if day_buttons:
                idx = min(day_offset, len(day_buttons) - 1)
                target = day_buttons[idx]
                coords = target["bounds"].replace("][", ",").strip("[]").split(",")
                x1, y1, x2, y2 = map(int, coords)
                self.tap((x1 + x2) // 2, (y1 + y2) // 2)
                print(f"  [PlanningPage] Selected calendar date: '{target['label']}'")
                time.sleep(0.8)
        except Exception as exc:
            print(f"  [PlanningPage] Calendar day pick note: {exc}")

        for ok_kw in ("OK", "Done", "Confirm", "Select"):
            if self._click_by_desc_or_contains(ok_kw, timeout=2):
                print(f"  [PlanningPage] Confirmed calendar with '{ok_kw}' ✓")
                time.sleep(1)
                return True
        return False

    # ── Step 5: Shop Audit (click everything & check what works) ───────

    def audit_shop_tab(self):
        """
        Open 'Shop' bottom tab and audit top controls, search bar, banners,
        Trusted Brands, and below-the-fold product/category sections.
        """
        results = []
        assert self._click_by_desc_or_contains("Shop", timeout=8), "Failed to open 'Shop' tab!"
        print("  [PlanningPage] Opened 'Shop' tab ✓")
        time.sleep(2)
        self.take_screenshot("planning_06_shop_home")

        # 1. Test Search EditText
        search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
        if search_fields:
            try:
                search_fields[0].click()
                time.sleep(0.5)
                search_fields[0].send_keys("vitamin")
                self._close_keyboard_safely()
                time.sleep(1.5)
                errs = self.detect_errors("Shop search")
                results.append({"item": "Search bar ('vitamin')", "clicked": True, "changed_ui": True, "errors": errs})
                search_fields = self.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                if search_fields:
                    search_fields[0].clear()
                    self._close_keyboard_safely()
                    time.sleep(0.8)
            except Exception as exc:
                results.append({"item": "Search bar", "clicked": False, "changed_ui": False, "errors": [str(exc)]})

        # Audit current visible controls, then scroll down once to audit products/sections below
        seen_targets = set()
        for scroll_pass in (0, 1):
            if scroll_pass == 1:
                self.swipe(540, 1800, 540, 600, 500)
                time.sleep(1.5)
                self.take_screenshot("planning_07_shop_scrolled")

            self._audit_visible_shop_nodes(results, seen_targets)

        return results

    def _audit_visible_shop_nodes(self, results, seen_targets):
        """Helper to click each visible clickable Shop node once and record response/errors."""
        skip_labels = {"Planning", "Pregnancy", "Baby Care", "Cycle", "Home", "Prep", "Journey", "Health", "Shop"}
        clickable = self._get_clickable_nodes()

        for idx, node in enumerate(clickable):
            lbl = node["label"] or f"icon_btn_{node['bounds']}"
            if lbl in skip_labels or lbl in seen_targets or node["class"] == "android.widget.EditText":
                continue
            seen_targets.add(lbl)

            before_xml = self.driver.page_source
            did_click = False
            try:
                if node["label"]:
                    did_click = self._click_by_desc_or_contains(node["label"], timeout=2)
                elif node["bounds"]:
                    coords = node["bounds"].replace("][", ",").strip("[]").split(",")
                    x1, y1, x2, y2 = map(int, coords)
                    if y1 > 120:
                        self.tap((x1 + x2) // 2, (y1 + y2) // 2)
                        did_click = True
            except Exception:
                did_click = False

            if not did_click:
                continue

            time.sleep(1.5)
            try:
                # If banner opened an external activity (e.g. browser), bring BabyCare back
                if self.driver.current_package != "com.dwork.babycare":
                    results.append({
                        "item": lbl,
                        "clicked": True,
                        "changed_ui": True,
                        "errors": [f"Opened external app: {self.driver.current_package}"],
                    })
                    self.driver.activate_app("com.dwork.babycare")
                    time.sleep(2)
                    self._click_by_desc_or_contains("Shop", timeout=4)
                    time.sleep(1.5)
                    continue

                after_xml = self.driver.page_source
                changed = (after_xml != before_xml)
                errs = self.detect_errors(f"Shop '{lbl}'")
                results.append({
                    "item": lbl,
                    "clicked": True,
                    "changed_ui": changed,
                    "errors": errs,
                })
                print(f"  [Shop Audit] '{lbl}' -> changed_ui={changed}, errors={errs}")

                # Return to Shop home if clicking opened a detail/cart/wishlist screen
                if changed and "care for you & your baby" not in after_xml.lower() and "trusted brands" not in after_xml.lower():
                    self.driver.back()
                    time.sleep(1.5)
                    if "shop" not in self.driver.page_source.lower():
                        self.driver.activate_app("com.dwork.babycare")
                        time.sleep(2)
                    if "trusted brands" not in self.driver.page_source.lower():
                        self._click_by_desc_or_contains("Shop", timeout=3)
                        time.sleep(1.5)
            except Exception as exc:
                results.append({
                    "item": lbl,
                    "clicked": True,
                    "changed_ui": False,
                    "errors": [str(exc)],
                })
                print(f"  [Shop Audit] '{lbl}' exception: {exc}")
                break
