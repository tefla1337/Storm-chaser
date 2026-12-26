#!/usr/bin/env python3
"""Checks for the passed-over storm test (research/PLAN.md section 37). Invented data only; no network, no pytest.
Run: python3 pipeline/test_passed_over.py          (exits 1 on the first failure)"""
import copy
import csv
import datetime as dt
import gzip
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research"))
import chase_bar as c  # noqa: E402
import passed_over as p  # noqa: E402

D, D1 = dt.date, c.D1


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# the runs and the days
check(all((b - a).days == 3 for w in p.TEST for a, b in zip(p.runs(w), p.runs(w)[1:])) and len(p.TEST) == 18 and 2003 not in p.TEST, "a run every third day, 18 winters")
mornings = [r + D1 * (k + 1) for r in p.runs(2010) for k in p.NEAR]
check(len(set(mornings)) == len(mornings) and all(c.date(2010, c.FIRST) + D1 * i in mornings for i in range(c.at(2010, c.date(2010, c.LAST)) + 1)), "3 to 5 days off covers every first morning once")
one = [1.0 if e == 60 else 0.0 for e in p.ENDS]                                     # an inch between 54 and 60 h
a, b = p.day_water(one, 11), p.day_water(one, 8)
check(abs(a[2] - 1 / 6) < 1e-9 and np.nansum(a) == a[2] and abs(b[2] - 4 / 6) < 1e-9 and np.isnan(a[1]), "a 6-hour total that straddles two report days counts by its hours")
flat = p.day_water([1.0] * len(p.ENDS), 11)
check(np.allclose(flat[2:], 4) and [p.block(k) for k in (2, 6, 7, 8, 9, 13)] == [0, 0, 1, 1, 2, 2], "every day from 2 to 13 holds 24 hours, and has its block")

# the files: five members or nothing, the right morning
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "reforecast").mkdir()
    for w in p.TEST:
        with gzip.open(root / f"reforecast/{w}-gefsv12.csv.gz", "wt", newline="") as h:
            wr = csv.writer(h)
            wr.writerow(["issue", "member", "place", *p.ENDS])
            for j, m in enumerate(p.MEMBERS):
                for r in p.runs(w)[:2]:
                    if (w, j, r) != (2000, 4, p.runs(2000)[1]):
                        for q in p.CELL:
                            wr.writerow([r, m, q, *(j if q == "Alta" and 24 * 5 + 11 < e <= 24 * 6 + 11 else 0 for e in p.ENDS)])
    fc = p.reforecasts(root)
    check(("Alta", 2000, p.runs(2000)[0]) in fc and ("Alta", 2000, p.runs(2000)[1]) not in fc and len(fc) == 2 * (2 * 18 - 1), "a run with a member missing is left out")
    x = fc["Alta", 2001, p.runs(2001)[0]]
    check(x[5] == max(x[2:]) and abs(np.nansum(x) - 8) < .01 and not np.nansum(fc["Jackson", 2001, p.runs(2001)[0]]), "the members are averaged, the water lands on its day and at its place")

# trimming: five members against the full set, no snow in it
rng = np.random.default_rng(3)
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "ensembles/daily").mkdir(parents=True)
    snow = {q: {} for q in p.PLACES}
    for w in c.SIX:
        base = {}
        for i in range(170):
            for q in p.PLACES:
                snow[q][D(w, 11, 1) + D1 * i] = float(rng.gamma(.5, 8))
        for fam, n in (("ecmwf", 51), ("gefs", 31)):
            with gzip.open(root / f"ensembles/daily/{w}-{fam}.csv.gz", "wt", newline="") as h:
                wr = csv.writer(h)
                wr.writerow(["issue", "place", "day", "read", *(f"m{i}" for i in range(51))])
                for i in range(0, 120, 4):
                    r = D(w, 11, 20) + D1 * i
                    for code, q in (("CLN", "Alta"), ("689:WY:SNTL", "Jackson")):
                        for k in range(1, 14):
                            mid = base.setdefault((r, q, k), rng.gamma(1, .4))
                            wr.writerow([r, code, k, "chart", *(f"{max(0, mid + rng.normal(0, .02 if k <= 4 else 1.5)):.3f}" for _ in range(n))])
    trim = p.match(root, snow)
    six = p.six_said(root, snow)
    check({w for w, _ in six} == set(c.SIX) and set(next(iter(six.values()))) == {(q, k) for q in p.PLACES for k in range(2, 12)}, "the six winters' full ensembles give the same kind of calls")
    check(set(trim) == set(range(2, 12)) and trim[2][1] > .9 and trim[11][1] < trim[2][1] - .2 and trim[11][0] > 0, "the more the members scatter, the harder five of them are trimmed")

# invented winters
snow, fc, outside = p.invent(np.random.default_rng(1))
fac = p.factors(fc, snow)
bent = copy.deepcopy(snow)
for d in bent["Alta"]:
    if c.winter(d) == 2010:
        bent["Alta"][d] *= 3
