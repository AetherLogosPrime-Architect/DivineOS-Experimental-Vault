import datetime

import standing_holds as s

LOG = """HOLD: #5 at aaaaaaaaa0 (first)
HOLD: #5 at aaaaaaaaa0. — Aletheia Sophia Risner, 2026-12-20
HOLD: #6 at bbbbbbbbb0. — Aletheia Sophia Risner, 2026-12-30
HOLD: #7 at ccccccccc0. — Aletheia Sophia Risner, 2026-12-01
CONFIRMS: #7 at ddddddddd0
"""


def test_only_open_jobs_still_held_are_listed_oldest_first():
    today = datetime.date(2026, 12, 31)
    assert s.standing(LOG, {5, 6, 7}, today) == [(5, 11), (6, 1)]
    assert s.standing(LOG, {6}, today) == [(6, 1)]


def test_a_later_yes_ends_the_hold():
    assert s.last_verdicts(LOG)[7][0] == "CONFIRMS"
