#!/usr/bin/env python3
"""Checks for the test of more detail past the end of NBM in Colorado (research/PLAN.md section 70). Invented data only; no network, no pytest.
Run: python3 pipeline/test_far_detail.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import far_detail as f  # noqa: E402

D, D1 = dt.date, dt.timedelta(1)
MEMBERS = f.p15.MEMBERS


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the run's early and late ----------
runs = [D(s, 11, 14) + D1 * i for s in f.SIX for i in range(140)]
fc = {(m, c, d): np.full((13, MEMBERS[m]), 2. if m == "gefs" else 1.) for m in f.o.FAMS for c in f.HOME for d in runs}
day = D(2024, 1, 10)
for m in f.o.FAMS:
    fc[m, "STORM", day] = fc[m, "STORM", day].copy()
    fc[m, "STORM", day][8:10] *= 2                                                # mornings 10 and 11
x = f.say(fc)
check(np.isclose(x["STORM", day][0], 1.4) and np.isclose(x["STORM", day][1], 1), "twice the usual on mornings 10 and 11: 1.4 of the five's usual, and early by one usual")
check(np.isclose(x["CABTP", day][1], 0) and f.h.FAR == range(10, 15), "nothing leans elsewhere, and section 67's mornings are put back")
check(np.isclose(f.say(fc, "mornings 11 to 14")["STORM", day][1], .5), "from the 11th on, early is mornings 11 and 12")

# ---------- the cases ----------
have = {c: {d + D1 * 10: 1. for d in runs} for c in f.HOME}
for c in f.HOME:
    have[c] |= {D(s, 11, 14) + D1 * k: 1. for s in f.SIX for k in range(160)}
have["STORM"][day + D1 * 12] = 6.
del have["CABTP"][day + D1 * 14]
rows = f.cases(x, have, 6.)
r = next(r for r in rows if (r.place, r.day) == ("STORM", day))
check(r.y == 10 and r.early == 2 and r.late == 8 and r.big and np.isclose(r.usual, 5) and np.isclose(r.early_usual, 2) and r.word == "snowier", "what came, early and late, and a morning of 6\"")
check(not any((r.place, r.day) == ("CABTP", day) for r in rows) and sum(r.big for r in rows) == 5, "a missing morning leaves the run out; five runs hold the big one")

# ---------- the four numbers, by hand ----------
Case = f.Case


def made(what, places=("STORM",)):
    """Twelve runs a winter, ten days apart, cycling through `what`: (word, of, lean, early, late, big); the usual is 2 early and 3 late."""
    return [Case(c, D(s, 11, 24) + D1 * 10 * i, s, w, of, lean, e + l, 5., e, 2., l, 3., big) for c in places for s in f.SIX for i, (w, of, lean, e, l, big) in enumerate(what * (12 // len(what)))]


four = [("snowier", 1.6, .5, 6., 6., True), ("quieter", .6, -.5, 1., 3., False), ("quieter", .4, 0., 1., 1., False), ("snowier", 1.3, 0., 2., 6., True), ("about usual", 1., 0., 2., 3., False), ("quieter", .7, 0., 1., 3., True)]
rows = made(four)
v = f.much(rows, "quieter", 200)
check(np.isclose(v["r"], 2) and np.isclose(v["share"], .4) and np.isclose(v["plain"], .8) and v["n"] == 12 and all(np.isclose(x, 2) for x in v["by"].values()), "a plain \"quieter\" brought twice what \"much quieter\" did")
swing = [r._replace(y=r.y * (.5 if r.season == 2025 else 3 if r.season == 2022 else 1)) for r in rows]
check(np.isclose(f.much(swing, "quieter", 50)["r"], 2), "and winters that run high and low don't move it")
draws = f.cc.redraw([r.day for r in rows], 5, 50)
check(np.isclose(f.times(rows, draws)[0], 3), "a big morning after every \"snowier\" and one \"quieter\" in three: three times as often")
lop = [r._replace(big=r.season == 2022, word=("snowier" if (r.season == 2022) == (i % 6 > 0) else "quieter")) for i, r in enumerate(rows)]
check(np.isclose(f.times(lop, draws)[0], 1), "a winter full of big mornings and of \"snowier\" runs is not skill")
o = f.odds(rows, 100)
check(np.isclose(o["any"], .5) and np.isclose(o["said"]["snowier"], 1) and np.isclose(o["said"]["quieter"], 1 / 3) and o["gain"] > 0, "the odds said come from the other winters")
flip = [r._replace(big=(not r.big) if r.season == 2025 else r.big) for r in rows]
check(f.odds(flip, 50)["by"][2025] == (0., 2 / 3), "and a winter that went the other way shows it")
v = f.when(rows, 100)
check(np.isclose(v["early"], 1.5) and np.isclose(v["late"], .5) and np.isclose(v["r"], 3) and v["n"] == (12, 12) and v["right"] == (1., 1.), "early over late, each of its usual")
check(np.isclose(f.when([r._replace(early=r.early * (3 if r.season == 2022 else 1), late=r.late * (3 if r.season == 2022 else 1), lean=.5 if r.season == 2022 else r.lean) for r in made([("about usual", 1., -.5, 2., 3., False)])], 50)["r"], 1), "a wet winter is not early")
spread = [Case("STORM", D(s, 11, 24) + D1 * i, s, "quieter", .7, 0., float(i % 11), 5., 0., 2., 0., 3., False) for s in f.SIX for i in range(110)]
t = f.range_table(spread)
check(np.allclose(t["quieter"], (.4, 1.6)) and np.isnan(t["snowier"][0]), "the middle half of 0 to 10 inches, of a usual of 5, is 2 to 8")
g = f.ranges(spread, 50)
check(np.isclose(g["all"], 7 / 11) and np.isclose(g["above"], 2 / 11) and np.isclose(g["gain"], 0), "7 of 11 inside; no gain where one word is all there is")
dry = [r._replace(y=0.) if r.season == 2025 else r for r in spread]
check(f.ranges(dry, 50)["by"][2025] == (0., 0., 1.), "a winter that ran off shows it")
two = [r._replace(place=c, y=r.y * k, usual=r.usual * k) for c, k in (("STORM", 1), ("CABTP", 4)) for r in spread]
check(np.allclose(f.range_table(two)["quieter"], (.4, 1.6)), "a snowier mountain weighs no more")

# ---------- the words ----------
ok = dict(r=1.6, span=(1.1, 2), by=dict.fromkeys(f.SIX, 1.5), share=.4, plain=.6)
check(f.says_much(ok) == "Worth a stronger word" and f.says_much(ok | {"span": (.9, 2)}) == f.says_much(ok | {"r": 1.2}) == f.says_much(ok | {"share": .7}) == "Not shown", "a stronger word needs all three")
od = dict(r=1.6, span=(1.1, 2), gain=.01, by=dict.fromkeys(f.SIX, (.5, .2)))
check(f.says_odds(od) == "Say the odds" and f.says_odds(od | {"gain": 0}) == f.says_odds(od | {"r": 1.4}) == f.says_odds(od | {"by": od["by"] | {2022: (.2, .5), 2023: (.2, .2)}}) == "Not shown", "the odds need all four")
ra = dict(span=(.01, .2), all=.5, inside=dict.fromkeys(f.WORDS, .5), by=dict.fromkeys(f.SIX, (.25, .5, .25)))
off = {2022: (.6, .3, .1), 2025: (.1, .3, .6)}
check(f.says_range(ra) == f.says_range(ra | {"by": ra["by"] | {2022: off[2022]}}) == "Say the range" and f.says_range(ra | {"by": ra["by"] | off}) == "Runs off by whole winters", "one winter may run off, not two")
check(f.says_range(ra | {"span": (-.01, .2)}) == f.says_range(ra | {"all": .35}) == f.says_range(ra | {"inside": ra["inside"] | {"quieter": .3}}) == "Not shown", "a range that holds too little or is no better isn't said")
w = dict(r=1.6, span=(1.1, 2), early=1.3, late=.8, by=dict.fromkeys(f.SIX, 1.5))
check(f.says_when(w) == "Say early or late" and f.says_when(w | {"late": 1.01}) == f.says_when(w | {"by": w["by"] | {2022: .9, 2023: float("nan")}}) == "Not shown", "early or late needs both sides, and five winters")

# ---------- at a mountain ----------
turn = [r._replace(early=r.late * 2 / 3, late=r.early * 1.5) if r.word == "quieter" and r.lean else r for r in made([("snowier", 1.6, 0., 4., 6., True), ("quieter", .6, .5, 1., 4., False), ("quieter", .4, -.5, 3., 1., False), ("about usual", 1., 0., 2., 3., False)], ("CABTP",))]
five = rows + turn + made([("snowier", 1.3, 0., 2., 3., False), ("quieter", .6, 0., 1., 2., True)], ("CO070",)) + [r._replace(place=c) for c in ("SCEC2", "SMASS") for r in rows]
t = f.there(five)
check(t["much quieter"]["STORM"] and t["odds"]["STORM"] and not t["odds"]["CO070"] and t["when"]["STORM"] and t["when"]["CABTP"] and not t["when"]["CO070"], "a detail is left out where it points the wrong way, or has nothing to go on")
low = [Case(c, r.day, r.season, "quieter", .7, 0., r.y * k, 5., 0., 2., 0., 3., False) for c, k in (*((c, 1) for c in list(f.HOME)[1:]), ("STORM", .1)) for r in spread]
t = f.there(low)["range"]
check(not t["STORM"] and t["CABTP"] and f.ranges(low, 20)["all"] >= .4, "and a range where it holds too little, though the five hold")

# ---------- from forecasts whose truth is known ----------
g = np.random.default_rng(5)


def weather():
    """Spells of three mornings, two in five of them snowy."""
    out = {}
    for s in f.SIX:
        wet = np.repeat(g.random(60) < .4, 3)[:170]
        for k in range(170):
            out[D(s, 11, 14) + D1 * k] = float(g.gamma(1.2, 4) if wet[k] else g.gamma(.3, 1))
    return out


def world(know, level=None):
    """What fell, and forecasts that see `know` of it ten to fourteen mornings ahead; the rest of what they show is some other weather. level: each winter's reports at this many times the rest."""
    truth, other, fc = weather(), weather(), {}
    for d in runs:
        mid = np.array([know * truth.get(d + D1 * m, 2.) + (1 - know) * other.get(d + D1 * m, 2.) for m in f.cc.MORNINGS]) / 2
        for m in f.o.FAMS:
            for c in f.HOME:
                fc[m, c, d] = mid[:, None] * g.gamma(4, .25, (13, MEMBERS[m]))
    return fc, {c: {d: float(np.round(y * (level or {}).get(f.p15.winter(d), 1))) for d, y in truth.items()} for c in f.HOME}


