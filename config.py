"""Voice Type configuration."""

import os

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# Groq API settings
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = "whisper-large-v3"  # best quality, free on Groq

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
LANGUAGE = "ru"

# Hotkey for push-to-talk (hold to record, release to transcribe)
HOTKEY = "ctrl+shift"

# Log file path
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice-type.log")
