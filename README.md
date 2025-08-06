# Meeting Assistant - Audio Recording & AI Summarization

This project provides a complete solution for recording Google Meet sessions and generating AI-powered meeting summaries using LangChain and OpenAI.

## 🚀 Features

- **Automated Google Meet Joining**: Automatically joins Google Meet sessions
- **Audio Recording**: Records meeting audio for specified duration
- **Speech-to-Text**: Transcribes audio using OpenAI's Whisper
- **AI Summarization**: Generates structured meeting summaries using LangChain + OpenAI
- **File Management**: Saves transcripts and summaries in multiple formats

## 📁 Project Structure

```
agent_meet/
├── 📁 basic_meet/                    # Basic meeting tools
│   ├── meet.py                       # Basic Google Meet joining
│   ├── test_summarizer.py            # Simple transcription tool
│   ├── meeting_summarizer.py         # Full AI pipeline
│   ├── demo_summarizer.py            # Demo with sample data
│   └── README.md                     # Basic tools documentation
│
├── 📁 automated_pipeline/            # Automated pipeline tools
│   ├── automated_pipeline.py         # Complete automated pipeline
│   ├── quick_start.py                # Simple wrapper for easy setup
│   ├── test_full_recording.py        # Test full recording feature
│   └── README.md                     # Automated pipeline documentation
│
├── 📁 calendar_automated/            # Calendar-integrated tools
│   ├── calendar_automated_pipeline.py # 🚀 MAIN SCRIPT - Calendar integration
│   ├── google_calendar_integration.py # Google Calendar API integration
│   ├── setup_calendar.py             # Google Calendar setup helper
│   └── README.md                     # Calendar integration documentation
│
├── config.env                        # Configuration template
├── test_env_loading.py               # Environment loading test
└── README.md                         # This documentation
```

## 🛠️ Installation

### 1. Install Dependencies
```bash
pip install selenium sounddevice scipy openai-whisper langchain langchain-openai python-dotenv google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 2. Install System Dependencies
```bash
# Install FFmpeg (required for Whisper)
sudo apt update && sudo apt install -y ffmpeg

# Install Chrome (if not already installed)
# The script uses Chrome for web automation
```

### 3. Set Up Configuration
```bash
# Option A: Using .env file (recommended)
cp config.env .env
# Edit .env file with your details

# Option B: Using environment variables
export OPENAI_API_KEY='your-openai-api-key-here'
export GOOGLE_EMAIL='your-email@gmail.com'
export GOOGLE_PASSWORD='your-password'
export MEET_LINK='https://meet.google.com/your-meet-link'
```

## 🎯 Usage

### Option 1: Calendar-Integrated Pipeline (🚀 RECOMMENDED)

**Fully automated solution that finds meetings from Google Calendar:**

```bash
# Navigate to calendar directory
cd calendar_automated

# Method 1: Setup Google Calendar integration
python setup_calendar.py
# Follow the setup instructions to get credentials.json

# Method 2: List upcoming meetings
python calendar_automated_pipeline.py --mode list --days 7

# Method 3: Join next meeting automatically
python calendar_automated_pipeline.py --mode single

# Method 4: Continuous monitoring (joins meetings automatically)
python calendar_automated_pipeline.py --mode continuous --check-interval 60
```

### Option 2: Manual Pipeline (Manual Meeting Links)

**One-command solution with manual meeting links:**

```bash
# Navigate to automated pipeline directory
cd automated_pipeline

# Method 1: Using environment variables
export GOOGLE_EMAIL="your-email@gmail.com"
export GOOGLE_PASSWORD="your-password"
export MEET_LINK="https://meet.google.com/your-meet-link"
export OPENAI_API_KEY="your-openai-key"
python automated_pipeline.py

# Method 2: Using command line arguments
python automated_pipeline.py --email your-email --password your-password --meet-link your-link --duration 60

# Method 2b: Record entire meeting
python automated_pipeline.py --email your-email --password your-password --meet-link your-link --record-full-meeting --max-duration 3600

# Method 3: Using .env file (recommended)
cp ../config.env .env
# Edit .env with your details
python quick_start.py
```

**What it does automatically:**
- ✅ **Finds meetings** from Google Calendar automatically
- ✅ **Joins Google Meet** using meeting links from calendar
- ✅ **Records audio** (fixed duration OR entire meeting)
- ✅ **Transcribes audio** using Whisper
- ✅ **Generates AI-powered summary** using LangChain + OpenAI
- ✅ **Saves all results** with timestamps
- ✅ **Cleans up browser** automatically
- ✅ **Continuous monitoring** for upcoming meetings

### Option 3: Basic Meeting Tools (Legacy)

```bash
# Navigate to basic meet directory
cd basic_meet

# 1. Record a Meeting:
python meet.py
# Joins the Google Meet specified in the script
# Records audio for the specified duration
# Saves audio as `meeting.wav`

# 2. Generate AI Summary:
python meeting_summarizer.py
# Transcribes the audio using Whisper
# Generates structured summary using LangChain + OpenAI
# Saves results to multiple files
```

### Option 4: Transcription Only (No OpenAI Required)

```bash
# Navigate to basic meet directory
cd basic_meet

python test_summarizer.py
```
- Only transcribes audio to text
- No AI summarization
- Useful for testing or when you don't have OpenAI API

### Option 5: Demo with Sample Data

```bash
# Navigate to basic meet directory
cd basic_meet

