"""What I put off comes back: finished at once, old after a few days."""
import datetime

import drawer_check as D

DAY = datetime.date(2027, 1, 10)


def test_a_line_whose_requests_are_all_finished_comes_back_at_once():
    items = D.waiting("- [w] 907 new head, then read it | waiting on: Aether\n- [ ] not mine here\n- [x] done 907\n")
    found = D.flags(items, {907: "MERGED"}, {}, DAY)
    assert len(found) == 1 and "finished" in found[0][0]


def test_one_still_open_is_left_alone_until_it_has_sat_too_long():
    seen = {}
    items = ["832 and 950 to land | waiting on: Aether"]
    states = {832: "MERGED", 950: "OPEN"}
    assert D.flags(items, states, seen, DAY) == []
    late = D.flags(items, states, seen, DAY + datetime.timedelta(days=3))
    assert "waiting 3 days" in late[0][0]


def test_dates_and_small_ask_numbers_are_not_read_as_requests():
    assert D._NUMBER.findall("His ask #8 (12-31) at 11:50 on 2027-01-01") == []


def test_a_line_that_carries_an_old_date_is_old_on_first_sight():
    assert D.written_on("dead hook (since 10-04)", DAY) == datetime.date(2026, 10, 4)
    assert D.written_on("no date, at 11:50", DAY) == DAY
