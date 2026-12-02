"""Process locks for the Windows shared state and Linux companion state."""

from __future__ import annotations

import ctypes
import os
import sys
import threading
import time
from pathlib import Path
from contextlib import contextmanager
from ctypes import wintypes


_WAIT_OBJECT_0 = 0
_WAIT_ABANDONED = 0x80
_WAIT_TIMEOUT = 0x102
_MUTEX_NAME = "Local\\HotspotsFinder.RhinoSpotterSyncState.v1"


def linux_state_dir() -> Path:
    setting = os.environ.get("XDG_STATE_HOME")
    base = Path(setting) if setting else Path()
    if not base.is_absolute():
        base = Path.home() / ".local" / "state"
    return base / "HotspotsFinder"


_held_locks = threading.local()


@contextmanager
def linux_file_lock(path: Path, timeout_ms: int = 30_000):
    import fcntl

    path = path.absolute()
    if getattr(_held_locks, "pid", None) != os.getpid():
        _held_locks.pid = os.getpid()
        _held_locks.paths = set()
    held = _held_locks.paths
    if path in held:
        yield
        return

    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        deadline = time.monotonic() + max(0, timeout_ms) / 1000
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Timed out waiting for Community Deposits state lock.") from None
                time.sleep(min(remaining, 0.05))
        held.add(path)
        try:
            yield
        finally:
            held.remove(path)
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


@contextmanager
def sync_state_mutex(timeout_ms: int = 30_000):
    if sys.platform == "linux":
        with linux_file_lock(linux_state_dir() / "rhinospotter_sync_state.lock", timeout_ms):
            yield
        return
    if os.name != "nt":
        raise OSError("The shared RhinoSpotter sync-state mutex requires Windows.")
    kernel = ctypes.WinDLL("Kernel32.dll", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.ReleaseMutex.argtypes = [wintypes.HANDLE]
    kernel.ReleaseMutex.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    handle = kernel.CreateMutexW(None, False, _MUTEX_NAME)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    owned = False
    try:
        result = kernel.WaitForSingleObject(handle, max(0, int(timeout_ms)))
        if result == _WAIT_TIMEOUT:
            raise TimeoutError("Timed out waiting for RhinoSpotter sync state lock.")
        if result not in (_WAIT_OBJECT_0, _WAIT_ABANDONED):
            raise ctypes.WinError(ctypes.get_last_error())
        owned = True
        yield
    finally:
        try:
            if owned and not kernel.ReleaseMutex(handle):
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            if not kernel.CloseHandle(handle):
                raise ctypes.WinError(ctypes.get_last_error())
