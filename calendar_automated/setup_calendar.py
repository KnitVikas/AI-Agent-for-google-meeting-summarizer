#!/usr/bin/env python3
"""
Google Calendar Setup Script
Helps users set up Google Calendar integration
"""

import os
import json
from dotenv import load_dotenv

def print_setup_instructions():
    """
    Print detailed setup instructions
    """
    print("📅 Google Calendar Integration Setup")
    print("=" * 50)
    print()
    print("🔧 Step 1: Create Google Cloud Project")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select existing one")
    print("3. Enable the Google Calendar API:")
    print("   - Go to 'APIs & Services' > 'Library'")
    print("   - Search for 'Google Calendar API'")
    print("   - Click 'Enable'")
    print()
    print("🔑 Step 2: Create OAuth 2.0 Credentials")
    print("1. Go to 'APIs & Services' > 'Credentials'")
    print("2. Click 'Create Credentials' > 'OAuth 2.0 Client IDs'")
    print("3. Choose 'Desktop application' as application type")
    print("4. Give it a name (e.g., 'Meeting Assistant')")
    print("5. Click 'Create'")
    print("6. Download the JSON file")
    print("7. Rename it to 'credentials.json' and place it in this directory")
    print()
    print("⚙️ Step 3: Configure Environment")
    print("1. Copy config.env to .env:")
    print("   cp config.env .env")
    print("2. Edit .env file with your settings")
    print("3. Test the setup:")
    print("   python test_calendar_setup.py")
    print()
    print("🚀 Step 4: Test Calendar Integration")
    print("1. List upcoming meetings:")
    print("   python google_calendar_integration.py --list")
    print("2. Run calendar-integrated pipeline:")
    print("   python calendar_automated_pipeline.py --mode list")
    print()

def check_credentials_file():
    """
    Check if credentials file exists
    """
    if os.path.exists('credentials.json'):
        print("✅ credentials.json found")
        return True
    else:
        print("❌ credentials.json not found")
        print("💡 Please download your OAuth 2.0 credentials from Google Cloud Console")
        return False

def test_calendar_connection():
    """
    Test the calendar connection
    """
    try:
        from google_calendar_integration import GoogleCalendarIntegration
        
        print("🔍 Testing Google Calendar connection...")
        
        calendar = GoogleCalendarIntegration()
        
        if calendar.authenticate():
            print("✅ Successfully authenticated with Google Calendar")
            
            # Try to fetch meetings
            meetings = calendar.get_upcoming_meetings(days_ahead=1)
            print(f"✅ Successfully fetched {len(meetings)} meetings")
            
            return True
        else:
            print("❌ Failed to authenticate with Google Calendar")
            return False
            
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("💡 Install required packages:")
        print("   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
        return False
    except Exception as e:
        print(f"❌ Error testing calendar connection: {e}")
        return False

def create_sample_credentials():
    """
    Create a sample credentials.json file structure
    """
    sample_credentials = {
        "installed": {
            "client_id": "your-client-id.apps.googleusercontent.com",
            "project_id": "your-project-id",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": "your-client-secret",
            "redirect_uris": ["http://localhost"]
        }
    }
    
    with open('credentials_sample.json', 'w') as f:
        json.dump(sample_credentials, f, indent=2)
    
    print("📝 Created credentials_sample.json")
    print("💡 Use this as a reference for the structure of your credentials.json file")

def main():
    """
    Main function
    """
    print_setup_instructions()
    
    print("🔍 Checking current setup...")
    print("-" * 30)
    
    # Check credentials file
    creds_ok = check_credentials_file()
    
    # Test calendar connection if credentials exist
    if creds_ok:
        connection_ok = test_calendar_connection()
    else:
        connection_ok = False
    
    print()
    print("📊 Setup Status:")
    print(f"   Credentials file: {'✅' if creds_ok else '❌'}")
    print(f"   Calendar connection: {'✅' if connection_ok else '❌'}")
    
    if not creds_ok:
        print()
        print("💡 Next steps:")
        print("1. Follow the setup instructions above")
        print("2. Download credentials.json from Google Cloud Console")
        print("3. Place it in this directory")
        print("4. Run this script again to test")
        
        # Create sample credentials file
        create_sample_credentials()
    
    elif not connection_ok:
        print()
        print("💡 Next steps:")
        print("1. Check your internet connection")
        print("2. Verify your Google Calendar API is enabled")
        print("3. Make sure your credentials.json is valid")
        print("4. Try running the authentication again")
    
    else:
        print()
        print("🎉 Setup complete! You can now use:")
        print("   python google_calendar_integration.py --help")
        print("   python calendar_automated_pipeline.py --help")

if __name__ == "__main__":
    main() 