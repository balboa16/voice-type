"""Voice Type — system-wide voice-to-text dictation for Windows.

Usage:
    pythonw main.py   (no console window, tray only)
    python main.py    (with console for debugging)

Hold Ctrl+Shift to record, release to transcribe and paste.
"""

import sys
import threading
import time

import config
import keyboard
import logger

logger.setup()
log = logger.log

from recorder import AudioRecorder
from transcriber import Transcriber
from tray import TrayApp
from typer import type_text


def main():
    log.info("Voice Type starting...")
    log.info(
        f"Hotkey: {config.HOTKEY} | Groq API ({config.GROQ_MODEL}) | Lang: {config.LANGUAGE}"
    )

    recorder = AudioRecorder()

    log.info("Connecting to Groq API...")
    transcriber = Transcriber()

    shutdown_event = threading.Event()

    def on_quit():
        log.info("Shutting down...")
        shutdown_event.set()

    # Start tray
    tray = TrayApp(on_quit=on_quit)
    tray.run_in_thread()
    time.sleep(0.5)
    log.info("Ready! Tray icon active.")

    # Hotkey handling — track all parts of the combo (e.g. ctrl+shift)
    hotkey_parts = [k.strip() for k in config.HOTKEY.lower().split("+")]
    is_recording = False
    processing = False

    def all_keys_pressed() -> bool:
        return all(keyboard.is_pressed(k) for k in hotkey_parts)

    def on_key_event(event):
        nonlocal is_recording, processing
        if processing:
            return

        if all_keys_pressed() and not is_recording:
            is_recording = True
            tray.set_recording(True)
            recorder.start()
        elif not all_keys_pressed() and is_recording:
            is_recording = False
            audio = recorder.stop()
            tray.set_processing()
            processing = True

            def process():
                nonlocal processing
                try:
                    text = transcriber.transcribe(audio)
                    if text:
                        type_text(text)
                except Exception as e:
                    log.error(f"Transcription error: {e}")
                finally:
                    processing = False
                    tray.set_idle()

            threading.Thread(target=process, daemon=True).start()

    keyboard.hook(on_key_event)

    try:
        shutdown_event.wait()
    except KeyboardInterrupt:
        pass

    log.info("Bye!")
    sys.exit(0)


if __name__ == "__main__":
    main()
