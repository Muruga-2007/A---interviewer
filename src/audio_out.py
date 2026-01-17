import pyttsx3

def speak(text):
    """
    Converts text to speech using pyttsx3.
    """
    try:
        engine = pyttsx3.init()
        # Optional: Adjust rate and volume
        # rate = engine.getProperty('rate')
        # engine.setProperty('rate', rate+50)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Error in TTS: {e}")
