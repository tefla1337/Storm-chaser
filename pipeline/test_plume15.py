#!/usr/bin/env python3
"""Checks for the 15-day chart test (research/PLAN.md section 21). Invented data only; no network, no pytest.
Run: python3 pipeline/test_plume15.py          (exits 1 on the first failure)
     python3 pipeline/test_plume15.py tries    what the main reading can see, on invented winters (about a minute)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research"))
import plume15 as p  # noqa: E402

D = dt.date
PLACE = tuple(p.PLACES)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def close(a, b, tol=1e-9):
    return np.allclose(a, b, atol=tol)


# ---------- invented winters ----------
def climate(rng, winters):
    """[winter, day] of inches from Oct 1 on: 49 five-day spells, some stormy, most nearly dry."""
    return (rng.gamma(.5, .5, (winters, 49, 1)) * rng.gamma(.7, 1, (winters, 49, 5))).reshape(winters, 245)


def ensembles(rng, gauge, bold, true, seasons=p.OLD + p.NEW, raw=2.0):
    """Every five-day spell has a story: one of 400 spare winters' same days. A member tells it with chance `bold`, else some random winter's; the truth is made
    to follow it with chance `true`. bold == true is an honest ensemble; true 0 knows nothing. gauge: {place: {date: inches}}. Returns (forecasts, gauges)."""
    pool = {q: climate(rng, 400) for q in PLACE}
    fc = {}
    for s in seasons:
        spells = 49
        story = rng.integers(0, 400, spells)
        follows = rng.random(spells) < true
        for q in PLACE:
            for i in np.flatnonzero(follows):
                for j in range(5):
                    gauge[q][D(s, 10, 1) + p.D1 * int(5 * i + j)] = float(pool[q][story[i], 5 * i + j])
        for d in p.issue_days(s):
            k0 = (d - D(s, 10, 1)).days
            for f in p.PAIR:
                n = p.MEMBERS[f]
                k = np.arange(k0 + 1, k0 + p.DAYS + 1)
                tells = np.where(rng.random((spells, n)) < bold, story[:, None], rng.integers(0, 400, (spells, n)))
                for q in PLACE:
                    v = pool[q][tells[k // 5], k[:, None]] / raw
                    fc[f, "chart", q, d] = fc[f, "gauge", q, d] = v
    return fc, {q: p.Gauge(v) for q, v in gauge.items()}


def world(seed, bold, true):
    rng = np.random.default_rng(seed)
    gauge = {q: {D(2000 + w, 10, 1) + p.D1 * k: float(v) for (w, k), v in np.ndenumerate(climate(rng, 26))} for q in PLACE}
    return ensembles(rng, gauge, bold, true)


def one_try(bold, true, n=60):
    p.DRAWS = 1000
    got = []
    for i in range(n):
        fc, g = world(1000 + i, bold, true)
        got.append(p.slope(p.table_held(p.rows(fc, g), g, p.MAIN)))
    says = [p.say_held(*x) for x in got]
    return f"{bold:.2f} / {true:.2f}   {true / bold:.2f}   {np.mean([b for b, _ in got]):.2f}   " + ", ".join(f"{k} {100 * says.count(k) / n:.0f}%" for k in sorted(set(says)))


def tries():
    from concurrent.futures import ProcessPoolExecutor
    print("bold / true   slope aimed at   mean slope   labels at days 9 to 11")
    with ProcessPoolExecutor() as ex:
        print("\n".join(ex.map(one_try, *zip((.35, 0), (.35, .1), (.35, .2), (.35, .35), (.5, .35)))))


if sys.argv[1:] == ["tries"]:
    tries()
    sys.exit()

# --- the pull ---
d = p.issue_days(2023)
check(d[0] == D(2023, 11, 14) and d[-1] == D(2024, 4, 2) and len(d) == 141, "every run's days 1 to 13 lie in Nov 15 to Apr 15")
lats, lons = np.arange(43.75, 40.2, -.25), np.arange(-111.75, -110.7, .25)
ends = list(range(3, 145, 3)) + list(range(150, 361, 6))
rates = np.ones((len(ends), 2, len(lats), len(lons))) * 25.4 / 24 / 3600                    # an inch a day
rates[:, :, list(lats).index(40.5), 0] *= 3                                                 # the European chart cell at Alta
rates[:, :, list(lats).index(40.5), 1] *= 5                                                 # the American one
pts = {k: v for k, v in p.ea.places().items() if k in p.PLACES}
check(set(pts) == set(p.PLACES) == set(p.CODE) == set(p.BIG), "both places have a gauge position, a chart name and a big-storm line")
t = p.day_totals(rates, ends, lats, lons, pts, "ecmwf")
check(len(t) == 2 * 13 * 2 and close(t["CLN", 9, "chart"], 3) and close(t["689:WY:SNTL", 13, "chart"], 1), "a gauge day is 24 h of the chart's own cell")
check(close(p.day_totals(rates, ends, lats, lons, pts, "gefs")["CLN", 9, "chart"], 5), "the American ensemble has its own cell")
check(1 < t["CLN", 9, "gauge"][0] < 5 and close(t["689:WY:SNTL", 1, "gauge"], 1), "the gauge read is the four points around it")
ramp = rates.copy()
ramp[ends.index(240):] = 0                                                                  # dry from hour 234
z = p.day_totals(ramp, ends, lats, lons, pts, "ecmwf")
check(close(z["689:WY:SNTL", 9, "chart"], 10 / 24) and close(z["689:WY:SNTL", 10, "chart"], 0), "SNOTEL day 9 runs from hour 224 to 248, a 6 h step split by hours")
check(all(near == cell for q in p.PLACES for f, step in (("ecmwf", .25), ("aifs", .25), ("gefs", .5)) for near, cell in
          [(tuple(round(x / step) * step for x in (p.ar.PLACES[p.CODE[q]]["lat"], p.ar.PLACES[p.CODE[q]]["lon"])), p.CELL[q][f])]), "the cells are the nearest to the chart's points today")

# --- usual ---
g = p.Gauge({D(w, 10, 1) + p.D1 * i: (1.0 if w == 2022 else .1) for w in (2020, 2021, 2022) for i in range(240)})
check(close(g.usual(D(2022, 12, 1), 9, 11), .3) and close(g.usual(D(2021, 12, 1), 9, 11), 3 * .55), "a date's usual never uses its own winter")
check(g.usual_share(D(2022, 12, 1), 9, 11, 2) == 0 and g.usual_share(D(2021, 12, 1), 9, 11, 2) == .5, "nor does the usual share of big storms")
snowy = p.Gauge({D(2010, 11, 15) + p.D1 * i: 1.0 for i in range(0, 150, 2)} | {D(2020, 10, 1) + p.D1 * i: .1 for i in range(240)})
check(snowy.winters == [2020], "a winter that lists only its snowy days sets no usual")
check(np.isnan(p.Gauge({D(2020, 12, 1): 1}).total(D(2020, 11, 30), 1, 2)), "a missing gauge day leaves the window out")

# --- the chart's own arithmetic ---
fc, gg = world(1, .35, .35)
rs = p.rows(fc, gg)
check(len(p.table_held(rs, gg, p.MAIN)["f"]) == 2 * 841 and len(p.table_held(rs, gg, p.MAIN, 1)["f"]) == 2 * 840, "Feb 29 counts, and drops only when another winter has none")
check(len(rs) == 2 * 841 and {r.era for r in rs} == {p.OLD, p.NEW}, "one row a run and place")
r = rs[0]
check(close(p.mean(r, 9, 11), (r.x["ecmwf"][8:11].sum(0).mean() + r.x["gefs"][8:11].sum(0).mean()) / 2), "51 and 31 members weigh alike")
one = r._replace(x={"ecmwf": np.tile(np.arange(4.), (13, 1)) / 13, "gefs": np.tile([10., 20.], (13, 1)) / 13})
check(close(p.quantiles(one, 1, 13, (.1, .5, .51, .9)), [0, 3, 10, 20]), "ranges are read as the chart reads them")
tot = sum(gg["CLN"].total(q.day, 6, 8) for q in rs if q.place == "CLN" and q.era == p.NEW)
check(close(sum(q.x["gefs"][5:8].sum(0).mean() for q in rs if q.place == "CLN" and q.era == p.NEW), tot, 1e-6), "a factor makes days 6 to 8 add up to the gauge over its three winters")
shown = p.rows(fc, gg, chart_factors=True)[0]
check(close(shown.x["ecmwf"] / fc["ecmwf", "chart", "CLN", shown.day], p.SCORED["CLN"]["European"]), "the chart's own factors are those it had when it was tested")

# --- the slope ---
rng = np.random.default_rng(3)
n = 600
x, grp, day = rng.normal(0, 1, n), [("a", 1)] * 300 + [("b", 1)] * 300, [D(2020 + i // 100, 11, 14) + p.D1 * (i % 100) for i in range(n)]
b, rr = p.held(x + 5, .4 * x + 9 * np.array([q[0] == "b" for q in grp]), grp, np.ones(n), p.Draws(day, n=500))
check(close(b, .4) and close(rr, .4), "a steady offset in a place or era is not counted as knowledge")
some = {true: [world(10 + i, .35, true) for i in range(6)] for true in (.35, 0)}
own = {true: [p.slope(p.table_held(p.rows(*w), w[1], p.MAIN)) for w in ws] for true, ws in some.items()}
said = {true: np.mean([v for v, _ in q]) for true, q in own.items()}                          # six worlds: give or take 0.12 (tries has 60)
check(.5 < said[.35] < 1.4 and sum(q[0] > 0 for _, q in own[.35]) >= 5, "honest invented ensembles hold most of their departures")
check(abs(said[0]) < .3 and sum(q[0] > 0 for _, q in own[0]) <= 1, "ones that know nothing hold next to none")
null = np.mean([p.slope(p.table_held(p.rows(*w), w[1], p.MAIN, k))[0] for w in some[.35] for k in (1, 3, 5)])
check(abs(null) < .12, "against another winter's gauge even the honest ones hold none")

# --- storms, days and ranges ---
odds = p.table_odds(rs, gg, p.MAIN)
k = [o for o in odds if o[2] >= p.SHOWN]
check(len(k) > 30 and np.mean([o[3] >= p.BIG[o[0]] for o in k]) > np.mean([o[4] for o in k]), "in an honest ensemble a storm on the chart comes more often than usual")
flat = r._replace(x={f: np.ones((13, 3)) for f in p.PAIR})
spike = r._replace(x={f: np.ones((13, 3)) + 2 * (np.arange(1, 14) == 10)[:, None] for f in p.PAIR})
check(p.named_day(flat, 9, 13) is None and p.named_day(spike, 9, 13) == 1 and p.named_day(spike, 4, 8) is None, "only a day that stands out is named")
dr = p.Draws([D(2020, 11, 14) + p.D1 * i for i in range(100)], n=50)
check(len(dr.blocks) == 10 and set(dr.w.sum(1)) == {10}, "ten-day blocks, redrawn whole")
check(p.Draws([D(2020, 11, 14), D(2021, 11, 14)], n=50).w.min() == 1, "a winter is never redrawn from another")

# --- the words ---
check([p.say_held(.3, q) for q in ((-.1, .4), (-.1, .9), (.1, .9), (.1, 1.1))]
      == ["No useful signal", "No signal shown", "Signal, overstated", "Signal, not shown overstated"], "slope words")
check([p.say_factor(*q) for q in ((1.02, (.95, 1.09)), (1.2, (1.1, 1.3)), (1.05, (1.01, 1.12)), (.8, (.7, 1.02)))]
      == ["Holds", "Needs its own", "Not settled", "Not settled"], "factor words")
check([p.say_range(*q, .8) for q in ((.7, (.6, .78)), (.7, (.6, .85)), (.8, (.72, .88)), (.9, (.82, .95)))]
      == ["Too narrow", "Not settled", "About right", "Too wide"], "range words")
check(p.say_odds(19, (2, 3), (.5, .9)) == "Counts only" and p.say_odds(20, (1.1, 3), (.5, .9)) == "Means something; came less often than said"
      and p.say_odds(20, (.9, 3), (.5, 1.2)).startswith("Not shown to beat the calendar"), "storm words")
check([p.say_day(*q) for q in ((1.5, (1.01, 2)), (1.4, (1.2, 1.6)), (1.8, (.9, 2)))] == ["The day means something", "A weak hint", "No day shown"], "day words")
check([p.say_ai(1.3, (1.2, 1.4), f) for f in (1.2, 1.1, .9)] == ["Needs its own", *["Needs its own, but this fall disagrees"] * 2] and p.say_ai(1.0, (.95, 1.05), 1.3) == "Holds", "an AI factor needs this fall to agree")
check(p.say_held(.3, (.05, .9), .1) == "No signal shown" and p.say_held(.3, (.05, .9), -.1) == "Signal, overstated", "a signal must clear what other winters' gauges give")
run = subprocess.run([sys.executable, str(HERE.parent / "research/plume15.py"), "score", "x", "y"], capture_output=True, text=True)
check(run.returncode != 0 and "Usage" in run.stderr, "score refuses to run before the review")
print("all passed")
