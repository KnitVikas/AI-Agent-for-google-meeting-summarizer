#!/usr/bin/env python3
"""
Calendar-Integrated Automated Meeting Pipeline
Automatically finds meetings from Google Calendar and joins them
"""

import os
import time
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
from google_calendar_integration import GoogleCalendarIntegration
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'automated_pipeline'))
from automated_pipeline import AutomatedMeetingPipeline
import argparse

class CalendarAutomatedPipeline:
    def __init__(self, config=None):
        """
        Initialize the calendar-integrated pipeline
        """
        self.config = config or self._get_default_config()
        self.calendar = None
        self.meeting_pipeline = None
        
    def _get_default_config(self):
        """
        Get default configuration
        """
        load_dotenv()
        
        return {
            "google_email": os.getenv("GOOGLE_EMAIL", "your-email@gmail.com"),
            "google_password": os.getenv("GOOGLE_PASSWORD", "your-password"),
            "audio_duration": int(os.getenv("AUDIO_DURATION", "30")),
            "wait_before_recording": int(os.getenv("WAIT_BEFORE_RECORDING", "10")),
            "record_full_meeting": os.getenv("RECORD_FULL_MEETING", "false").lower() == "true",
            "max_recording_duration": int(os.getenv("MAX_RECORDING_DURATION", "7200")),
            "meeting_end_detection": os.getenv("MEETING_END_DETECTION", "false").lower() == "true",
            "openai_api_key": os.getenv("OPENAI_API_KEY"),
            "whisper_model": os.getenv("WHISPER_MODEL", "base"),
            "openai_model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            "output_dir": os.getenv("OUTPUT_DIR", "."),
            "enable_summarization": os.getenv("ENABLE_SUMMARIZATION", "true").lower() == "true",
            "calendar_credentials": os.getenv("CALENDAR_CREDENTIALS", "credentials.json"),
            "calendar_token": os.getenv("CALENDAR_TOKEN", "token.json"),
            "auto_join_threshold": int(os.getenv("AUTO_JOIN_THRESHOLD", "5")),  # minutes before meeting
            "look_ahead_days": int(os.getenv("LOOK_AHEAD_DAYS", "1")),
            "join_current_meetings": os.getenv("JOIN_CURRENT_MEETINGS", "true").lower() == "true"
        }
    
    def setup_calendar(self):
        """
        Set up Google Calendar integration
        """
        print("📅 Setting up Google Calendar integration...")
        
        self.calendar = GoogleCalendarIntegration(
            credentials_file=self.config["calendar_credentials"],
            token_file=self.config["calendar_token"]
        )
        
        if not self.calendar.authenticate():
            print("❌ Failed to authenticate with Google Calendar")
            return False
        
        print("✅ Google Calendar integration ready")
        return True
    
    def find_meeting_to_join(self):
        """
        Find a meeting to join (current or upcoming)
        
        Returns:
            dict: Meeting information or None
        """
        if not self.calendar:
            print("❌ Calendar not initialized")
            return None
        
        # First, check for current meetings
        if self.config["join_current_meetings"]:
            current_meeting = self.calendar.get_current_meeting()
            if current_meeting:
                print(f"🎯 Found current meeting: {current_meeting['summary']}")
                return current_meeting
        
        # Check for upcoming meetings within threshold
        meetings = self.calendar.get_upcoming_meetings(
            days_ahead=self.config["look_ahead_days"]
        )
        
        upcoming_meetings = [m for m in meetings if m['is_upcoming']]
        
        if not upcoming_meetings:
            print("📭 No upcoming meetings found")
            return None
        
        # Find meetings starting within threshold
        threshold_seconds = self.config["auto_join_threshold"] * 60
        now = datetime.now()
        
        for meeting in upcoming_meetings:
            start_time = datetime.fromisoformat(meeting['start_time'])
            time_until_start = (start_time - now).total_seconds()
            
            if time_until_start <= threshold_seconds and time_until_start > -300:  # Within threshold, not too late
                print(f"🎯 Found meeting starting soon: {meeting['summary']}")
                print(f"   ⏰ Starts in {time_until_start/60:.1f} minutes")
                return meeting
        
        print("📭 No meetings starting within threshold")
        return None
    
    def run_automated_meeting(self, meeting):
        """
        Run the automated pipeline for a specific meeting
        
        Args:
            meeting (dict): Meeting information
        """
        print(f"🚀 Starting automated pipeline for: {meeting['summary']}")
        print("=" * 60)
        
        # Update config with meeting link
        meeting_config = self.config.copy()
        if meeting['meeting_link']:
            meeting_config['meet_link'] = meeting['meeting_link']
        else:
            print("⚠️ No meeting link found, using default link")
            meeting_config['meet_link'] = os.getenv("MEET_LINK", "https://meet.google.com/cer-qysu-jsx")
        
        # Create meeting-specific output directory
        meeting_name = meeting['summary'].replace(' ', '_').replace('/', '_')[:50]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        meeting_config['output_dir'] = os.path.join(
            self.config['output_dir'], 
            f"{meeting_name}_{timestamp}"
        )
        
        # Initialize and run pipeline
        self.meeting_pipeline = AutomatedMeetingPipeline(meeting_config)
        
        # Save meeting info
        meeting_info_file = os.path.join(meeting_config['output_dir'], 'meeting_info.json')
        os.makedirs(meeting_config['output_dir'], exist_ok=True)
        
        with open(meeting_info_file, 'w', encoding='utf-8') as f:
            json.dump(meeting, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"💾 Meeting info saved to: {meeting_info_file}")
        
        # Run the pipeline
        success = self.meeting_pipeline.run_pipeline()
        
        if success:
            print(f"✅ Successfully processed meeting: {meeting['summary']}")
        else:
            print(f"❌ Failed to process meeting: {meeting['summary']}")
        
        return success
    
    def run_continuous_monitoring(self, check_interval=60):
        """
        Run continuous monitoring for meetings
        
        Args:
            check_interval (int): Check interval in seconds
        """
        print("🔄 Starting continuous meeting monitoring...")
        print(f"⏰ Check interval: {check_interval} seconds")
        print(f"🎯 Auto-join threshold: {self.config['auto_join_threshold']} minutes")
        print("💡 Press Ctrl+C to stop monitoring")
        print("=" * 60)
        
        processed_meetings = set()
        
        try:
            while True:
                print(f"\n🔍 Checking for meetings... ({datetime.now().strftime('%H:%M:%S')})")
                
                meeting = self.find_meeting_to_join()
                
                if meeting and meeting['id'] not in processed_meetings:
                    print(f"🎯 Found meeting to join: {meeting['summary']}")
                    
                    # Run the automated pipeline
                    success = self.run_automated_meeting(meeting)
                    
                    if success:
                        processed_meetings.add(meeting['id'])
                        print(f"✅ Meeting processed: {meeting['summary']}")
                    else:
                        print(f"❌ Failed to process meeting: {meeting['summary']}")
                else:
                    print("📭 No new meetings to join")
                
                print(f"⏳ Waiting {check_interval} seconds before next check...")
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            print("\n⏹️ Monitoring stopped by user")
            print("✅ Continuous monitoring completed")
    
    def run_single_meeting(self):
        """
        Run pipeline for a single meeting
        """
        print("🎯 Looking for a meeting to join...")
        
        meeting = self.find_meeting_to_join()
        
        if meeting:
            return self.run_automated_meeting(meeting)
        else:
            print("📭 No suitable meeting found")
            return False
    
    def list_upcoming_meetings(self, days=7):
        """
        List upcoming meetings
        
        Args:
            days (int): Number of days to look ahead
        """
        if not self.calendar:
            if not self.setup_calendar():
                return
        
        print(f"📋 Upcoming meetings (next {days} days):")
        print("=" * 50)
        
        meetings = self.calendar.get_upcoming_meetings(days_ahead=days)
        
        if not meetings:
            print("📭 No upcoming meetings found")
            return
        
        for i, meeting in enumerate(meetings, 1):
            print(f"\n{i}. {meeting['summary']}")
            print(f"   📅 Start: {meeting['start_time']}")
            print(f"   📅 End: {meeting['end_time']}")
            print(f"   👤 Organizer: {meeting['organizer']}")
            
            if meeting['meeting_link']:
                print(f"   🔗 Link: {meeting['meeting_link']}")
            else:
                print(f"   ⚠️  No meeting link found")
            
            if meeting['is_happening_now']:
                print(f"   🟢 Status: Happening now")
            elif meeting['is_upcoming']:
                hours_until = meeting['time_until_start'] / 3600
                if hours_until < 1:
                    minutes_until = meeting['time_until_start'] / 60
                    print(f"   🟡 Status: Starts in {minutes_until:.0f} minutes")
                else:
                    print(f"   🟡 Status: Starts in {hours_until:.1f} hours")
            else:
                print(f"   🔴 Status: Past meeting")

