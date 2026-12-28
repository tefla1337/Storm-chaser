#!/usr/bin/env python3
"""Checks for the test of Colorado three to eight mornings out (research/PLAN.md section 76, stretch C and part 3). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_far.py        (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import gzip
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_far as h  # noqa: E402

cm, D, D1 = h.cm, dt.date, dt.timedelta(days=1)
g = np.random.default_rng(4)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def packed(path, head, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with (gzip.open if path.suffix == ".gz" else open)(path, "wt", newline="") as f:
        csv.writer(f).writerows([head, *rows])


def said(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        f(*a)
    return out.getvalue()


def refused(f, *a):
    try:
        f(*a)
    except SystemExit:
        return True
    return False


tmp = tempfile.TemporaryDirectory()
data = pathlib.Path(tmp.name) / "data"
runs, fall = data.parent / "runs", data.parent / "fall"
HEAD = ["issue", "place", "morning", "what", "m0", "m1"]

# ---------- invented winters: a daily snowfall shared by the resorts, seen in advance with an error that grows ----------
truth = {}
for y in cm.SIX:
    wet = np.repeat(g.random(40) < .5, 5)
    for i in range(175):
        truth[D(y, 11, 10) + D1 * i] = float(g.gamma(2, 2) if wet[i] else 0)
fc = {(f, y): [] for f in h.o.FAMS for y in cm.SIX}
for y in cm.SIX:
    for d in (D(y, 11, 14) + D1 * i for i in range(0, 140, 2)):
        for m in h.o.MORNINGS:
            for c in h.ah.HOME:
                v = truth.get(d + D1 * m, 0) * np.exp(g.normal(0, .06 * m))
                for f in h.o.FAMS:
                    for what, k in (("utah", 1), ("water", 1 / 15)):
                        fc[f, y].append((d, c, m, what, f"{.8 * v * k:.4f}", f"{1.2 * v * k:.4f}"))
for (f, y), rows in fc.items():
    packed(data / f"alta-or-home/{y}-{f}.csv.gz", HEAD, rows)
    if y == 2025:                                                                 # this winter's file, there by mistake: the same rows a year on
        packed(data / f"alta-or-home/2026-{f}.csv.gz", HEAD, [(d.replace(year=d.year + 1), *r) for d, *r in rows])
sky, hours = [], [6, 12, 18, 24, 30, 36, 42, 48, *range(60, 241, 12)]
for y in [*h.OLDER, *cm.SIX]:
    for d in (D(y, 11, 10) + D1 * i for i in range(0, 150, 2 if y > 2018 else 6)):
        for hour in hours:
            at = (d - D(y, 11, 1)).days + hour / 24
            for kind, v in (("t", -10 + 5 * np.sin(at / 3 + y)), ("u", 5 + 9 * np.sin(at / 5 + y)), ("v", 9 * np.cos(at / 4 + y))):
                sky.append((d, kind, hour, *[round(v + g.normal(0, .3), 2)] * 5))
        for hour in range(6, 241, 6):
            sky.append((d, "p", hour, *[round(float(g.gamma(.5, 3)), 2)] * 5))
packed(data / "storm-ski/gefs.csv.gz", ["run", "kind", "hour", "CLN", "JHRV", "CABTP", "SCEC2", "STORM"], sky)
prec = []
for s in h.GAUGE.values():
    for y in [*h.OLDER, *cm.SIX]:
        total = 5.
        for i in range(185):
            d = D(y, 11, 1) + D1 * i
            total += round(truth.get(d + D1, 0) / 12, 1) if y > 2018 else round(float(g.gamma(.5, .4)), 1)      # the report's morning is a day later
            prec.append((s, d, f"{total:.1f}"))
packed(data / "backtest/obs/snotel_daily.csv", ["triplet", "date", "prec"], prec)
packed(data / "backtest/obs/alta_collins_daily.csv", ["date", "new_snow", "new_water"], [])


def private(name, up=1.):
    rows = [(d, r, "no", int(up * v * 1.5 * np.exp(g.normal(0, .3)) + .5)) for r in cm.PLACES.values() for d, v in truth.items()]
    rows += [(D(2026, 12, 5), "Steamboat", "no", 40), (D(2024, 1, 10), "Steamboat", "yes", 99)]
    packed(data.parent / name, ["date", "resort", "estimated", "snow_in"], rows)
    return data.parent / name


REPORTS = private("reports.csv")

# ---------- the number ----------
n = h.numbers(data)
key = next(k for k, v in n.ours.items() if k[0] == "CABTP" and v > 3)
raw = {f: np.mean([float(x) for r in fc[f, cm.winter(key[1])] if r[:4] == (key[1], "CABTP", (key[2] - key[1]).days, "utah") for x in r[4:]]) for f in h.o.FAMS}
check(np.isclose(n.ours[key], (h.LEVEL["CABTP", "ecmwf"] * raw["ecmwf"] + h.LEVEL["CABTP", "gefs"] * raw["gefs"]) / 2, atol=1e-3), "the number is the middle of the two averages, each at Utah's own level at that place")
check(np.isclose(n.american[key], h.LEVEL["CABTP", "gefs"] * raw["gefs"], atol=1e-3) and np.isclose(n.ratio[key], 15, atol=.05) and np.isclose(n.water[key], raw["gefs"] / 15, atol=1e-3), "the American alone at its own level; the ratio and the water come before any level")
check(all(n.ours["HIGH", *k[1:]] == v for k, v in n.ours.items() if k[0] == "SMASS") and len(set(h.LEVEL)) == 10, "Highlands is read against Snowmass's number; a level for each place and family")

# ---------- this winter stays shut ----------
have = cm.reports(REPORTS)
check(max(k[2] for k in n.ours) < cm.LOCK, "this winter's forecasts are not opened, though their file is there")
check(refused(h.singles, h.Numbers({("STORM", D(2026, 12, 1), D(2026, 12, 5)): 9.}, {}, {}, {}), {**have, "STORM": {D(2026, 12, 5): 4.}}, lambda *_: None), "a number dated this winter is refused, not left out quietly")
check(D(2026, 12, 5) not in have["STORM"] and 99 not in have["STORM"].values(), "nor is a report of this winter, or an estimated one, read")
out = data.parent / "page.md"
for extra in ([], ["--yes"]):
    p = subprocess.run([sys.executable, str(ROOT / "research/colorado_far.py"), "read", str(data), str(REPORTS), str(out), *extra], capture_output=True, text=True)
    check(p.returncode != 0 and not out.exists(), f"read refuses without --reviewed {extra}")

# ---------- rows ----------
at = cm.weather(data)
rs = h.singles(n, have, at)
check(set(rs.lead) == set(range(3, 9)) and rs.f.min() >= 1 and len(np.unique(rs.place)) == 6, "single mornings 3 to 8 after the run, from 1\" forecast, six resorts")
m = rs.place == 0
day = np.argmax(np.bincount(rs.day[m]))
check((m & (rs.day == day)).sum() == 3 and h.mornings(rs, m & (rs.day == day)) == 1, "a morning forecast three times counts once")
ts, k = h.totals(n, have)
i = int(np.flatnonzero((k == 3) & (ts.place == 1))[5])
first = D.fromordinal(ts.day[i])
issue = first - D1 * int(ts.lead[i])
check(np.isclose(ts.f[i], sum(n.ours["CABTP", issue, first + D1 * j] for j in range(3))) and ts.r[i] == sum(have["CABTP"][first + D1 * j] for j in range(3)), "a total is its mornings' number and their reports")
check(set(ts.lead[k == 3]) == set(range(3, 8)) and set(ts.lead[k == 2]) == set(range(3, 9)) and ts.f.min() >= 2.5, "totals first due 3 to 7 or 8 mornings out, 3\"+ said in whole inches")
less = {**have, "CABTP": {d: v for d, v in have["CABTP"].items() if d != first + D1}}
q, kk = h.totals(n, less)
check(not ((q.place == 1) & (q.day == ts.day[i]) & (q.lead == ts.lead[i])).any(), "a total with a report missing is left out")
check(np.allclose(h.look(rs, n.ours), rs.f) and np.allclose(h.look_totals(ts, k, n.ours), ts.f), "another table is read on the same rows")

# ---------- the gauges ----------
water = h.gauged(data)
d = next(d for d in sorted(truth) if d.year == 2023 and truth[d] > 5)
check(np.isclose(water["STORM"][d], round(truth[d] / 12, 1)), "a report's morning goes with the gauge's day before")
packed(data.parent / "one/backtest/obs/snotel_daily.csv", ["triplet", "date", "prec"], [(h.GAUGE["STORM"], D(2010, 1, i), 7 + (i >= 10)) for i in range(5, 16)])
packed(data.parent / "one/backtest/obs/alta_collins_daily.csv", ["date", "new_snow", "new_water"], [])
one = h.gauged(data.parent / "one")["STORM"]
check([d for d, v in one.items() if v] == [D(2010, 1, 11)], "an inch on the gauge's 10th is the report of the 11th")
packed(data.parent / "one/storm-ski/gefs.csv.gz", ["run", "kind", "hour", "CLN", "JHRV", "CABTP", "SCEC2", "STORM"],
       [(D(y, 1, 6), "p", x, 0, 0, 1, 2 * (x == 114), 25.4 * (90 <= x <= 108)) for y in (2010, 2021) for x in range(6, 241, 6)])
old = h.old_numbers(data.parent / "one")
check(np.isclose(old["STORM", D(2010, 1, 6), D(2010, 1, 10)], 40) and np.isclose(sum(v for k, v in old.items() if k[0] == "STORM"), 40), "older winters: the four six-hour waters of the report's 24 hours, in tenths of an inch")
check(np.isclose(old["CO070", D(2010, 1, 6), D(2010, 1, 11)], 2 / 2.54) and {k[1].year for k in old} == {2010}, "Copper's is storm-ski's SCEC2 column; none of the six recent winters is in it")

# ---------- the slices, with six forecasts of a morning in the rows ----------
sl, names, sizes = h.slices(rs)
check(len(sl) == 16 and len(names) == 7 and sizes == list(sl)[7:10], "sixteen slices: seven by weather, three sizes, three parts of the winter, three of days ahead")
fake = cm.invented(rs, np.random.default_rng(1), sl)
lot = h.one_a_morning(rs, fake, np.random.default_rng(1))
key = rs.place * 10_000_000 + rs.day
check(all(len(set(lot[key == x])) == 1 for x in np.unique(key)[:50]) and any(len(set(fake[key == x])) > 1 for x in np.unique(key)[:50]), "invented reports: one a morning, whichever forecast it is set beside")
dr = cm.redraws(rs, 120)
plant = np.where((sl["coldest third"] == 1) & (rs.place == 2), 2.5, 1)
got, chance = h.read_slices(rs._replace(r=rs.f * plant * np.exp(np.random.default_rng(2).normal(0, .1, len(rs.f)))), dr)
hit = {(q.name, q.place): q for q in got}
check(hit["coldest third", "Copper"].word == "Steady miss" and hit["coldest third", "Steamboat"].word == "Not shown", "a planted miss is found where it is, and not next door")
check(chance.shape == (120, 16, 7) and hit["coldest third", "Copper"].mornings == h.mornings(rs, (sl["coldest third"] == 1) & (rs.place == 2)) < ((sl["coldest third"] == 1) & (rs.place == 2)).sum(), "chance covers every slice at every resort; mornings are counted once")
alone = {(q.name, q.place): q.whole for q in cm.read(rs._replace(r=lot), {"3 to 6\" forecast": sl["3 to 6\" forecast"]}, dr, sized=False)}
every = {(q.name, q.place): q.whole for q in h.read_slices(rs._replace(r=lot), dr)[0]}
check(all(every[k] >= v for k, v in alone.items()) and any(every[k] > v for k, v in alone.items()), "\"anywhere\" is over all the slices, not only over its own kind")
low = [cm.Slice("coldest third", "Steamboat", .8, (.7, .9), .01, .01, [.8, .8, 1.2, 1.3, np.nan, np.nan], 4, "Steady miss", 100, 9)]
was, cm.read = cm.read, lambda *a, **k: low
check(h.read_slices(rs._replace(r=lot), dr[:3])[0][0].word == "Not shown", "a winter without the slice is no vote for a miss that goes down")
cm.read = was

# ---------- the older winters, water or snow, the fix ----------
orow = h.old_rows(data, water)
check(set(orow.winter) == set(h.OLDER) and set(orow.place) == {0, 1, 2} and orow.f.min() >= 1, "older rows: fifteen winters, three places, 0.10\" and up")
with h.winters(h.OLDER):
    osl = cm.by_weather(orow)
up = orow._replace(r=orow.f * np.where(osl["windiest third"] == 1, 1.6, 1) * np.exp(np.random.default_rng(3).normal(0, .1, len(orow.f))))
o = h.older(up, cm.redraws(up, 100))
check(cm.SIX == tuple(range(2020, 2026)) and len(o) == 28, "the shared tests are back on the six winters afterwards; seven slices at three places and all together")
q = o["windiest third", "Steamboat"]
check(h.holds(q, True) == "Holds in older winters" and h.holds(q, False) == "Goes the other way" and h.holds(None, True) == "No gauge that far back", "a planted miss holds, asked the way it goes; the other way round it goes the other way")
check(np.isclose(q.index, 1.6, atol=.1) and q.same[1] == 15, "its size comes back, in all fifteen winters")
wet = h.water_or_snow(rs, n, water, dr[:20])
check({p for _, p in wet} == {"All of them", "Steamboat", "Winter Park", "Copper", "A-Basin"} and {s for s, _ in wet} == set(sl), "water or snow at the four with a gauge close, every slice")
mild = {(h.CODES[p], D.fromordinal(d)) for p, d, x in zip(rs.place, rs.day, sl["mildest third"]) if x == 1}
wetter = {c: {d: v * (2 if (c, d) in mild else 1) for d, v in x.items()} for c, x in water.items()}
a, b, _ = h.water_or_snow(rs, n, wetter, dr[:20])["mildest third", "Winter Park"]
a0, b0, _ = wet["mildest third", "Winter Park"]
check(a[0] > 1.5 * a0[0] and b[0] < .7 * b0[0], "more water at the gauge shows as water; the reports, unchanged, then as less snow an inch of it")
z = rs._replace(r=rs.f * np.array([2, 1, 1, 1, 1, .5])[rs.place])
two = h.some(rs, np.isin(rs.winter, (2020, 2021)))
two = two._replace(r=two.f * np.where(two.winter == 2020, 1, 2))
check(np.allclose(h.own_factor(z), z.r) and np.allclose(h.own_factor(two), two.f * np.where(two.winter == 2020, 2, 1)), "each resort's own factor, made without the winter it is used on")
check(h.same_way(1.2, 1.1) and not h.same_way(1.2, 1.05) and h.same_way(.8, .9) and not h.same_way(.8, .95), "the American goes the same way from 1.10, or 0.91")
check(h.follows("Steady miss", "Helps", False) == "put to Aybars" and "old version" in h.follows("Steady miss", "Helps", True) and "never a multiplier" in h.follows("Steady miss", "Not shown", False) and "lead" in h.follows("Lead", "Helps", False), "what follows from each word")

# ---------- Utah's level: this fall's charts against the same runs' raw forecasts, no report ----------
rows, days = {f: [] for f in h.o.FAMS}, [D(2026, 11, 17) + D1 * i for i in range(12)]
up = {"STORM": 1.5, "CABTP": 2.}
for c in h.ah.HOME:
    for d in days:
        snow = g.gamma(1, 3, 10)                                                  # report mornings 0 to 9: 24 hours from 5 am MST the day before, step 24 (m - 1) + 12
        line = [float(sum(snow[j] * min(max((6 * (s + 1) - 24 * (j - 1) - 12) / 24, 0), 1) for j in range(1, 10))) for s in range(40)]
        for f in h.o.FAMS:
            rows[f] += [(d, c, m, what, *[f"{snow[m] * w:.4f}"] * 2) for m in h.o.MORNINGS for what, w in (("utah", 1), ("water", 1 / 15))]
        by = up.get(c, 1.) * (1.5 if c == "SMASS" and d >= days[6] else 1)        # Snowmass's moves in mid fall
        path = runs / f"utah/{c.lower()}-fam/{d:%Y%m%d}00.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"status": "read", "flags": {f: [""] * 40 for f in h.o.FAMS}, **{f: [round(by * x, 3) for x in line] for f in h.o.FAMS}}))
        path.with_name(f"{d:%Y%m%d}12.json").write_text("{}")
for f in h.o.FAMS:
    packed(fall / f"2026-{f}.csv.gz", HEAD, rows[f])
text = said(h.level, data, runs, str(fall))
got = {}
with contextlib.redirect_stdout(io.StringIO()):
    got = h.level(data, runs, str(fall))
check(np.isclose(got["STORM", "ecmwf"], 1.5, atol=.01) and np.isclose(got["CABTP", "gefs"], 2, atol=.01) and np.isclose(got["CO070", "gefs"], 1, atol=.01), "Utah's level comes back, morning set against its own 24 hours of the chart")
gaps = [abs(r[4] - up["STORM"] * r[5]) for r in h.lines(data, runs, str(fall)) if r[0] == "STORM"]
check(max(gaps) < .02 and len(gaps) == 2 * 12 * 7, "each morning by itself, 3 to 9")
check(all(("NO: " in x) == ("Snowmass" in x) for x in text.splitlines() if x.startswith("|") and "ensemble" not in x and "---" not in x), "a level that moves in mid fall is called unsteady, the others not")
check("DIFFERS" in text, "a level that is not the one in the code says so")
asked, was, days_was = [], h.ah.pull, h.p15.issue_days
h.ah.pull = lambda o, s: asked.append((s, h.p15.issue_days(2026)))
h.pull(fall, runs)
h.ah.pull, h.p15.issue_days = was, days_was
check(asked == [([2026], days)], "the pull asks for the 00z runs with a chart and no others")

# ---------- nothing before the read sees an amount ----------
seen, was = [], cm.rows
cm.rows = lambda numbers, have, sky: seen.append(max((v for x in have.values() for v in x.values()), default=0)) or was(numbers, have, sky)
check(said(h.counts, data, REPORTS) == said(h.counts, data, private("other.csv", 5.)) and len(seen) == 8 and max(seen) == 0, "counts come out the same whatever the reports and gauges say: every amount is blanked before it meets a forecast")
job = ("coldest third", 1.4, True, range(1), 20)
check(h.tried((data, REPORTS, *job)) == h.tried((data, data.parent / "other.csv", *job)) and h.tried_level((data, REPORTS, .2, range(1), 20)) == h.tried_level((data, data.parent / "other.csv", .2, range(1), 20)), "and so do the tries")
h.tried_older((data, "coldest third", 1.4, range(1), 20))
check(max(seen) == 0, "theirs are blanked too")
cm.rows = was

# ---------- the whole path ----------
h.read(data, REPORTS, out, 60)
page, sheet = out.read_text(), list(csv.DictReader(open(out.with_suffix(".csv"))))
for part in ("## 1. The level", "Said / came / both", "## 2. The slices", "chance alone gives about", "## 3. Confirming", "## 4. Would a fix have helped?", "15 older winters", "water or snow"):
    check(part in page, f"the page holds: {part}")
check(all(x in page for x in cm.SHORT.values()) and len({(r["slice"], r["resort"]) for r in sheet}) == len(sheet) == page.split("## 2.")[1].split("## 3.")[0].count(" of 6 | ") + page.split("## 2.")[1].split("## 3.")[0].count(" of 5 | "), "every slice's row at every resort, on the page and in the sheet")
check(not re.search(r"\d{4}-\d\d-\d\d|\d{8}|Jan |Dec \d", page + out.with_suffix(".csv").read_text()), "no date on either")
hits = [r for r in sheet if r["word"] != "Not shown"]
tail = page.split("## 3.")[1]
check(hits and all(tail.split("## 4.")[0].count(f"| {r['slice']}, {r['resort']}: ") == 1 and tail.split("## 4.")[1].count(f"| {r['slice']}, {r['resort']}: ") == 1 for r in hits), "each steady miss and lead has its checks and its fix")
print("all good")
