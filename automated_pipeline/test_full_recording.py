#!/usr/bin/env python3
"""
Test Full Meeting Recording Feature
Demonstrates the full meeting recording functionality without requiring Google Meet login
"""

import os
import time
import queue
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from datetime import datetime

def test_full_recording(duration=30, max_duration=60):
    """
    Test the full meeting recording functionality
    """
    print("🎙️ Testing Full Meeting Recording Feature")
    print("=" * 50)
    print(f"📝 This will record for {duration} seconds (simulating a short meeting)")
    print(f"⏰ Maximum duration set to {max_duration} seconds")
    print("💡 Press Ctrl+C to stop recording early")
    print("-" * 50)
    
    # Create output directory
    output_dir = "./test_recordings"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_dir, f"test_recording_{timestamp}.wav")
    
    q = queue.Queue()
    
    def callback(indata, frames, time, status):
        q.put(indata.copy())
    
    audio_buffer = []
    start_time = time.time()
    
    print(f"🎙️ Starting recording... (will stop after {duration} seconds)")
    
    try:
        with sd.InputStream(samplerate=16000, channels=1, callback=callback):
            while True:
                # Check if max duration reached
                elapsed_time = time.time() - start_time
                if elapsed_time >= max_duration:
                    print(f"⏰ Maximum recording duration ({max_duration} seconds) reached")
                    break
                
                # Check if test duration reached
                if elapsed_time >= duration:
                    print(f"✅ Test duration ({duration} seconds) completed")
                    break
                
                try:
                    data = q.get(timeout=0.1)  # 100ms timeout
                    audio_buffer.append(data)
                    
                    # Show progress every 5 seconds
                    if len(audio_buffer) % 50 == 0:  # 50 chunks = 5 seconds
                        elapsed = time.time() - start_time
                        print(f"⏱️  Recording... {elapsed:.0f}s elapsed")
                        
                except queue.Empty:
                    continue
                    
    except KeyboardInterrupt:
        print("\n⏹️  Recording stopped by user")
    
    if audio_buffer:
        audio = np.concatenate(audio_buffer, axis=0)
        write(filename, 16000, audio)
        recording_duration = time.time() - start_time
        print(f"✅ Audio saved to {filename} ({recording_duration:.1f} seconds recorded)")
        
        # Show file info
        file_size = os.path.getsize(filename) / 1024  # KB
        print(f"📁 File size: {file_size:.1f} KB")
        
        return filename
    else:
        print("⚠️ No audio recorded")
        return None

def main():
    """
    Main function to run the test
    """
    print("🚀 Full Meeting Recording Test")
    print("=" * 50)
    
    # Test parameters
    test_duration = 15  # 15 seconds for testing
    max_duration = 30   # 30 seconds maximum
    
    print(f"🎯 Test Configuration:")
    print(f"   - Test Duration: {test_duration} seconds")
    print(f"   - Max Duration: {max_duration} seconds")
    print(f"   - Speak during recording to test audio capture")
    print()
    
    # Run the test
    result = test_full_recording(test_duration, max_duration)
    
    if result:
        print("\n" + "=" * 50)
        print("✅ Test completed successfully!")
        print(f"📁 Recording saved to: {result}")
        print("\n💡 To use this with real meetings:")
        print("   python automated_pipeline.py --record-full-meeting --max-duration 3600")
    else:
        print("\n❌ Test failed!")

if __name__ == "__main__":
    main() 