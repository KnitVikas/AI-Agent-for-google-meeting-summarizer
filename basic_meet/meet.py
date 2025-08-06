import time
import queue
import numpy as np
import sounddevice as sd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import whisper
from scipy.io.wavfile import write

# Configuration
GOOGLE_EMAIL = "your-email@gmail.com"
GOOGLE_PASSWORD = "your-password"
MEET_LINK = "https://meet.google.com/cer-qysu-jsx"
AUDIO_DURATION = 300 # seconds

def join_google_meet(meet_link: str, email: str, password: str):
    options = Options()
    options.add_argument("--use-fake-ui-for-media-stream")
    options.add_argument("--disable-infobars")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        # Go to Google login
        driver.get("https://accounts.google.com/")
        wait = WebDriverWait(driver, 10)
        
        # Enter email
        email_field = wait.until(EC.element_to_be_clickable((By.ID, "identifierId")))
        email_field.clear()
        email_field.send_keys(email)
        
        # Click Next
        next_button = wait.until(EC.element_to_be_clickable((By.ID, "identifierNext")))
        next_button.click()
        
        # Wait for password field and enter password
        time.sleep(3)
        try:
            # Try different selectors for password field
            password_selectors = [
                (By.NAME, "password"),
                (By.CSS_SELECTOR, 'input[type="password"]'),
                (By.XPATH, "//input[@type='password']"),
                (By.CSS_SELECTOR, '[data-testid="password-input"]')
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = wait.until(EC.element_to_be_clickable(selector))
                    break
                except TimeoutException:
                    continue
            
            if password_field is None:
                print("❌ Could not find password field. Please check if 2FA is enabled or login manually.")
                return driver
            
            password_field.clear()
            password_field.send_keys(password)
            
            # Click password next
            password_next_selectors = [
                (By.ID, "passwordNext"),
                (By.CSS_SELECTOR, '[data-testid="password-next"]'),
                (By.XPATH, "//span[text()='Next']")
            ]
            
            password_next = None
            for selector in password_next_selectors:
                try:
                    password_next = wait.until(EC.element_to_be_clickable(selector))
                    break
                except TimeoutException:
                    continue
            
            if password_next:
                password_next.click()
            else:
                print("❌ Could not find password next button")
                return driver
                
        except Exception as e:
            print(f"❌ Error during password entry: {e}")
            print("Please check if 2FA is enabled or login manually.")
            return driver
        
        time.sleep(5)
        
        # Navigate to meet
        driver.get(meet_link)
        time.sleep(10)
        
        # Try to turn off mic and camera
        try:
            mic_button = driver.find_element(By.CSS_SELECTOR, '[aria-label="Turn off microphone"]')
            mic_button.click()
            time.sleep(1)
        except NoSuchElementException:
            pass
            
        try:
            camera_button = driver.find_element(By.CSS_SELECTOR, '[aria-label="Turn off camera"]')
            camera_button.click()
            time.sleep(1)
        except NoSuchElementException:
            pass
        
        # Try to join meeting
        join_buttons = driver.find_elements(By.TAG_NAME, 'button')
        joined = False
        for btn in join_buttons:
            if "Join" in btn.text or "join" in btn.text.lower():
                btn.click()
                joined = True
                break
        
        if not joined:
            print("⚠️ Could not find join button automatically. Please join manually.")
        else:
            print("✅ Joined the meeting")
            
    except Exception as e:
        print(f"❌ Error during login: {e}")
        print("Please check your credentials and try again.")
    
    return driver

def record_audio(duration=30, filename="meeting.wav"):
    q = queue.Queue()

    def callback(indata, frames, time, status):
        q.put(indata.copy())

    audio_buffer = []

    print(f"🎙️ Recording for {duration} seconds...")
    with sd.InputStream(samplerate=16000, channels=1, callback=callback):
        for _ in range(int(duration * 10)):
            data = q.get()
            audio_buffer.append(data)

    audio = np.concatenate(audio_buffer, axis=0)
    write(filename, 16000, audio)
    print("✅ Audio saved")
    return filename

def transcribe_audio(file_path):
    print("🧠 Transcribing...")
    model = whisper.load_model("base")
    result = model.transcribe(file_path)
    print("📄 Transcription:\n")
    print(result["text"])
    return result["text"]

def main():
    driver = join_google_meet(MEET_LINK, GOOGLE_EMAIL, GOOGLE_PASSWORD)
    print("⏳ Waiting 10 seconds before recording...")
    time.sleep(10)
    audio_file = record_audio(duration=AUDIO_DURATION)
    transcribe_audio(audio_file)
    print("🚀 Done!")

if __name__ == "__main__":
    main()
