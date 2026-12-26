#!/usr/bin/env python3
"""Checks for the test of where our snow number starts (research/PLAN.md section 41). Invented data only; no network, no pytest.
Run: python3 pipeline/test_our_start.py        (exits 1 on the first failure)"""
import datetime as dt
import gzip
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import our_start as o  # noqa: E402

D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the pull ----------
lats, lons = np.arange(45, 39.2, -.25), np.arange(-112, -109.2, .25)
ends = list(range(3, 145, 3)) + list(range(150, 241, 6))
rates = np.zeros((len(ends), 2, len(lats), len(lons)))
wet = ends.index(75)                                                              # hours 72 to 75: the evening before the report of morning 3, at every place
rates[wet, 1] = 25.4 / 3 / 3600                                                   # an inch for member 1 alone
t = np.full((len(ends) + 1, 2, len(lats), len(lons)), 262.)
calm = {c: np.zeros((len(ends) + 1, 2)) for c in o.POINT}
got = o.run_days("ecmwf", rates, ends, t, [calm], lats, lons)
check({k[0] for k in got} == set(o.START) and {k[1] for k in got} == set(range(2, 10)) and {k[2] for k in got} == set(o.WHAT), "three clocks, report mornings 2 to 9, four numbers each")
check(all(np.allclose(got[p, m, "water"], [0, m == 3]) for p in o.START for m in o.MORNINGS), "water falling at hour 72 to 75 is on the report of morning 3, member by member")
a, b, _ = o.RATIO["ecmwf", "CLN"]
check(np.isclose(got["CLN", 3, "utah"][1], a + b * 262), "Utah's side is water times the published ratio")
crest = o.CREST["ecmwf", "CLN"][0] + o.CREST["ecmwf", "CLN"][1] * 262 - 273.15
check(np.isclose(got["CLN", 3, "warm"][1], crest), "the temperature comes back weighed by water")
check(np.isclose(got["CLN", 3, "chart"][1], (a + b * 262) * o.ar.bend("CLN", np.array([crest]))[0] * .94), "inside 84 hours the chart's side has its temperature correction")
late = np.roll(rates, 12, axis=0)                                                 # hours 108 to 111: 5 to 8 am, morning 5's at Alta and still 4's at the Bowl
far = o.run_days("ecmwf", late, ends, t, [calm], lats, lons)
check(np.isclose(far["CLN", 5, "chart"][1], (a + b * 262) * .9), "after 84 hours, 10% off")
check(np.isclose(far["JHRV", 4, "chart"][1], far["JHRV", 4, "utah"][1]) and far["JHRV", 4, "utah"][1] > 1, "Jackson's ratio stays as published")
edge = np.zeros_like(rates)
edge[ends.index(90)] = 25.4 / 3 / 3600                                            # hours 87 to 90: Alta's day turns at hour 83, the Bowl's at 90
e = o.run_days("ecmwf", edge, ends, t, [calm], lats, lons)
check(np.isclose(e["CLN", 4, "water"][0], 1) and np.isclose(e["JHRV", 3, "water"][0], 1) and np.isclose(e["JHRV5", 4, "water"][0], 1), "each place's own 24 hours")
split = np.zeros_like(rates)
split[ends.index(60)] = 25.4 / 3 / 3600                                           # hours 57 to 60: one hour of three after 11z
e = o.run_days("ecmwf", split, ends, t, [calm], lats, lons)
check(np.isclose(e["CLN", 3, "water"][0], 1 / 3) and np.isclose(e["CLN", 2, "water"][0], 2 / 3) and np.isclose(e["JHRV5", 2, "water"][0], 1) and np.isclose(e["JHRV", 2, "water"][0], 1), "Alta's day turns at 11z, Jackson's 5 am clock at 12z")
place = {}
for f in o.FAMS:                                                                  # water at one cell only: the chart reads its own family's cell, and nothing else
    for c in o.POINT:
        la, lo = o.p15.CELL[o.GAUGE[c]][f]
        one = np.zeros_like(rates)
        one[wet, :, np.flatnonzero(np.isclose(lats, la))[0], np.flatnonzero(np.isclose(lons, lo))[0]] = 25.4 / 3 / 3600
        winds = [{k: np.full((len(ends) + 1, 2), v) for k in o.POINT} for v in ((10.,) if f == "ecmwf" else (10., 4.))]
        place[f, c] = o.run_days(f, one, ends, t, winds, lats, lons)[c, 3, "chart"][0]
