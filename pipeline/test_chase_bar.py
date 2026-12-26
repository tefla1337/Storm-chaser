#!/usr/bin/env python3
"""Checks for the chase bar test (research/PLAN.md section 35). Invented data only; no network, no pytest.
Run: python3 pipeline/test_chase_bar.py          (exits 1 on the first failure)"""
import copy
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

D, D1 = dt.date, c.D1


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# trips
days = {D(2020, 12, 1) + D1 * i: 0.0 for i in range(150)}
for d, v in ((D(2021, 1, 10), 9), (D(2021, 1, 11), 9), (D(2021, 1, 12), 9), (D(2021, 1, 14), 20), (D(2021, 2, 1), 15), (D(2021, 2, 6), 15)):
    days[d] = float(v)
dry = {d: 0.0 for d in days}
offer = c.on_offer({"Alta": days, "Jackson": dry}, 2020)
got = {d: v for d, (v, _) in c.trips(offer).items() if v}
check(got[D(2021, 1, 12)] == 29 and D(2021, 1, 10) not in got, "a trip is the best three mornings near by, and a smaller one within four days is not a second trip")
check(all((b - a).days >= 5 for a, b in zip(sorted(got), sorted(got)[1:])), "trips are at least five days apart")
check(got[D(2021, 1, 30)] == 15 and got[D(2021, 2, 4)] == 15, "equal totals go to the earlier start; a storm five days on is its own trip")
check(min(offer) == D(2020, 12, 15) and max(offer) == D(2021, 4, 10), "first mornings run Dec 15 to Apr 10")
shut = c.on_offer({"Alta": days, "Jackson": dry}, 2020, windows=(((12, 26), (1, 13)), ((2, 3), (2, 11))))
check(max(d for d in shut if d < D(2021, 1, 20)) == D(2021, 1, 11) and min(d for d in shut if d > D(2021, 1, 20)) == D(2021, 2, 3), "with dates taken out, all three mornings must be open")
hole = dict(days)
del hole[D(2021, 1, 13)]
check(D(2021, 1, 12) in c.on_offer({"Alta": dry, "Jackson": hole}, 2020) and c.total(hole, D(2021, 1, 12)) is None, "a missing morning drops that place, not the day")

# the records
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n2010-01-05,10,0.8,8\n2010-01-07,6,0.9,15\n2010-01-08,0,0,0\n")
    (root / "rb_daily.csv").write_text("date,bowl_in,raymer_in\n2010-01-06,7.0,\n2010-01-07,,4\n")
    two, soft = c.load(root)
    check(c.total(two["Alta"], D(2010, 1, 6)) == 16 and D(2010, 1, 5) in two["Alta"] and two["Alta"][D(2010, 1, 6)] == 10, "Alta's row is in the next morning's report, and a day not listed had no snow")
    check(c.total(soft, D(2010, 1, 6)) == 10, "light snow: only days of 10% density or less, unlisted days count as none")
    check(two["Jackson"] == {D(2010, 1, 6): 7.0}, "a blank Bowl morning stays missing")
check(c.good_one(3, 12) == 20 and c.good_one(3, 0) == 20 and c.good_one(3, 20) == 28 and abs(c.good_one(5, 20) - 100 / 3) < 1e-9, "what a good one is when trips are counted another way")

# the bar: k = 1, a trip every fifth morning, sizes even between 0 and 1 (floor 0): the known answer is V = (1 + V^2) / 2
rng = np.random.default_rng(0)
train = [{i: float(x) for i, x in zip(range(0, 50, 5), row)} for row in rng.random((40000, 10))]
b = c.bars(train, 1, floor=0.0)
v, want = 0.0, []
for _ in range(10):
    want.append(v)
    v = (1 + v * v) / 2
check(np.allclose([b[0, i] for i in range(45, -1, -5)], want, atol=.01), "one chase: the bar matches the known best rule")
two = c.bars(train, 2, floor=0.0)
check(all(two[1, i] <= two[0, i] + 1e-9 for i in range(46)) and two[1, 0] < two[0, 0], "with two chases left the bar is lower than with one")
check(all(b[0, i] >= b[0, i + 5] - 1e-9 for i in range(0, 45, 5)) and b[0, 45] == 0, "the bar falls as the winter runs out, to the floor")
check((c.bars(train, 1) == c.FLOOR).all(), "nothing under the floor is worth a chase")
check(c.worth(50, 12, 40) == 28 and c.worth(11) == 0, "floor and cap")
check(c.fixed_bar([{0: 20.0, 9: 40.0}, {0: 21.0, 9: 39.0}], 1) == 22, "the one bar that earns most on the training winters")
check(c.walk({0: 15.0, 9: 30.0, 20: 40.0}, 1, lambda i, left: 25) == [(9, 30.0)], "the first trip over the bar is taken")

