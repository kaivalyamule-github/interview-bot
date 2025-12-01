import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import config

def setup_login():
    print("----------------------------------------------------------------")
    print("   GOOGLE LOGIN SETUP")
    print("----------------------------------------------------------------")
    print(f"1. Creating Chrome Profile at: {config.CHROME_DATA_PATH}")
    print("2. A Browser window will open.")
    print("3. Log in to your Google Account manually.")
    print("4. IMPORTANT: When asked 'Turn on Sync?', click 'Yes'.")
    print("5. Once you are logged in and see the Google Meet homepage,")
    print("   close the browser window manually to save the data.")
    print("----------------------------------------------------------------")
    input("Press ENTER to start...")

    # Ensure folder exists
    if not os.path.exists(config.CHROME_DATA_PATH):
        os.makedirs(config.CHROME_DATA_PATH)

    opt = Options()
    
    # 1. Point to the persistent folder
    opt.add_argument(f"--user-data-dir={config.CHROME_DATA_PATH}")
    
    # 2. Anti-Detection measures (So Google lets you log in)
    opt.add_argument("--disable-blink-features=AutomationControlled")
    opt.add_experimental_option("excludeSwitches", ["enable-automation"])
    opt.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=opt)
    
    try:
        driver.get("https://accounts.google.com/signin/v2/identifier?service=mail")
        
        # Keep script running until user closes the window
        while True:
            try:
                _ = driver.window_handles
                time.sleep(1)
            except:
                break
                
        print("\nSUCCESS: Profile saved! You can now run 'main.py'.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    setup_login()