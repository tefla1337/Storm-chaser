#!/usr/bin/env python3
"""Checks for the test of "snowier" and "quieter than usual" in Colorado (research/PLAN.md section 67). Invented data only; no network, no pytest.
Run: python3 pipeline/test_far_words.py        (exits 1 on the first failure)"""
import datetime as dt
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import far_words as h  # noqa: E402

D, D1 = dt.date, dt.timedelta(1)
MEMBERS = h.p15.MEMBERS


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the word ----------
check([h.word(x) for x in (1.25, 1.24, .76, .75)] == ["snowier", "about usual", "about usual", "quieter"], "the lines belong to the outer words")
runs = [D(s, 11, 14) + D1 * i for s in h.SIX for i in range(140)]
flat = {(f, c, d): np.full((13, MEMBERS[f]), 2. if f == "gefs" else 1.) for f in h.o.FAMS for c in h.HOME for d in runs}
check(all(np.isclose(v, 1) for v in h.against_usual(flat).values()), "a model that always shows the same is always at its own usual, whatever its level")
one = {k: v.copy() for k, v in flat.items()}
day = D(2024, 1, 10)
one["gefs", "STORM", day][8:] *= 3                                                # mornings 10 to 14
one["gefs", "CABTP", day][:8] *= 3                                                # mornings 2 to 9
x = h.against_usual(one)
check(np.isclose(x["STORM", day], 2) and np.isclose(x["CABTP", day], 1), "only mornings 10 to 14 count, and the two ensembles weigh alike")
check(np.isclose(x["STORM", D(2024, 1, 11)], 1) and x["STORM", D(2023, 1, 11)] < 1, "a run changes the usual of other winters, never its own")
fading = {k: v * max(0, 200 - (k[2] - D(h.p15.winter(k[2]), 11, 14)).days) for k, v in flat.items()}
x = h.against_usual(fading)
check(min(d for _, d in x) == D(2020, 11, 24) and {(d.month, d.day) for _, d in x} >= {(3, 23)} and not any((d.month, d.day) == (3, 24) for _, d in x), "words from Nov 24 to Mar 23")
check(all(abs(v - 1) < .02 for v in x.values()), "and a season that fades leaves no lean at its ends")
era = {k: v * (4 if k[0] == "ecmwf" and h.p15.winter(k[2]) in h.p15.NEW else 1) for k, v in flat.items()}
check(all(np.isclose(v, 1) for v in h.against_usual(era).values()), "the European is set against its own era only")

# ---------- what came, by hand ----------
Case = h.Case
rows = [Case("STORM", D(s, 12, 1) + D1 * 10 * i, s, w, y, 4.) for s in h.SIX for i, (w, y) in enumerate((("snowier", 8.), ("quieter", 2.), ("about usual", 4.)) * 4)]
v = h.after(rows, 200)
check(np.isclose(v["apart"], 4) and np.isclose(v["share"]["snowier"], 2) and np.isclose(v["share"]["quieter"], .5) and np.allclose(list(v["by"].values()), 4), "twice the usual after one word and half after the other is four times")
check(v["more"] == {"snowier": 1.0, "about usual": 0.0, "quieter": 0.0} and np.isclose(v["any"], 1 / 3), "and how often more than the usual fell")
swing = [r._replace(y=r.y * (.5 if r.season == 2025 else 1)) for r in rows]
check(np.isclose(h.after(swing, 50)["by"][2025], 4), "a dry winter leaves that winter's ratio alone")
wet = [r._replace(y=8. if r.season == 2022 else 2., word="snowier" if (r.season == 2022) == (i % 8 > 0) else "quieter") for i, r in enumerate(rows)]
check(np.isclose(h.after(wet, 50)["apart"], 1), "a wet winter with many \"snowier\" runs is not skill")
two = rows + [r._replace(place="CABTP", y=r.y * 10, usual=40.) for r in rows]
check(np.isclose(h.after(two, 50, weigh=True)["apart"], 4), "a snowier mountain weighs no more")

# ---------- the readings, on winters whose truth is known ----------
g = np.random.default_rng(5)


