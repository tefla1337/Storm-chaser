#!/usr/bin/env python3
"""Checks for research/nws_peak_grade.py (research/PLAN.md section 97). Invented numbers only; no network, no pytest.
Run: python3 pipeline/test_nws_peak_grade.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import gzip
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import nws_peak_grade as g  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- which issue, which halves ----------
HEAD = "office,peak,elev_ft,issued_utc,end_local,end_utc,hours,snow,snow_low,snow_high,water,water_low,water_high".split(",")
M = dt.date(2024, 1, 10)


def row(issued, end, hours, snow, low="", high="", peak="ALTA"):
    return dict(zip(HEAD, ["SLC", peak, "9800", issued, end, "", hours, snow, low, high, "", "", ""]))


ROWS = [
    # 3:00 am Jan 9 (10z): both halves of the day to the Jan 10 report, and of the next
    row("2024-01-09T10:00Z", "2024-01-09 17", 12, 2.0, 1.0, 4.0), row("2024-01-09T10:00Z", "2024-01-10 05", 12, 3.0, 2.0, 6.0),
    row("2024-01-09T10:00Z", "2024-01-10 17", 12, "", 1.0, 2.0), row("2024-01-09T10:00Z", "2024-01-10 11", 6, 0.5), row("2024-01-09T10:00Z", "2024-01-10 17", 6, 0.7),
    row("2024-01-09T10:00Z", "2024-01-11 05", 12, 1.0),
    # an older one the same night, and one after 5 am, both to be passed over
    row("2024-01-09T05:00Z", "2024-01-09 17", 12, 9.0), row("2024-01-09T05:00Z", "2024-01-10 05", 12, 9.0),
    row("2024-01-09T12:30Z", "2024-01-09 17", 12, 8.0), row("2024-01-09T12:30Z", "2024-01-10 05", 12, 8.0),
    # the afternoon before: too old to stand in
    row("2024-01-19T21:00Z", "2024-01-20 17", 12, 5.0), row("2024-01-19T21:00Z", "2024-01-21 05", 12, 5.0),
]
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "SLC.csv.gz"
    with gzip.open(f, "wt", newline="") as h:
        w = csv.DictWriter(h, HEAD, lineterminator="\n")
        w.writeheader()
        w.writerows(ROWS)
    runs = g.products(f, {"ALTA"})["ALTA"]
check(tuple(g.said(runs, M, 1)) == (5.0, 3.0, 10.0), "the newest issue before 5 am, day and night added, their ends too")
two = g.said(runs, M + g.D1, 2)
check(abs(two[0] - 2.2) < 1e-9 and np.isnan(two[1]), "two mornings out: a half without a 12 hour number is its two 6 hour ones, and then has no ends")
check(g.said(runs, dt.date(2024, 1, 21), 1) is None, "yesterday afternoon's issue doesn't stand in for a missing one")
check(g.said(runs, dt.date(2024, 1, 12), 2) is None, "a half that isn't there gives no number")
check(not g.ends_count("BOU", dt.date(2022, 12, 14)) and g.ends_count("BOU", dt.date(2022, 12, 15)) and not g.ends_count("RIW", dt.date(2023, 12, 10)) and g.ends_count("RIW", dt.date(2023, 12, 11))
      and not g.ends_count("SLC", dt.date(2024, 1, 1)) and not g.ends_count("BOU", dt.date(2025, 10, 9)), "ends only from issues whose ends belong to their forecast")

# ---------- the readings ----------
rng = np.random.default_rng(3)
n = 1200
win = np.repeat([2022, 2023, 2024, 2025], n // 4)
block = win * 100 + np.tile(np.arange(n // 4) // 20, 4)
place = np.tile(["STORM", "CLN", "JHRV"], n // 3)
base = rng.gamma(2., 2., n)
S, W = base * np.exp(rng.normal(0, .3, n)), base * np.exp(rng.normal(0, .3, n))


def made(S, W, r):
    return g.Rows(place, win, block, S, W, S, (S + W) / 2, r, W * .5, W * 1.5)


w = g.redraws(block, 300)
near = S + rng.normal(0, .2, n)
good, bad, high = made(S, W, base), made(S, W, near), made(S, S * 3, near)
check((w.sum(1) == n).all(), "each redraw keeps the number of mornings")
check(g.word(g.closer(good, good.SW, good.S, w)) == "TAKE THEM IN", "two forecasts that miss apart: the average is taken")
check(g.word(g.closer(bad, bad.SW, bad.S, w)) == "LEAVE THEM OUT", "when ours is right, theirs stay out")
check(g.word(g.closer(high, high.SW, high.S, w)) == "LEAVE THEM OUT", "a number three times too high stays out")
low = made(base * .5, base * 1.5, base + rng.normal(0, .05, n))
c = g.closer(low, low.SW, low.S, w)
check(c["change"] < -.9 and c["even"] > -.5 * abs(c["change"]), "a gain that is only the level shrinks when the levels are evened")
c = {"range": (-.1, -.01), "change": -.05, "ahead": 3, "winters": 4, "even": -.02, "right": (.5, .5)}
check([g.word(c | x) for x in ({}, {"range": (-.1, .01)}, {"change": -.02}, {"ahead": 2}, {"even": .01}, {"right": (.47, .5)}, {"change": .05, "range": (.01, .1)})]
      == ["TAKE THEM IN", "A LEAN", "NO CHANGE", "NO CHANGE", "NO CHANGE", "NO CHANGE", "LEAVE THEM OUT"], "each mark can turn it down by itself")

# a flag has to beat mornings with the same inches from us
S = np.tile([3., 5.], n // 2)
W = np.where((S == 5) & (np.arange(n) % 4 == 1), 7., 4.)
r = np.where((S == 5) & (rng.random(n) < .5), 7., 2.)
f = g.flag(made(S, W, r), w)
check(f["yes"][0] / f["yes"][1] > .4 > .3 > f["no"][0] / f["no"][1] and f["word"] == "NOT A REASON BY ITSELF", "sitting at the top of our 3 to 5 inches isn't a reason")
f = g.flag(made(S, W, np.where(W > 6, 7., 2.)), w)
check(f["word"] == "A REASON TO GO UP" and f["diff"] == 1, "6 inches that come only when they say so is")
check(g.flag(made(S, np.where(np.arange(n) < 40, W, 4.), r), w)["word"] == "TOO FEW", "under 20 such mornings: too few")

Rs = {"A": good, "B": good}
p = g.page(Rs)
check("TAKE THEM IN" in p and "nan" not in p.split("## 4.")[0], "the page prints whole")
check(g.settle("@X@" + "@N@" * 5, "X", "less") == "lessNNNNN" and g.settle("@X@@X@" + "@N@" * 4, "X", "less") == "XXNNNN" and g.settle("@X@@N@", "X", "less") == "XN" and "@" not in p, "one pass alone of the six is told as less")
have = {"CLN": {M: 7.}}
check(g.there(have) == {"CLN": {M: 0.}} and have["CLN"][M] == 7., "before the read an amount is taken out")
x = subprocess.run([sys.executable, str(ROOT / "research/nws_peak_grade.py"), "read", "a", "b", "c"], capture_output=True, text=True)
check(x.returncode and "reviewed" in x.stderr, "read refuses without --reviewed")
print("all checks passed")
