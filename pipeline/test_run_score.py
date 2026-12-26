#!/usr/bin/env python3
"""Checks for the newest-run test (research/PLAN.md section 32). Invented data only; no network, no pytest.
Run: python3 pipeline/test_run_score.py   (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys
import tempfile
import warnings

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_archive as ra  # noqa: E402
import run_score as rs  # noqa: E402

T0 = dt.datetime(2024, 11, 14)
H6 = dt.timedelta(hours=6)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(fn, what):
    try:
        fn()
    except ValueError:
        return check(True, what)
    check(False, what)


# --- the reader ---
run = dt.datetime(2025, 1, 15, 6)
stamps = [(run + dt.timedelta(hours=h - 6)).strftime("%Y-%m-%dT%H:%M") for h in range(0, 24 * 7)]
vals = [None] * 7 + [float(h) for h in range(1, 145)] + [None] * (24 * 7 - 151)
answer = {"utc_offset_seconds": 0, "hourly_units": {"precipitation": "mm"}, "hourly": {"time": stamps, "precipitation": vals}}
got = ra.parse(answer, run, 1)[0]
check(got[0] == 1 and got[-1] == 144 and len(got) == 144, "an 06z run is read from its first hour to hour 144")
refused(lambda: ra.parse(answer, run - H6, 1), "an answer that starts at another hour is refused")
refused(lambda: ra.parse([answer], run, 2), "a missing place is refused")
every = list(ra.runs(2024))
check(every[0] == dt.datetime(2024, 11, 13) and every[-1] == dt.datetime(2025, 4, 14, 18) and len(every) == 612, "a winter is every run from Nov 13 to Apr 14")
tmp = pathlib.Path(tempfile.mkdtemp())
ra.write(tmp / "x.csv.gz", {("2025-01-15T06", "CLN"): [0.1, None, 2.0]})
check(ra.read(tmp / "x.csv.gz") == {("2025-01-15T06", "CLN"): [0.1, None, 2.0]}, "a blank hour stays blank on disk")

rng = np.random.default_rng(3)
api = {i: list(np.repeat(rng.gamma(0.3, 1.0, 88), 3)) for i in range(6)}
own = {h: [sum(api[i][:h]) for i in range(6)] for h in [*range(3, 145, 3), *range(150, 241, 6)]}
like, a, b = ra.compare(api, own)
check(max(like, key=like.get) == 0 and like[0] > 0.999 and abs(a - b) < 1e-9, "the file check: the same water on the same clock passes")
off = {i: v[1:] + [0.0] for i, v in api.items()}
check(max(ra.compare(off, own)[0], key=ra.compare(off, own)[0].get) == -1, "a service whose clock is an hour early is caught")

# --- the windows ---
d = dt.date(2025, 1, 15)
check(rs.window_hours(dt.datetime(2025, 1, 15), d, (3, 4), 8) == (80, 128), "days 3 to 4 at a SNOTEL gauge from a 00z run: hours 80 to 128")
check(rs.window_hours(dt.datetime(2025, 1, 14, 18), d, (3, 4), 11) == (89, 137), "the same days from the 18z run before, at the stake: hours 89 to 137")
check(abs(rs.water([25.4] * 144, 80, 128) - 48) < 1e-9, "48 hours of an inch an hour is 48 inches")
check(np.isnan(rs.water([1.0] * 144, 100, 145)) and np.isnan(rs.water([1.0, None, 1.0], 0, 3)) and np.isnan(rs.water(None, 0, 3)), "past the end, a blank hour or no run is blank, never 0")
for w, (step, hours) in rs.WINDOWS.items():
    a, b = map(int, w.split("-"))
    ends = [(rs.window_hours(t - dt.timedelta(hours=step * k), d, (a, b), 11)[1], ra.HOURS[(t - dt.timedelta(hours=step * k)).hour])
            for t in (dt.datetime(2025, 1, 15, h) for h in hours) for k in range(3)]
    check(all(e <= n for e, n in ends), f"days {w}: all three runs reach the end of the window at every start hour")
check(rs.window_hours(dt.datetime(2025, 1, 14, 6), d, (3, 4), 8)[1] > 144, "days 3 to 4 from 00z: the fourth run back stops short, as the rules say")


# --- invented winters ---
def table(seed, noise, shared=0.0, dry=0.6, wins=rs.WINDOWS):
    """Storms a few days long. noise[k]: how far off the run k steps back is (lognormal); shared: an error all of a time's runs have in common."""
    rng = np.random.default_rng(seed)
    out = {}
    for w in wins:
        step, hours = rs.WINDOWS[w]
        for ps in rs.REGIONS.values():
            n = 300 * len(hours) // 2
            truth = np.repeat(rng.gamma(0.5, 1.0, n // 8 + 1), 8)[:n]
            err = np.exp(np.array([rng.normal(0, s, n) if s else np.zeros(n) for s in noise]).T + np.repeat(rng.normal(0, shared, n // 8 + 1), 8)[:n, None])
            for p in ps:
                rows = []
                for i in range(n):
                    s = 2024 + (i >= n // 2)
                    j = i % (n // 2)
                    t = dt.datetime(s, 11, 14) + dt.timedelta(days=j // len(hours), hours=hours[j % len(hours)])
                    rows.append((t, s, (j // len(hours)) // 10, truth[i], list(dry * truth[i] * err[i])))
                out[p, w] = rs.make_rows(rows)
    return out


def read_label(t, w="3-4", n=1000):
    dr = rs.block_draws(t, (w,), n, 1)
    r = rs.pct(rs.redraw(t, w, dr), 2.5, 97.5)
    win = [rs.score(t, w, keep=lambda q, *_, s=s: q.season == s) for s in rs.SEASONS]
    return rs.label(rs.score(t, w), r, win, rs.score(t, w, guard=True))


sharp = table(1, (0.05, 0.8, 0.8, 0.8))
check(read_label(sharp) == "The newest is closer", "a planted better newest run is found")
check(read_label(table(2, (0.6, 0.6, 0.6, 0.6))) == "The average is closer", "three runs with separate errors: the average is found")
check(read_label(table(3, (0.01, 0.01, 0.01, 0.01), shared=0.6)) == "About the same", "runs that are all alike read about the same")
check(read_label(table(4, (0.45, 0.62, 0.62, 0.7), shared=0.4)) in ("Not decided", "The newest is slightly closer", "The average is slightly closer", "About the same", "The average is closer"), "a near tie gets one of the written labels")
g = rs.score(sharp, "3-4")
check(abs(g + rs.score(sharp, "3-4", a=rs.average(3), b=rs.newest)) < 1e-12, "swapping the sides flips the sign")
dr = rs.block_draws(sharp, ("3-4",), 50, 1)
ones = {k: np.ones(3) for k in dr}
check(np.allclose(rs.redraw(sharp, "3-4", ones), g), "a redraw that takes every block once gives the point gain")
late = lambda r: np.array([t.hour == 18 for t in r.time])  # noqa: E731
check(np.allclose(rs.redraw(sharp, "3-4", ones, b=rs.before, rows=late), rs.score(sharp, "3-4", b=rs.before, keep=lambda r, *_: late(r))), "one start hour alone: the redraw and the point gain agree")
check(rs.label(0.08, (0.02, 0.1), (0.1, 0.05), -0.01) == "Not decided", "ahead only by smoothing is not a win")
check(rs.label(-0.08, (-0.1, -0.02), (-0.1, -0.05), -0.01) == "The average is closer" and rs.label(-0.03, (-0.04, -0.01), (-0.1, -0.05), -0.01) == "The average is slightly closer", "the 5% line splits closer from slightly closer")
check(rs.label(0.08, (0.02, 0.1), (0.2, -0.01), 0.1) == "Not decided", "one winter the other way is no win")

# --- the factor ---
p = rs.PLACES[0]
r = sharp[p, "3-4"]
other = r.season == 2025
check(np.allclose(rs.factor(r)[0][~other], r.y[other].sum() / rs.average(3)(r)[other].sum()), "a winter's factor comes from the other winter")
bent = r._replace(y=np.where(other, r.y, r.y * 9))
check(np.allclose(rs.factor(bent)[0][~other], rs.factor(r)[0][~other]) and np.allclose(rs.refitted(bent, rs.newest)[~other], rs.refitted(r, rs.newest)[~other]), "changing a winter's gauge leaves its own factor and line alone")
check(rs.refitted(r, rs.newest).min() >= 0, "the refitted line never goes below 0")

# --- the jumps ---
ts = [T0 + dt.timedelta(days=x) for x in (0, 3, 5, 5.25, 9, 11)]
check(rs.first_votes(ts) == [ts[0], ts[3], ts[5]], "the first jump counts, five days after it drop, then the next first")
check(rs.first_votes(ts[:4]) == rs.first_votes(ts)[:2], "later runs never change an earlier vote")
flat = {(q, "3-4"): rs.make_rows([(dt.datetime(s, 11, 14) + dt.timedelta(days=i), s, i // 10, 0.5, [0.5] * 4) for s in rs.SEASONS for i in range(140)]) for q in rs.PLACES}
for (q, _), v in flat.items():
    if q in rs.REGIONS["Utah"]:
        v.f[7, 0], v.f[8, 0], v.f[30, 0], v.f[60, 0] = 1.6, 2.6, 0.62, 0.05          # up, a bigger one a day later, too small, down
st = rs.jumps(flat, "3-4")
check([(s[0], s[1].day, s[4]) for s in st] == [("Utah", 21, True), ("Utah", 13, False)], "a storm's vote is its first jump, not its widest; a small one is no jump; down counts too")
check(st[0][6]["newest"] > 1 and abs(st[0][6]["earlier"]) < 1e-9, "each side's miss is its own")
name, *_ = rs.jump_reading(st, rs.block_draws(flat, ("3-4",), 100, 1))
check(name == "Counts only", "under 20 storms: counts only")
with warnings.catch_warnings(), np.errstate(all="ignore"):          # weather that never varies leaves nothing to fit
    warnings.simplefilter("ignore")
    page = rs.report({(q, w): v for (q, _), v in flat.items() for w in rs.WINDOWS}, {}, {})
check("| Days 3 to 4 | Counts only | 2 (2 / 0 / 0) | | | | | |" in page, "and the page then prints no miss and no range")
two = [("Utah", dt.datetime(s, 12, 1) + dt.timedelta(days=6 * i), s, i // 2, True, {"newest": n, "average": 0.5, "earlier": e}, {"newest": n, "average": 0.5, "earlier": e})
       for i in range(12) for s, n, e in ((2024, 0.1, 0.9), (2025, 0.52, 0.9))]
each = {(s, b): np.ones(50) for s in rs.SEASONS for b in range(6)}
check(rs.jump_reading(two, each)[0] == "Not decided", "one winter the other way is no jump reading")
t = table(5, (0.02, 0.9, 0.9, 0.9), dry=1.0)
check(rs.jump_reading(rs.jumps(t, "3-4"), rs.block_draws(t, ("3-4",), 1000, 1))[0] == "Follow the newest", "jumps toward the truth read: follow the newest")
t = table(6, (0.9, 0.02, 0.02, 0.02), dry=1.0)
check(rs.jump_reading(rs.jumps(t, "3-4"), rs.block_draws(t, ("3-4",), 1000, 1))[0] == "Keep to the two earlier runs", "a jump away from two good runs reads: keep to those two")
two = [(*q[:5], {"newest": 0.9, "average": 0.5, "earlier": e}, {"newest": 0.9, "average": 0.5, "earlier": e}) for q, e in zip(two, (0.4, 0.6) * 12)]
check(rs.jump_reading(two, each)[0] == "Use the average", "the average ahead of the newest, and level with the two before it, reads: use the average")

# --- the page ---
rs.DRAWS = 200
t = table(7, (0.4, 0.5, 0.6, 0.7), shared=0.3)
for k, v in t.items():
    if k[1] == "3-4":
        v.f[[x.hour == 0 for x in v.time], 3] = np.nan
ens = {w: {k: rs.cut(v, np.array([x.hour == 0 for x in v.time])) for k, v in t.items() if k[1] == w} for w in ("1-2", "6-8")}
page = rs.report(t, {}, ens)
check("nan" not in page and page.count("\n| Days") == 6, "the page fills every cell, three windows twice")
print("all good")