by = lambda f, c, *w: sum(q * x for q, x in zip(o.RATIO[f, c], (1, 262, *w), strict=True))  # noqa: E731
fix = lambda f: o.ar.bend("CLN", np.array([o.CREST[f, "CLN"][0] + o.CREST[f, "CLN"][1] * 262 - 273.15]))[0] * .94  # noqa: E731
check(np.isclose(place["ecmwf", "CLN"], by("ecmwf", "CLN", 10) * fix("ecmwf")) and np.isclose(place["gefs", "CLN"], by("gefs", "CLN", 10, 4) * fix("gefs"))
      and np.isclose(place["ecmwf", "JHRV"], by("ecmwf", "JHRV", 10)) and np.isclose(place["gefs", "JHRV"], by("gefs", "JHRV", 10, 4)), "each family and place has its own cell, ratio and winds")
check(np.isclose(o.layer(5500., 1450., 850 / 500), (5500 - 1450) / (287.05 / 9.80665 * np.log(1.7))), "a layer's temperature from its depth")

# ---------- the two starts ----------
day, F = D(2023, 12, 27), tuple(o.FAMS)
fc = {(f, "CLN", day): {"utah": np.ones((8, 2)) * 2, "chart": np.array([[1., 5.]] * 8), "warm": np.full((8, 2), -5.), "water": np.ones((8, 2))} for f in F}
level, factors = {("CLN", f): 1. for f in F}, {("CLN", f, 2023): 2. for f in F}
ts = {(t.n, t.first): t for t in o.totals(fc, level, factors, "CLN")}
check(sorted(ts) == [(2, m) for m in range(3, 9)] + [(3, m) for m in range(3, 8)], "eleven totals a run, none past morning 9")
check(np.isclose(o.today(ts[3, 3]), 6) and np.isclose(o.today(ts[3, 5]), 6.6) and np.isclose(o.today(ts[2, 5]), 4), "a tenth more from a January 1 first morning, at 5 inches and up only")
check(np.isclose(o.today(ts[2, 3]._replace(day=D(2024, 4, 8), utah=dict.fromkeys(F, 10.))), 10) and np.isclose(o.today(ts[2, 3]._replace(day=D(2024, 4, 7), utah=dict.fromkeys(F, 10.))), 11), "and it ends with a first morning of April 10")
check(np.isclose(o.today(ts[3, 5]._replace(place="JHRV")), 6), "never at Jackson")
part = 1 / 24 + 23 / 24 * .91 / .9                                                # hour 83 to 84 still carries the bend
check(np.isclose(o.corrected(ts[2, 3]), 3 * 2 * (1 + part)) and np.isclose(o.corrected(ts[2, 5]), 3 * 2 * 2 * .91 / .9) and np.isclose(ts[2, 3].middle, o.corrected(ts[2, 3])), "the corrected start: each ensemble's average, its factor and trim from the other winters, the middle of the two")
own = {("CLN", "ecmwf", 2023): 3., ("CLN", "gefs", 2023): 2., ("CLN", "ecmwf", 2024): 99., ("CLN", "gefs", 2024): 99.}
two = next(t for t in o.totals(fc, {("CLN", "ecmwf"): 1.8, ("CLN", "gefs"): 1.7}, own, "CLN") if (t.n, t.first) == (2, 5))
check(np.allclose([two.utah[f] for f in F], [4 * 1.8, 4 * 1.7]) and np.allclose([two.chart[f] for f in F], [6 * 3 * .91 / .9, 6 * 2 * .91 / .9]), "each family keeps its own level and its own winter's factor")
live = next(t for t in o.totals(fc, level, own, "CLN", live=True) if (t.n, t.first) == (2, 5))
check(np.allclose([live.chart[f] for f in F], [6 * o.ar.WATER["CLN"]["European"], 6 * o.ar.WATER["CLN"]["American"]]), "the live chart's own factors are its own")
check([round(o.trim_left_out("CLN", s)[4] * .9, 2) for s in range(2020, 2026)] == [.9, .91, .85, .91, .90, .91] and (o.trim_left_out("JHRV", 2022) == 1).all() and o.trim_left_out("CLN", 2022)[1] == 1, "the 10% off, by winter, and none of it before hour 84 or at Jackson")
apart = o.Total("CLN", day, 3, 2, 2023, dict.fromkeys(F, 3.), dict.fromkeys(F, 7.5), 7., -5.)
check(len(o.storms([apart])) == 1 and not o.storms([apart._replace(chart=dict.fromkeys(F, 6.))]), "a storm is judged on both starts, not on one")
check(np.isclose(ts[2, 3].warm, -5), "how warm a total is")
check([t.first for t in o.storms(ts.values())] and all((o.today(t) + o.corrected(t)) / 2 >= 5 for t in o.storms(ts.values())), "both starts have a say in what counts as a storm")

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "our-start").mkdir()
    for f, k in (("ecmwf", 1.5), ("gefs", 2.)):
        with gzip.open(root / f"our-start/2026-{f}.csv.gz", "wt") as h:
            h.write("issue,place,morning,what,m0,m1\n" + "".join(f"2026-12-01,{p},{m},{w},{m},{m}\n" for p in o.START for m in o.MORNINGS for w in o.WHAT))
    for folder in ("alta-fam", "jhrv-fam"):
        (root / "utah" / folder).mkdir(parents=True)
        run = [sum(m * min(max(h - (24 * (m - 1) + 12), 0), 24) / 24 for m in range(2, 10)) for h in range(6, 241, 6)]
        (root / "utah" / folder / "2026120100.json").write_text(json.dumps({"status": "read", "ecmwf": [1.5 * x for x in run], "gefs": [2 * x for x in run]}))
    k, rows = o.utah_level(root, root)
    check(all(np.isclose(k[c, "ecmwf"], 1.5) and np.isclose(k[c, "gefs"], 2) for c in o.PLACES) and len(rows) == 28, "Utah's level comes back from its running totals, each day against its own")
    (root / "blend/asnow").mkdir(parents=True)
    with open(root / "blend/asnow/2023-24.csv", "w") as h:
        h.write("run_date,site,lead_start_h,lead_end_h,asnow\n" + "".join(f"2023-12-27,{c},{a},{a + 6},{.0254 if a == 78 else 0}\n" for c in o.PLACES for a in range(36, 163, 6)))
    n = o.nbm(root)                                                               # 06z run: hours 78 to 84 end at 18z, December 30
    check(n["CLN", day] == {3: 0, 4: 0, 5: 0, 6: 0} | {4: n["CLN", day][4]} and np.isclose(n["CLN", day][4], 1) and np.isclose(n["JHRV", day][3], 1), "NBM's snow falls on the right morning at each place's clock")
