import os
import whisper
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough
import json
from dotenv import load_dotenv

class MeetingSummarizer:
    def __init__(self, openai_api_key=None):
        """
        Initialize the MeetingSummarizer with OpenAI API key
        """
        # Load environment variables from .env file
        load_dotenv()
        
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass it to the constructor.")
        
        # Initialize Whisper model
        print("🧠 Loading Whisper model...")
        self.whisper_model = whisper.load_model("base")
        
        # Initialize OpenAI LLM
        print("🤖 Initializing OpenAI LLM...")
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.3,
            api_key=self.openai_api_key
        )
        
        # Create the summarization chain
        self.summarization_chain = self._create_summarization_chain()
        
    def _create_summarization_chain(self):
        """
        Create the LangChain summarization pipeline
        """
        # Template for meeting summarization
        template = """
        You are an expert meeting summarizer. Analyze the following meeting transcript and provide a comprehensive summary.
        
        Meeting Transcript:
        {transcript}
        
        Please provide a structured summary with the following sections:
        
        1. **Meeting Overview**: Brief description of what the meeting was about
        2. **Key Points Discussed**: Main topics and important points covered
        3. **Action Items**: Any tasks, assignments, or follow-ups mentioned
        4. **Decisions Made**: Important decisions or conclusions reached
        5. **Next Steps**: Future actions or upcoming meetings mentioned
        
        If the transcript is empty or contains no speech, indicate that no content was detected.
        
        Format your response in a clear, professional manner.
        """
        
        prompt = ChatPromptTemplate.from_template(template)
        
        # Create the chain
        chain = (
            {"transcript": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return chain
    
    def transcribe_audio(self, audio_file_path):
        """
        Transcribe audio file using Whisper
        """
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        
        print(f"🎙️ Transcribing audio file: {audio_file_path}")
        result = self.whisper_model.transcribe(audio_file_path)
        
        transcript = result["text"].strip()
        print(f"📄 Transcription completed. Length: {len(transcript)} characters")
        
        if not transcript:
            print("⚠️ No speech detected in the audio file")
        
        return transcript
    
    def summarize_meeting(self, transcript):
        """
        Summarize the meeting transcript using LangChain and OpenAI
        """
        if not transcript or transcript.strip() == "":
            return "No content detected in the meeting transcript."
        
        print("🤖 Generating meeting summary...")
        summary = self.summarization_chain.invoke(transcript)
        return summary
    
    def process_meeting(self, audio_file_path="meeting.wav"):
        """
        Complete pipeline: transcribe audio and summarize meeting
        """
        try:
            # Step 1: Transcribe audio
            transcript = self.transcribe_audio(audio_file_path)
            
            # Step 2: Summarize meeting
            summary = self.summarize_meeting(transcript)
            
            # Step 3: Save results
            self._save_results(transcript, summary)
            
            return {
                "transcript": transcript,
                "summary": summary,
                "success": True
            }
            
        except Exception as e:
            print(f"❌ Error processing meeting: {e}")
            return {
                "transcript": "",
                "summary": f"Error: {str(e)}",
                "success": False
            }
    
    def _save_results(self, transcript, summary):
        """
        Save transcript and summary to files
        """
        # Save transcript
        with open("meeting_transcript.txt", "w", encoding="utf-8") as f:
            f.write(transcript)
        print("💾 Transcript saved to: meeting_transcript.txt")
        
        # Save summary
        with open("meeting_summary.txt", "w", encoding="utf-8") as f:
            f.write(summary)
        print("💾 Summary saved to: meeting_summary.txt")
        
        # Save both in JSON format
        results = {
            "transcript": transcript,
            "summary": summary,
            "timestamp": str(pd.Timestamp.now())
        }
        
        with open("meeting_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("💾 Results saved to: meeting_results.json")

def main():
    """
    Main function to run the meeting summarizer
    """
    print("🎯 Meeting Summarizer")
    print("=" * 50)
    
    # Check if OpenAI API key is available
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        return
    
    try:
        # Initialize summarizer
        summarizer = MeetingSummarizer(openai_api_key)
        
        # Process the meeting
        results = summarizer.process_meeting("meeting.wav")
        
        if results["success"]:
            print("\n" + "=" * 50)
            print("📋 MEETING SUMMARY")
            print("=" * 50)
            print(results["summary"])
            print("\n" + "=" * 50)
            print("✅ Meeting processing completed successfully!")
        else:
            print("❌ Failed to process meeting")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    import pandas as pd  # Import here to avoid dependency issues
    main() 