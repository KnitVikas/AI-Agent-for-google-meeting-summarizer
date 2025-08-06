#!/usr/bin/env python3
"""
Quick Start Script for Meeting Assistant
Simple wrapper to run the automated pipeline with minimal setup
"""

import os
import sys
from dotenv import load_dotenv
from automated_pipeline import AutomatedMeetingPipeline

def load_config_from_env():
    """
    Load configuration from environment variables
    """
    # Load environment variables from .env file
    load_dotenv()
    
    config = {}
    
    # Required settings
    config["google_email"] = os.getenv("GOOGLE_EMAIL")
    config["google_password"] = os.getenv("GOOGLE_PASSWORD")
    config["meet_link"] = os.getenv("MEET_LINK")
    
    # Optional settings with defaults
    config["audio_duration"] = int(os.getenv("AUDIO_DURATION", "30"))
    config["wait_before_recording"] = int(os.getenv("WAIT_BEFORE_RECORDING", "10"))
    config["record_full_meeting"] = os.getenv("RECORD_FULL_MEETING", "false").lower() == "true"
    config["max_recording_duration"] = int(os.getenv("MAX_RECORDING_DURATION", "7200"))
    config["meeting_end_detection"] = os.getenv("MEETING_END_DETECTION", "false").lower() == "true"
    config["openai_api_key"] = os.getenv("OPENAI_API_KEY")
    config["whisper_model"] = os.getenv("WHISPER_MODEL", "base")
    config["openai_model"] = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    config["output_dir"] = os.getenv("OUTPUT_DIR", "./meetings")
    config["enable_summarization"] = os.getenv("ENABLE_SUMMARIZATION", "true").lower() == "true"
    
    return config

def check_requirements(config):
    """
    Check if all required configuration is present
    """
    missing = []
    
    if not config["google_email"]:
        missing.append("GOOGLE_EMAIL")
    if not config["google_password"]:
        missing.append("GOOGLE_PASSWORD")
    if not config["meet_link"]:
        missing.append("MEET_LINK")
    
    if missing:
        print("❌ Missing required configuration:")
        for item in missing:
            print(f"   - {item}")
        print("\n💡 Please set the required environment variables or use config.env file")
        return False
    
    if config["enable_summarization"] and not config["openai_api_key"]:
        print("⚠️  OpenAI API key not set. Summarization will be disabled.")
        config["enable_summarization"] = False
    
    return True

def main():
    """
    Main function for quick start
    """
    print("🚀 Meeting Assistant - Quick Start")
    print("=" * 50)
    
    # Load configuration
    config = load_config_from_env()
    
    # Check requirements
    if not check_requirements(config):
        print("\n📝 Setup Instructions:")
        print("1. Copy config.env to .env")
        print("2. Fill in your details in .env file")
        print("3. Run: source .env && python quick_start.py")
        print("\nOr run with command line arguments:")
        print("python automated_pipeline.py --email your-email --password your-password --meet-link your-link")
        sys.exit(1)
    
    # Create output directory
    os.makedirs(config["output_dir"], exist_ok=True)
    
    # Run pipeline
    pipeline = AutomatedMeetingPipeline(config)
    success = pipeline.run_pipeline()
    
    if success:
        print("\n🎉 Quick start completed successfully!")
        print(f"📁 Check the '{config['output_dir']}' directory for results")
    else:
        print("\n❌ Quick start failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 