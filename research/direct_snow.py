#!/usr/bin/env python3
"""How close is our own snow total, the kind pipeline/direct_ens.py makes, to the Utah Snow Ensemble's charts at Alta and Jackson? Two calculations on the same model runs, not a test against the ground.
Rules, samples and reading: research/PLAN.md section 56. One-off; forecasts only, opens no report and no score.

  direct_snow.py DATA RUNS       DATA: a research-data checkout (our-start/2026-*). RUNS: a runs-<season> checkout (snow15, utah/<name>-fam, -lines and alta). Needs numpy. Prints.
"""
import collections
import datetime as dt
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_radar as ar  # noqa: E402
import fam_total as ft  # noqa: E402
import our_start as os_  # noqa: E402

FAMS = {"ecmwf": "European", "gefs": "American"}
FOLDER = {"ecmwf": "european", "gefs": "american"}
PLACES = {"CLN": "Alta", "JHRV": "Jackson"}
LAST = 7                                    # mornings
WET, LEAST = 1, {"24 h": 1, "72 h": 3, "storm": 3}         # inches, Utah's
WIDE = 1                                    # a total given as a wider range is dropped
RUNS, STORMS, BETTER = 10, 5, .75           # the reading's bars
Row = collections.namedtuple("Row", "place family length run first n utah raw raised older")


# ---------- Utah's ----------
def morning(run, m):
    """The end of morning m: 12Z, m days after the run's date."""
    return dt.datetime.combine(run.date() + dt.timedelta(days=m), dt.time(12), dt.timezone.utc)


def utah(runs, place, run, ends):
    """{family: (least, most)} between the first and last of `ends` on that run's chart; a family it can't give is left out."""
    try:
        r = ft.read_run(runs, place, f"{run:%Y%m%d%H}", ends)
    except (ValueError, FileNotFoundError):     # some 12z charts never came
        return {}
    return {f: r[f]["total"] for f in FAMS if "total" in r[f]}


def one(x):
    return None if x is None or x[1] - x[0] > WIDE else sum(x) / 2


