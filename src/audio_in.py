import speech_recognition as sr
import os
import tempfile

class Ear:
    def __init__(self):
        """
        Initializes the recognizer and calibrates for ambient noise ONCE.
        This improves efficiency and sensitivity.
        """
        self.r = sr.Recognizer()
        # Set a lower threshold for better sensitivity to low voices
        self.r.energy_threshold = 300 
        self.r.dynamic_energy_threshold = True
        self.r.pause_threshold = 0.8  # Allow short pauses
        
        try:
            with sr.Microphone() as source:
                print("Calibrating microphone for background noise... (Please be quiet for 1 second)")
                self.r.adjust_for_ambient_noise(source, duration=1.0)
                print(f"Calibration complete. Energy threshold: {self.r.energy_threshold}")
        except Exception as e:
            print(f"Error during calibration: {e}")
            # Fallback defaults
            self.r.energy_threshold = 300

    def listen(self, brain_instance=None):
        """
        Listens to the microphone using the pre-calibrated settings.
        """
        with sr.Microphone() as source:
            print("Listening...")
            try:
                # Listen for audio with a more generous timeout
                audio = self.r.listen(source, timeout=5, phrase_time_limit=15)
                # print("Processing audio...") # Reduced verbosity
                
                # Save to temporary wav file
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_wav:
                    temp_wav.write(audio.get_wav_data())
                    temp_wav_path = temp_wav.name
                
                # Transcribe using Whisper (if brain is provided)
                text = ""
                if brain_instance:
                    text = brain_instance.transcribe(temp_wav_path)
                
                # Fallback to Google if Whisper failed or no brain provided
                if not text:
                    text = self.r.recognize_google(audio)
                
                # Clean up temp file
                if os.path.exists(temp_wav_path):
                    os.remove(temp_wav_path)
                    
                print(f"You said: {text}")
                return text

            except sr.WaitTimeoutError:
                # Silent timeout return to keep loop smooth
                return ""
            except sr.UnknownValueError:
                print("Could not understand audio.")
                return ""
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
                return ""
            except Exception as e:
                print(f"Error in input: {e}")
                return ""