have = {D(2023, 12, 30): 4., D(2023, 12, 31): 0., D(2024, 1, 1): 7.}
check(o.fell(have, ts[2, 3]) == 4 and o.fell(have, ts[3, 3]) == 11 and o.fell(have, ts[3, 4]) is None, "what fell is the same mornings, and a gap drops the total")
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "backtest/obs").mkdir(parents=True), (root / "rendezvous-bowl").mkdir()
    (root / "backtest/obs/alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n2023-12-29,4,.3,8\n2023-12-30,,.3,8\n")
    (root / "rendezvous-bowl/rb_daily.csv").write_text("date,bowl_in,raymer_in\n2023-12-30,5,6\n2023-12-31,,6\n")
    check(o.reports(root) == {"CLN": {D(2023, 12, 30): 4.}, "JHRV": {D(2023, 12, 30): 5.}}, "Alta's row is on the next morning's report, the Bowl's on its own date")

keep = {k: getattr(o.p15, k) for k in ("load", "factor", "Gauge")} | {"days": o.es.gauge_days}
asked = []
o.p15.load, o.p15.Gauge, o.es.gauge_days = lambda *a, **k: {}, lambda v: v, lambda _: {}
o.p15.factor = lambda fc, gauge, g, f, winters, read: asked.append((g, f, tuple(winters), read)) or {"ecmwf": 2.76, "gefs": 2.35}[f]
made = o.water_factors(pathlib.Path())
o.p15.load, o.p15.factor, o.p15.Gauge, o.es.gauge_days = keep["load"], keep["factor"], keep["Gauge"], keep["days"]
check(("CLN", "ecmwf", (2024, 2025), "gauge") in asked and ("689:WY:SNTL", "gefs", (2023, 2024), "gauge") in asked and all(len(a[2]) == 2 for a in asked) and len(asked) == 12, "a winter's factor is made on the other two, at the place's own gauge")
check(np.isclose(made["CLN", "ecmwf", 2024], 3.05) and np.isclose(made["CLN", "gefs", 2024], 2.35) and [made["CLN", f, 2021] for f in F] == [3.05, 2.35] and [made["JHRV", f, 2020] for f in F] == [1.25, 1.18], "the gauge's points to the chart's cell, and the live factors for the winters they never saw")

