#!/usr/bin/env python3
"""Is the newest European single run closer than the average of the last few? Rules, readings and limits: research/PLAN.md section 32.

Usage: run_score.py <research-data checkout> <out.md>

Reads newest-run/<season>-hres.csv.gz (run_archive.py), backtest/obs/ and, for one table printed beside, ensembles/. Needs numpy.
Writes aggregates only.

Terms (section 32): a row is one place, window and issue time (the start of the newest run). The factor for a place, window and
winter is gauge total over three-run-average total in the other winter, the same for every side. A miss is |forecast x factor - gauge|,
inches; a place's average miss is divided by its average gauge water; regions count a third each. Gain: above 0, the newest is closer.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

from ens_archive import places
from ens_score import NAMES, PLACES, REGIONS, block_draws, gain, gauge_days, pc, pct, region_mean, rg
from run_archive import SEASONS, read

WINDOWS = {"3-4": (6, (0, 6, 12, 18)), "1-2": (6, (0, 6, 12, 18)), "6-8": (12, (0, 12))}     # hours between runs, start hours
MAIN = "3-4"
FIRST, LAST = (11, 14), (4, 15)          # first issue date, last gauge day a window may hold
DRAWS, SEED, BLOCK_DAYS, CHUNK = 10_000, 20261226, 10, 500
CLOSER, SAME = 0.05, 0.05
RATIO, GAP, STORM_DAYS, MIN_STORMS = 1.5, 0.30, 5, 20
WET = 0.50
IN_MM = 25.4

# One place and window, arrays by row. f is (row, 4): the run started at T, then the three before it, raw inches; the fourth may be nan.
Rows = collections.namedtuple("Rows", "time season block y f")


# ---------- reading ----------
def window_hours(run, day, window, start_z):
    """Hours after `run` where the window counted from `day` starts and ends."""
    a, b = window
    lo = dt.datetime.combine(day, dt.time(start_z)) + dt.timedelta(days=a) - run
    return int(lo.total_seconds() // 3600), int(lo.total_seconds() // 3600) + 24 * (b - a + 1)


def water(hours, lo, hi):
    """Inches from hour lo to hour hi of a run (hours[0] is the first hour), or nan if any is blank or past its end."""
    v = hours[lo:hi] if hours and lo >= 0 and hi <= len(hours) else [None]
    return float("nan") if None in v else sum(v) / IN_MM


def load(data_dir):
    """({(place, window): Rows}, {(place, window): {reason: n}})"""
    gauge, starts = gauge_days(data_dir / "backtest/obs"), {p: places()[p][2] for p in PLACES}
    out, gaps = {}, collections.defaultdict(collections.Counter)
    runs = {s: read(data_dir / f"newest-run/{s}-hres.csv.gz") for s in SEASONS}
    for p in PLACES:
        for w, (step, hours) in WINDOWS.items():
            a, b = map(int, w.split("-"))
            rows = []
            for s in SEASONS:
                day = first = dt.date(s, *FIRST)
                while day + dt.timedelta(days=b) <= dt.date(s + 1, *LAST):
                    y = [gauge[p].get(day + dt.timedelta(days=k)) for k in range(a, b + 1)]
                    for h in hours:
                        t = dt.datetime.combine(day, dt.time(h))
                        f = []
                        for k in range(4):
                            r = t - dt.timedelta(hours=step * k)
                            f.append(water(runs[s].get((r.strftime("%Y-%m-%dT%H"), p)), *window_hours(r, day, (a, b), starts[p])))
                        if None in y:
                            gaps[p, w]["gauge gap"] += 1
                        elif np.isnan(f[:3]).any():
                            gaps[p, w]["a run missing or blank"] += 1
                        else:
                            rows.append((t, s, (day - first).days // BLOCK_DAYS, sum(y), f))
                    day += dt.timedelta(days=1)
            out[p, w] = make_rows(rows)
    return out, gaps


def make_rows(rows):
    return Rows([r[0] for r in rows], np.array([r[1] for r in rows]), np.array([r[2] for r in rows]),
                np.array([r[3] for r in rows], float), np.array([r[4] for r in rows], float))


def cut(r, k):
    return Rows([t for t, i in zip(r.time, k) if i], r.season[k], r.block[k], r.y[k], r.f[k])


# ---------- the score ----------
def newest(r):
    return r.f[:, 0]


def average(n):
    return lambda r: r.f[:, :n].mean(axis=1)


def before(r):
    return r.f[:, 1]


def earlier(r):
    return r.f[:, 1:3].mean(axis=1)


def factor(r, base=average(3), weight=None):
    """Each row's factor, (draw, row), from the other winter only."""
    w = np.ones((1, len(r.y))) if weight is None else weight
    out, x = np.empty(w.shape), base(r)
    for s in np.unique(r.season):
        other = r.season != s
        out[:, ~other] = ((w[:, other] @ r.y[other]) / (w[:, other] @ x[other]))[:, None]
    return out


