#!/usr/bin/env python3
"""Checks for the test of early or late, and of a word only one ensemble says, past day 10 at Alta and Jackson (research/PLAN.md section 71). Invented data only; no network, no pytest.
Run: python3 pipeline/test_far_lean.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import far_lean as f  # noqa: E402

D, D1 = dt.date, dt.timedelta(1)
MEMBERS = f.p15.MEMBERS


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- what a run says ----------
runs = [D(s, 11, 14) + D1 * i for s in f.SIX for i in range(140)]
fc = {(m, c, d): np.full((13, MEMBERS[m]), 2. if m == "gefs" else 1.) for m in f.o.FAMS for c in f.HOME for d in runs}
day, next_ = D(2024, 1, 10), D(2024, 1, 11)
fc["gefs", "CLN", day] = fc["gefs", "CLN", day] * np.r_[np.ones(8), 3, 3, np.ones(3)][:, None]                       # the American only: three times the snow on mornings 10 and 11, 1.8 times over the five
for m in f.o.FAMS:
    fc[m, "JHRV", day] = fc[m, "JHRV", day] * .4
x = f.say(fc)
check(np.allclose(x["CLN", day][:2], (1.4, 1)) and x["CLN", day][2] == 1, "one ensemble at 1.8 and one at its usual: \"snowier\", early by one usual, and only one says it")
check(np.allclose(x["JHRV", day][:2], (.4, 0)) and x["JHRV", day][2] == 2 and x["CLN", next_][2] == 2, "both at 0.4: both say \"quieter\"; both at their usual: both say \"about usual\"")
check(f.h.FAR == range(10, 15) and np.isclose(f.say(fc, f.BESIDE)["CLN", day][0], 1.25) and f.h.FAR == range(10, 15), "mornings 11 to 14 are read apart, and section 67's mornings are put back")

# ---------- the cases ----------
have = {c: {D(s, 11, 14) + D1 * k: 1. for s in f.SIX for k in range(160)} for c in f.HOME}
have["CLN"][day + D1 * 11] = 7.
del have["JHRV"][day + D1 * 14]
rows = f.cases(x, have)
r = next(r for r in rows if (r.place, r.day) == ("CLN", day))
check((r.y, r.early, r.late, r.word, r.votes, r.season) == (11, 8, 3, "snowier", 1, 2023) and np.allclose((r.usual, r.early_usual, r.late_usual), (5, 2, 3)), "what fell, early and late, beside the usual")
check(not any((r.place, r.day) == ("JHRV", day) for r in rows), "a missing morning leaves the run out")


# ---------- one or both, by hand ----------
def made(what, place="CLN"):
    """Twelve runs a winter, ten days apart, cycling through `what`: (word, votes, lean, early, late); the usual is 2 early and 3 late."""
    return [f.Case(place, D(s, 11, 24) + D1 * 10 * i, s, w, lean, n, e + l, 5., e, 2., l, 3.) for s in f.SIX for i, (w, n, lean, e, l) in enumerate(what * (12 // len(what)))]


rows = made([("snowier", 2, .5, 6., 4.), ("snowier", 1, 0., 2., 5.5), ("quieter", 1, 0., 2., 3.), ("quieter", 2, -.5, 1., 1.5), ("about usual", 1, .5, 6., 3.), ("about usual", 2, -.5, 1., 6.)])
v = f.split(rows, 200)
check(np.isclose(v["both"]["r"], 4) and np.isclose(v["one"]["r"], 1.5) and v["one"]["n"] == (12, 12) and np.allclose(v["one"]["share"], (1.5, 1)) and v["both"]["more"] == (1., 0.), "four times when both say it, one and a half when one does; \"about usual\" is in neither")
swing = [r._replace(y=r.y * (.5 if r.season == 2025 else 3 if r.season == 2022 else 1)) for r in rows]
check(np.isclose(f.split(swing, 50)["one"]["r"], 1.5) and np.isclose(f.split(swing, 50)["one"]["by"][2022], 1.5), "winters that run high and low don't move it")
wet = [r._replace(y=10. if r.season == 2022 else 2., votes=1, word="snowier" if (r.season == 2022) == (i % 6 > 0) else "quieter") for i, r in enumerate(rows)]
check(np.isclose(f.split(wet, 50)["one"]["r"], 1), "a wet winter full of \"snowier\" runs is not skill")
never = f.split([r._replace(votes=2) for r in rows], 50)["one"]
check(never["n"] == (0, 0) and np.isnan(never["r"]) and f.says_one(never) == "Not shown with one", "nothing to go on is not shown")
ok = dict(r=1.6, span=(1.1, 2), share=(1.2, .7))
check(f.says_one(ok) == "Holds with one" and {f.says_one(ok | x) for x in ({"r": 1.4}, {"span": (.9, 2)}, {"share": (.95, .7)}, {"share": (1.2, 1.05)})} == {"Not shown with one"}, "it holds only with all four")

# ---------- both places, each on its own ----------
two = rows + [r._replace(place="JHRV", early=2., late=3., y=5.) for r in rows]
got = f.readings(two, 200)
check(got["CLN"][2] == "Say early or late" and got["JHRV"][2] == "Not shown" and got["CLN"][3] == "Not shown with one" and got["JHRV"][3] == "Not shown with one", "one place's lean says nothing for the other")
better = [r._replace(y=9., early=3., late=6.) if (r.word, r.votes) == ("snowier", 1) else r._replace(y=2.5) if (r.word, r.votes) == ("quieter", 1) else r for r in rows]
check(f.readings(better + two[len(rows):], 200)["CLN"][3] == "Holds with one", "and one ensemble's word can hold")

# ---------- the page, and no reading by accident ----------
g = np.random.default_rng(1)
fc = {k: v * g.gamma(2, .5, (13, 1)) for k, v in fc.items()}
have = {c: {d: float(np.round(g.gamma(.5, 6))) for d in days} for c, days in have.items()}
text = f.page(fc, have, 50)
check("nan" not in text and text.count("| Alta, only one |") == 4 and text.count("**Not shown") + text.count("**Say early") + text.count("**Holds with one") == 4, "the page prints, with a word for the main mornings only")
for args in ([], ["score", "x", "y"], ["score", "x", "y", "--review"]):
    no = subprocess.run([sys.executable, str(ROOT / "research/far_lean.py"), *args], capture_output=True, text=True)
    check(no.returncode and "Usage" in no.stderr, f"refuses {args or 'no arguments'}")
print("all good")
