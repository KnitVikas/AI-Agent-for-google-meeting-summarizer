#!/usr/bin/env python3
"""
Automated Meeting Pipeline
Combines meeting recording, transcription, and AI summarization into one seamless process.
"""

import os
import time
import queue
import numpy as np
import sounddevice as sd
import whisper
from scipy.io.wavfile import write
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough
import json
from datetime import datetime
import argparse
from dotenv import load_dotenv

class AutomatedMeetingPipeline:
    def __init__(self, config=None):
        """
        Initialize the automated pipeline
        """
        default_config = self._get_default_config()
        if config:
            default_config.update(config)
        self.config = default_config
        self.driver = None
        self.whisper_model = None
        self.llm = None
        self.summarization_chain = None
        
    def _get_default_config(self):
        """
        Get default configuration
        """
        # Load environment variables from .env file
        load_dotenv()
        
        return {
            "google_email": os.getenv("GOOGLE_EMAIL", "your-email@gmail.com"),
            "google_password": os.getenv("GOOGLE_PASSWORD", "your-password"),
            "meet_link": os.getenv("MEET_LINK", "https://meet.google.com/cer-qysu-jsx"),
            "audio_duration": int(os.getenv("AUDIO_DURATION", "30")),
            "wait_before_recording": int(os.getenv("WAIT_BEFORE_RECORDING", "10")),
            "record_full_meeting": os.getenv("RECORD_FULL_MEETING", "false").lower() == "true",
            "max_recording_duration": int(os.getenv("MAX_RECORDING_DURATION", "7200")),  # 2 hours max
            "meeting_end_detection": os.getenv("MEETING_END_DETECTION", "false").lower() == "true",
            "openai_api_key": os.getenv("OPENAI_API_KEY"),
            "whisper_model": os.getenv("WHISPER_MODEL", "base"),
            "openai_model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            "output_dir": os.getenv("OUTPUT_DIR", "."),
            "enable_summarization": os.getenv("ENABLE_SUMMARIZATION", "true").lower() == "true"
        }
    
    def setup_environment(self):
        """
        Set up the environment and check dependencies
        """
        print("🔧 Setting up automated meeting pipeline...")
        print("=" * 60)
        
        # Check OpenAI API key if summarization is enabled
        if self.config["enable_summarization"] and not self.config["openai_api_key"]:
            print("❌ OpenAI API key is required for summarization!")
            print("Please set OPENAI_API_KEY environment variable or disable summarization.")
            return False
        
        # Create output directory if it doesn't exist
        os.makedirs(self.config["output_dir"], exist_ok=True)
        
        print("✅ Environment setup completed")
        return True
    
    def join_google_meet(self):
        """
        Join Google Meet automatically
        """
        print("🌐 Joining Google Meet...")
        
        options = Options()
        options.add_argument("--use-fake-ui-for-media-stream")
        options.add_argument("--disable-infobars")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        try:
            # Go to Google login
            self.driver.get("https://accounts.google.com/")
            wait = WebDriverWait(self.driver, 10)
            
            # Enter email
            email_field = wait.until(EC.element_to_be_clickable((By.ID, "identifierId")))
            email_field.clear()
            email_field.send_keys(self.config["google_email"])
            
            # Click Next
            next_button = wait.until(EC.element_to_be_clickable((By.ID, "identifierNext")))
            next_button.click()
            
            # Wait for password field and enter password
            time.sleep(3)
            try:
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
                    print("❌ Could not find password field. Please check if 2FA is enabled.")
                    return False
                
                password_field.clear()
                password_field.send_keys(self.config["google_password"])
                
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
                    return False
                    
            except Exception as e:
                print(f"❌ Error during password entry: {e}")
                return False
            
            time.sleep(5)
            
            # Navigate to meet
            self.driver.get(self.config["meet_link"])
            time.sleep(10)
            
            # Try to turn off mic and camera
            try:
                mic_button = self.driver.find_element(By.CSS_SELECTOR, '[aria-label="Turn off microphone"]')
                mic_button.click()
                time.sleep(1)
            except NoSuchElementException:
                pass
                
            try:
                camera_button = self.driver.find_element(By.CSS_SELECTOR, '[aria-label="Turn off camera"]')
                camera_button.click()
                time.sleep(1)
            except NoSuchElementException:
                pass
            
            # Try to join meeting
            join_buttons = self.driver.find_elements(By.TAG_NAME, 'button')
            joined = False
            for btn in join_buttons:
                if "Join" in btn.text or "join" in btn.text.lower():
                    btn.click()
                    joined = True
                    break
            
            if not joined:
                print("⚠️ Could not find join button automatically. Please join manually.")
            else:
                print("✅ Joined the meeting successfully")
            
            return True
            
        except Exception as e:
            print(f"❌ Error during login: {e}")
            return False
    
    def record_audio(self, duration=None, filename="meeting.wav"):
        """
        Record audio from microphone with support for full meeting recording
        """
        if self.config["record_full_meeting"]:
            return self._record_full_meeting(filename)
        else:
            return self._record_fixed_duration(duration, filename)
    
    def _record_fixed_duration(self, duration=None, filename="meeting.wav"):
        """
        Record audio for a fixed duration
        """
        duration = duration or self.config["audio_duration"]
        filename = os.path.join(self.config["output_dir"], filename)
        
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
    
    def _record_full_meeting(self, filename="meeting.wav"):
        """
        Record audio for the entire meeting duration
        """
        filename = os.path.join(self.config["output_dir"], filename)
        max_duration = self.config["max_recording_duration"]
        
        q = queue.Queue()
        
        def callback(indata, frames, time, status):
            q.put(indata.copy())
        
        audio_buffer = []
        start_time = time.time()
        
        print(f"🎙️ Recording full meeting (max {max_duration} seconds)...")
        print("💡 Press Ctrl+C to stop recording early")
        
        try:
            with sd.InputStream(samplerate=16000, channels=1, callback=callback):
                while True:
                    # Check if max duration reached
                    elapsed_time = time.time() - start_time
                    if elapsed_time >= max_duration:
                        print(f"⏰ Maximum recording duration ({max_duration} seconds) reached")
                        break
                    
                    # Check for meeting end detection if enabled
                    if self.config["meeting_end_detection"] and self._is_meeting_ended():
                        print("🔚 Meeting end detected, stopping recording")
                        break
                    
                    try:
                        data = q.get(timeout=0.1)  # 100ms timeout
                        audio_buffer.append(data)
                        
                        # Show progress every 30 seconds
                        if len(audio_buffer) % 300 == 0:  # 300 chunks = 30 seconds
                            elapsed = time.time() - start_time
                            print(f"⏱️  Recording... {elapsed:.0f}s elapsed")
                            
                    except queue.Empty:
                        continue
                        
        except KeyboardInterrupt:
            print("\n⏹️  Recording stopped by user")
        
        if audio_buffer:
            audio = np.concatenate(audio_buffer, axis=0)
            write(filename, 16000, audio)
            recording_duration = time.time() - start_time
            print(f"✅ Audio saved ({recording_duration:.1f} seconds recorded)")
        else:
            print("⚠️ No audio recorded")
            filename = None
            
        return filename
    
    def _is_meeting_ended(self):
        """
        Detect if the meeting has ended by checking browser elements
        """
        try:
            if not self.driver:
                return False
            
            # Check for common meeting end indicators
            end_indicators = [
                "Meeting ended",
                "Call ended",
                "You left the meeting",
                "Meeting has ended",
                "Call has ended"
            ]
            
            page_text = self.driver.page_source.lower()
            for indicator in end_indicators:
                if indicator.lower() in page_text:
                    return True
            
            # Check for leave meeting button (if present, meeting might be ending)
            try:
                leave_buttons = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Leave') or contains(text(), 'End')]")
                if leave_buttons:
                    return False  # Meeting is still active
            except:
                pass
                
            return False
            
        except Exception as e:
            print(f"⚠️ Error detecting meeting end: {e}")
            return False
    
    def transcribe_audio(self, audio_file_path):
        """
        Transcribe audio using Whisper
        """
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        
        print("🧠 Loading Whisper model...")
        self.whisper_model = whisper.load_model(self.config["whisper_model"])
        
        print(f"🎙️ Transcribing audio file: {audio_file_path}")
        result = self.whisper_model.transcribe(audio_file_path)
        
        transcript = result["text"].strip()
        print(f"📄 Transcription completed. Length: {len(transcript)} characters")
        
        if not transcript:
            print("⚠️ No speech detected in the audio file")
            transcript = "No speech detected in the audio recording."
        
        return transcript
    
    def setup_summarization(self):
        """
        Set up LangChain and OpenAI for summarization
        """
        if not self.config["enable_summarization"]:
            return True
        
        print("🤖 Setting up AI summarization...")
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            model=self.config["openai_model"],
            temperature=0.3,
            api_key=self.config["openai_api_key"]
        )
        
        # Create summarization chain
        template = """
        You are an expert meeting summarizer. Analyze the following meeting transcript and provide a comprehensive summary.
        
        Meeting Transcript:
        {transcript}
        
        Please provide a structured summary with the following sections:
        
        1. **Meeting Overview**: Brief description of what the meeting was about
        2. **Key Points Discussed**: Main topics and important points covered
        3. **Action Items**: Any tasks, assignments, or follow-ups mentioned
        4. **Decisions Made**: Important decisions or conclusions reached
        5. **Next Steps**: Future actions or upcoming meetings mentioned
        
        If the transcript is empty or contains no speech, indicate that no content was detected.
        
        Format your response in a clear, professional manner.
        """
        
        prompt = ChatPromptTemplate.from_template(template)
        
        self.summarization_chain = (
            {"transcript": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        print("✅ AI summarization setup completed")
        return True
    
    def summarize_meeting(self, transcript):
        """
        Generate AI-powered meeting summary
        """
        if not self.config["enable_summarization"]:
            return "Summarization disabled. Enable with ENABLE_SUMMARIZATION=true"
        
        if not transcript or transcript.strip() == "" or "No speech detected" in transcript:
            return "No content detected in the meeting transcript."
        
        print("🤖 Generating AI-powered meeting summary...")
        summary = self.summarization_chain.invoke(transcript)
        return summary
    
    def save_results(self, transcript, summary, audio_file):
        """
        Save all results to files
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save transcript
        transcript_file = os.path.join(self.config["output_dir"], f"meeting_transcript_{timestamp}.txt")
        with open(transcript_file, "w", encoding="utf-8") as f:
            f.write(transcript)
        print(f"💾 Transcript saved to: {transcript_file}")
        
        # Save summary
        summary_file = os.path.join(self.config["output_dir"], f"meeting_summary_{timestamp}.txt")
        with open(summary_file, "w", encoding="utf-8") as f:
            f.write(summary)
        print(f"💾 Summary saved to: {summary_file}")
        
        # Save comprehensive results
        results = {
            "transcript": transcript,
            "summary": summary,
            "audio_file": audio_file,
            "timestamp": str(datetime.now()),
            "config": self.config,
            "transcript_length": len(transcript)
        }
        
        results_file = os.path.join(self.config["output_dir"], f"meeting_results_{timestamp}.json")
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"💾 Complete results saved to: {results_file}")
        
        return {
            "transcript_file": transcript_file,
            "summary_file": summary_file,
            "results_file": results_file
        }
    
    def run_pipeline(self):
        """
        Run the complete automated pipeline
        """
        print("🚀 Starting Automated Meeting Pipeline")
        print("=" * 60)
        
        try:
            # Step 1: Setup environment
            if not self.setup_environment():
                return False
            
            # Step 2: Join Google Meet
            if not self.join_google_meet():
                print("❌ Failed to join Google Meet")
                return False
            
            # Step 3: Wait before recording
            print(f"⏳ Waiting {self.config['wait_before_recording']} seconds before recording...")
            time.sleep(self.config["wait_before_recording"])
            
            # Step 4: Record audio
            audio_file = self.record_audio()
            
            # Step 5: Setup summarization (if enabled)
            if not self.setup_summarization():
                print("❌ Failed to setup summarization")
                return False
            
            # Step 6: Transcribe audio
            transcript = self.transcribe_audio(audio_file)
            
            # Step 7: Generate summary
            summary = self.summarize_meeting(transcript)
            
            # Step 8: Save results
            saved_files = self.save_results(transcript, summary, audio_file)
            
            # Step 9: Display results
            print("\n" + "=" * 60)
            print("📋 PIPELINE RESULTS")
            print("=" * 60)
            print(f"📄 Transcript Length: {len(transcript)} characters")
            print(f"🤖 Summary Generated: {'Yes' if self.config['enable_summarization'] else 'No'}")
            print(f"💾 Files Saved: {len(saved_files)} files")
            
            if self.config["enable_summarization"]:
                print("\n📋 MEETING SUMMARY")
                print("-" * 40)
                print(summary)
            
            print("\n" + "=" * 60)
            print("✅ Automated pipeline completed successfully!")
            
            return True
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            return False
        
        finally:
            # Cleanup
            if self.driver:
                print("🧹 Cleaning up browser...")
                self.driver.quit()

def main():
    """
    Main function with command line argument support
    """
    parser = argparse.ArgumentParser(description="Automated Meeting Pipeline")
    parser.add_argument("--email", help="Google email")
    parser.add_argument("--password", help="Google password")
    parser.add_argument("--meet-link", help="Google Meet link")
    parser.add_argument("--duration", type=int, help="Audio recording duration in seconds")
    parser.add_argument("--wait", type=int, help="Wait time before recording in seconds")
    parser.add_argument("--output-dir", help="Output directory for files")
    parser.add_argument("--no-summarization", action="store_true", help="Disable AI summarization")
    parser.add_argument("--whisper-model", help="Whisper model size (tiny, base, small, medium, large)")
    parser.add_argument("--openai-model", help="OpenAI model name")
    parser.add_argument("--record-full-meeting", action="store_true", help="Record the entire meeting instead of fixed duration")
    parser.add_argument("--max-duration", type=int, help="Maximum recording duration in seconds (default: 7200 = 2 hours)")
    parser.add_argument("--meeting-end-detection", action="store_true", help="Automatically detect when meeting ends")
    
    args = parser.parse_args()
    
    # Create pipeline with custom config
    config = {}
    if args.email:
        config["google_email"] = args.email
    if args.password:
        config["google_password"] = args.password
    if args.meet_link:
        config["meet_link"] = args.meet_link
    if args.duration:
        config["audio_duration"] = args.duration
    if args.wait:
        config["wait_before_recording"] = args.wait
    if args.output_dir:
        config["output_dir"] = args.output_dir
    if args.no_summarization:
        config["enable_summarization"] = False
    if args.whisper_model:
        config["whisper_model"] = args.whisper_model
    if args.openai_model:
        config["openai_model"] = args.openai_model
    if args.record_full_meeting:
        config["record_full_meeting"] = True
    if args.max_duration:
        config["max_recording_duration"] = args.max_duration
    if args.meeting_end_detection:
        config["meeting_end_detection"] = True
    
    # Create pipeline with merged config
    pipeline = AutomatedMeetingPipeline(config)
    success = pipeline.run_pipeline()
    
    if success:
        print("🎉 Pipeline completed successfully!")
    else:
        print("❌ Pipeline failed!")
        exit(1)

if __name__ == "__main__":
    main() 