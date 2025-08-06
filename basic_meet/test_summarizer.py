#!/usr/bin/env python3
"""
Test Summarizer - Simple Transcription Tool
Transcribes audio files using Whisper (no OpenAI required)
"""

import os
import whisper
from datetime import datetime

def transcribe_audio_only(audio_file="meeting.wav"):
    """
    Transcribe audio file to text using Whisper
    No OpenAI API key required
    """
    
    # Check if audio file exists
    if not os.path.exists(audio_file):
        print(f"❌ Audio file '{audio_file}' not found!")
        print("💡 Please record a meeting first using meet.py")
        return False
    
    print(f"🎵 Loading Whisper model...")
    
    try:
        # Load Whisper model
        model = whisper.load_model("base")
        
        print(f"🎤 Transcribing audio file: {audio_file}")
        
        # Transcribe audio
        result = model.transcribe(audio_file)
        transcript = result["text"]
        
        # Generate timestamp for file naming
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save transcript
        transcript_file = f"meeting_transcript_{timestamp}.txt"
        with open(transcript_file, "w", encoding="utf-8") as f:
            f.write(transcript)
        
        # Save results
        results_file = f"meeting_results_{timestamp}.json"
        import json
        results = {
            "audio_file": audio_file,
            "transcript": transcript,
            "timestamp": timestamp,
            "model": "whisper-base",
            "language": result.get("language", "unknown")
        }
        
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Transcription completed!")
        print(f"📝 Transcript saved to: {transcript_file}")
        print(f"📊 Results saved to: {results_file}")
        print(f"📄 Transcript length: {len(transcript)} characters")
        
        # Print first 200 characters of transcript
        print(f"\n📖 Preview:")
        print("-" * 50)
        print(transcript[:200] + "..." if len(transcript) > 200 else transcript)
        print("-" * 50)
        
        return True
        
    except Exception as e:
        print(f"❌ Error during transcription: {e}")
        return False

def main():
    """
    Main function
    """
    print("🎵 Test Summarizer - Audio Transcription Tool")
    print("=" * 50)
    print("This tool transcribes audio files using Whisper")
    print("No OpenAI API key required!")
    print()
    
    # Check for audio file
    audio_file = "meeting.wav"
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file '{audio_file}' not found!")
        print("💡 To use this tool:")
        print("1. Run meet.py to record a meeting")
        print("2. Then run this script to transcribe it")
        return
    
    # Transcribe audio
    success = transcribe_audio_only(audio_file)
    
    if success:
        print("\n🎉 Transcription completed successfully!")
        print("💡 You can now:")
        print("   - Read the transcript in the .txt file")
        print("   - Use the transcript with other AI tools")
        print("   - Run meeting_summarizer.py for AI summarization")
    else:
        print("\n❌ Transcription failed!")

if __name__ == "__main__":
    main() 