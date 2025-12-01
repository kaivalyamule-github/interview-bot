from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import config

class MeetBot:
    def __init__(self):
        self.driver = None

    def join_meeting(self, meeting_url):
        print(f"Launching Chrome with profile: {config.CHROME_DATA_PATH}")
        
        opt = Options()
        
        # 1. Use the Persistent Profile
        opt.add_argument(f"--user-data-dir={config.CHROME_DATA_PATH}")
        
        # 2. Auto-Allow Permissions (Mic/Cam)
        opt.add_argument("--use-fake-ui-for-media-stream")
        
        # 3. Anti-Detection (Helps avoid 'Bot detected' screens)
        opt.add_argument("--disable-blink-features=AutomationControlled")
        opt.add_experimental_option("excludeSwitches", ["enable-automation"])
        opt.add_experimental_option('useAutomationExtension', False)

        self.driver = webdriver.Chrome(options=opt)
        self.driver.get(meeting_url)

        print("\n" + "="*50)
        print("Waiting for you to join the meeting...")
        print("IMPORTANT: Ensure Mic is 'CABLE Output' and Speaker is 'Stereo Mix' / 'Speakers'")
        print("="*50 + "\n")
        
        # Wait until the user has actually joined (Check for 'End Call' button)
        # This prevents the bot from starting while you are still in the lobby
        try:
            WebDriverWait(self.driver, 600).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button[aria-label='Leave call']"))
            )
            print("✅ Detected that you have joined the meeting!")
        except:
            print("⚠️ Timed out waiting for join. Starting anyway...")
        
    def close(self):
        if self.driver:
            self.driver.quit()