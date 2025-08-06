# Automated Pipeline

This directory contains the automated pipeline tools for seamless meeting recording and processing.

## 📁 Files

- **`automated_pipeline.py`** - Complete automated pipeline with command line arguments
- **`quick_start.py`** - Simple wrapper for easy setup and usage
- **`test_full_recording.py`** - Test script for full meeting recording feature

## 🎯 Usage

### Quick Start (Recommended)
```bash
# 1. Set up .env file
cp ../config.env .env
# Edit .env with your details

# 2. Run quick start
python quick_start.py
```

### Automated Pipeline with Command Line Arguments
```bash
# Basic usage
python automated_pipeline.py --email your-email --password your-password --meet-link your-link

# Record entire meeting
python automated_pipeline.py --record-full-meeting --max-duration 3600

# Without AI summarization
python automated_pipeline.py --no-summarization

# Custom settings
python automated_pipeline.py \
  --email your-email \
  --password your-password \
  --meet-link your-link \
  --duration 60 \
  --wait 10 \
  --output-dir ./meetings \
  --whisper-model base \
  --openai-model gpt-3.5-turbo
```

### Test Full Recording Feature
```bash
python test_full_recording.py
```
- Tests the full meeting recording functionality
- No Google Meet login required
- Useful for testing audio recording capabilities

## ⚙️ Configuration

### Environment Variables (.env file)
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

### Command Line Arguments
- `--email` - Google email
- `--password` - Google password
- `--meet-link` - Google Meet link
- `--duration` - Audio recording duration in seconds
- `--wait` - Wait time before recording in seconds
- `--output-dir` - Output directory for files
- `--no-summarization` - Disable AI summarization
- `--whisper-model` - Whisper model size (tiny, base, small, medium, large)
- `--openai-model` - OpenAI model name
- `--record-full-meeting` - Record entire meeting instead of fixed duration
- `--max-duration` - Maximum recording duration in seconds
- `--meeting-end-detection` - Automatically detect when meeting ends

## 🚀 Features

### ✅ Complete Automation
- Joins Google Meet automatically
- Records audio for specified duration or entire meeting
- Transcribes audio using Whisper
- Generates AI-powered summary using LangChain + OpenAI
- Saves all results with timestamps
- Cleans up browser automatically

### ✅ Flexible Recording
- Fixed duration recording
- Full meeting recording
- Automatic meeting end detection
- Progress monitoring during recording
- Keyboard interrupt support (Ctrl+C)

### ✅ Multiple Output Formats
- Timestamped file naming
- TXT files for transcript and summary
- JSON files for structured data
- Organized output directories

## 📊 Output Files

- `meeting_transcript_YYYYMMDD_HHMMSS.txt` - Full transcript
- `meeting_summary_YYYYMMDD_HHMMSS.txt` - AI-generated summary
- `meeting_results_YYYYMMDD_HHMMSS.json` - Complete structured data
- `meeting.wav` - Recorded audio file 