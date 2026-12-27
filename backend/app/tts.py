import pyttsx3


class TextToSpeech:
    def __init__(self):
        self.engine = pyttsx3.init()

    def speak(self, text: str) -> None:
        if not text.strip():
            return

        self.engine.say(text)
        self.engine.runAndWait()