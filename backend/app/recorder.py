import sounddevice as sd
from scipy.io.wavfile import write


def record_audio(
    filename: str = "recording.wav",
    duration: int = 5,
    sample_rate: int = 16000,
    device: int = 1,
):
    print("Recording... Speak now!")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        device=device,
    )

    sd.wait()

    write(filename, sample_rate, audio)

    print(f"Recording saved: {filename}")