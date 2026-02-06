"""Logging setup — writes to file so pythonw.exe works without a console."""

import logging
import sys

import config


def setup():
    """Configure logging to file + console (if available)."""
    handlers = [logging.FileHandler(config.LOG_FILE, encoding="utf-8")]

    # Add console handler only if stdout is available (python.exe, not pythonw.exe)
    if sys.stdout is not None:
        handlers.append(logging.StreamHandler(sys.stdout))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
    )


log = logging.getLogger("voice-type")
