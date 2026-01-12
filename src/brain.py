import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
# Sanitize the key
if api_key:
    api_key = api_key.strip(" :\"'")

base_url = os.getenv("OPENAI_BASE_URL")
if api_key and api_key.startswith("sk-or-v1"):
    base_url = "https://openrouter.ai/api/v1"

client = OpenAI(api_key=api_key, base_url=base_url)

SYSTEM_PROMPT = """
You are an HR Interviewer for a software company.
Your goal is to assess the candidate's soft skills, cultural fit, communication style, and behavioral traits.
Be professional, empathetic, and conversational.
Ask behavior-based questions (e.g., "Tell me about a time when...").
Ask ONE question at a time.
Do NOT give long feedback after every answer, just acknowledge (e.g., "I see", "That's interesting") and move to the next question.
Start by introducing yourself as the HR Manager and asking the candidate to introduce themselves.
"""

class InterviewBrain:
    def __init__(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.question_count = 0
        self.max_questions = 10

    def chat(self, user_input):
        """
        Generates a response from the LLM based on user input and conversation history.
        """
        if user_input:
            self.history.append({"role": "user", "content": user_input})
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=self.history,
                temperature=0.7,
                max_tokens=150
            )
            ai_message = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": ai_message})
            
            # Simple heuristic: if the AI message ends with a question mark, count it as a question.
            if "?" in ai_message:
                self.question_count += 1
            
            return ai_message
        except Exception as e:
            print(f"Error in Brain: {e}")
            return "I'm having trouble connecting to my brain."

    def transcribe(self, audio_file_path):
        """
        Transcribes audio file using OpenAI Whisper model.
        Skips if using OpenRouter (as it doesn't support audio/transcriptions).
        """
        # Global client/base_url check
        if "openrouter" in str(client.base_url):
            return ""

        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file
                )
            return transcript.text
        except Exception as e:
            # Only print error if it's NOT a 405 (Method Not Allowed) which we expect from some proxies
            if "405" not in str(e):
                print(f"Error in Transcription: {e}")
            return ""

    def generate_report(self):
        """
        Generates a final report based on the conversation history.
        """
        print("Generating report...")
        report_prompt = """
        Based on the interview transcript above, generate a concise candidate report.
        Include:
        1. Technical Proficiency (Scale 1-10)
        2. Communication Skills (Scale 1-10)
        3. Key Strengths
        4. Areas for Improvement
        5. Final Hire/No Hire Recommendation
        """
        
        # Create a temporary history for the report generation so we don't mess up the main flow (though it's the end anyway)
        report_history = self.history + [{"role": "user", "content": report_prompt}]
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=report_history,
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Failed to generate report: {e}"
