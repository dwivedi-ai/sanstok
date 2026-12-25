"""Dates in the Common Era and in the Indian national (Shaka) calendar.

The national calendar has a fixed rule, so it can be computed. A Vikrama date depends on the moon and
on the region, so the writer types it.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta

from ..contracts import Bi

_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

SHAKA_MONTHS = [
    Bi(hi="चैत्र", en="Chaitra"), Bi(hi="वैशाख", en="Vaishakha"), Bi(hi="ज्येष्ठ", en="Jyeshtha"),
    Bi(hi="आषाढ़", en="Ashadha"), Bi(hi="श्रावण", en="Shravana"), Bi(hi="भाद्रपद", en="Bhadrapada"),
    Bi(hi="आश्विन", en="Ashvina"), Bi(hi="कार्तिक", en="Kartika"), Bi(hi="मार्गशीर्ष", en="Margashirsha"),
    Bi(hi="पौष", en="Pausha"), Bi(hi="माघ", en="Magha"), Bi(hi="फाल्गुन", en="Phalguna"),
]
_MONTHS_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून",
              "जुलाई", "अगस्त", "सितम्बर", "अक्तूबर", "नवम्बर", "दिसम्बर"]
_MONTHS_SA = [*_MONTHS_HI[:1], "फरवरी", *_MONTHS_HI[2:]]     # Sanskrit is written without the dot under फ
_MONTHS_EN = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
_DAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_DAYS_HI = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
_DAYS_SA = ["सोमवासरे", "मङ्गलवासरे", "बुधवासरे", "गुरुवासरे", "शुक्रवासरे", "शनिवासरे", "रविवासरे"]


@dataclass(frozen=True)
class Shaka:
    year: int
    month: int                                     # 1 = Chaitra
    day: int


def shaka(day: date) -> Shaka:
    """1 Chaitra is 22 March, or 21 March in a leap year. Chaitra has 30 days (31 in a leap year), the next
    five months 31 each and the last six 30 each."""
    def new_year(y: int) -> date:
        return date(y, 3, 21 if calendar.isleap(y) else 22)

    start_year = day.year if day >= new_year(day.year) else day.year - 1
    if start_year < 79:
        raise ValueError("before the first Shaka year")
    left = (day - new_year(start_year)).days
    lengths = [31 if calendar.isleap(start_year) else 30, *[31] * 5, *[30] * 6]
    month = 0
    while left >= lengths[month]:
        left -= lengths[month]
        month += 1
    return Shaka(start_year - 78, month + 1, left + 1)


def from_shaka(s: Shaka) -> date:
    year = s.year + 78
    leap = calendar.isleap(year)
    lengths = [31 if leap else 30, *[31] * 5, *[30] * 6]
    if not 1 <= s.month <= 12 or not 1 <= s.day <= lengths[s.month - 1]:
        raise ValueError("no such day")
    return date(year, 3, 21 if leap else 22) + timedelta(sum(lengths[:s.month - 1]) + s.day - 1)


def deva_digits(n: int | str) -> str:
    return str(n).translate(_DIGITS)


def common_era(day: date) -> Bi:
    return Bi(
        hi=f"{_DAYS_HI[day.weekday()]}, {deva_digits(day.day)} {_MONTHS_HI[day.month - 1]} {deva_digits(day.year)} ई.",
        en=f"{_DAYS_EN[day.weekday()]}, {day.day} {_MONTHS_EN[day.month - 1]} {day.year} CE")


def shaka_era(day: date) -> Bi:
    s = shaka(day)
    month = SHAKA_MONTHS[s.month - 1]
    return Bi(
        hi=f"{deva_digits(s.day)} {month.hi} {deva_digits(s.year)} शक (भारत का राष्ट्रीय पंचांग)",
        en=f"{s.day} {month.en} {s.year} Shaka (Indian national calendar)")


def in_sanskrit(day: date) -> str:
    """Pattern: १९४७ तमस्य वर्षस्य ... अगस्टमासस्य १५ दिनाङ्के ... रविवासरे. See `sa-wiki-dates` in writing.yaml."""
    return (f"{deva_digits(day.year)} तमस्य वर्षस्य {_MONTHS_SA[day.month - 1]}मासस्य "
            f"{deva_digits(day.day)} दिनाङ्के {_DAYS_SA[day.weekday()]}")