# ---------- the readings ----------
ok = dict(gain=.03, r_gain=(.01, .05), closer=4, now=.6, new=.5)
for change, words in (({}, "Switch: closer"), (dict(closer=3), "Switch: as close"), (dict(r_gain=(-.04, .05)), "Switch: as close"), (dict(r_gain=(-.06, .05)), "Keep today's start: not settled"), (dict(r_gain=(-.04, -.01)), "Keep today's start: the other is worse"),
                      (dict(new=.35), "Keep today's start: the other is worse"), (dict(new=.35, now=.7), "Switch: closer"), (dict(new=.41), "Switch: closer")):
    check(o.verdict(**ok | change) == words, f"{words} on {change or 'a clear gain'}")
sw = "Switch: closer"
check(o.final(sw, [sw, "Switch: as close"], [(True, "")], []) == sw and o.final(sw, [sw, "Keep x"], [], []).startswith("Keep") and o.final(sw, [sw], [(True, ""), (False, "why")], []) == "Keep today's start: why" and o.final("Keep x", [sw], [], []) == "Keep x", "a switch has to pass every check")
check(o.verdict(-.01, (-.04, .02), 3, .54, .59) == "Switch: as close" and o.verdict(-.01, (-.04, .02), 3, .53, .59) == "Keep today's start: not settled", "as close means the share above it too")
check(not o.not_low("JHRV", dict(r_new=(.51, .6)))[0] and o.not_low("JHRV", dict(r_new=(.49, .6)))[0] and o.not_low("CLN", dict(r_new=(.51, .6)))[0], "no switch at Jackson to a start that reads low")
check(o.final(sw, [sw], [], ["warm storms"]).endswith("not for warm storms"), "and leaves out a slice where it reads high")
check(o.reads_high(dict(new=.39, gain=-.01)) and not o.reads_high(dict(new=.41, gain=-.01)) and not o.reads_high(dict(new=.39, gain=.01)), "a slice is left out only if it is high and misses by more")

rng = np.random.default_rng(1)
days = [D(s, 11, 14) + dt.timedelta(days=int(i)) for s in range(2020, 2026) for i in range(130)]
now = rng.uniform(5, 25, len(days))
for true, words in ((1.3, "Switch: closer"), (1., "Keep today's start: the other is worse")):
    y = true * now * rng.lognormal(0, .25, len(days))
    check(o.compare(days, now, 1.3 * now, y, n=1000)[0] == words, f"reports at {true} times today's start read \"{words}\" for a start 1.3 times it")
w, v = o.compare(days, now, now * 1.001, now * rng.lognormal(0, .5, len(days)), n=1000)
check(w == "Switch: as close" and v["n"] == 780, "two starts that are the same read as close")

