import os
import subprocess
from app.config import FFMPEG_BIN


def convert_to_wav(input_path: str) -> str:
    """
    Converts any audio format (mp3/m4a/aac/wav) into 16kHz mono WAV.
    Required for Whisper processing.
    """
    output_path = input_path.rsplit(".", 1)[0] + ".wav"

    command = [
        FFMPEG_BIN,
        "-i", input_path,
        "-ac", "1",            # mono
        "-ar", "16000",        # 16kHz
        output_path
    ]

    subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if not os.path.exists(output_path):
        raise RuntimeError(f"WAV conversion failed for: {input_path}")

    return output_path


def chunk_audio(file_path: str, chunk_length: int = 30):
    """
    Splits WAV audio into 30-sec chunks for Whisper transcription.
    """
    base_dir = os.path.dirname(file_path)
    filename = os.path.basename(file_path).split(".")[0]

    output_pattern = os.path.join(base_dir, f"{filename}_chunk_%03d.wav")

    command = [
        FFMPEG_BIN,
        "-hide_banner",
        "-loglevel", "error",
        "-i", file_path,
        "-f", "segment",
        "-segment_time", str(chunk_length),
        "-reset_timestamps", "1",
        output_pattern
    ]

    subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    chunks = [
        os.path.join(base_dir, f)
        for f in os.listdir(base_dir)
        if f.startswith(f"{filename}_chunk_") and f.endswith(".wav")
    ]

    if not chunks:
        raise RuntimeError("Chunking failed — no output files created.")

    return sorted(chunks)
