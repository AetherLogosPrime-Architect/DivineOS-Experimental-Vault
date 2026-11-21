"""The operating system's own lock, taken without waiting.

Nobody ever judges whether a holder is dead or slow: the system releases the lock the instant the holding process
ends, however it ends, and a holder that is merely slow keeps it (Aletheia's hold on #686 and #736, 2026-10-28). A
lock file with an age had both defects: a check and then a write with a gap between them, and a slow job presumed
dead and run twice beside itself. Third copy of the same call (`his_words_bundle.py`, `suite_slot.py`), so it lives
here; migrating those two is a separate change.
"""

from __future__ import annotations

import errno
import sys

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl

_BUSY_ERRNOS = {errno.EACCES, errno.EAGAIN, errno.EDEADLK}


def try_lock(fh) -> bool:
    """Take the lock on the open file without waiting. False if someone else holds it."""
    try:
        if sys.platform == "win32":
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        # Only "someone else holds it" means busy; a read-only folder or a bad handle never clears.
        if exc.errno in _BUSY_ERRNOS:
            return False
        raise
    return True


def unlock(fh) -> None:
    if sys.platform == "win32":
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
