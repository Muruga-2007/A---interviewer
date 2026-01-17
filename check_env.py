import os
from dotenv import load_dotenv

# Try loading from current directory
print(f"Current working directory: {os.getcwd()}")
if os.path.exists(".env"):
    print(".env file FOUND in current directory.")
else:
    print(".env file NOT FOUND in current directory.")

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

if gemini_key:
    print(f"GEMINI_API_KEY is SET (First 5 chars: {gemini_key[:5]}...)")
else:
    print("GEMINI_API_KEY is NOT SET.")

if openai_key:
    # Use a secure slice or just say it exists
    print(f"OPENAI_API_KEY is SET (Length: {len(openai_key)})")
else:
    print("OPENAI_API_KEY is NOT SET.")
