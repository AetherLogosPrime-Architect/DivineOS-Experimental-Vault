"""The operating system's own lock, taken without waiting: the one shape three places in the house need.

`his_words_bundle.py` and `suite_slot.py` each carry a copy of this call (Aletheia's hold on #686 and #736: never
judge a holder's age, let the system release it the instant the holding process ends). The rage room is the third,
so it lives here. The two older copies are migrated in a later, separate change.
"""

from __future__ import annotations

import subprocess
import sys
import time

from divineos.core import os_lock


def test_a_second_handle_cannot_take_a_lock_the_first_holds_and_can_once_it_is_released(tmp_path):
    path = tmp_path / "x.lock"
    with open(path, "a+b") as first, open(path, "a+b") as second:
        assert os_lock.try_lock(first) is True
        assert os_lock.try_lock(second) is False
        os_lock.unlock(first)
        assert os_lock.try_lock(second) is True
        os_lock.unlock(second)


def test_a_lock_held_by_another_process_is_busy_and_is_freed_the_moment_that_process_dies(tmp_path):
    path = tmp_path / "y.lock"
    holder = subprocess.Popen(
        [
            sys.executable,
            "-c",
            (
                "import time; from divineos.core import os_lock; "
                f"f = open({str(path)!r}, 'a+b'); assert os_lock.try_lock(f); print('held', flush=True); time.sleep(60)"
            ),
        ],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout.readline().strip() == "held"
        with open(path, "a+b") as mine:
            assert os_lock.try_lock(mine) is False, (
                "busy while the other process lives, however long it has held it"
            )
    finally:
        holder.kill()
        holder.wait(timeout=20)
    # Measured 2026-11-21 on this machine: with the project's launcher Python the real process ends about ten
    # milliseconds after the launcher the test killed, so the lock is takeable then, not at the same instant.
    # Waiting two seconds is generous for that lag and still tells a real system lock (freed within ms of the
    # process ending) from a lock file with an age (freed after minutes).
    with open(path, "a+b") as mine:
        end = time.time() + 2
        taken = os_lock.try_lock(mine)
        while not taken and time.time() < end:
            time.sleep(0.02)
            taken = os_lock.try_lock(mine)
        assert taken, "freed by the system when the holder ended, nobody judged its age"
        os_lock.unlock(mine)
