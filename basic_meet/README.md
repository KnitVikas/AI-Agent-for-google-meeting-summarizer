# Basic Meeting Tools

This directory contains the basic meeting tools for recording and transcribing Google Meet sessions.

## 📁 Files

- **`meet.py`** - Basic Google Meet joining and audio recording
- **`test_summarizer.py`** - Simple transcription tool (no OpenAI required)
- **`meeting_summarizer.py`** - Full pipeline with LangChain + OpenAI summarization
- **`demo_summarizer.py`** - Demo with sample transcript to test summarization

## 🎯 Usage

### Basic Meeting Recording
```bash
python meet.py
```
- Joins Google Meet and records audio
- Saves audio as `meeting.wav`

### Transcription Only (No OpenAI Required)
```bash
python test_summarizer.py
```
- Transcribes audio to text using Whisper
- No AI summarization required

### Full AI Pipeline
```bash
# Set OpenAI API key
export OPENAI_API_KEY="your-key-here"

# Run full pipeline
python meeting_summarizer.py
```
- Transcribes audio using Whisper
- Generates AI-powered summary using LangChain + OpenAI

### Demo with Sample Data
```bash
export OPENAI_API_KEY="your-key-here"
python demo_summarizer.py
```
- Demonstrates AI summarization with sample meeting transcript

## ⚙️ Configuration

Edit the variables in each script:
- `GOOGLE_EMAIL` - Your Google email
- `GOOGLE_PASSWORD` - Your Google password
- `MEET_LINK` - Google Meet link
- `AUDIO_DURATION` - Recording duration in seconds

## 📊 Output Files

- `meeting.wav` - Recorded audio
- `meeting_transcript.txt` - Plain text transcript
- `meeting_summary.txt` - AI-generated summary
- `meeting_results.json` - Complete results in JSON format 