# no look ahead, and a winter's bars never use its own snow
snow = c.invent(np.random.default_rng(3), .3)
base, have = c.choose(snow, 2)
late = copy.deepcopy(snow)
cut = D(2012, 2, 10)
for p in c.PLACES:
    for d in list(late[p]):
        if cut + D1 * 10 < d < D(2012, 6, 1):
            late[p][d] = 70.0 if d.day % 9 == 0 else 0.0
new, _ = c.choose(late, 2)
for way in ("Falling bar", "One fixed bar", "First good one, 20\"+", "Beat the winter so far", "Falling bar, moved by the winter so far"):
    early = [[t for t in x[way][2011] if t[0] <= c.at(2011, cut)] for x in (base, new)]
    check(early[0] == early[1], f"what comes later never changes an earlier choice: {way.lower()}")
check(any(base["Falling bar, told the winter's total"][w] != base["Falling bar"][w] for w in c.WINTERS), "being told the total does move the bar")
after = {y: {c.at(y, d): v for d, (v, _) in c.trips(c.on_offer(late, y)).items()} for y in c.WINTERS}
check(after[2011] != have[2011], "(the changed winter really is changed)")
rest = [y for y in c.WINTERS if y != 2011]
check((c.bars([have[y] for y in rest], 2, last=120) == c.bars([after[y] for y in rest], 2, last=120)).all(), "a winter's bars don't move when its own snow changes")
check(abs(c.so_far(snow, 2011, cut) - c.so_far(late, 2011, cut)) < 1e-12, "snow so far stops at its date")
top = base["Best in hindsight"]
check(all(c.earned(top[w]) >= c.earned(base[way][w]) - 1e-9 for way in c.WAYS[1:-1] for w in c.WINTERS), "no way beats hindsight in any winter")

# readings
check(c.say_way((.1, 2), (.1, 2)).startswith("The falling bar is better than both") and c.say_way((.1, 2), (-1, 2)).startswith("Waiting") and c.say_way((-1, 2), (.1, 2)) == "Not shown", "words for the first question")
check(c.say_ahead((.01, .5)) == "Tells something" and c.say_ahead((-.2, .5)) == "Not shown", "words for the second")
check(c.say_episodes(19, (.6, .9)) == "Counts only" and c.say_episodes(20, (.6, .9)).startswith("The later") and c.say_episodes(20, (.1, .4)).startswith("The nearer") and c.say_episodes(20, (.4, .7)) == "Not decided", "words for the third")
same = np.array([(x, x) for x in range(22)], float)
check(abs(c.together(same) - 1) < 1e-9 and abs(c.together(same * (1, -1)) + 1) < 1e-9, "rank correlation")