fc, have = world(.6, {2021: 1.3, 2025: .7})
words = f.readings(f.cases(f.say(fc), have, 6.), 300)[1]
check((words["odds"], words["range"], words["when"]) == ("Say the odds", "Say the range", "Say early or late"), "forecasts that know something get their details, winters high and low")
check(f.readings(f.cases(f.turned(f.say(fc), g), have, 6.), 300)[1]["when"] == "Not shown", "early and late by a coin don't")
fc0, have0 = world(0)
check(set(f.readings(f.cases(f.say(fc0), have0, 6.), 300)[1].values()) == {"Not shown"}, "and forecasts that know only the average get none")
p = f.page(fc, have, "inches of snow")
check("**Say the odds.**" in p and "nan" not in p and p.count("For the app") == 2 and p.count("is left out") == 1 and p.count("Points the same way") == 1 and "| Steamboat | " in p, "the page prints")
a = f.app(p)
check(list(a["from"]) == ["10", "11"] and all(f"{c} {a['from'][m]['any'][c]:.3f}" in p for m in a["from"] for c in f.HOME) and all(f"{x[0]:.2f} to {x[1]:.2f} ({w})" in p for m in a["from"].values() for w, x in m["half"].items()) and all(len(v) == 13 for v in a["usual"].values()), "and the app's numbers are read off it")
q = f.page(fc, have, "inches of water", words=False)
check(not any(w in q for w in ("Say ", "Not shown", "Worth", "Runs off", "left out", "same way", "For the app", "by date")), "and says no word at the gauges")

for name in ("gauges", "score"):
    no = subprocess.run([sys.executable, str(ROOT / "research/far_detail.py"), name, "a", "b", "c"], capture_output=True, text=True)
    check(no.returncode != 0 and "Usage" in no.stderr, f"{name} refuses without --reviewed")
print("all good")
