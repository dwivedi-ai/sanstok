"""The table of month starts and the first official day are from the source `national-calendar`."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from sanstok.writing import dates
from sanstok.writing.dates import Shaka, from_shaka, shaka

# month: (Gregorian month, day) of its first day; Chaitra begins a day earlier in a leap year
STARTS = {1: (3, 22), 2: (4, 21), 3: (5, 22), 4: (6, 22), 5: (7, 23), 6: (8, 23), 7: (9, 23), 8: (10, 23),
          9: (11, 22), 10: (12, 22), 11: (1, 21), 12: (2, 20)}


def test_first_official_day():
    assert shaka(date(1957, 3, 22)) == Shaka(1879, 1, 1)


@pytest.mark.parametrize("year", [1957, 1999, 2000, 2024, 2025, 2026, 2027, 2028, 2100])
def test_months_begin_on_their_fixed_days(year):
    leap = date(year, 12, 31).timetuple().tm_yday == 366
    for month, (m, d) in STARTS.items():
        start = date(year + (m < 3), m, d - (month == 1 and leap))
        assert shaka(start) == Shaka(year - 78, month, 1)
        assert shaka(start - timedelta(1)).month == (month - 2) % 12 + 1


def test_every_day_of_two_centuries_goes_there_and_back():
    day, before = date(1900, 1, 1), None
    while day < date(2100, 1, 1):
        found = shaka(day)
        assert from_shaka(found) == day
        assert before is None or (found.year, found.month, found.day) > before
        before, day = (found.year, found.month, found.day), day + timedelta(1)


def test_days_that_do_not_exist():
    for wrong in (Shaka(1948, 1, 31), Shaka(1948, 13, 1), Shaka(1948, 7, 31), Shaka(1948, 2, 0)):
        with pytest.raises(ValueError):
            from_shaka(wrong)
    assert from_shaka(Shaka(1946, 1, 31)) == date(2024, 4, 20)              # 2024 is a leap year


def test_wording():
    day = date(2026, 12, 24)
    assert dates.common_era(day).en == "Thursday, 24 December 2026 CE"
    assert dates.common_era(day).hi == "गुरुवार, २४ दिसम्बर २०२६ ई."
    assert dates.shaka_era(day).en == "3 Pausha 1948 Shaka (Indian national calendar)"
    assert dates.shaka_era(day).hi.startswith("३ पौष १९४८ शक")
    # pattern from the notes: २०२४ तमस्य वर्षस्य दिसम्बरमासस्य ... रविवासरे (22 December 2024)
    assert dates.in_sanskrit(date(2024, 12, 22)) == "२०२४ तमस्य वर्षस्य दिसम्बरमासस्य २२ दिनाङ्के रविवासरे"