fac2 = p.factors(fc, bent)
check(all(fac[q, 2010, b] == fac2[q, 2010, b] for q in p.PLACES for b in range(3)) and fac["Alta", 2011, 0] != fac2["Alta", 2011, 0], "a winter never sets its own snow factor")
said = p.calls(fc, fac, p.NO_TRIM)
rows = p.cases(said, snow)
check(len(rows) > 20 and [(x["winter"], x["issue"]) for x in rows] == [(x["winter"], x["issue"]) for x in p.cases(said)], "the cases don't depend on what fell")
check(all(x["near"][2] in p.NEAR and x["far"][2] in p.FAR and x["far"][2] >= x["near"][2] + 5 and x["far"][0] > x["near"][0] and x["near"][0] >= 12 for x in rows), "each case is a decent trip and a bigger one five days or more behind it")
x = rows[0]
other = {q: {d: v for d, v in t.items() if c.winter(d) != x["winter"]} for q, t in snow.items()}
check(abs(p.usual(other, x["far"][1], x["issue"] + D1 * (x["far"][2] + 1)) - x["far usual"]) < 1e-9, "what the dates usually bring leaves the case's own winter out")
start = [("Alta", x["issue"] + D1 * (x[w][2] + 1)) for w in ("near", "far")]
pair = {**x, "near": (1, "Alta", x["near"][2]), "far": (1, "Alta", x["far"][2])}
check(p.skied_line([pair], {(q, d + D1) for q, d in start[1:]}).endswith("both 0, only the near one 0, only the later one 1, neither 0.") and "neither 1" in p.skied_line([pair], {("Jackson", start[0][1]), ("Alta", start[0][1] + D1 * 2)}), "a storm skied well only by its own place and dates")
check(all(b["far, once near"] is not None for b in rows if b["issue"] < c.date(b["winter"], (3, 25))), "the later storm is looked up again once it is near")
check(all((b["issue"] - a["issue"]).days >= 10 for a, b in zip(rows, rows[1:]) if a["winter"] == b["winter"]) and all(x["issue"] + D1 * (x["near"][2] + 1) >= c.date(x["winter"], c.FIRST) for x in rows), "cases are ten days apart, the near trip on Dec 15 or later")


def sure(shift):
    """Calls that are exactly what fell; shift: what the days past 6 are multiplied by."""
    return {(w, i): {(q, k): (c.total(snow[q], i + D1 * (k + 1)) or 0) * (shift if k > 6 else 1) for q in p.PLACES for k in range(2, 12)} for w in p.TEST for i in p.runs(w)}


true, hot = p.cases(sure(1), snow), p.cases(sure(4), snow)
check(p.by_winter(true, p.later_won)[0] > .8 and c.say_episodes(len(true), p.by_winter(true, p.later_won)[1]) == "The later, bigger one usually won", "with true calls the later, bigger one wins")
check(p.by_winter(hot, p.later_won)[0] < p.by_winter(true, p.later_won)[0] - .2, "with calls that run four times too high far out, it wins less")
check(c.say_episodes(19, (.6, .9)) == "Counts only" and p.by_winter([{"winter": 2005, "v": 1}, {"winter": 2005, "v": 0}, {"winter": 2006, "v": 1}], lambda x: x["v"])[0] == 2 / 3, "under 20 cases only counts; the share is over cases, the range over winters")

# holding out
seen = p.looks(said, 2012)
later = {k: ({q: v * 9 for q, v in x.items()} if k[0] == 2012 and k[1] > D(2013, 2, 1) else x) for k, x in said.items()}
cut = D(2013, 2, 1)
check([x for x in seen if x[0] < cut] == [x for x in p.looks(later, 2012) if x[0] < cut], "a later run never changes an earlier look")
view = {("Alta", 2): 20.0, ("Alta", 5): 25.0, ("Jackson", 3): 10.0}
issue = p.runs(2012)[5]
check(p.looks({(2012, issue): view}, 2012) == [] and p.looks({(2012, issue): {**view, ("Alta", 5): 15.0}}, 2012) == [(issue + D1 * 3, 20.0, "Alta")], "a trip is passed when a bigger one starts within four days behind it")
got = p.play(2012, said, snow, 2, lambda i, left: 0, (0.0, 1.0))
check(len(got) == 2 and (got[1][0] - got[0][0]).days >= 5 and all(x[1] > 12 for x in got), "chases are at most the number held, five days apart, and never for a foot or less")
pay, took, ones = p.holding_out(said, snow, outside, p.TEST, 2)
rich = {w: ({d: v * 4 for d, v in t.items()}) for w, t in outside.items()}
pay2, _, _ = p.holding_out(said, snow, rich, p.TEST, 2)
check(list(pay['20"']) == list(pay2['20"']) and list(pay["Falling bar"]) != list(pay2["Falling bar"]), "the falling bar comes from the winters outside the test")
check(not set(outside) & set(p.TEST) and len(pay["Falling bar"]) == 18, "no test winter is among them")
odd = np.random.default_rng(5).normal(0, 1, 18)
odd = (odd - odd.mean()) / odd.std(ddof=1)
check([p.say_holding(odd + 18 ** -.5 * x) for x in (4, 2.2, 0)] == ["On real forecasts, holding out beats going at the first 20 inches" + t for t in ("", ", but thinly")] + ["Not shown"] and "worse" in p.say_holding(odd - 1),
      "question 2's readings: clear, thin when the 99% range touches 0, not shown")
top = p.stood_out(sure(1), snow, p.TEST)
near = [x for x in top if x["off"] == "3 to 5"]
check(len(near) > 45 and np.mean([x["own"] >= x["size"] - 1e-6 for x in near]) == 1 and np.mean([x["other"] > x["own"] for x in near if x["rank"] == 1]) == 0, "with true calls the winter's biggest trip is never hidden")

script = HERE.parent / "research" / "passed_over.py"
r = subprocess.run([sys.executable, str(script), "score", "x", "y"], capture_output=True, text=True)
check(r.returncode != 0 and "reviewed" in r.stderr, "no result is read before the rules are reviewed")
print("All checks passed.")
