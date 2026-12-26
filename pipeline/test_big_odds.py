#!/usr/bin/env python3
"""Checks for the test of our odds of a big storm at Alta and Jackson (research/PLAN.md section 46). Invented data only; no network, no pytest.
Run: python3 pipeline/test_big_odds.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import gzip
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import big_odds as k  # noqa: E402

o, bs, po = k.o, k.bs, k.po


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


g = np.random.default_rng(2)

# ---------- the odds are the brief's own ----------
start, first = g.uniform(5.5, 45, 400), g.integers(4, 9, 400)
lo, ml, hi = k.spread(start, first)
p = k.chances(start, first)
same = all((lo[i], hi[i]) == tuple(bs.half_up(ml[i] * x) for x in bs.start_shares(int(ml[i]), int(first[i]))) and all(abs(p[i, j] - bs.chance(t, lo[i], ml[i], hi[i])) < 1e-9 for j, t in enumerate(k.LINES)) for i in range(400))
check(same, "ranges and chances match band_score's, call by call")
check(k.spread(np.array([3.]), np.array([5]))[1][0] == 3 and k.chances(np.array([3.]), np.array([5]))[0, 0] == .05, "a start under 6\" still gets odds")
check(np.allclose(k.lean(np.array([-30, -20, -11, -4, 5.]), -.05), np.exp([.45, .45, 0, -.35, -.35])), "the lean turns at -11 C and is flat past -20 and -4")

# ---------- older water to report mornings ----------
six = np.zeros((5, len(po.ENDS)))
six[:, po.ENDS.index(84)] = 6                                                     # hours 78 to 84; Alta's day starts at 83 (morning 4), Jackson's at 90
check(np.allclose(k.by_day("CLN", six)[0], [1, 0, 0, 0, 0, 0]) and k.by_day("JHRV", six).sum() == 0, "a total that straddles two report days counts by its hours")
six[:, po.ENDS.index(96)] = 1
t, wind = np.full((5, len(k.HOURS)), 262.), np.full((5, len(k.HOURS)), 10.)
a, b, c = o.RATIO["ecmwf", "CLN"]
inches, wet, warm = k.snow("CLN", six, t, wind)
check(np.allclose(inches[:, 0], 2 * (a + b * 262 + c * 10)) and np.allclose(warm[:, 0] / wet[:, 0], o.CREST["ecmwf", "CLN"][0] + o.CREST["ecmwf", "CLN"][1] * 262 - 273.15), "Utah's ratio and the storm's temperature come from the run's own layer")
t2 = t.copy()
t2[:, k.HOURS.index(96):] = 252
check((k.snow("CLN", six, t2, wind)[0][:, 0] > inches[:, 0]).all(), "colder air makes more snow of the same water")
check(k.wet("CLN", six) and not k.wet("CLN", six * .02), "runs too dry for any call are not fetched")

# ---------- reports ----------
day = dt.date(2010, 1, 5)
call = k.Call("CLN", day, 4, 2, 2009, -10., 10., 10., 11., None)
have = {day + dt.timedelta(days=4): 7.}
check([x.y for x in k.reported([call], have)] == [7.] and not k.reported([call._replace(season=2021)], have) and not k.reported([call._replace(place="JHRV")], have), "a day Alta's older file doesn't list had no snow; any other gap drops the call")
check([len(k.asked([call._replace(now=v)])) for v in (5.4, 5.5)] == [0, 1], "a call is 6\"+ in whole inches")

# ---------- fitting ----------


def made(n, seasons, by, up, place):
    out, r = [], np.random.default_rng(len(place) + n)
    for i in range(n):
        s = int(r.choice(seasons))
        temp, mid = r.uniform(-18, -4), r.uniform(6, 25)
        out.append(k.Call(place, dt.date(s, 12, 1) + dt.timedelta(days=int(r.integers(0, 100))), int(r.integers(4, 9)), 2, s, temp, mid, mid, mid, float(up * mid * k.lean(temp, by) * np.exp(.6 * r.standard_normal()))))
    return out


hides, k.HIDDEN = k.HIDDEN, dict.fromkeys(o.PLACES, 0.)      # the calls made up here hide nothing
sets = [k.Set({c: made(n, w, -.05, 1.3, c) for c in o.PLACES}, 200) for n, w in ((2500, range(2004, 2012)), (1800, range(2020, 2026)))]
came = [{c: k.fell(v) for c, v in s.calls.items()} for s in sets]
got, how = k.answer(*sets, *came, {c: np.array([x.y for x in v]) for c, v in sets[1].calls.items()})
check(abs(how["lean"] + .05) <= .02 and all(1.15 <= x <= 1.45 for v in (how["raises"], *how["live"].values()) for x in (v.values() if v is how["raises"] else [v["a lean"]])), "a true lean and level are found, and the level that would go live")
check(all(v["real"][1][0] > 0 and v["short"][0] > .03 for v in got.values()), "and shown on winters left out, with the shortfall that made them")
check(all(v["pick"] == "a lean" for v in got.values()), "it is put forward over a raise alone and a chart that is only today's start")
f = k.left_out(sets[0].tables, came[0], sets[0].season)
odd = {c: np.where((sets[0].season[c] == 2005)[:, None], 1 - v, v) for c, v in came[0].items()}
check(k.left_out(sets[0].tables, odd, sets[0].season)[1][2005] == f[1][2005], "a winter's own reports never reach its own fit")

flat = [k.Set({c: made(n, w, 0, 1., c) for c in o.PLACES}, 200) for n, w in ((2500, range(2004, 2012)), (1800, range(2020, 2026)))]
got, how = k.answer(*flat, *({c: k.fell(v) for c, v in s.calls.items()} for s in flat), {c: np.array([x.y for x in v]) for c, v in flat[1].calls.items()})
check(abs(how["lean"]) <= .02 and {c: v["pick"] for c, v in got.items()} == {"CLN": "nothing", "JHRV": "the chart"}, "honest odds are left alone; the chart's start may stand in at Jackson if it does no worse")
k.HIDDEN = hides

# ---------- the readings ----------
check([k.luck(*v) for v in ((.08, (.02, .14)), (.02, (.001, .04)), (.01, (-.02, .04)), (.06, (-.01, .12)))] == ["More than luck", "No shortfall worth acting on", "No shortfall worth acting on", "Not settled"], "what counts as more than luck")
a = np.zeros((6, 3)), np.array([[1, 0, 0]] * 3 + [[0, 0, 0]] * 3), k.Whole(np.array([2004] * 3 + [2005] * 3), 500)
check(k.gap(*a) == (.5, (0, 1)) and np.allclose(k.shortfall(*a, "JHRV")[0], .55), "whole winters are redrawn: two winters apart leave everything open; what five members hide is put back")
ok, no = (True, [], {}), (False, ["x"], {})
v = dict(short=(.08, (.02, .14)), marks={"a raise": ok, "a lean": ok, "the chart": ok}, real=(.1, (.05, .2)), over_raise=(.02, (.01, .03)), over_chart=(.01, (-.01, .02)))
check(k.pick(v, "CLN") == "the chart" and k.pick(v | dict(over_chart=(.02, (.01, .03))), "CLN") == "a lean", "the chart's start wins unless the lean is shown better, since it makes one set of numbers")
check(k.pick(v | dict(over_chart=(.02, (.01, .03)), over_raise=(.01, (-.01, .02))), "CLN") == "the chart", "a lean that only beats the chart, not a raise, doesn't hand it to the raise")
w = v | dict(marks=v["marks"] | {"the chart": no})
check(k.pick(w, "CLN") == "a lean" and k.pick(w | dict(over_raise=(.01, (-.01, .02))), "CLN") == "a raise" and k.pick(w | dict(real=(.1, (-.1, .2))), "CLN") == "a raise", "a lean must beat a raise alone, and be real on the older winters")
check(k.pick(w | dict(marks=dict.fromkeys(v["marks"], no)), "CLN") == "nothing", "nothing passes, nothing is put forward")
x = v | dict(short=(.02, (-.01, .05)))
only = lambda *names: x | dict(marks={n: ok if n in names else no for n in v["marks"]})  # noqa: E731
check([k.pick(only("the chart"), c) for c in ("CLN", "JHRV")] == ["nothing", "the chart"] and [k.pick(only(n), "CLN") for n in ("a raise", "a lean")] == ["nothing", "a lean"], "with no shortfall shown, only a real lean or the chart's start at Jackson can go on")

# ---------- files ----------
with tempfile.TemporaryDirectory() as tmp:
    d = pathlib.Path(tmp)
    with gzip.open(d / "2010.csv.gz", "wt", newline="") as h:
        wr = csv.writer(h)
        wr.writerow(["issue", "member", "place", "what", *k.HOURS])
        for m in po.MEMBERS:
            for what in ("t", "wind"):
                wr.writerow(["2011-01-01", m, "CLN", what, *([1.] * len(k.HOURS))])
                if m != "p04":
                    wr.writerow(["2011-01-04", m, "CLN", what, *([1.] * len(k.HOURS))])
    check(list(k.temps(d, 2010)) == [("CLN", dt.date(2011, 1, 1))], "a run missing a member is left out")
print("all ok")
