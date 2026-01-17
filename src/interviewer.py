from src.audio_in import Ear
from src.audio_out import speak
from src.brain import InterviewBrain
import time
import os
from datetime import datetime

def start_interview():
    """
    Orchestrates the interview process.
    """
    print("Starting interview session...")
    brain = InterviewBrain()
    ear = Ear()
    
    # 1. Initial Greeting
    greeting = brain.chat("") # Empty input to trigger first response
    print(f"AI: {greeting}")
    speak(greeting)

    # 2. Conversation Loop
    while True:
        try:
            # Check question limit
            if brain.question_count >= brain.max_questions:
                print("Max questions reached. Ending interview.")
                end_message = "That concludes our interview. Thank you for your time. I will now generate your report."
                print(f"AI: {end_message}")
                speak(end_message)
                break

            # Listen to user
            user_input = ear.listen(brain)
            if not user_input:
                continue
            
            if "exit" in user_input.lower() or "quit" in user_input.lower():
                print("Ending interview based on user request.")
                speak("Thank you for your time. Goodbye!")
                break

            # Generate response
            print("Thinking...")
            ai_response = brain.chat(user_input)
            
            # Speak response
            print(f"AI: {ai_response}")
            speak(ai_response)
            
        except KeyboardInterrupt:
            print("\nInterview interrupted by user.")
            break
        except Exception as e:
            print(f"Error in interview loop: {e}")
            break

    # 3. Generate Report
    report = brain.generate_report()
    print("\n--- INTERVIEW REPORT ---\n")
    print(report)
    
    # Save report
    if not os.path.exists("reports"):
        os.makedirs("reports")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"reports/interview_{timestamp}.txt"
    with open(filename, "w") as f:
        f.write(report)
    print(f"\nReport saved to {filename}")
