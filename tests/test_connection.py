"""
Sanity check script: Test connection between Appium Server and Android Emulator.
"""
from appium import webdriver
from appium.options.android import UiAutomator2Options
import time

def test_device_connection():
    print("\n[Step 1] Configuring UiAutomator2 Capabilities...")
    
    # UiAutomator2Options tells Appium how to communicate with Android
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.automation_name = "UiAutomator2"
    options.app_package = "com.dwork.babycare"
    options.app_activity = "com.dwork.babycare.MainActivity"
    
    # Don't reset app state during this basic connection test
    options.no_reset = True
    
    # Timeout waiting for a command before Appium shuts down the session
    options.new_command_timeout = 60

    print("[Step 2] Sending session request to Appium Server (http://127.0.0.1:4723)...")
    
    # Initialize the remote WebDriver session
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    
    try:
        print("[Step 3] Session created successfully!")
        
        # Verify which package and activity are currently active on the device
        current_pkg = driver.current_package
        current_act = driver.current_activity
        
        print(f" -> Active Package : {current_pkg}")
        print(f" -> Active Activity: {current_act}")
        
        # Keep open for 3 seconds to observe on your emulator screen
        time.sleep(3)
        print("[Step 4] Verification Passed: Appium successfully controls the emulator!")
        
    finally:
        print("[Step 5] Tearing down session...")
        driver.quit()
        print("Driver session closed cleanly.")

if __name__ == "__main__":
    test_device_connection()