def refitted(r, side):
    """The smoothing guard: a side's own straight line, fitted on the other winter, nothing below 0."""
    x, out = side(r), np.empty(len(r.y))
    for s in np.unique(r.season):
        other = r.season != s
        slope, base = np.polyfit(x[other], r.y[other], 1)
        out[~other] = np.maximum(base + slope * x[~other], 0)
    return out


def score(table, win, a=newest, b=average(3), regions=REGIONS, keep=None, guard=False, own=False):
    """Point gain of a over b. keep(r, factored a, factored b) may choose rows; factors always come from every row. own: a factor a side."""
    miss = ({}, {})
    for p in (p for ps in regions.values() for p in ps):
        r = table[p, win]
        got = [refitted(r, s) if guard else s(r) * factor(r, s if own else average(3))[0] for s in (a, b)]
        k = np.ones(len(r.y), bool) if keep is None else keep(r, *got)
        if not k.any():
            return float("nan")
        for m, x in zip(miss, got):
            m[p] = np.abs(x - r.y)[k].mean() / r.y.mean()
    return float(gain(*(region_mean(m, regions) for m in miss)))


def redraw(table, win, draws, a=newest, b=average(3), regions=REGIONS, own=False, rows=None):
    """score()'s gain, once a draw. rows(r) may choose rows without looking at a forecast's amount; factors always come from every row."""
    n, res = len(next(iter(draws.values()))), []
    for lo in range(0, n, CHUNK):
        miss = ({}, {})
        for p in (p for ps in regions.values() for p in ps):
            r = table[p, win]
            w = np.array([draws[int(s), int(k)][lo:lo + CHUNK] for s, k in zip(r.season, r.block)]).T
            k = np.ones(len(r.y), bool) if rows is None else rows(r)
            for m, side in zip(miss, (a, b)):
                off = np.abs(factor(r, side if own else average(3), w)[:, k] * side(r)[k] - r.y[k])
                m[p] = (w[:, k] * off).sum(axis=1) / w[:, k].sum(axis=1) / ((w @ r.y) / w.sum(axis=1))
        res.append(gain(*(region_mean(m, regions) for m in miss)))
    return np.concatenate(res)


def label(g, r95, winters, guard):
    """The first that fits. Every argument is signed: above 0 is the newest closer."""
    for who, s in (("The newest", 1), ("The average", -1)):
        if min(s * v for v in r95) > 0 and all(s * v > 0 for v in winters) and s * guard > 0:
            return f"{who} is closer" if s * g >= CLOSER else f"{who} is slightly closer"
    return "About the same" if max(abs(v) for v in r95) <= SAME else "Not decided"


# ---------- after a big jump ----------
SIDES = {"newest": newest, "average": average(3), "earlier": earlier}


def first_votes(times):
    """The first counts, everything in the next STORM_DAYS days drops, then the next first. Never looks ahead."""
    out = []
    for t in sorted(times):
        if not out or t - out[-1] > dt.timedelta(days=STORM_DAYS):
            out.append(t)
    return out


def jumps(table, win, regions=REGIONS):
    """[(region, time, season, block, up?, {side: factored miss}, {side: raw miss})]"""
    out = []
    for region, ps in regions.items():
        by_time = collections.defaultdict(list)
        for p in ps:
            r = table[p, win]
            f = factor(r)[0]
            new, old = newest(r) * f, earlier(r) * f
            hit = (np.abs(new - old) >= GAP) & (np.maximum(new, old) >= RATIO * np.minimum(new, old))
            x = {k: s(r) for k, s in SIDES.items()}
            for i in np.flatnonzero(hit):
                by_time[r.time[i]].append((r.season[i], r.block[i], new[i] - old[i], {k: abs(v[i] * f[i] - r.y[i]) for k, v in x.items()},
                                           {k: abs(v[i] - r.y[i]) for k, v in x.items()}))
        for t in first_votes(by_time):
            v = by_time[t]
            out.append((region, t, int(v[0][0]), int(v[0][1]), sum(q[2] for q in v) > 0,
                        *({k: float(np.mean([q[c][k] for q in v])) for k in SIDES} for c in (3, 4))))
    return out


