#!/usr/bin/env python3
"""Tests for the NW-flow hour count in fetch_case_700.py (run: python3 pipeline/test_case_700.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from fetch_case_700 import nw_hours, day_summary
import datetime as dt

assert nw_hours([290, 340, 289, 341, None, 315, None]) == (3, 5)   # bounds in, 289/341 out, gaps uncounted
assert nw_hours([]) == (0, 0)
assert nw_hours([None, None]) == (0, 0)

# Through day_summary: 06 MT 01-10 to 12 MT 01-11 is 31 hourly steps; one in-window gap, hours outside ignored
times = [f"2026-01-10T{h:02d}:00" for h in range(24)] + [f"2026-01-11T{h:02d}:00" for h in range(24)]
dirs = [300] * 48                                  # outside the window these must not count
for i in range(6, 24): dirs[i] = 200               # 01-10 06–23 MT: SW, 18 h
dirs[30] = None                                    # 01-11 06 MT missing
d = {"hourly": {"time": times, "temperature_700hPa": [-10.0] * 48, "wind_speed_700hPa": [20.0] * 48,
                "wind_direction_700hPa": dirs}}
s = day_summary(d, dt.date(2026, 1, 10))
assert (s["nw_h"], s["nw_n"]) == (12, 30), (s["nw_h"], s["nw_n"])   # 01-11 00–12 MT minus the gap
# Regression (PR 12 review): a full window is 31 hourly samples over a 30 h span, both ends included
d["hourly"]["wind_direction_700hPa"] = [300] * 48
s = day_summary(d, dt.date(2026, 1, 10))
assert (s["nw_h"], s["nw_n"]) == (31, 31), (s["nw_h"], s["nw_n"])
print("ok")
