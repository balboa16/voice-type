"""Speech-to-text transcription using Groq API (Whisper large-v3)."""

import io
import logging
import time
import wave

import config
import numpy as np
from groq import Groq

log = logging.getLogger("voice-type")


class Transcriber:
    """Sends audio to Groq API for transcription."""

    def __init__(self):
        if not config.GROQ_API_KEY:
            raise RuntimeError(
                "GROQ_API_KEY not set! Add it to voice-type/.env file.\n"
                "Get a free key at https://console.groq.com/keys"
            )
        self.client = Groq(api_key=config.GROQ_API_KEY)
        log.info(f"Groq API ready (model: {config.GROQ_MODEL})")

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe audio numpy array to text via Groq API."""
        if audio is None or len(audio) == 0:
            return ""

        min_duration = 0.5  # seconds
        if len(audio) / config.SAMPLE_RATE < min_duration:
            return ""

        # Convert float32 numpy array to WAV bytes in memory
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wf:
            wf.setnchannels(config.CHANNELS)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(config.SAMPLE_RATE)
            # Convert float32 [-1, 1] to int16
            audio_int16 = (audio * 32767).astype(np.int16)
            wf.writeframes(audio_int16.tobytes())
        wav_buffer.seek(0)

        t0 = time.perf_counter()
        transcription = self.client.audio.transcriptions.create(
            file=("audio.wav", wav_buffer),
            model=config.GROQ_MODEL,
            language=config.LANGUAGE,
            response_format="text",
        )
        result = transcription.strip()
        elapsed = time.perf_counter() - t0
        log.info(f"Transcribed in {elapsed:.1f}s: '{result}'")
        return result
