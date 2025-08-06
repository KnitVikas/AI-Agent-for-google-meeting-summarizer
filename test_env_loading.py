#!/usr/bin/env python3
"""
Test Environment Loading
Verifies that environment variables are correctly loaded from .env file
"""

import os
from dotenv import load_dotenv

def test_env_loading():
    """
    Test loading environment variables from .env file
    """
    print("🔍 Testing Environment Variable Loading")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("💡 Please copy config.env to .env and configure it:")
        print("   cp config.env .env")
        return False
    
    print("✅ .env file found")
    
    # Load environment variables
    load_dotenv()
    print("✅ Environment variables loaded")
    
    # Test key environment variables
    env_vars = {
        "GOOGLE_EMAIL": "Google Email",
        "GOOGLE_PASSWORD": "Google Password", 
        "MEET_LINK": "Meet Link",
        "AUDIO_DURATION": "Audio Duration",
        "OPENAI_API_KEY": "OpenAI API Key",
        "WHISPER_MODEL": "Whisper Model",
        "OPENAI_MODEL": "OpenAI Model",
        "OUTPUT_DIR": "Output Directory",
        "CALENDAR_CREDENTIALS": "Calendar Credentials",
        "AUTO_JOIN_THRESHOLD": "Auto Join Threshold"
    }
    
    print("\n📋 Environment Variables Status:")
    print("-" * 40)
    
    all_good = True
    
    for var_name, description in env_vars.items():
        value = os.getenv(var_name)
        
        if value:
            # Mask sensitive values
            if "PASSWORD" in var_name or "KEY" in var_name:
                display_value = value[:4] + "*" * (len(value) - 8) + value[-4:] if len(value) > 8 else "***"
            else:
                display_value = value
            print(f"✅ {description}: {display_value}")
        else:
            print(f"❌ {description}: Not set")
            all_good = False
    
    print("-" * 40)
    
    if all_good:
        print("🎉 All environment variables are configured!")
        print("💡 You can now run the automated pipeline")
    else:
        print("⚠️  Some environment variables are missing")
        print("💡 Please check your .env file configuration")
    
    return all_good

def main():
    """
    Main function
    """
    success = test_env_loading()
    
    if success:
        print("\n✅ Environment loading test passed!")
    else:
        print("\n❌ Environment loading test failed!")
        print("💡 Please configure your .env file and try again")

if __name__ == "__main__":
    main() 