def world(know, level=None):
    """Spells of snow, `know` of them seen ten to fourteen mornings ahead; level: each winter's reports at this many times the rest."""
    truth = {}
    for s in h.SIX:
        wet = np.repeat(g.random(40) < .4, 5)[:170]
        for k in range(170):
            truth[D(s, 11, 14) + D1 * k] = float(g.gamma(1.2, 4) if wet[k] else g.gamma(.3, 1)) * (level or {}).get(s, 1)
    usual, fc = np.mean(list(truth.values())), {}
    for d in runs:
        mid = np.array([know * truth.get(d + D1 * m, usual) / (level or {}).get(h.p15.winter(d), 1) + (1 - know) * usual for m in h.cc.MORNINGS]) / 2
        for f in h.o.FAMS:
            for c in h.HOME:
                fc[f, c, d] = np.maximum(mid[:, None] * g.gamma(4, .25, (13, MEMBERS[f])), 0)
    return fc, {c: dict(truth) for c in h.HOME}


fc, have = world(.6)
out, five = h.reading(h.cases(h.against_usual(fc), have), 300)
check(five["says"] == "The words mean something" and five["winters"] == "Holds from winter to winter" and all(v["says"] == "Say it" for v in out.values()), "forecasts that know something get their words")
fc2, have2 = world(.6, {2021: 1.6, 2025: .5})
out, five = h.reading(h.cases(h.against_usual(fc2), have2), 300)
check(all(v["says"] == "Say it" for v in out.values()), "also when whole winters run high and low")
odd = [Case(c, r.day, r.season, r.word, {"snowier": 3.8, "about usual": 5., "quieter": 2.2}[r.word], 4.) for r in rows for c in h.HOME]
out, five = h.reading(odd, 100)
check(five["apart"] > 1.5 and five["says"] == "Not settled" and all(v["says"] == "Leave it out" for v in out.values()), "\"snowier\" with less than the usual after it doesn't pass")
p = h.page(h.against_usual(fc2), have2, "inches of snow")
check(p.count("**Say it**") == 5 and "nan" not in p, "the page prints")
q = h.page(h.against_usual(fc2), have2, "inches of water", words=False)
check(not any(w in q for w in ("Say it", "Leave it", "mean something", "Too weak", "Not settled", "Holds", "Not steady")), "and says no word at the gauges")
w = {(c, s): r for c, s, *r in h.why(fc2, have2)}
check(len(w) == 30 and w["STORM", 2025][1] > 1.5 * w["STORM", 2022][1] and w["STORM", 2025][2] > 1.5, "a winter at half its snow reads high, corrected or not")
check("low in" in h.why_page(fc2, have2, "inches of snow") and "nan" not in h.why_page(fc2, have2, "inches of snow"), "and that page prints")
fc3, have3 = world(0)
out, five = h.reading(h.cases(h.against_usual(fc3), have3), 300)
check(five["says"] != "The words mean something" and all(v["says"] == "Leave it out" for v in out.values()), "forecasts that know only the average get none")
have["STORM"] = {D(d.year + 1 if d.year < 2026 and h.p15.winter(d) < 2025 else d.year - 5, d.month, d.day): y for d, y in have["STORM"].items() if (d.month, d.day) != (2, 29)}      # another winter's snow
out, five = h.reading(h.cases(h.against_usual(fc), have), 300)
check(out["STORM"]["says"] == "Leave it out" and out["CABTP"]["says"] == "Say it", "one mountain whose forecasts know nothing is left out")
gone = {c: {d: y for d, y in v.items() if d != D(2024, 1, 20)} for c, v in have3.items()}
n, m = (len(h.cases(h.against_usual(fc3), x)) for x in (have3, gone))
check(n - m == 25, "a run with a missing morning among its five is left out")

with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t) / "usual.json"
    f.write_text(json.dumps({n: {"CLN": {"10": [7]}} for n in h.o.FAMS.values()}))
    h.save_usual({("gefs" if g == 0 else "ecmwf", "STORM", D(s, 11, 14) + D1 * i): np.full((13, 3), g + 1.) for g in (0, 1) for s in h.SIX for i in range(140)}, f)
    u = json.loads(f.read_text())
check(all(u[n]["CLN"] == {"10": [7]} and u[n]["STORM"] == {"10": [5. * v] * 120, "11": [4. * v] * 120, "12": [3. * v] * 120, "13": [2. * v] * 120} for n, v in (("American", 1), ("European", 2))), "a model's usual, by first morning and date, goes in beside the other places'")

for name in ("gauges", "score"):
    no = subprocess.run([sys.executable, str(ROOT / "research/far_words.py"), name, "a", "b", "c"], capture_output=True, text=True)
    check(no.returncode != 0 and "Usage" in no.stderr, f"{name} refuses without --reviewed")
print("all good")
