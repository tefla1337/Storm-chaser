#!/usr/bin/env python3
"""Checks for the Colorado single-run snow test (research/PLAN.md section 33). Invented data only; no network, no pytest.
Run: python3 pipeline/test_single_run_snow.py   (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "research"), str(HERE)]
import single_run_snow as s  # noqa: E402

D = dt.timedelta(days=1)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# --- the points behind the map's number
for c in s.SITES:
    p = s.points(c)
    check(abs(sum(w for *_, w in p) - 1) < 1e-9 and all(abs(la - s.am.SITES[c]["lat"]) < 0.25 and abs(lo - s.am.SITES[c]["lon"]) < 0.25 for la, lo, _ in p),
          f"{c}: weights add to 1 and every point is near the resort")

# --- a morning is hours 24k - 12 to 24k + 12 of its run, and the ratio is the average of a step's two ends
run = dt.date(2024, 12, 1)
t0 = dt.datetime.combine(run, dt.time())
water = {(run, "CO070"): np.zeros(s.END // s.STEP)}
water[run, "CO070"][2] = 0.5                 # hours 12 to 18: morning 1
water[run, "CO070"][5] = 0.3                 # hours 30 to 36: still morning 1
water[run, "CO070"][6] = 0.2                 # hours 36 to 42: morning 2
ratio = {("CO070", t0 + dt.timedelta(hours=6 * k)): (10.0 + k, 20.0) for k in range(s.END // s.STEP + 1)}
real, s.days = s.days, lambda season: [run]
runs, m = s.mornings(water, ratio, "CO070", 2024)
s.days = real
check(np.allclose(m[0, 0], [0.5 * 12.5 + 0.3 * 15.5, 16, 0.8]) and np.allclose(m[0, 1], [0.2 * 16.5, 4, 0.2]) and np.allclose(m[0, 2:], 0), "each step lands on its morning, at the average of its two ratios")
check(max(s.days(2024)) == dt.date(2025, 4, 14) and min(s.days(2024)) == dt.date(2024, 11, 13), "runs start the day before the first report and stop the day before the last")

# --- reports: a date is the morning of the report; estimated and blank ones are never a number
with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t) / "resort_daily_snow.csv"
    f.write_text("resort,date,snow_in,estimated\nCopper Mountain,2024-12-02,7,no\nCopper Mountain,2024-12-03,9,yes\nCopper Mountain,2024-12-04,,no\nWinter Park,2024-12-05,4,no\n")
    rep = s.reports(f, "CO070", [run])
check(rep[0, 0] == 7 and np.isnan(rep[0, 1:]).all(), "only the resort's own, unestimated number is read, on its own date")
x, y, ok = s.paired(m[:, :, 0], rep)
check(x[0, 1] == 0 and y[0, 0] == 7 and ok.sum() == 1, "a morning without a report is blank on both sides")

# --- the run picks the storms, never the report
a = np.zeros((2, 10))
a[0, 0], a[1, 5] = 3, 9
check(list(s.storms(a)) == [True, False], "a storm run is 3 inches by the run in mornings 1 to 5, not later")
gone = np.zeros((2, 10))
gone[0, 0] = np.nan
check(list(s.side(None, a, gone)[3]) == [True, False] and s.side(None, a, gone)[1][0, 0] == 0, "a storm run stays one when its big morning has no report, and that morning counts for neither side")
gone[0, :5] = np.nan
check(not s.side(None, a, gone)[3].any(), "a storm run with no report in five mornings is not counted as a perfect forecast")


# --- whole readings, invented
def winter(season, r, seed, noise=0.0, far=None):
    rng = np.random.default_rng(seed)
    runs = [dt.date(season, 11, 13) + i * D for i in range(153)]
    snow = np.round(rng.gamma(0.4, 5, 165), 1)
    run = np.stack([snow[i + 1:i + 11] for i in range(153)])
    rep = run * r * np.exp(rng.normal(0, noise, 165) if noise else np.zeros(165))[np.arange(153)[:, None] + np.arange(1, 11)]
    if far is not None:
        rep[:, 5:] = run[:, 5:] * far
    return runs, run, rep


def both(r1, r2, **k):
    late = k.pop("late", 1)
    return s.read({2024: s.side(*winter(2024, r1, 1, **k)), 2025: s.side(*winter(2025, r2, 2, **k))}, late, 500)


o = both(1.5, 1.5)
check(o["label"] == "Reads low" and o["factor"] == 1.5 and o["helps"] and o["far_ok"] and o["miss"][2024][1] < 1e-9, "a planted shortfall is found, sized and fixed")
check(both(0.6, 0.6)["label"] == "Reads high", "a planted excess reads high")
check(both(1.0, 1.0)["label"] == "Not decided", "a map that is right is never called low or high")
check(both(1.6, 1.04)["label"] == both(0.6, 0.97)["label"] == "Not decided", "one winter alone is not enough")
check(both(1.5, 1.5, far=0.9)["far_ok"] is False, "a factor that spoils mornings 6 to 10 stops at five days")
check(both(1.5, 1.5, far=1.24)["far_ok"] is False and both(1.5, 1.5, far=1.26)["far_ok"], "nearer past five days means nearer in inches")
check(both(1.5, 1.5, far=1.3)["far_ok"] and both(1.5, 1.5, far=1.3, late=0.9)["far_ok"] is False, "past five days our inches are first brought up to the map's")
check([both(x, x)["label"] for x in (1.09, 1.11, 1 / 1.09, 1 / 1.11)] == ["Not decided", "Reads low", "Not decided", "Reads high"], "the line is 1.10 either way")
check(abs(both(1.2, 1.8)["all"]["both"] - (1.2 * 1.8) ** 0.5) < 1e-9, "each winter counts half")
o = both(1.2, 2.4)
check(abs(o["miss"][2024][1] / o["miss"][2024][0] - 6) < 1e-6 and abs(o["square"][2024][1] / o["square"][2024][0] - 36) < 1e-6, "each winter is judged by the other winter's factor")
check(both(1.12, 2.4)["helps"] is False, "two winters too far apart for one factor: it does not help")
p, q = winter(2024, 1.5, 1), winter(2025, 1.5, 2)
swap = s.read({2024: s.side(p[0], p[2], p[1]), 2025: s.side(q[0], q[2], q[1])}, 1, 500)
check(abs(swap["all"]["both"] * both(1.5, 1.5)["all"]["both"] - 1) < 1e-9, "swapping the sides turns R over")
w = s.draws(p[0], 50, np.random.default_rng(0))
check(all(len({tuple(w[:, i]) for i in range(k, min(k + 10, 153))}) == 1 for k in range(0, 153, 10)), "a block's runs are drawn together")

# --- dates: a report filed a day off is caught
runs, run, rep = winter(2024, 1.3, 3, noise=0.3)
check(np.argmax(s.date_check(run, rep, runs)) == 1, "reports on their own date match best there")
late = np.full_like(rep, np.nan)
late[1:] = rep[:-1]
check(np.argmax(s.date_check(run, late, runs)) == 2, "reports filed a day late are caught")

check(s.gate(run, rep, runs) is None and s.gate(run, late, runs) == "Dates do not match", "a resort with its dates off is not read")
few = np.where(np.arange(10)[None] + np.arange(153)[:, None] < 59, rep, np.nan)
check(s.gate(run, few, runs) == "Too thin", "59 reported mornings are too thin")
one = run * (np.arange(153)[:, None] < 45)
check(s.gate(one, one, runs) == "Too thin", "storm runs in under six blocks are too thin")

# --- the reading refuses to run before the review
try:
    s.main(["score", "x", "y"])
    check(False, "score needs --reviewed")
except SystemExit as e:
    check(e.code == 2, "score needs --reviewed")
print("all passed")
