import speech_recognition as sr
import os
from langdetect import detect, LangDetectException

class SpeechToTextTool:
    # Converts speech from file or microphone into text using SpeechRecognition
    # Now supports automatic language detection!
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.detected_language = None
        try:
            self.microphone = sr.Microphone()
        except:
            self.microphone = None

    def run(self, audio_file_path: str = None):
        # Converts audio file to text
        # If no file path provided, listens from microphone
        if audio_file_path and os.path.exists(audio_file_path):
            return self.transcribe_file(audio_file_path)
        else:
            return self.listen()

    def transcribe_file(self, audio_file_path: str):
        # Converts an audio file to text with multi-language support
        # First, try to transcribe without language specification to detect it
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
                
                # Try English first as fallback
                try:
                    text = self.recognizer.recognize_google(audio, language=None)
                    print(f"Transcribed: {text}")
                    
                    # Detect the language from transcribed text
                    try:
                        self.detected_language = detect(text)
                        print(f"Detected language: {self.detected_language}")
                    except LangDetectException:
                        self.detected_language = "en"
                    
                    return text
                except:
                    # If that fails, return error
                    raise
                    
        except sr.UnknownValueError:
            return "Error: Could not understand the audio"
        except sr.RequestError as e:
            return f"Error: Speech service error - {e}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_detected_language(self):
        """Returns the detected language code (e.g., 'en', 'es', 'fr', 'ar', etc.)"""
        return self.detected_language or "en"

    def listen(self):
        # Captures voice input from microphone and returns recognized text
        if not self.microphone:
            return "Error: No microphone available"
            
        print("Speak now - I am listening...")

        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source)

        try:
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Sorry, I could not understand that.")
            return "Error: Could not understand the audio"
        except sr.RequestError as e:
            print(f"Speech service error: {e}")
            return f"Error: Speech service error - {e}"
