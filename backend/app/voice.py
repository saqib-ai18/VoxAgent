from backend.app.recorder import record_audio
from backend.app.speech import SpeechToText
from backend.app.llm import LLMService
from backend.app.tts import TextToSpeech


def listen_and_transcribe():
    stt = SpeechToText()
    llm = LLMService()
    tts = TextToSpeech()

    print("\nVoxAgent is ready! Say 'exit' or 'quit' to stop.")

    while True:
        record_audio(filename="recording.wav", duration=5)

        text = stt.transcribe("recording.wav")

        if not text.strip():
            print("No speech detected. Please try again.")
            continue

        print(f"\nYou said: {text}")

        if text.strip().lower() in ["exit", "quit"]:
            print("VoxAgent: Goodbye!")
            tts.speak("Goodbye!")
            break

        response = llm.generate_response(text)

        print(f"\nVoxAgent: {response}")

        tts.speak(response)


if __name__ == "__main__":
    listen_and_transcribe()