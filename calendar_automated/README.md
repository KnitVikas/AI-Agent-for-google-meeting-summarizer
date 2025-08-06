# Calendar Automated Pipeline

This directory contains the calendar-integrated automated pipeline that automatically finds meetings from Google Calendar and joins them.

## 📁 Files

- **`calendar_automated_pipeline.py`** - **🚀 MAIN SCRIPT** - Calendar-integrated automated pipeline
- **`google_calendar_integration.py`** - Google Calendar API integration
- **`setup_calendar.py`** - Google Calendar setup helper

## 🎯 Usage

### Setup Google Calendar Integration
```bash
# 1. Run the setup helper
python setup_calendar.py

# 2. Follow the instructions to:
#    - Create a Google Cloud Project
#    - Enable Google Calendar API
#    - Create OAuth 2.0 credentials
#    - Download credentials.json

# 3. Test the setup
python google_calendar_integration.py --next-only
```

### Calendar-Integrated Pipeline

#### List Upcoming Meetings
```bash
python calendar_automated_pipeline.py --mode list --days 7
```

#### Join Next Meeting
```bash
python calendar_automated_pipeline.py --mode single
```

#### Continuous Monitoring
```bash
python calendar_automated_pipeline.py --mode continuous --check-interval 60
```

#### Custom Auto-join Threshold
```bash
python calendar_automated_pipeline.py --mode single --auto-join-threshold 10
```

### Google Calendar Integration (Standalone)
```bash
# List all upcoming meetings
python google_calendar_integration.py --days 7

# Show only next meeting
python google_calendar_integration.py --next-only

# Show only current meeting
python google_calendar_integration.py --current-only

# Include past meetings
python google_calendar_integration.py --include-past

# Save to specific file
python google_calendar_integration.py --output meetings.json
```

## ⚙️ Configuration

### Environment Variables (.env file)
```env
# Google Meet Settings
GOOGLE_EMAIL=your-email@gmail.com
GOOGLE_PASSWORD=your-password

# Recording Settings
AUDIO_DURATION=60
WAIT_BEFORE_RECORDING=10
RECORD_FULL_MEETING=false
MAX_RECORDING_DURATION=7200
MEETING_END_DETECTION=false

# AI Settings
OPENAI_API_KEY=your-openai-api-key-here
ENABLE_SUMMARIZATION=true
WHISPER_MODEL=base
OPENAI_MODEL=gpt-3.5-turbo

# Output Settings
OUTPUT_DIR=./meetings

# Google Calendar Settings
CALENDAR_CREDENTIALS=credentials.json
CALENDAR_TOKEN=token.json
AUTO_JOIN_THRESHOLD=5
LOOK_AHEAD_DAYS=1
JOIN_CURRENT_MEETINGS=true
```

### Command Line Arguments

#### Calendar Pipeline Arguments
- `--mode` - Operation mode: single, continuous, or list
- `--check-interval` - Check interval in seconds for continuous mode
- `--days` - Number of days to look ahead for listing meetings
- `--auto-join-threshold` - Minutes before meeting to auto-join
- `--credentials` - Path to Google Calendar credentials file
- `--token` - Path to Google Calendar token file

#### Calendar Integration Arguments
- `--days` - Number of days to look ahead
- `--include-past` - Include meetings from the past few hours
- `--next-only` - Show only the next meeting
- `--current-only` - Show only the current meeting
- `--output` - Output JSON file
- `--credentials` - Path to credentials.json file
- `--token` - Path to token.json file

## 🚀 Features

### ✅ Automatic Meeting Discovery
- Finds meetings from Google Calendar automatically
- Extracts meeting links from calendar events
- Detects meeting types (Google Meet, Zoom, Teams, etc.)
- Smart filtering for video meetings

### ✅ Smart Meeting Detection
- Current meetings - Joins meetings happening now
- Upcoming meetings - Joins meetings starting within threshold
- Meeting links - Extracts Google Meet links automatically
- Conference data - Supports Zoom, Teams, WebEx links

### ✅ Multiple Operation Modes
- Single meeting mode - Join one meeting
- Continuous monitoring - Monitor for meetings 24/7
- List meetings - View upcoming meetings without joining

### ✅ Intelligent Scheduling
- Auto-join threshold - Minutes before meeting to join
- Look-ahead days - How far ahead to check for meetings
- Check interval - How often to check for new meetings
- Meeting end detection - Automatically detect when meetings end

## 📊 Output Structure

### Meeting-Specific Directories
```
meetings/
├── Meeting_Name_20241201_143022/
│   ├── meeting_info.json          # Calendar event details
│   ├── meeting_transcript_20241201_143022.txt
│   ├── meeting_summary_20241201_143022.txt
│   ├── meeting_results_20241201_143022.json
│   └── meeting.wav
└── Another_Meeting_20241201_150000/
    ├── meeting_info.json
    ├── meeting_transcript_20241201_150000.txt
    ├── meeting_summary_20241201_150000.txt
    ├── meeting_results_20241201_150000.json
    └── meeting.wav
```

### Meeting Info Structure
```json
{
  "id": "calendar_event_id",
  "summary": "Meeting Title",
  "description": "Meeting description",
  "start_time": "2024-12-01T14:30:00",
  "end_time": "2024-12-01T15:00:00",
  "meeting_link": "https://meet.google.com/abc-defg-hij",
  "organizer": "organizer@example.com",
  "attendees": ["attendee1@example.com", "attendee2@example.com"],
  "status": "confirmed",
  "time_until_start": 300.0,
  "is_happening_now": false,
  "is_upcoming": true
}
```

## 🔧 Setup Requirements

### Google Cloud Console Setup
1. Create a Google Cloud Project
2. Enable Google Calendar API
3. Create OAuth 2.0 credentials (Desktop application)
4. Download credentials.json

### Dependencies
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

## 🔒 Security & Privacy

- OAuth 2.0 authentication - Secure Google API access
- Read-only access - Only reads calendar, doesn't modify
- Local token storage - Credentials stored locally
- Meeting-specific directories - Organized output structure 