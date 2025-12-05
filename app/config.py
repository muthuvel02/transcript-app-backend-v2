import os
from dotenv import load_dotenv

load_dotenv()


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MYSQL_URL = os.getenv("MYSQL_URL")

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # app/config.py
PROJECT_ROOT = os.path.dirname(BASE_DIR)                      # transcript-backend/

# Upload folder (from .env OR default)
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", os.path.join(PROJECT_ROOT, "storage", "audio"))

# Transcript output folder
TRANSCRIPT_FOLDER = os.path.join(PROJECT_ROOT, "storage", "transcripts")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TRANSCRIPT_FOLDER, exist_ok=True)

# PORTABLE FFMPEG AUTO-DETECT

possible_ffmpeg_paths = [
    os.path.join(PROJECT_ROOT, "ffmpeg-8.0.1-essentials_build", "bin", "ffmpeg.exe"),
    os.path.join(PROJECT_ROOT, "ffmpeg", "bin", "ffmpeg.exe"),
    os.path.join(PROJECT_ROOT, "ffmpeg-8.0.1-full_build", "bin", "ffmpeg.exe"),
]

FFMPEG_BIN = None

for path in possible_ffmpeg_paths:
    if os.path.exists(path):
        FFMPEG_BIN = path
        break

if not FFMPEG_BIN:
    raise FileNotFoundError(
        "❌ FFmpeg not found in project root.\n\n"
        "Make sure you extracted the folder correctly into transcript-backend.\n"
        "Expected something like:\n"
        "  transcript-backend/ffmpeg-8.0.1-essentials_build/bin/ffmpeg.exe\n"
    )