# forecasts: a storm forecast on day k is the report k + 1 mornings after the issue date
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "ensembles/daily").mkdir(parents=True)
    fall = {p: {} for p in c.PLACES}
    r2 = np.random.default_rng(5)
    for w in c.SIX:
        for i in range(181):
            for p in c.PLACES:
                fall[p][D(w, 11, 1) + D1 * i] = float(r2.gamma(.4, 8))
        for fam, dryness in (("ecmwf", 20.0), ("gefs", 10.0)):
            lines = ["issue,place,day,read,m0,m1"]
            for j in range(140):
                iss = D(w, 11, 14) + D1 * j
                for code, p in (("CLN", "Alta"), ("689:WY:SNTL", "Jackson")):
                    for k in range(1, 14):
                        x = fall[p].get(iss + D1 * (k + 1), 0.0) / dryness
                        lines += [f"{iss},{code},{k},chart,{x * .5},{x * 1.5}", f"{iss},{code},{k},gauge,9,9"]
            (root / f"ensembles/daily/{w}-{fam}.csv.gz").write_bytes(gzip.compress("\n".join(lines).encode()))
    fc = c.forecasts(root)
    fac = c.factors(fc, fall)
    check(np.allclose(fac["Alta", 2021, "near"], (20, 10)) and np.allclose(fac["Jackson", 2024, "far"], (20, 10)), "factors: inches at the stake for an inch of forecast water, each ensemble its own")
    ps = c.pairs(fc, fac, fall)
    check(len(ps) > 600 and np.allclose([p[2] for p in ps], [p[3] for p in ps]), "a perfect forecast calls exactly what falls, on the right mornings")
    spoiled = {p: {d: v * (5 if c.winter(d) == 2021 else 1) for d, v in x.items()} for p, x in fall.items()}
    check(np.allclose(c.factors(fc, spoiled)["Alta", 2021, "near"], (20, 10)) and not np.allclose(c.factors(fc, spoiled)["Alta", 2020, "near"], (20, 10)), "a winter's factor comes from the other two of its era")
    ep = c.episodes(fc, fac, fall)
    check(ep and all((b["issue"] - a["issue"]).days >= 10 for a, b in zip(ep, ep[1:])) and all(e["far"][0] >= 1.25 * e["near"][0] >= 1.25 * c.FLOOR for e in ep), "episodes are ten days apart and meet the rule")
    check(all(e["near fell"] >= e["near"][0] - 1e-6 and e["far fell"] >= e["far"][0] - 1e-6 for e in ep), "what fell is read on the named mornings, a day either side")
    have6 = {w: {c.at(w, d): v for d, (v, _) in c.trips(c.on_offer(fall, w)).items()} for w in c.SIX}
    check(all(e["far"][2] >= e["near"][2] + 5 for e in ep), "the later storm starts five days after the near one or more, so no morning is read for both")
    copies = c.as_called(have6, ps)
    check(all(len(v) == c.COPIES for v in copies.values()) and max(abs(x[i] - have6[w][i]) for w in have6 for x in copies[w] for i in have6[w] if have6[w][i] < 15) < 3, "a past call is drawn from days that turned out alike")
    pay, got, used = c.with_forecasts(have6, ps, 2)
    check(set(pay) == set(c.SIX) and 0 < used <= 2 and all(any(abs(v - x) < 1e-9 for t in have6.values() for x in t.values()) for _, v in got), "called on the forecast, paid in what fell")

    odd = [(w, i, x * (3 if w == 2022 else 1), v) for w, i, x, v in ps]
    check((c.called_bars(have6, ps, 2, 2022)[0] == c.called_bars(have6, odd, 2, 2022)[0]).all() and (c.called_bars(have6, ps, 2, 2023)[0] != c.called_bars(have6, odd, 2, 2023)[0]).any(), "a winter's own forecasts are never in its bars")
    went = c.rehearsal(fc, fac, fall, have6, ps)
    check(all(abs(h - g) < 1e-6 and h >= need and p in c.PLACES for t in went.values() for _, p, h, need, g in t) and all((b[0] - a[0]).days >= 5 for t in went.values() for a, b in zip(t, t[1:])) and any(went.values()),
          "the six-winter rehearsal takes trips over the bar, five days apart")

# older winters: the bars come from the newer ones alone
with tempfile.TemporaryDirectory() as tmp:
    root, sky = pathlib.Path(tmp), c.invent(np.random.default_rng(8), 0, range(1975, 2026))

    def write(boost=1.0):
        a = [(d, v) for d, v in sorted(sky["Alta"].items()) if c.winter(d) >= 2004]
        (root / "alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n" + "".join(f"{d - D1},{v},{v / 12},8\n" for d, v in a))
        (root / "rb_daily.csv").write_text("date,bowl_in,raymer_in\n" + "".join(f"{d},{v * (boost if c.winter(d) < 2004 else 1)},\n" for d, v in sorted(sky["Jackson"].items()) if c.winter(d) != 1980))
        seen = []                                                        # read in the morning to 1985-86, in the evening since; the hour is given in each November
        for d, v in sorted(sky["Alta"].items()):
            late = c.winter(d) >= 1986
            hour = "" if d.month != 11 or c.winter(d) < 1979 else "1600" if late else "0630"
            seen.append(f'"{d - D1 * late}",",,0,{hour}","{v * 25.4 / 2:.3f}",",{"I" if c.winter(d) == 1990 else ""},7"\n')
        (root / "USC00420072.csv").write_text("DATE,PRCP_ATTRIBUTES,SNOW,SNOW_ATTRIBUTES\n" + "".join(seen))
    write()
    winters, scale, have, pay, one = c.older(root)
    seen = c.observer(root)
    check(all(abs(seen[d] * 2 - v) < .01 for d, v in sky["Alta"].items() if c.winter(d) in (1977, 1984, 1987, 2003)), "older winters: a morning reading keeps its date, an evening one goes to the next morning's report")
    check(abs(scale - 2) < .001 and 1980 not in winters and 1990 not in winters and len(winters) == 27, "older winters: the observer is brought to the stake's size; winters with holes or flagged days are out")
    write(3.0)
    _, _, more, _, same = c.older(root)
    check(same == one and more[1985] != have[1985], "older winters never set a bar")
    check(all((pay["Best in hindsight"] >= v - 1e-9).all() for v in pay.values()), "and none beats hindsight")

script = HERE.parent / "research" / "chase_bar.py"
r = subprocess.run([sys.executable, str(script), "score", "x", "y"], capture_output=True, text=True)
check(r.returncode != 0 and "reviewed" in r.stderr, "no result is read before the rules are reviewed")
print("All checks passed.")
