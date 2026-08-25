from __future__ import annotations

import errno
import os
from pathlib import Path
from typing import BinaryIO


class StateFileOwnershipError(RuntimeError):
    """Raised when another Task Cockpit server owns the requested state file."""


class StateFileOwnership:
    """One local server lease for a state file, backed by an OS file lock."""

    def __init__(self, state_path: str | Path):
        self.state_path = Path(state_path).expanduser().resolve()
        self.lock_path = self.state_path.with_name(self.state_path.name + ".lock")
        self._handle: BinaryIO | None = None

    def acquire(self) -> "StateFileOwnership":
        if self._handle is not None:
            return self
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        handle = self.lock_path.open("a+b")
        try:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\\0")
                handle.flush()
            self._lock_nonblocking(handle)
        except OSError as exc:
            handle.close()
            if exc.errno in {errno.EACCES, errno.EAGAIN} or getattr(exc, "winerror", None) in {32, 33}:
                raise StateFileOwnershipError(
                    f"state file is already owned by another Task Cockpit server process: {self.state_path}. "
                    "Stop that server or choose a different --data file. The operating system releases this "
                    "lock when its process exits; do not delete the .lock sidecar while a server may be running."
                ) from None
            raise
        self._handle = handle
        return self

    def release(self) -> None:
        if self._handle is None:
            return
        handle, self._handle = self._handle, None
        try:
            self._unlock(handle)
        finally:
            handle.close()

    def __enter__(self) -> "StateFileOwnership":
        return self.acquire()

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.release()

    @staticmethod
    def _lock_nonblocking(handle: BinaryIO) -> None:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            return
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)

    @staticmethod
    def _unlock(handle: BinaryIO) -> None:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            return
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
