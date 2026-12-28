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
check(np.isclose(n.american[key], h.LEVEL["CABTP", "gefs"] * raw["gefs"], atol=1e-3) and np.isclose(n.european[key], h.LEVEL["CABTP", "ecmwf"] * raw["ecmwf"], atol=1e-3) and np.isclose(n.ratio[key], 15, atol=.05) and np.isclose(n.water[key], raw["gefs"] / 15, atol=1e-3), "each family alone at its own level; the ratio and the water come before any level")
check(all(n.ours["HIGH", *k[1:]] == v for k, v in n.ours.items() if k[0] == "SMASS") and len(set(h.LEVEL)) == 10, "Highlands is read against Snowmass's number; a level for each place and family")

# ---------- this winter stays shut ----------
have = cm.reports(REPORTS)
check(max(k[2] for k in n.ours) < cm.LOCK, "this winter's forecasts are not opened, though their file is there")
check(refused(h.singles, {("STORM", D(2026, 12, 1), D(2026, 12, 5)): 9.}, {**have, "STORM": {D(2026, 12, 5): 4.}}, lambda *_: None), "a number dated this winter is refused, not left out quietly")
check(D(2026, 12, 5) not in have["STORM"] and 99 not in have["STORM"].values(), "nor is a report of this winter, or an estimated one, read")
out = data.parent / "page.md"
for extra in ([], ["--yes"]):
    p = subprocess.run([sys.executable, str(ROOT / "research/colorado_far.py"), "read", str(data), str(REPORTS), str(out), *extra], capture_output=True, text=True)
    check(p.returncode != 0 and not out.exists(), f"read refuses without --reviewed {extra}")

# ---------- rows ----------
at = cm.weather(data)
rs = h.singles(n.ours, have, at)
check(set(rs.lead) == set(range(3, 9)) and rs.f.min() >= 1 and len(np.unique(rs.place)) == 6, "single mornings 3 to 8 after the run, from 1\" forecast, six resorts")
m = rs.place == 0
day = np.argmax(np.bincount(rs.day[m]))
check((m & (rs.day == day)).sum() == 3 and cm.mornings(rs, m & (rs.day == day))[0, -1] == 1, "a morning forecast three times counts once")
ts, k = h.totals(n.ours, have)
i = int(np.flatnonzero((k == 3) & (ts.place == 1))[5])
first = D.fromordinal(ts.day[i])
issue = first - D1 * int(ts.lead[i])
check(np.isclose(ts.f[i], sum(n.ours["CABTP", issue, first + D1 * j] for j in range(3))) and ts.r[i] == sum(have["CABTP"][first + D1 * j] for j in range(3)), "a total is its mornings' number and their reports")
check(set(ts.lead[k == 3]) == set(range(3, 8)) and set(ts.lead[k == 2]) == set(range(3, 9)) and ts.f.min() >= 2.5, "totals first due 3 to 7 or 8 mornings out, 3\"+ said in whole inches")
less = {**have, "CABTP": {d: v for d, v in have["CABTP"].items() if d != first + D1}}
q, kk = h.totals(n.ours, less)
check(not ((q.place == 1) & (q.day == ts.day[i]) & (q.lead == ts.lead[i])).any(), "a total with a report missing is left out")
st = h.stretch(n, have, at)
check(np.allclose(h.look(rs, n.ours), rs.f) and np.allclose(st.others["The American alone"][0].f, h.look(st.others["The American alone"][0], n.american)) and [k for k, o in st.others.items() if o[2]] == ["The American alone"], "each family is read on its own mornings; only the American hasn't changed since")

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

# ---------- the older winters, water or snow, the fix ----------
orow = h.old_rows(data, water)
check(set(orow.winter) == set(h.OLDER) and set(orow.place) == {0, 1, 2} and orow.f.min() >= 1, "older rows: fifteen winters, three places, 0.10\" and up")
with h.winters(h.OLDER):
    osl = cm.by_weather(orow)
up = orow._replace(r=orow.f * np.where(osl["windiest third"] == 1, 1.6, 1) * np.exp(np.random.default_rng(3).normal(0, .1, len(orow.f))))
o = h.older(up, cm.redraws(up, 100))
check(cm.SIX == tuple(range(2020, 2026)) and len(o) == 28, "the shared tests are back on the six winters afterwards; seven slices, the mild beside the cold among them, at three places and all together")
q = o["windiest third", "Steamboat"]
check(h.holds(q, True) == "Holds in older winters" and h.holds(q, False) == "Goes the other way" and h.holds(None, True) == "No gauge that far back", "a planted miss holds, asked the way it goes; the other way round it goes the other way")
check(np.isclose(q.index, 1.6, atol=.1) and q.same[1] == 15, "its size comes back, in all fifteen winters")
sl = cm.slices(rs)
wet = h.water_or_snow(rs, n, water, cm.redraws(rs, 20))
check({p for _, p in wet} == {"All of them", "Steamboat", "Winter Park", "Copper", "A-Basin"} and {s for s, _ in wet} == {*sl, cm.MILD}, "water or snow at the four with a gauge close, every slice")
mild = {(h.CODES[p], D.fromordinal(d)) for p, d, x in zip(rs.place, rs.day, sl["mildest third"]) if x == 1}
wetter = {c: {d: v * (2 if (c, d) in mild else 1) for d, v in x.items()} for c, x in water.items()}
a, b, _ = h.water_or_snow(rs, n, wetter, cm.redraws(rs, 20))["mildest third", "Winter Park"]
a0, b0, _ = wet["mildest third", "Winter Park"]
check(a[0] > 1.5 * a0[0] and b[0] < .7 * b0[0], "more water at the gauge shows as water; the reports, unchanged, then as less snow an inch of it")
back = h.checked({("windiest third", "Steamboat"): q})[1]
check("Holds in older winters: 1." in back("windiest third", "Steamboat", True)[0] and back("windiest third", "Steamboat", False)[0].startswith("Goes the other way") and back("windiest third", "Snowmass", True) == ["No gauge that far back"] and back("March and April", "Steamboat", True) == ["Not a weather slice"], "the page's cell on the older winters")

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
cm.rows = lambda numbers, have, sky: seen.append(all(np.isnan(v) for x in have.values() for v in x.values())) or was(numbers, have, sky)
check(said(h.counts, data, REPORTS) == said(h.counts, data, private("other.csv", 5.)) and len(seen) > 8 and all(seen), "counts come out the same whatever the reports and gauges say: every amount is blanked before it meets a forecast")
h.tried_older((data, "coldest third", 1.4, range(1), 20))
check(all(seen), "and before the tries")
cm.rows = was

# ---------- the whole path ----------
h.read(data, REPORTS, out, 60, 60)
page, sheet = out.read_text(), list(csv.DictReader(open(out.with_suffix(".csv"))))
for part in ("**1. The level.**", "said / came / both", "**2. The slices.**", "**Alta's pattern.**", "**3. Checks on each.**", "**4. Would a fix have helped?**", "15 older winters", "water or snow"):
    check(part in page, f"the page holds: {part}")
check(all(x in page for x in cm.WHERE) and len({(r["kind"], r["what"], r["where"]) for r in sheet}) == len(sheet) > 80, "every row at every resort in the sheet")
check(not re.search(r"\d{4}-\d\d-\d\d|\d{8}|Jan |Dec \d", page + out.with_suffix(".csv").read_text()), "no date on either")
print("all good")
