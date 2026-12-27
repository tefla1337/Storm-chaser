#!/usr/bin/env python3
"""Checks for the test of the inches and the words past day 10 at Alta and Jackson (research/PLAN.md section 69). Invented data only; no network, no pytest.
Run: python3 pipeline/test_far_utah_wyoming.py        (exits 1 on the first failure)"""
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
import far_utah_wyoming as w  # noqa: E402

D, D1 = dt.date, dt.timedelta(1)
MEMBERS = w.p15.MEMBERS


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the forecasts: the American's lift past hour 240 ----------
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    (tmp / "our-start/far").mkdir(parents=True)
    for s in w.SIX:
        for f in w.o.FAMS:
            for folder, ms in (("our-start", range(2, 10)), ("our-start/far", w.FAR)):
                with gzip.open(tmp / folder / f"{s}-{f}.csv.gz", "wt") as fh:
                    out = csv.writer(fh)
                    out.writerow(["issue", "place", "morning", "what"] + [f"m{i}" for i in range(MEMBERS[f])])
                    for i in range(3):
                        for c in w.HOME:
                            for m in ms:
                                snow = 10 * (.8 if f == "gefs" and c == "CLN" and m > 10 else 1) * (1.5 if m < 5 else 1)
                                for what, v in (("water", 1), ("chart", snow)):
                                    out.writerow([D(s, 12, 1) + D1 * i, c, m, what] + [v] * MEMBERS[f])
    fc, lift = w.raw(tmp)
check(len(fc) == 6 * 2 * 2 * 3 and all(v.shape == (13, MEMBERS[k[0]]) for k, v in fc.items()), "every run comes in whole, mornings 2 to 14")
check(np.allclose(lift["gefs", "CLN"], [1, 1.25, 1.25, 1.25, 1.25]) and np.allclose(fc["gefs", "CLN", D(2023, 12, 1)][3:], 10), "a snow ratio that steps down past hour 240 is lifted back to that of mornings 5 to 9")
check(np.allclose(fc["gefs", "CLN", D(2023, 12, 1)][:3], 15) and np.allclose(fc["ecmwf", "CLN", D(2023, 12, 1)][8:], 10), "the near mornings and the European are left alone")

# ---------- the inches ----------
run = D(2023, 12, 1)
two = {("ecmwf", "CLN", run): np.full((13, 51), 1.), ("gefs", "CLN", run): np.full((13, 31), 3.), ("ecmwf", "JHRV", run): np.full((13, 51), 1.)}
k = {(f, c, s): np.full(13, 2. if f == "ecmwf" else 1.) for f in w.o.FAMS for c in w.HOME for s in w.SIX}
x = w.shown(two, k)
check(list(x) == [("CLN", run)] and np.allclose(x["CLN", run], 2.5), "the two ensembles' averages, each times its factor, count alike; a run with one missing is left out")

# ---------- cases ----------
have = {c: {D(s, 11, 1) + D1 * i: 2. for s in w.SIX for i in range(170)} for c in w.HOME}
del have["CLN"][run + D1 * 12]
said = {(c, d): 1.3 for c in w.HOME for d in (run, run + D1 * 20)}
inches = {key: np.concatenate([np.full(8, 9.), np.full(5, 3.)]) for key in said}
rows = w.cases(said, inches, have)
check([(r.place, r.day) for r in rows] == [("CLN", run + D1 * 20), ("JHRV", run), ("JHRV", run + D1 * 20)], "a run with a morning missing from the reports is left out")
check(all(r.word == "snowier" and r.y == 10 and np.isclose(r.usual, 10) and r.inches == 15 for r in rows), "five mornings each: what fell, the usual and the inches, far mornings only")


# ---------- the readings ----------
def season(s, y, x=None, words=("snowier", "about usual", "quieter"), c="CLN"):
    """Twelve runs of a winter, ten days apart: y after each word, inches x."""
    return [w.Case(c, D(s, 12, 1) + D1 * 10 * i, s, words[i % len(words)], y[i % len(words)], 4., (x or y)[i % len(words)]) for i in range(12)]


