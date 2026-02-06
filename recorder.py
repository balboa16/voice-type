"""Audio recorder using sounddevice."""

import logging
import threading

import config
import numpy as np
import sounddevice as sd

log = logging.getLogger("voice-type")


class AudioRecorder:
    """Records audio from the microphone into a buffer."""

    def __init__(self):
        self._buffer: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._lock = threading.Lock()
        self._recording = False

    @property
    def is_recording(self) -> bool:
        return self._recording

    def _callback(self, indata: np.ndarray, frames: int, time_info, status):
        if status:
            log.warning(f"Audio: {status}")
        with self._lock:
            self._buffer.append(indata.copy())

    def start(self):
        """Start recording audio from the default microphone."""
        if self._recording:
            return
        with self._lock:
            self._buffer.clear()
        self._stream = sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=config.CHANNELS,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()
        self._recording = True
        log.info("Recording started")

    def stop(self) -> np.ndarray | None:
        """Stop recording and return audio as a numpy array."""
        if not self._recording:
            return None
        self._stream.stop()
        self._stream.close()
        self._stream = None
        self._recording = False
        with self._lock:
            if not self._buffer:
                return None
            audio = np.concatenate(self._buffer, axis=0).flatten()
            self._buffer.clear()
        duration = len(audio) / config.SAMPLE_RATE
        log.info(f"Recording stopped ({duration:.1f}s)")
        return audio