def jump_reading(storms, draws):
    """(label, {side: mean miss}, {side: raw mean miss}, {(a, b): 95% range of a's miss minus b's})"""
    if not storms:
        return "Counts only", {}, {}, {}
    fac, raw = ({k: float(np.mean([s[c][k] for s in storms])) for k in SIDES} for c in (5, 6))
    n = np.array([draws[s[2], s[3]] for s in storms])
    ok, span = n.sum(axis=0) > 0, {}
    for a, b in (("newest", "average"), ("newest", "earlier"), ("average", "earlier")):
        diff = np.array([s[5][a] - s[5][b] for s in storms])
        span[a, b] = pct((diff @ n)[ok] / n.sum(axis=0)[ok], 2.5, 97.5)
    lo, hi = span["newest", "average"]
    each = [np.mean([s[5]["newest"] - s[5]["average"] for s in storms if s[2] == w] or [0.0]) for w in SEASONS]
    if len(storms) < MIN_STORMS:
        name = "Counts only"
    elif hi < 0 and raw["newest"] <= raw["average"] and max(each) < 0:
        name = "Follow the newest"
    elif lo > 0 and raw["average"] <= raw["newest"] and min(each) > 0:
        stay = span["average", "earlier"][0] > 0 and raw["earlier"] <= raw["average"]
        name = "Keep to the two earlier runs" if stay else "Use the average"
    else:
        name = "Not decided"
    return name, fac, raw, span


# ---------- the page ----------
def ensemble(data_dir, table, win):
    """{(place, win): Rows} of 00z issue times with §14's saved ensemble mean in the fourth column."""
    out = {}
    mean = {}
    for s in SEASONS:
        with gzip.open(data_dir / f"ensembles/{s}-ecmwf.csv.gz", "rt") as f:
            rd = csv.reader(f)
            next(rd)
            for issue, place, w, *v in rd:
                if w == win and "" not in v:
                    mean[place, dt.date.fromisoformat(issue)] = float(np.mean([float(x) for x in v]))
    for p in PLACES:
        r = table[p, win]
        k = np.array([t.hour == 0 and (p, t.date()) in mean for t in r.time])
        c = cut(r, k)
        c.f[:, 3] = [mean[p, t.date()] for t in c.time]
        out[p, win] = c
    return out


def days(w):
    return "Days " + w.replace("-", " to ")


def cell(table, w, draws, **kw):
    rows = kw.pop("rows", None)
    point = score(table, w, keep=rows and (lambda r, *_: rows(r)), **kw)
    return f"{pc(point)}, {rg(pct(redraw(table, w, draws, rows=rows, **kw), 2.5, 97.5))}"