python demo_summarizer.py
```
- Demonstrates the AI summarization with a sample meeting transcript
- Requires OpenAI API key (can be set in .env file)
- Great for testing the summarization functionality

### Option 6: Automated Pipeline without Summarization

```bash
# Navigate to automated pipeline directory
cd automated_pipeline

python automated_pipeline.py --no-summarization
```
- Runs the full pipeline but skips AI summarization
- Useful when you don't have OpenAI API key

### Option 7: Record Entire Meeting

```bash
# Navigate to automated pipeline directory
cd automated_pipeline

# Record entire meeting (up to 2 hours by default)
python automated_pipeline.py --record-full-meeting

# Record entire meeting with custom max duration (1 hour)
python automated_pipeline.py --record-full-meeting --max-duration 3600

# Record entire meeting with automatic end detection
python automated_pipeline.py --record-full-meeting --meeting-end-detection
```
- Records the entire meeting duration instead of fixed seconds
- Supports automatic meeting end detection
- Can be stopped early with Ctrl+C
- Shows recording progress every 30 seconds

## ⚙️ Configuration

### Environment File (.env)
The easiest way to configure the application is using a `.env` file:

```bash
# Copy the template
cp config.env .env

# Edit the .env file with your details
nano .env
```

**Example .env file:**
```env
# Google Meet Settings
GOOGLE_EMAIL=your-email@gmail.com
GOOGLE_PASSWORD=your-password
MEET_LINK=https://meet.google.com/your-meet-link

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
```

### Google Calendar Setup
To use the calendar-integrated pipeline, you need to set up Google Calendar API access:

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

### Meeting Settings (`meet.py`)
```python
GOOGLE_EMAIL = "your-email@gmail.com"
GOOGLE_PASSWORD = "your-password"
MEET_LINK = "https://meet.google.com/your-meet-link"
AUDIO_DURATION = 30  # seconds
RECORD_FULL_MEETING = false  # true to record entire meeting
MAX_RECORDING_DURATION = 7200  # maximum recording time in seconds (2 hours)
MEETING_END_DETECTION = false  # automatically detect when meeting ends
```

### AI Model Settings (`meeting_summarizer.py`)
```python
# Whisper model size (options: tiny, base, small, medium, large)
self.whisper_model = whisper.load_model("base")

# OpenAI model and settings
self.llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.3,
    api_key=self.openai_api_key
)
```

## 📊 Output Files

### Generated Files:
- `meeting.wav` - Recorded audio file
- `meeting_transcript.txt` - Plain text transcript
- `meeting_summary.txt` - AI-generated summary
- `meeting_results.json` - Complete results in JSON format
- `transcription_results.json` - Transcription results (from test script)
- `demo_summary.txt` - Demo summary (from demo script)
- `demo_results.json` - Demo results in JSON format

### Summary Structure:
The AI-generated summary includes:
1. **Meeting Overview** - Brief description of the meeting
2. **Key Points Discussed** - Main topics covered
3. **Action Items** - Tasks and assignments
4. **Decisions Made** - Important decisions reached
5. **Next Steps** - Future actions and upcoming meetings

## 🔧 Troubleshooting

### Common Issues:

1. **NumPy Compatibility Error**:
   ```bash
   pip install "numpy<2"
   ```

2. **FFmpeg Not Found**:
   ```bash
   sudo apt install -y ffmpeg
   ```

3. **Chrome/ChromeDriver Issues**:
   - Ensure Chrome is installed
   - The script uses Chrome for web automation

4. **OpenAI API Key Not Set**:
   ```bash
   export OPENAI_API_KEY='your-key-here'
   ```

5. **No Speech Detected**:
   - Check microphone permissions
   - Ensure there's actual speech during recording
   - Try increasing `AUDIO_DURATION`

### Selenium Login Issues:
The script includes robust error handling for Google login, but if you encounter issues:
- Check your Google credentials
- Ensure 2FA is properly configured
- Try running the script multiple times (Google's login page can be inconsistent)

## 🎯 Example Workflow

1. **Set up your environment**:
   ```bash
   export OPENAI_API_KEY='your-key-here'
   ```

2. **Configure meeting details** in `meet.py`:
   ```python
   GOOGLE_EMAIL = "your-email@gmail.com"
   GOOGLE_PASSWORD = "your-password"
   MEET_LINK = "https://meet.google.com/your-meet-link"
   AUDIO_DURATION = 60  # 1 minute recording
   ```

3. **Record a meeting**:
   ```bash
   python meet.py
   ```

4. **Generate summary**:
   ```bash
   python meeting_summarizer.py
   ```

5. **Review results**:
   - Check `meeting_summary.txt` for the AI-generated summary
   - Check `meeting_transcript.txt` for the full transcript
   - Check `meeting_results.json` for structured data

## 🔒 Security Notes

- Store your OpenAI API key securely
- Consider using environment variables for sensitive data
- The script includes credentials in the code - consider moving them to environment variables for production use

## 📈 Future Enhancements

- Real-time transcription during meetings
- Speaker identification
- Sentiment analysis
- Integration with calendar systems
- Web interface for easier management
- Support for other meeting platforms (Zoom, Teams, etc.)

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is open source and available under the MIT License. 