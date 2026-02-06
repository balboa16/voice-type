"""Type text at the current cursor position using Windows API directly."""

import ctypes
import logging
import time

log = logging.getLogger("voice-type")

# Windows API constants
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
VK_CONTROL = 0x11
VK_V = 0x56
KEYEVENTF_KEYUP = 0x0002

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Fix 64-bit pointer truncation — ctypes defaults to c_int (32-bit)
kernel32.GlobalAlloc.restype = ctypes.c_void_p
kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
user32.SetClipboardData.restype = ctypes.c_void_p
user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]


def _send_ctrl_v():
    """Send Ctrl+V via keybd_event (simple, reliable)."""
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(VK_V, 0, 0, 0)
    user32.keybd_event(VK_V, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)


def _set_clipboard(text: str) -> bool:
    """Set clipboard text using Win32 API directly."""
    if not user32.OpenClipboard(0):
        log.error("OpenClipboard failed")
        return False
    try:
        user32.EmptyClipboard()
        data = text.encode("utf-16-le") + b"\x00\x00"
        h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        if not h:
            log.error("GlobalAlloc failed")
            return False
        p = kernel32.GlobalLock(h)
        if not p:
            log.error("GlobalLock failed")
            return False
        ctypes.memmove(p, data, len(data))
        kernel32.GlobalUnlock(h)
        user32.SetClipboardData(CF_UNICODETEXT, h)
        return True
    finally:
        user32.CloseClipboard()


def type_text(text: str):
    """Paste text at the current cursor position via clipboard + Ctrl+V."""
    if not text:
        return

    if not _set_clipboard(text):
        log.error("Failed to set clipboard")
        return

    time.sleep(0.05)
    _send_ctrl_v()
    log.info(f"Pasted: {text}")
