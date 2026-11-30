# Baby Care Mobile App Automation Framework 👶📱

A professional end-to-end mobile test automation framework for the **Baby Care** Android application (`com.dwork.babycare`), built using **Python**, **Appium**, and **Pytest** following the **Page Object Model (POM)** design pattern.

---

## 🏗️ Project Architecture

```
babycare_testing/
├── pages/                  # Page Object Model (POM) layer
│   ├── base_page.py        # Reusable base actions, explicit waits, gestures
│   ├── onboarding_page.py  # 3-slide walkthrough & navigation
│   ├── signup_page.py      # Registration form interactions
│   ├── signin_page.py      # Sign In form & element locators
│   └── dashboard_page.py   # Post-login Dashboard verification & widgets
│
├── tests/                  # Test Suites & Execution Scripts
│   ├── test_signup.py      # Pytest suite for Onboarding & Registration (TC001, TC002)
│   ├── test_signin.py      # Pytest suite for Sign In & Dashboard verification (TC005)
│   ├── test_connection.py  # Sanity connectivity test
│   ├── signup.py           # Standalone automated signup runner
│   └── signin.py           # Standalone automated signin runner
│
├── test_data/              # Test Data Management
│   └── signup_data.py      # Dynamic & static test datasets
│
├── utilities/              # Reusable Utilities
│   └── common_utils.py     # ADB permissions & system helpers
│
├── screenshots/            # Automated test execution screenshots (.gitkeep)
├── reports/                # HTML Test Execution Reports (.gitkeep)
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

### Run all tests with HTML report:
```bash
python -m pytest -vs --html=reports/test_report.html --self-contained-html
```

### Run only Sign In test (with Dashboard verification):
```bash
python -m pytest tests/test_signin.py -vs
```

### Run only Sign Up & Onboarding tests:
```bash
python -m pytest tests/test_signup.py -vs
```

### Run standalone scripts directly:
```bash
python tests/signin.py
python tests/signup.py
```

---

## 📋 Test Coverage

| Test ID | Feature | Scenario | Status |
| :--- | :--- | :--- | :--- |
| **TC_BC_001** | Onboarding | 3-step walkthrough slides to registration | ✅ Automated |
| **TC_BC_002** | Registration | Sign up with valid credentials | ✅ Automated |
| **TC_BC_005** | Sign In | Sign in with valid credentials & reach Dashboard | ✅ Automated |

---

## 📸 Test Evidence & Failure Handling
- Automatic screenshots are captured during critical test milestones in `screenshots/`.
- If any test assertion fails, `conftest.py` automatically captures and logs a full failure screenshot with a timestamp.
- Detailed HTML reports are generated inside `reports/test_report.html`.