# ---------- ours ----------
def live(runs, place, family, run):
    """{"raw", "raised"}: [morning 1 to LAST] inches from the 15-day chart's saved run, or None."""
    p = runs / "snow15" / FOLDER[family] / f"{run:%Y%m%d%H}.json"
    if not p.exists():
        return None
    j = json.loads(p.read_text())
    snow, water, every = np.mean(j["sum"][place], 0) / 10, np.array(j["water"][place]) / 100, j["every_h"]
    trim, bent = j.get("trim", {}).get(place, 1), j.get("bend", {}).get(place, ([0, 1], [1, 1], 0, 1))
    crest = ft.warmth(snow, water, trim, bent, every)
    ratio = np.clip((crest - ar.FIT[0]) / ar.FIT[1], 2, 35)
    up = ar.WATER[place][FAMS[family]] / j["raised"][place]                     # a run saved before a factor changed
    at = [int((morning(run, m) - run).total_seconds() // 3600 // every) for m in range(LAST + 1)]
    if at[0] < 0:
        raise ValueError("a run that starts after 12Z")
    raw = np.append(0, np.cumsum(np.diff(water) / j["raised"][place] * ratio))
    return {"raw": np.diff(raw[at]), "raised": np.diff(snow[at]) * up}


def fall(fc, place, family, run):
    """The same from the fall's rebuild; morning 1 isn't in it."""
    v = fc.get((family, "JHRV5" if place == "JHRV" else place, run.date()))
    if v is None or run.hour:
        return None
    first = lambda what: np.append(np.nan, v[what][:LAST - 1].mean(1))          # noqa: E731
    return {"raw": first("utah"), "raised": first("chart") * ar.WATER[place][FAMS[family]]}


# ---------- totals ----------
def spells(wet):
    """[(first, how many)] of the runs of True."""
    out = []
    for i, w in enumerate(wet):
        if w and i and wet[i - 1]:
            out[-1][1] += 1
        elif w:
            out.append([i, 1])
    return [tuple(x) for x in out]


def bridged(wet):
    """True, False or None (no reading) for mornings in a row: the gaps between two wet ones made wet. Written after the reading: the rules' own way, everywhere else here, takes a gap as dry."""
    out = list(wet)
    for i, w in enumerate(out):
        if w is None and i and out[i - 1] and next((x for x in out[i:] if x is not None), False):
            out[i] = True
    return out


def windows(middle, start, join=False):
    """[(length, first morning, mornings)] of one run. middle: {morning: the middle of Utah's two families, or None}. join: see bridged()."""
    days = range(start, LAST + 1)
    out = [("24 h", m, 1) for m in days] + [("72 h", m, 3) for m in days if m + 2 <= LAST]
    wet = [None if middle.get(m) is None else middle[m] >= WET for m in days]
    return out + [("storm", start + i, n) for i, n in spells(bridged(wet) if join else wet)]


def both(got):
    v = [one(got.get(f)) for f in FAMS]
    return None if None in v else sum(v) / 2


def rows(runs, ours, start, join=False):
    """(every Row, {(place, family): totals dropped for a wide range or no reading}, {(place, calendar morning): [middles]})."""
    out, lost, by_day = [], collections.Counter(), collections.defaultdict(list)
    for place, folder in (("CLN", "alta-fam"), ("JHRV", "jhrv-fam")):
        for p in sorted((runs / "utah" / folder).glob("*.json")):
            run = dt.datetime.strptime(p.stem + "+0000", "%Y%m%d%H%z")
            mine = {f: v for f in FAMS if (v := ours(place, f, run)) is not None}
            if not mine:
                continue
            middle = {m: both(utah(runs, place, run, [morning(run, m - 1), morning(run, m)])) for m in range(start, LAST + 1)}
            for m, v in middle.items():
                if v is not None:
                    by_day[place, morning(run, m).date()].append(v)
            for length, first, n in windows(middle, start, join):
                ends = [morning(run, first - 1), morning(run, first - 1 + n)]
                chart, older = utah(runs, place, run, ends), utah(runs, place, run - dt.timedelta(hours=12), ends)
                for f, v in mine.items():
                    said = one(chart.get(f))
                    if said is None:
                        lost[place, f] += 1
                    elif said >= LEAST[length]:
                        k = slice(first - 1, first - 1 + n)
                        out.append(Row(place, f, length, run, first, n, said, float(v["raw"][k].sum()), float(v["raised"][k].sum()), one(older.get(f))))
    return out, lost, by_day


def storms(by_day, place, join=False):
    """{calendar morning: which storm}: mornings in a row where the middle, averaged over the runs that hold them, is WET or more."""
    days = sorted(d for p, d in by_day if p == place)
    if not days:
        return {}
    every = [days[0] + dt.timedelta(days=i) for i in range((days[-1] - days[0]).days + 1)]
    wet = [np.mean(by_day[place, d]) >= WET if (place, d) in by_day else None for d in every]
    return {every[i + k]: s for s, (i, n) in enumerate(spells(bridged(wet) if join else wet)) for k in range(n)}


def held(r, storm):
    """The storms a total touches."""
    return {storm[d] for k in range(r.n) if (d := morning(r.run, r.first + k).date()) in storm}


def scaled(q, storm):
    """Raw times one number, made on the totals that share no storm with this one (None when there are none)."""
    has, out = [held(r, storm) for r in q], []
    for r, s in zip(q, has):
        rest = [x for x, t in zip(q, has) if not s & t and x.run != r.run]
        out.append(r.raw * sum(x.utah for x in rest) / sum(x.raw for x in rest) if rest and sum(x.raw for x in rest) > 0 else None)
    return out


def past_only(q, least=3):
    """The same with only the totals that were over when this run began; None until there are `least`. Written after the reading: scaled() also uses later storms, which nobody would have."""
    out = []
    for r in q:
        rest = [x for x in q if morning(x.run, x.first + x.n - 1) <= r.run]
        out.append(r.raw * sum(x.utah for x in rest) / sum(x.raw for x in rest) if len(rest) >= least else None)
    return out


def after(got, storm):
    print("\nWritten after the reading. The one number; the difference that 9 in 10 totals stay under, and the worst; typical with a number from past storms only, beside the older chart on the same totals")
    for place in PLACES:
        for f in FAMS:
            for length in ("72 h", "storm"):
                q = [r for r in got if r[:3] == (place, f, length)]
                off = [abs(a - r.utah) for a, r in zip(scaled(q, storm[place]), q) if a is not None]
                old = [abs(r.older - r.utah) for r in q if r.older is not None]
                pair = [(abs(a - r.utah), abs(r.older - r.utah)) for a, r in zip(past_only(q), q) if a is not None and r.older is not None]
                print(f"{PLACES[place]}, {FAMS[f]}, {length}: {sum(r.utah for r in q) / sum(r.raw for r in q):.2f}; {np.percentile(off, 90):.1f}\" and {max(off):.1f}\" (the older chart {np.percentile(old, 90):.1f}\" and {max(old):.1f}\"); "
                      f"{np.median([x[0] for x in pair]):.1f}\" / {np.median([x[1] for x in pair]):.1f}\" ({len(pair)} totals)")


def carried(kept, was):
    """Also after the reading: the fall's number, made on four cells, put on the live sample's snow, which is one cell's."""
    print("\nWritten after the reading. 72 h totals: the number the fall gives and the one the live runs give; the fall's on the live runs, less Utah's, and typical")
    for place in PLACES:
        for f in FAMS:
            (u, raw), (v, one_cell) = (np.array([(r.utah, r.raw) for r in got if r[:3] == (place, f, "72 h")]).T for got in (was, kept))
            k = u.sum() / raw.sum()
            print(f"{PLACES[place]}, {FAMS[f]}: {k:.2f}, {v.sum() / one_cell.sum():.2f}; {(one_cell * k - v).mean():+.2f}\" on {v.mean():.1f}\", {typical(one_cell * k, v):.2f}\" ({len(v)} totals)")


def reading(n_runs, n_storms, pairs):
    """pairs: [(typical difference of raw times its number, of the older chart)] at 72 h and storm."""
    if n_runs < RUNS or n_storms < STORMS or any(None in p for p in pairs):
        return "Too few"
    return "Can stand in for Utah's chart" if all(a <= BETTER * b for a, b in pairs) else "No better than the older chart"


def typical(a, b):
    return float(np.median(np.abs(np.array(a) - np.array(b)))) if len(a) else None


def table(got, storm, pick=lambda r: True):
    out, inch = {}, lambda x: "-" if x is None else f'{x:.1f}"'  # noqa: E731
    print("| | Totals / runs / storms | Utah's average | Raw less Utah | typical | Raised less Utah | typical | Raw times one number, typical | Same totals with an older chart: raw times one number / the older chart |\n|---|---|---|---|---|---|---|---|---|")
    for place in PLACES:
        for f in FAMS:
            for length in LEAST:
                q = [r for r in got if r[:3] == (place, f, length) and pick(r)]
                if not q:
                    continue
                u, raw, up = (np.array([getattr(r, k) for r in q]) for k in ("utah", "raw", "raised"))
                s = scaled(q, storm[place])
                fits = [(a, r.utah) for a, r in zip(s, q) if a is not None]
                pair = [(a, r.older, r.utah) for a, r in zip(s, q) if a is not None and r.older is not None]
                a, b = typical([x[0] for x in pair], [x[2] for x in pair]), typical([x[1] for x in pair], [x[2] for x in pair])
                n = len({r.run for r in q}), len(set().union(*(held(r, storm[place]) for r in q)))
                out[place, f, length] = *n, (a, b)
                less = lambda v: f"{(v - u).mean():+.1f}\" ({v.sum() / u.sum() - 1:+.0%})"  # noqa: E731,B023
                print(f"| {PLACES[place]}, {FAMS[f]}, {length} | {len(q)} / {n[0]} / {n[1]} | {u.mean():.1f}\" | {less(raw)} | {inch(typical(raw, u))} | {less(up)} | {inch(typical(up, u))} | "
                      f"{inch(typical([x[0] for x in fits], [x[1] for x in fits]))} | {inch(a)} / {inch(b)} ({len(pair)}) |")
    return out


def verdicts(out):
    for p in PLACES:
        for f in FAMS:
            q = [out[p, f, k] for k in ("72 h", "storm") if (p, f, k) in out]
            print(f"{PLACES[p]}, {FAMS[f]}: **{reading(min(x[0] for x in q), min(x[1] for x in q), [x[2] for x in q])}**" if len(q) == 2 else f"{PLACES[p]}, {FAMS[f]}: **Too few**")


def main(argv):
    data, runs = map(pathlib.Path, argv)
    kept = {}
    fc = os_.load(data, (2026,), ("chart", "utah", "warm", "water"))
    for name, ours, start in (("Live", lambda *a: live(runs, *a), 1), ("Fall", lambda *a: fall(fc, *a), 2)):
        got, lost, by_day = rows(runs, ours, start)
        kept[name] = got
        storm = {p: storms(by_day, p) for p in PLACES}
        print(f"\n## {name}: runs {min(r.run for r in got):%b %d %Hz} to {max(r.run for r in got):%b %d %Hz}; totals dropped, no reading or too wide a range: " + ", ".join(f"{PLACES[p]} {FAMS[f]} {n}" for (p, f), n in sorted(lost.items())))
        for title, pick in (("Mornings to 7", lambda r: True), ("Ending by morning 3", lambda r: r.first + r.n - 1 <= 3), ("Starting at morning 4 or later", lambda r: r.first >= 4)):
            print(f"\n**{title}**")
            out = table(got, storm, pick)
            if name == "Fall" and title == "Mornings to 7":
                verdicts(out)
        if name == "Fall":
            after(got, storm)
            carried(kept["Live"], got)
            print("\nWritten after the reading. The same table with a morning that has no reading, between two wet ones, joining them instead of ending the storm")
            got, _, by_day = rows(runs, ours, start, join=True)
            verdicts(table(got, {p: storms(by_day, p, join=True) for p in PLACES}))


if __name__ == "__main__":
    main(sys.argv[1:])
