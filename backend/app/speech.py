import os
import sys
from pathlib import Path

# Locate NVIDIA DLL directories.
site_packages = Path(sys.prefix) / "Lib" / "site-packages"
nvidia_dir = site_packages / "nvidia"

dll_directories = [
    str(directory)
    for directory in nvidia_dir.glob("*/bin")
    if directory.is_dir()
]

# Add NVIDIA directories to the process PATH.
os.environ["PATH"] = (
    os.pathsep.join(dll_directories)
    + os.pathsep
    + os.environ.get("PATH", "")
)

# Keep Windows DLL directory handles alive.
dll_handles = [
    os.add_dll_directory(directory)
    for directory in dll_directories
]

from faster_whisper import WhisperModel


class SpeechToText:
    def __init__(self, model_size: str = "small"):
        self.model = WhisperModel(
            model_size,
            device="cuda",
            compute_type="float16",
        )

    def transcribe(self, audio_path: str) -> str:
        segments, _ = self.model.transcribe(
            audio_path,
            beam_size=1,
        )

        return " ".join(
            segment.text.strip()
            for segment in segments
        )
