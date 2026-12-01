# Baby Care Mobile App Automation Framework 👶📱

A professional end-to-end mobile test automation framework for the **Baby Care** Android application (`com.dwork.babycare`), built using **Python**, **Appium**, and **Pytest** following the **Page Object Model (POM)** design pattern.

---

## 🏗️ Project Architecture

```
babycare_testing/
├── pages/                  # Page Object Model (POM) layer
│   ├── base_page.py        # Reusable base actions, Flutter tap helpers, XML UI parsing
│   ├── onboarding_page.py  # 3-slide walkthrough & navigation
│   ├── signup_page.py      # Registration form interactions
│   ├── signin_page.py      # Sign In form & element locators
│   ├── dashboard_page.py   # Post-login Dashboard verification & widgets
│   ├── pregnancy_page.py   # Pregnancy dashboard, Vitamin, Symptom, Gallery, Bottom Tabs
│   └── planning_page.py    # Planning phase creation, Prep period log & Shop audit
│
├── tests/                  # Test Suites & Execution Scripts
│   ├── test_signup.py      # Pytest suite for Onboarding & Registration (TC001, TC002)
│   ├── test_signin.py      # Pytest suite for Sign In & Dashboard verification (TC005)
│   ├── test_pregnancy.py   # Pytest suite for Pregnancy Dashboard & Navigation (TC006)
│   ├── test_connection.py  # Sanity connectivity test
│   ├── signup.py           # Standalone automated signup runner
│   ├── signin.py           # Standalone automated signin runner
│   ├── pregnancy.py        # Exhaustive standalone Pregnancy QA runner
│   └── planning.py         # Standalone Planning, Prep Period & Shop audit runner
│
├── test_data/              # Test Data Management
│   └── signup_data.py      # Dynamic & static test datasets
│
├── utilities/              # Reusable Utilities
│   └── common_utils.py     # ADB permissions & system helpers
│
├── screenshots/            # Automated test execution screenshots (.gitkeep)
├── reports/                # HTML Test Execution Reports (.gitkeep)
├── PREGNANCY_TEST_CASES.md # Observed Pregnancy test cases & bug report
├── PLANNING_TEST_CASES.md  # Observed Planning, Prep & Shop test cases & findings
├── conftest.py             # Pytest fixtures & auto-screenshot on failure hook
├── pytest.ini              # Pytest configuration
├── requirements.txt        # Python package dependencies
└── .gitignore              # Git ignore rules
```

---

## ⚙️ Prerequisites

1. **Python 3.10+** installed
2. **Node.js** & **Appium 2.x** installed:
   ```bash
   npm install -g appium
   appium driver install uiautomator2
   ```
3. **Android SDK & Platform Tools** configured (`adb`, emulator or real device)
4. **Java JDK 17+ / 21+** configured (`JAVA_HOME`)

---

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Appium Server
```bash
appium
```
Appium will listen on `http://127.0.0.1:4723`.

### 3. Ensure Device is Connected
```bash
adb devices
```

---

## 🧪 Running Tests

### Run all Pytest suites with HTML report:
```bash
python -m pytest -vs --html=reports/test_report.html --self-contained-html
```

### Run individual Pytest suites:
```bash
python -m pytest tests/test_signup.py -vs
python -m pytest tests/test_signin.py -vs
python -m pytest tests/test_pregnancy.py -vs
```

### Run standalone end-to-end automation scripts directly:
```bash
python tests/signup.py
python tests/signin.py
python tests/pregnancy.py
python tests/planning.py
```

---

## 📋 Test Coverage

| Test ID | Feature | Scenario | Status |
| :--- | :--- | :--- | :--- |
| **TC_BC_001** | Onboarding | 3-step walkthrough slides to registration | ✅ Automated |
| **TC_BC_002** | Registration | Sign up with valid credentials | ✅ Automated |
| **TC_BC_005** | Sign In | Sign in with valid credentials & reach Dashboard | ✅ Automated |
| **TC_BC_006** | Pregnancy | Pregnancy dashboard, quick actions & bottom navigation | ✅ Automated |
| **TC_PREG_001–019** | Pregnancy (Full) | Exhaustive interactive flows, photo upload & bug audit | ✅ Automated |
| **TC_PLAN_001–007** | Planning & Shop | Phase creation (`third baby`), Prep period log & Shop audit | ✅ Automated |

---

## 📸 Test Evidence & Failure Handling
- Automatic screenshots are captured during critical test milestones in `screenshots/`.
- If any test assertion fails, `conftest.py` automatically captures and logs a full failure screenshot with a timestamp.
- Detailed HTML reports are generated inside `reports/test_report.html`.