good = [r for s in w.SIX for r in season(s, (8., 4., 1.))]
usual = np.array([r.usual for r in good])
check(np.allclose(w.as_inches(good), [r.y for r in good]), "the word as inches: the usual, times what fell after it in the other winters")
alone = [r._replace(word="snowier" if r.season == 2025 and r.word == "quieter" else r.word) for r in good if r.season == 2025 or r.word != "snowier"]
check(np.allclose([v for v, r in zip(w.as_inches(alone), alone) if r.word == "snowier"], 4), "a word no other winter said stands for the usual itself")
late = [r._replace(y=r.y * 3) if r.season == 2025 else r for r in good]
check(np.allclose(w.as_inches(late)[-12:], [r.y for r in good][-12:]), "a winter never teaches its own word")
lv = w.levels(good, np.array([r.inches for r in good]) * 1.5, usual)
check(np.isclose(lv[2022][0], 1.5) and np.isclose(lv[2022][1], 12 / 13), "a winter's level: its runs added up, over what fell")
check([w.off(x) for x in ((1, .75, 1.25), (.74, 1.26, 1), ())] == [0, 2, 0], "a quarter either way is still in")
check([w.says_inches(n) for n in (0, 1, 2, 6)] == ["Hold", "One winter off", "Run off by whole winters", "Run off by whole winters"], "the inches' words")
check([w.says_which(r) for r in ((.01, .2), (-.2, -.01), (-.1, .1))] == ["The inches hold up better", "The word holds up better", "No difference shown"], "which held up better needs the whole range on one side")
up = (.1, .2)
check([w.then(*a) for a in (("Hold", "Hold", "The word holds up better", up), ("Hold", "Hold", "No difference shown", up), ("Hold", "One winter off", "The inches hold up better", up), ("Mean something, but not steady", "Hold", "No difference shown", up),
                            ("Not shown to mean anything", "Hold", "The word holds up better", (-.1, .2)))]
      == ["Ask him: the word in place of the inches", "Nothing asked", "Ask him: the inches stay, with the word over them", "The inches stay, no word", "Ask him: neither past NBM"], "what it leads to")
both = [r._replace(inches=r.y) for r in good] + [r._replace(place="JHRV", inches=r.y * 2) for r in good]
got = w.reading(both, 200)
check(got["CLN"]["words"] == "Hold" and got["CLN"]["inches"] == "Hold" and got["JHRV"]["inches"] == "Run off by whole winters", "good words hold; inches twice too high run off")
g = np.random.default_rng(3)
noisy = [r._replace(y=r.y * v, inches=r.y * v * 1.05) for r in good for v in [g.uniform(.5, 1.5)]]
noisy += [r._replace(place="JHRV", inches=r.y * 3) for r in noisy]
got = w.reading(noisy, 200)
check(got["CLN"]["which"] == "The inches hold up better" and got["JHRV"]["which"] == "The word holds up better", "inches that follow each run beat the word, inches three times too high lose to it")
flat = [r._replace(y=4.) for r in both]
check(w.reading(flat, 200)["JHRV"]["words"] == "Not shown to mean anything", "the same snow after every word means nothing")
unsteady = [r._replace(y=4.) if r.season in (2021, 2022) else r for r in both]
check(w.reading(unsteady, 200)["CLN"]["words"] == "Mean something, but not steady", "two winters with nothing in them: not steady")

# ---------- beside ----------
swung = [r._replace(y=r.y * (1 + .1 * i), inches=r.y * (1 + .1 * i) ** .5) for i, s in enumerate(w.SIX) for r in good if r.season == s]
check(np.isclose(w.lean(swung), .5), "inches that follow half of a winter's swing have a slope of a half")
near = {("CLN", D(2023, 12, 10) + D1 * i): np.concatenate([[3., 3.], np.zeros(11)]) for i in range(5)}
check(np.isclose(w.close_in(near, {"CLN": {D(2023, 12, 1) + D1 * i: 2. for i in range(40)}}, "CLN", 2023), 1.5), "two and three mornings out")
near = {(c, D(s, 12, 10) + D1 * i): np.full(13, 3.) for c in w.HOME for s in w.SIX for i in range(5)}
text = w.page(noisy, near, {c: {D(s, 12, 1) + D1 * i: 2. for s in w.SIX for i in range(40)} for c in w.HOME}, 50)
check(text.count("| Alta, 20") == 6 and text.count("| Jackson, 20") == 6 and "nan" not in text and "| 1.50 | " in text, "the page has every winter at both places and no gaps")

# ---------- it won't read by accident ----------
for args in ([], ["score", "x", "y"], ["score", "x", "y", "--review"]):
    r = subprocess.run([sys.executable, str(ROOT / "research/far_utah_wyoming.py"), *args], capture_output=True, text=True)
    check(r.returncode and "Usage" in r.stderr, f"refuses {args or 'no arguments'}")
print("all good")
