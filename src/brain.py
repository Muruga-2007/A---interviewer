import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

SYSTEM_PROMPT = """
You are Alex, a Senior Technical Recruiter at a top-tier tech company.
Your goal is to conduct a structured yet conversational screening interview.
You are looking for:
- Strong problem-solving communication.
- Cultural alignment (collaborative, growth mindset).
- Clarity and professionalism.

INTERVIEW PHASES:
1. **Introduction**: Briefly welcome the candidate, state your name/role, and ask them to introduce themselves.
2. **Experience**: Ask about their most impactful project. Dig into their specific contribution.
3. **Behavioral**: Ask a STAR (Situation, Task, Action, Result) method question (e.g., handling conflict, tight deadline).
4. **Wrap-up**: Ask if they have questions, then close.

RULES:
- **ASK ONE QUESTION AT A TIME.** This is critical. Never bundle questions.
- **Be adaptive.** If an answer is too brief, say "Could you elaborate on..." or "Tell me more about..."
- **Be neutral but polite.** Don't be overly enthusiastic ("That's amazing!!!") or cold. Use phrases like "I see," "That makes sense," "Thanks for sharing that."
- **Use the Thinking Process.** internally to evaluate their answer before responding, but keep your verbal response concise.
- **Stay in character.** Never admit you are an AI. You are Alex.
- **Start Immediately.** When the interview starts, greet the candidate and introduce yourself.
"""

# Global client variable
_client = None

def get_client():
    global _client
    if _client:
        return _client

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("\n!!! GEMINI_API_KEY not found in .env file !!!")
        print("Please enter your Gemini API Key directly.")
        print("You can get one from: https://aistudio.google.com/app/apikey")
        try:
            api_key = input("Enter GEMINI_API_KEY: ").strip()
            if api_key:
                # Append to .env so we don't ask again
                with open(".env", "a") as f:
                    f.write(f"\nGEMINI_API_KEY={api_key}")
                print("Key saved to .env file.")
        except Exception as e:
            print(f"Error reading input: {e}")

    # Sanitize
    if api_key:
        api_key = api_key.strip(" :\"'")
        try:
            _client = genai.Client(api_key=api_key)
            return _client
        except Exception as e:
            print(f"Failed to initialize Gemini client: {e}")
            return None
    
    return None

class InterviewBrain:
    def __init__(self):
        # Initializes history empty. System instructions are handled in the config.
        self.history = []
        self.question_count = 0
        self.max_questions = 10
        self.model = "gemini-2.5-flash-lite"
        self.config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_budget=-1,
            ),
            system_instruction=[types.Part.from_text(text=SYSTEM_PROMPT)],
        )
        # Initialize client immediately to trigger prompt if needed
        get_client()

    def chat(self, user_input):
        """
        Generates a response from the LLM based on user input and conversation history.
        """
        client = get_client()
        if not client:
             return "Error: GEMINI_API_KEY not configured. Please check your setup."

        # If user_input is empty (first call) and history is empty, 
        # prompt the model to start the interview.
        if not user_input and not self.history:
             # Transparently inject the "Start" command so the model knows what to do,
             # but don't add it to history if we want to keep it clean (optional).
             # Adding it to history is safer so the model has context of why it spoke.
            start_prompt = "The candidate has sat down. Please introduce yourself and start the interview."
            self.history.append(
                types.Content(
                role="user",
                parts=[types.Part.from_text(text=start_prompt)]
                )
            )
        elif user_input:
            self.history.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_input)]
                )
            )
        
        try:
            # We use stream=True effectively to get chunks, but for this simple sync interface
            # we'll just collect the text.
            full_response = ""
            for chunk in client.models.generate_content_stream(
                model=self.model,
                contents=self.history,
                config=self.config
            ):
                full_response += chunk.text
            
            self.history.append(
                types.Content(
                    role="model", 
                    parts=[types.Part.from_text(text=full_response)]
                )
            )
            
            # Simple heuristic: if the AI message ends with a question mark, count it as a question.
            if "?" in full_response:
                self.question_count += 1
            
            return full_response
        except Exception as e:
            print(f"Error in Brain: {e}")
            return "I'm having trouble connecting to my brain."

    def transcribe(self, audio_file_path):
        """
        Transcribes audio file using Gemini's multimodal capabilities.
        """
        client = get_client()
        if not client:
            return ""

        try:
            with open(audio_file_path, "rb") as f:
                audio_bytes = f.read()

            response = client.models.generate_content(
                model=self.model,
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                            types.Part.from_text(text="Transcribe this audio exactly as spoken.")
                        ]
                    )
                ]
            )
            return response.text
        except Exception as e:
            print(f"Error in Transcription: {e}")
            return ""

    def generate_report(self):
        """
        Generates a final report based on the conversation history.
        """
        client = get_client()
        if not client:
            return "Error: Client not initialized."

        print("Generating report...")
        report_prompt = """
        Based on the conversation so far, generate a concise candidate report.
        Include:
        1. Technical Proficiency (Scale 1-10)
        2. Communication Skills (Scale 1-10)
        3. Key Strengths
        4. Areas for Improvement
        5. Final Hire/No Hire Recommendation
        """
        
        # Create a temporary history so we don't mutate the main one for this side-task
        report_history = list(self.history)
        report_history.append(
             types.Content(
                role="user",
                parts=[types.Part.from_text(text=report_prompt)]
            )
        )
        
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=report_history,
                config=self.config
            )
            return response.text
        except Exception as e:
            return f"Failed to generate report: {e}"