def report(table, gaps, ens):
    draws = {w: block_draws(table, (w,), DRAWS, SEED) for w in WINDOWS}
    L = ["# The newest European run against the average of the last three", "",
         "Rules: `research/PLAN.md` section 32. Script: `pipeline/run_score.py`. Water at gauges, not snow, winters 2024-25 and 2025-26. A gain above 0 means the newest run was closer, below 0 the average.", "",
         "| Window | Reading | Gain | 95% range | 2024-25 / 2025-26 | Smoothing guard | Rows | 10-day blocks |", "|---|---|---|---|---|---|---|---|"]
    for w in WINDOWS:
        g, r95 = score(table, w), pct(redraw(table, w, draws[w]), 2.5, 97.5)
        win = [score(table, w, keep=lambda r, *_, s=s: r.season == s) for s in SEASONS]
        gd = score(table, w, guard=True)
        L.append(f"| {days(w)}{'' if w == MAIN else ' (supporting)'} | **{label(g, r95, win, gd)}** | {pc(g)} | {rg(r95)} | {' / '.join(map(pc, win))} | {pc(gd)} | "
                 f"{sum(len(table[p, w].y) for p in PLACES)} | {len(draws[w])} |")
    L += ["", "## After a big jump", "", f"A jump: the newest and the average of the two runs before it are {RATIO} times and {GAP:.2f}\"+ apart after the factor. Average miss in inches of water; one vote a storm, the first jump to come in.", "",
          "| Window | Reading | Storms (Utah / Jackson / Colorado) | Miss: newest / average / earlier two | Without the factor | Newest minus average, 95% | Newest minus earlier | Average minus earlier |", "|---|---|---|---|---|---|---|---|"]
    for w in WINDOWS:
        st = jumps(table, w)
        name, fac, raw, span = jump_reading(st, draws[w])
        if name == "Counts only":
            L.append(f"| {days(w)}{'' if w == MAIN else ' (supporting)'} | Counts only | {len(st)} ({' / '.join(str(sum(s[0] == r for s in st)) for r in REGIONS)}) | | | | | |")
            continue
        L.append(f"| {days(w)}{'' if w == MAIN else ' (supporting)'} | **{name}** | {len(st)} ({' / '.join(str(sum(s[0] == r for s in st)) for r in REGIONS)}) | "
                 + " | ".join([" / ".join(f"{m[k]:.2f}" for k in SIDES) for m in (fac, raw)] + [f"{a:+.2f} to {b:+.2f}" for a, b in span.values()]) + " |")
    L += ["", "Jumps up and jumps down apart, no label:"]
    for w in WINDOWS:
        for up, name in ((True, "up"), (False, "down")):
            st = [s for s in jumps(table, w) if s[4] == up]
            if 0 < len(st) < MIN_STORMS:
                L.append(f"- {days(w)}, {name}: {len(st)} storms; too few to print more")
            elif st:
                near = collections.Counter(min(s[5], key=s[5].get) for s in st)
                L.append(f"- {days(w)}, {name}: {len(st)} storms; miss, newest / average / earlier two, " + " / ".join(f"{np.mean([s[5][k] for s in st]):.2f}" for k in SIDES)
                         + "; nearest on " + " / ".join(str(near[k]) for k in SIDES))
    L += ["", "## Beside, no verdict", "", "Gain of the newest run, with its 95% range.", "", "| Against | " + " | ".join(map(days, WINDOWS)) + " |", "|---|" + "---|" * len(WINDOWS)]
    L.append("| The average of two runs | " + " | ".join(cell(table, w, draws[w], b=average(2)) for w in WINDOWS) + " |")
    L.append("| The average of four runs, where the fourth reaches | " + " | ".join("not asked" if w == "6-8" else cell(table, w, draws[w], b=average(4), rows=lambda r: ~np.isnan(r.f[:, 3])) for w in WINDOWS) + " |")
    for z in (0, 6, 12, 18):
        L.append(f"| {z:02d}z against the one run before it | " + " | ".join(
            "none" if z not in WINDOWS[w][1] else cell(table, w, draws[w], b=before, rows=lambda r, z=z: np.array([t.hour == z for t in r.time])) for w in WINDOWS) + " |")
    for reg, ps in REGIONS.items():
        L.append(f"| {reg} alone, the average of three | " + " | ".join(cell(table, w, draws[w], regions={reg: ps}) for w in WINDOWS) + " |")
    L.append(f"| Only windows where the newest and the average of three come to {WET:.2f}\"+ on average | " + " | ".join(pc(score(table, w, keep=lambda r, a, b: (a + b) / 2 >= WET)) for w in WINDOWS) + " |")
    L += ["", "On 00z runs only, each side with its own factor. A gain above 0 means the first named was closer.", "", "| | " + " | ".join(map(days, ens)) + " |", "|---|" + "---|" * len(ens)]
    for name, side in (("newest run", newest), ("average of three runs", average(3))):
        L.append(f"| The ensemble's mean against the {name} | " + " | ".join(cell(t, w, draws[w], a=lambda r: r.f[:, 3], b=side, own=True) for w, t in ens.items()) + " |")
    L += ["", "## Rows left out", ""]
    L += [f"- {NAMES[p]}, {days(w).lower()}: " + ", ".join(f"{k} {n}" for k, n in sorted(c.items())) for (p, w), c in sorted(gaps.items()) if c] or ["None."]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    data = pathlib.Path(argv[0])
    table, gaps = load(data)
    pathlib.Path(argv[1]).write_text(report(table, gaps, {w: ensemble(data, table, w) for w in ("1-2", "6-8")}))


if __name__ == "__main__":
    main(sys.argv[1:])
