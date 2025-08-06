#!/usr/bin/env python3
"""
Google Calendar Integration
Fetches scheduled meetings and their links from Google Calendar
"""

import os
import json
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv
import argparse

# Google Calendar API scopes
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class GoogleCalendarIntegration:
    def __init__(self, credentials_file=None, token_file=None):
        """
        Initialize Google Calendar integration
        """
        self.credentials_file = credentials_file or 'credentials.json'
        self.token_file = token_file or 'token.json'
        self.service = None
        
    def authenticate(self):
        """
        Authenticate with Google Calendar API
        """
        creds = None
        
        # Load existing token if available
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # If no valid credentials available, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    print(f"❌ Credentials file '{self.credentials_file}' not found!")
                    print("💡 Please download your credentials from Google Cloud Console:")
                    print("1. Go to https://console.cloud.google.com/")
                    print("2. Create a project and enable Google Calendar API")
                    print("3. Create credentials (OAuth 2.0 Client ID)")
                    print("4. Download as 'credentials.json'")
                    return False
                
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        # Build the service
        self.service = build('calendar', 'v3', credentials=creds)
        return True
    
    def get_upcoming_meetings(self, days_ahead=7, include_past=False):
        """
        Get upcoming meetings from Google Calendar
        
        Args:
            days_ahead (int): Number of days to look ahead
            include_past (bool): Include meetings from the past few hours
            
        Returns:
            list: List of meeting dictionaries
        """
        if not self.service:
            print("❌ Not authenticated. Run authenticate() first.")
            return []
        
        # Calculate time range
        now = datetime.utcnow()
        if include_past:
            # Include meetings from the past 2 hours
            time_min = (now - timedelta(hours=2)).isoformat() + 'Z'
        else:
            time_min = now.isoformat() + 'Z'
        
        time_max = (now + timedelta(days=days_ahead)).isoformat() + 'Z'
        
        print(f"📅 Fetching meetings from {time_min} to {time_max}")
        
        try:
            # Get events from primary calendar
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                print("📭 No upcoming meetings found")
                return []
            
            meetings = []
            for event in events:
                meeting = self._parse_event(event)
                if meeting:
                    meetings.append(meeting)
            
            return meetings
            
        except Exception as e:
            print(f"❌ Error fetching meetings: {e}")
            return []
    
    def _parse_event(self, event):
        """
        Parse a calendar event and extract meeting information
        
        Args:
            event (dict): Google Calendar event
            
        Returns:
            dict: Parsed meeting information or None if not a meeting
        """
        # Check if event has a meeting link
        meeting_link = None
        
        # Check for Google Meet link in description
        if 'description' in event:
            description = event['description']
            if 'meet.google.com' in description:
                # Extract Google Meet link
                import re
                meet_pattern = r'https://meet\.google\.com/[a-zA-Z0-9\-]+'
                match = re.search(meet_pattern, description)
                if match:
                    meeting_link = match.group(0)
        
        # Check for Google Meet link in location
        if not meeting_link and 'location' in event:
            location = event['location']
            if 'meet.google.com' in location:
                meeting_link = location
        
        # Check for conference data (Google Meet, Zoom, etc.)
        if not meeting_link and 'conferenceData' in event:
            conference_data = event['conferenceData']
            if 'entryPoints' in conference_data:
                for entry_point in conference_data['entryPoints']:
                    if entry_point.get('entryPointType') == 'video':
                        meeting_link = entry_point.get('uri')
                        break
        
        # If no meeting link found, check if it's a video call event
        if not meeting_link:
            # Check if event has video call indicators
            summary = event.get('summary', '').lower()
            description = event.get('description', '').lower()
            
            video_indicators = [
                'meet', 'meeting', 'call', 'video', 'zoom', 'teams', 'webex',
                'conference', 'standup', 'sync', 'huddle'
            ]
            
            has_video_indicator = any(indicator in summary or indicator in description 
                                    for indicator in video_indicators)
            
            if not has_video_indicator:
                return None  # Not a meeting
        
        # Parse start and end times
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        # Convert to datetime objects
        if 'T' in start:  # Has time
            start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
        else:  # All-day event
            start_dt = datetime.fromisoformat(start)
            end_dt = datetime.fromisoformat(end)
        
        # Check if meeting is happening now or soon
        now = datetime.now(start_dt.tzinfo) if start_dt.tzinfo else datetime.now()
        time_until_start = start_dt - now
        
        meeting = {
            'id': event['id'],
            'summary': event.get('summary', 'No Title'),
            'description': event.get('description', ''),
            'start_time': start_dt.isoformat(),
            'end_time': end_dt.isoformat(),
            'meeting_link': meeting_link,
            'organizer': event.get('organizer', {}).get('email', 'Unknown'),
            'attendees': [attendee.get('email') for attendee in event.get('attendees', [])],
            'status': event.get('status', 'confirmed'),
            'time_until_start': time_until_start.total_seconds(),
            'is_happening_now': start_dt <= now <= end_dt,
            'is_upcoming': time_until_start.total_seconds() > 0
        }
        
        return meeting
    
    def get_next_meeting(self):
        """
        Get the next upcoming meeting
        
        Returns:
            dict: Next meeting information or None
        """
        meetings = self.get_upcoming_meetings(days_ahead=7)
        
        # Filter for upcoming meetings
        upcoming_meetings = [m for m in meetings if m['is_upcoming']]
        
        if not upcoming_meetings:
            return None
        
        # Return the next meeting (earliest start time)
        return min(upcoming_meetings, key=lambda x: x['time_until_start'])
    
    def get_current_meeting(self):
        """
        Get the meeting currently happening
        
        Returns:
            dict: Current meeting information or None
        """
        meetings = self.get_upcoming_meetings(days_ahead=1, include_past=True)
        
        # Filter for meetings happening now
        current_meetings = [m for m in meetings if m['is_happening_now']]
        
        if not current_meetings:
            return None
        
        # Return the first current meeting
        return current_meetings[0]
    
    def save_meetings_to_file(self, meetings, filename=None):
        """
        Save meetings to a JSON file
        
        Args:
            meetings (list): List of meeting dictionaries
            filename (str): Output filename
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meetings_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(meetings, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"💾 Meetings saved to: {filename}")
        return filename

def main():
    """
    Main function with command line argument support
    """
    parser = argparse.ArgumentParser(description="Google Calendar Meeting Fetcher")
    parser.add_argument("--days", type=int, default=7, help="Number of days to look ahead")
    parser.add_argument("--include-past", action="store_true", help="Include meetings from the past few hours")
    parser.add_argument("--next-only", action="store_true", help="Show only the next meeting")
    parser.add_argument("--current-only", action="store_true", help="Show only the current meeting")
    parser.add_argument("--output", help="Output JSON file")
    parser.add_argument("--credentials", help="Path to credentials.json file")
    parser.add_argument("--token", help="Path to token.json file")
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    print("📅 Google Calendar Meeting Fetcher")
    print("=" * 50)
    
    # Initialize calendar integration
    calendar = GoogleCalendarIntegration(
        credentials_file=args.credentials,
        token_file=args.token
    )
    
    # Authenticate
    if not calendar.authenticate():
        print("❌ Authentication failed!")
        return
    
    print("✅ Successfully authenticated with Google Calendar")
    
    # Get meetings based on arguments
    if args.current_only:
        meeting = calendar.get_current_meeting()
        if meeting:
            meetings = [meeting]
            print("🎯 Current Meeting:")
        else:
            print("📭 No meeting currently happening")
            return
    elif args.next_only:
        meeting = calendar.get_next_meeting()
        if meeting:
            meetings = [meeting]
            print("🎯 Next Meeting:")
        else:
            print("📭 No upcoming meetings found")
            return
    else:
        meetings = calendar.get_upcoming_meetings(args.days, args.include_past)
        print(f"📋 Found {len(meetings)} meetings:")
    
    # Display meetings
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
    
    # Save to file if requested
    if args.output or len(meetings) > 0:
        output_file = args.output or f"meetings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        calendar.save_meetings_to_file(meetings, output_file)
    
    print(f"\n✅ Found {len(meetings)} meetings")

if __name__ == "__main__":
    main() 