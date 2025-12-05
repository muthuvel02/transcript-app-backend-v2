import time
import requests
import os
from app.config import GROQ_API_KEY

GROQ_WHISPER_URL = "https://api.groq.com/openai/v1/audio/transcriptions"


def transcribe_chunk(chunk_path: str, retries=5) -> str:
    """
    Sends one chunk to Groq Whisper with automatic retry.
    Skips empty or zero-duration audio files.
    """

    # Skip empty files (0 bytes)
    if os.path.getsize(chunk_path) == 0:
        print(f"Skipping empty chunk: {chunk_path}")
        return ""

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}

    files = {
        "file": (os.path.basename(chunk_path), open(chunk_path, "rb")),
        "model": (None, "whisper-large-v3"),
        "response_format": (None, "text")
    }

    for attempt in range(retries):

        response = requests.post(GROQ_WHISPER_URL, headers=headers, files=files)

        if response.status_code == 200:
            return response.text.strip()

        if response.status_code == 429:  # rate limit
            print("Rate limit hit. Waiting 3 seconds…")
            time.sleep(3)
            continue

        if "file is empty" in response.text:
            print(f"Skipping empty chunk (Whisper rejected it): {chunk_path}")
            return ""

        raise RuntimeError(f"Groq API error: {response.text}")

    raise RuntimeError("Failed after multiple retries.")
