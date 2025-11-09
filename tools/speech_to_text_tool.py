import os
import speech_recognition as sr

class SpeechToTextTool:
    """
    Converts speech (from file or microphone) into text using SpeechRecognition.
    """

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

    def run(self, audio_file_path: str = None):
        """Converts an audio file to text, or listens from the microphone if no path is provided."""
        if audio_file_path and os.path.exists(audio_file_path):
            return self.transcribe_file(audio_file_path)
        else:
            return self.listen()

    def transcribe_file(self, audio_file_path: str):
        """Converts an audio file to text."""
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
            text = self.recognizer.recognize_google(audio)
            return text
        except sr.UnknownValueError:
            return "Error: Could not understand the audio"
        except sr.RequestError as e:
            return f"Error: Speech service error - {e}"
        except Exception as e:
            return f"Error: {str(e)}"

    def listen(self):
        """Captures voice input from microphone and returns recognized text."""
        print("Speak now — I'm listening...")

        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source)

        try:
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Sorry, I couldn't understand that.")
            return "Error: Could not understand the audio"
        except sr.RequestError as e:
            print(f"Speech service error: {e}")
            return f"Error: Speech service error - {e}"
