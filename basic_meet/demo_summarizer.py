import os
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough
import json
from datetime import datetime
from dotenv import load_dotenv

def create_summarization_chain(openai_api_key):
    """
    Create the LangChain summarization pipeline
    """
    # Initialize OpenAI LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3,
        api_key=openai_api_key
    )
    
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
        | llm
        | StrOutputParser()
    )
    
    return chain

def demo_with_sample_transcript(openai_api_key):
    """
    Demo the summarization with a sample meeting transcript
    """
    # Sample meeting transcript
    sample_transcript = """
    John: Good morning everyone, welcome to our weekly team meeting. Today we're going to discuss the Q4 project updates and plan for next quarter.
    
    Sarah: Thanks John. I wanted to start by updating everyone on the marketing campaign progress. We've seen a 25% increase in engagement since last month.
    
    Mike: That's great news Sarah. On the technical side, we've completed 80% of the backend development for the new feature. We should be ready for testing by next week.
    
    Lisa: Perfect timing. I've been working on the user interface mockups and they're ready for review. We should schedule a design review meeting for Friday.
    
    John: Excellent work everyone. Let's set some action items. Sarah, can you prepare a detailed report on the marketing metrics for the board meeting next Monday?
    
    Sarah: Absolutely, I'll have that ready by Friday.
    
    Mike: I'll coordinate with the QA team to start testing the new feature next week.
    
    Lisa: I'll send out the design mockups for feedback by tomorrow.
    
    John: Great. Let's also plan for next quarter. We need to start working on the mobile app development. Sarah, can you research the market requirements?
    
    Sarah: Sure, I'll start that research this week.
    
    John: Perfect. Any other business? No? Alright, meeting adjourned. Thanks everyone.
    """
    
    print("🎯 Meeting Summarizer Demo")
    print("=" * 50)
    print("📋 Sample Meeting Transcript:")
    print("-" * 30)
    print(sample_transcript)
    print("-" * 30)
    
    try:
        # Create summarization chain
        print("🤖 Creating summarization chain...")
        chain = create_summarization_chain(openai_api_key)
        
        # Generate summary
        print("🧠 Generating AI-powered summary...")
        summary = chain.invoke(sample_transcript)
        
        # Save results
        results = {
            "transcript": sample_transcript,
            "summary": summary,
            "timestamp": str(datetime.now()),
            "demo": True
        }
        
        with open("demo_summary.txt", "w", encoding="utf-8") as f:
            f.write(summary)
        print("💾 Demo summary saved to: demo_summary.txt")
        
        with open("demo_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("💾 Demo results saved to: demo_results.json")
        
        return summary
        
    except Exception as e:
        print(f"❌ Error in demo: {e}")
        return None

def main():
    """
    Main function to run the demo
    """
    # Load environment variables from .env file
    load_dotenv()
    
    # Check if OpenAI API key is available
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        print("Or add it to your .env file:")
        print("echo 'OPENAI_API_KEY=your-api-key-here' >> .env")
        print("\n💡 You can still test the transcription without OpenAI:")
        print("python test_summarizer.py")
        return
    
    try:
        summary = demo_with_sample_transcript(openai_api_key)
        
        if summary:
            print("\n" + "=" * 50)
            print("📋 AI-GENERATED MEETING SUMMARY")
            print("=" * 50)
            print(summary)
            print("\n" + "=" * 50)
            print("✅ Demo completed successfully!")
            print("\n💡 To use with your own audio files:")
            print("1. Record a meeting using: python meet.py")
            print("2. Summarize it using: python meeting_summarizer.py")
        else:
            print("❌ Demo failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 