# ---------- the page, start to finish, on invented forecasts and reports ----------
def page(utah, bowl=1., nbm=1., warm=1., five=1.):
    """Reports scatter around the corrected start, spell by spell. utah: Utah's lines over it; bowl: Jackson's reports over it; nbm: NBM over it; warm: what fell in warm spells over it; five: the chart on Jackson's 5 am clock over it."""
    g = np.random.default_rng(3)
    fc, rep, blend = {}, {"CLN": {}, "JHRV": {}}, {}
    for s in range(2020, 2026):
        spell = np.repeat(np.arange(33), 5)
        z, hot = g.lognormal(1.2, .5, 33)[spell], (np.arange(33) % 4 == 0)[spell]
        for i, v in enumerate(z):
            for c, k in (("CLN", 1), ("JHRV", bowl)):
                rep[c][D(s, 11, 14) + dt.timedelta(days=i)] = v * k * (warm if hot[i] else 1) * g.lognormal(-.045, .3)
        for i in range(0, 140, 2):
            d, ms = D(s, 11, 14) + dt.timedelta(days=i), slice(i + 2, i + 10)
            two = lambda x: np.repeat(np.asarray(x, float)[:, None], 2, 1)  # noqa: E731
            for f in F:
                fc |= {(f, clock, d): {"utah": two(z[ms] * utah), "chart": two(z[ms] * (five if clock == "JHRV5" else 1)), "warm": two(np.where(hot[ms], -4, -13)), "water": np.ones((8, 2))} for clock in o.START}
            blend |= {(c, d): {m: z[i + m] * nbm for m in range(3, 7)} for c in o.PLACES}
    held = {k: getattr(o, k) for k in ("utah_level", "water_factors", "load", "reports", "nbm", "DRAWS", "TRIM_LEFT_OUT")}
    o.utah_level, o.water_factors, o.load = lambda *_: ({(c, f): 1. for c in o.PLACES for f in F}, []), lambda _: {(c, f, s): 1. for c in o.PLACES for f in F for s in range(2020, 2026)}, lambda *_: fc
    o.reports, o.nbm, o.DRAWS, o.TRIM_LEFT_OUT = lambda _: rep, lambda _: blend, 300, {}
    text = o.score(None, None)
    for k, v in held.items():
        setattr(o, k, v)
    return {part.split("\n")[0]: part for part in text.split("## ")[1:]}


said = page(.7)
check(all("**Switch: closer.**" in said[c] for c in o.PLACES.values()), "the page: reports around the corrected start, Utah's lines 30% under it")
nums = lambda text, row: [float(x) for x in next(x for x in text.splitlines() if row in x).split("|")[5].replace('"', "").split("/")]  # noqa: E731
check(nums(said["Alta"], "averaged with NBM")[1] < nums(said["Alta"], "averaged with NBM")[0] < nums(said["Alta"], "(the reading)")[0], "NBM is weighed into both starts")
said = page(1.4)
check(all("**Switch: closer.**" in said[c] for c in o.PLACES.values()), "and 40% over it")
check(nums(said["Alta"], "level times 0.95")[0] < nums(said["Alta"], "(the reading)")[0] < nums(said["Alta"], "level times 1.05")[0], "today's start moves with Utah's level")
said = page(.7, bowl=1.1)
check("Switch" in said["Alta"].split("\n")[2] and "reads low" in said["Jackson"].split("\n")[2], "Jackson alone keeps today's start when the corrected one runs short there")
said = page(.7, five=2.)
check("Switch" in said["Alta"].split("\n")[2] and "5 am clock" in said["Jackson"].split("\n")[2], "and when a switch doesn't hold on the 5 am clock")
said = page(.8, nbm=1.6)
check("with NBM weighed in" in said["Alta"].split("\n")[2], "a start that is only better before NBM is weighed in is not taken")
said = page(.55, warm=.65)
check("not for warm storms" in said["Alta"].split("\n")[2] and int(next(x for x in said["Alta"].splitlines() if "Without the storms" in x).split("|")[9].split("/")[0]) < int(next(x for x in said["Alta"].splitlines() if "(the reading)" in x).split("|")[9].split("/")[0]), "warm storms that fall short are left out, and the rest is read again")
print("all ok")
