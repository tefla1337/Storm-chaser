#!/usr/bin/env python3
"""Tests for alta_snowbird.py (research/PLAN.md section 13). Invented data only."""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import alta_snowbird as m  # noqa: E402

fails = 0


def check(ok, what):
    global fails
    print("ok  " if ok else "FAIL", what)
    fails += not ok


D = dt.date
# storms: consecutive mornings averaging 1"+; a dry morning splits; Alta's bad week and off-season are out
alta = {D(2022, 1, 1): 4, D(2022, 1, 2): 2, D(2022, 1, 3): 0, D(2022, 1, 4): 5, D(2021, 2, 14): 9, D(2022, 5, 1): 9}
bird = {D(2022, 1, 1): 6, D(2022, 1, 2): 0, D(2022, 1, 3): 1, D(2022, 1, 4): 0, D(2021, 2, 14): 9, D(2022, 5, 1): 9}
rows = m.build(alta, bird)
check([r["storm"].day for r in rows] == [1, 1, 4], "storm runs, bad week and off-season dropped")
check([m.missed(r) for r in rows] == [False, False, True], "0 against 5 is a missed report, 0 against 2 is not")
check(m.build(alta, bird, {(2022, 1)}) == [], "a dropped month is out")

# a real difference: 4"+ average, 4"+ apart, a quarter of the average
check(m.real(10, 14) and not m.real(10, 13) and not m.real(30, 35) and not m.real(1, 6), "real difference rule")

# slipped month: Snowbird filed a day late
a = {D(2022, 1, d): (d * 7) % 11 for d in range(1, 31)}
check(m.slipped_months(a, {d + m.D1: v for d, v in a.items()}) == {(2022, 1): 1}, "a month filed a day late is caught")
check(m.slipped_months(a, dict(a)) == {}, "an aligned month is kept")

# direction edges, wrap through north
check(m.between(350, 320, 40) and m.between(10, 320, 40) and not m.between(40, 320, 40) and not m.between(319, 320, 40), "north wraps")

# wind: a front is SW in the first 6 h and NW in the last 6 h of the 24 h to 11Z
end = dt.datetime(2022, 1, 5, 11, tzinfo=dt.timezone.utc)
l0 = {end - dt.timedelta(hours=i): (-8.0, 25.0, 300 if i < 12 else 220) for i in range(24)}
one = m.add_wind([{"day": D(2022, 1, 5), "season": 2021, "a": 5, "s": 5, "storm": 1}], l0)
check(len(one) == 1 and one[0]["front"] and one[0]["ws"] == 25, "front day found, mean speed kept")


# planted effect: Snowbird reads 0.8 of Alta always, and 1.5x that in north flow
def plant(boost):
    out = []
    for y in m.WIND_SEASONS:
        for i in range(40):
            north = i % 3 == 0
            al = 4 + (i * 5) % 7
            out.append({"day": D(y, 12, 1) + i * 2 * m.D1, "season": y, "storm": (y, i), "a": al, "s": al * 0.8 * (boost if north else 1) * (0.9 + 0.05 * (i % 5)),
                        "wd": 350 if north else 220, "t": -8 - i % 2, "ws": 15 + 10 * (i % 2), "front": False})
    return out


for boost, want in ((1.5, "shown"), (1.0, "not shown")):
    rs = plant(boost)
    w = [{**r, "in_kind": {k: f(r) for k, f in m.KINDS.items()}} for r in rs]
    got = m.judge(rs, w, "N (320-40)", 400)
    check(got["outcome"] == want and abs(got["index"] - boost) < 0.06, f"planted x{boost}: {want}")
rs = plant(1.5)
w = [{**r, "s": r["a"], "in_kind": {k: f(r) for k, f in m.KINDS.items()}} for r in rs]
check(m.judge(rs, w, "N (320-40)", 400)["outcome"] == "lead", "water that does not agree holds a result at 'lead'")
sys.exit(1 if fails else 0)