def main():
    """
    Main function with command line argument support
    """
    parser = argparse.ArgumentParser(description="Calendar-Integrated Automated Meeting Pipeline")
    parser.add_argument("--mode", choices=["single", "continuous", "list"], default="single",
                       help="Operation mode: single meeting, continuous monitoring, or list meetings")
    parser.add_argument("--check-interval", type=int, default=60,
                       help="Check interval in seconds for continuous mode")
    parser.add_argument("--days", type=int, default=7,
                       help="Number of days to look ahead for listing meetings")
    parser.add_argument("--auto-join-threshold", type=int, default=5,
                       help="Minutes before meeting to auto-join")
    parser.add_argument("--credentials", help="Path to Google Calendar credentials file")
    parser.add_argument("--token", help="Path to Google Calendar token file")
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    print("📅 Calendar-Integrated Automated Meeting Pipeline")
    print("=" * 60)
    
    # Create pipeline with custom config
    config = {}
    if args.credentials:
        config["calendar_credentials"] = args.credentials
    if args.token:
        config["calendar_token"] = args.token
    if args.auto_join_threshold:
        config["auto_join_threshold"] = args.auto_join_threshold
    
    pipeline = CalendarAutomatedPipeline(config)
    
    # Set up calendar integration
    if not pipeline.setup_calendar():
        print("❌ Failed to set up calendar integration")
        return
    
    # Run based on mode
    if args.mode == "single":
        success = pipeline.run_single_meeting()
        if success:
            print("🎉 Single meeting pipeline completed successfully!")
        else:
            print("❌ Single meeting pipeline failed!")
    
    elif args.mode == "continuous":
        pipeline.run_continuous_monitoring(args.check_interval)
    
    elif args.mode == "list":
        pipeline.list_upcoming_meetings(args.days)

if __name__ == "__main__":
    main() 