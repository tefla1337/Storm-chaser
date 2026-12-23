#!/usr/bin/env python3
"""How wide should a snow range be? Rules, readings and limits: research/PLAN.md section 16. One-off, plus one read at season's end.

Usage:
    range_width.py counts <research-data checkout>                          how many wet windows; no gauge is read
    range_width.py past   <research-data checkout> <forecasts.csv> <out.md> --reviewed      past winters, ECMWF and GEFS together
    range_width.py rule   <research-data checkout>                          the drafted rule (band_score.START) on both sets of winters
    range_width.py briefs <forecasts.csv>                                   how wide our logged ranges are; no result is read
    range_width.py utah   <runs-<season> checkout> [<alta daily csv> --read]   this winter's Utah ranges: counts only, or the one reading

Needs numpy. Reads ensembles/ and backtest/obs/ through ens_score.py. Writes aggregates only.

Terms (section 16). The pool is all 82 members (51 ECMWF, 31 GEFS), as on the Utah charts, times one shared factor per place, window and
winter: gauge total over pool mean total in the era's other winters. Middle: the pool's median. As-is range: its 10th to 90th percentile,
by rank/(n+1), so a perfect ensemble holds exactly 80% whatever its size. Wet window: middle 0.50"+. Held-out: everything fitted on the
other winters of the era, then tried on this one.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
from math import comb

import numpy as np

import ens_score as es

WET = 0.50
DRAWS, SEED = 2000, 20261223
KINDS = ("as is", "stretched", "fixed share")
# Window a-b holds the gauge's days D+a to D+b, which are report mornings D+a+1 to D+b+1. Our logged rows are matched on the first morning.
MORNINGS = {"1-2": (2, 3), "3-5": (4, 6), "6-8": (7, 9)}
REG = {p: i for i, ps in enumerate(es.REGIONS.values()) for p in ps}
PENALTY = 10                                 # 2 / 0.2, the interval score of an 80% range
K_MORNINGS, DRY_IN, MIN_VOTES = (2, 5, 8), 0.05, 10
READ_ON = dt.date(2027, 4, 30)


def quant(x, qs):
    """Percentiles of each row's members by rank/(n+1)."""
    return np.quantile(x, qs, axis=1, method="weibull").T


# One window's rows over all places. q: raw (p10, p50, p90) of the pool; mean: its raw mean; top: its largest and smallest member.
class Pool:
    def __init__(self, table, win, fams=es.FAMILIES):
        parts = {k: [] for k in ("season", "block", "place", "y", "q", "mean", "lo", "hi", "e", "g")}
        for i, p in enumerate(es.PLACES):
            r = table[p, win]
            x = np.concatenate([r.x[f] for f in fams], axis=1)
            for k, v in (("season", r.season), ("block", r.block), ("place", np.full(len(r.y), i)), ("y", r.y), ("q", quant(x, (.1, .5, .9))),
                         ("mean", x.mean(axis=1)), ("lo", x.min(axis=1)), ("hi", x.max(axis=1)), ("e", r.m["ecmwf"]), ("g", r.m["gefs"])):
                parts[k].append(v)
        for k, v in parts.items():
            setattr(self, k, np.concatenate(v))
        self.region = np.array([REG[p] for p in es.PLACES])[self.place]


def shared_factor(c, w, s):
    """Each row's place factor, fitted without winter s."""
    o = c.season != s
    n = len(es.PLACES)
    return (np.bincount(c.place[o], w[o] * c.y[o], n) / np.maximum(np.bincount(c.place[o], w[o] * c.mean[o], n), 1e-9))[c.place]


def equal_regions(region, w):
    """w scaled so each region that has rows counts the same."""
    out = w.astype(float).copy()
    for g in np.unique(region):
        t = w[region == g].sum()
        out[region == g] *= 1 / t if t else 0
    return out


def wquant(v, w, q):
    """Weighted quantile: the smallest value with at least share q of the weight at or below it."""
    o = np.argsort(v, kind="stable")
    c = np.cumsum(w[o])
    return float(v[o][min(np.searchsorted(c, q * c[-1] - 1e-12), len(v) - 1)])


def fit(mid, lo, hi, y, w):
    """(stretch below, stretch above, share low, share high): each side leaves 10% of the weight out."""
    below = wquant((mid - y) / np.maximum(mid - lo, 1e-9), w, .9)
    above = wquant((y - mid) / np.maximum(hi - mid, 1e-9), w, .9)
    r = y / mid
    return max(below, 0), max(above, 0), -wquant(-r, w, .9), wquant(r, w, .9)


def ranges(c, w=None):
    """dict of the wet rows: index, y, mid, {kind: (lo, hi)} held out, and the fit used for each winter.
    Winter s: the factor, which of the other winters' windows are wet, and the fit all come from the other winters only."""
    w = np.ones(len(c.y)) if w is None else w
    if len(np.unique(c.season)) < 2:
        raise ValueError("a winter with no other winter to fit on")
    got, fits = [], {}
    for s in np.unique(c.season):
        fac = shared_factor(c, w, s)
        lo, mid, hi = (c.q * fac[:, None]).T
        wet = (mid >= WET) & (w > 0)
        o, t = wet & (c.season != s), wet & (c.season == s)
        a, b, c1, c2 = fits[int(s)] = fit(mid[o], lo[o], hi[o], c.y[o], equal_regions(c.region[o], w[o]))
        l, m, h = lo[t], mid[t], hi[t]
        got.append((np.flatnonzero(t), m, l, h, np.maximum(m - a * (m - l), 0), m + b * (h - m), c1 * m, c2 * m, fac[t]))
    row, mid, l, h, sl, sh, fl, fh, fac = map(np.concatenate, zip(*got))
    return {"row": row, "y": c.y[row], "mid": mid, "season": c.season[row], "region": c.region[row], "w": w[row],
            "r": {"as is": (l, h), "stretched": (sl, sh), "fixed share": (fl, fh)}, "fits": fits, "fac": fac}


def tally(d, kind, pick=None):
    """(share inside, share above, share below, interval score over the middle), regions counted equally."""
    k = np.ones(len(d["y"]), bool) if pick is None else pick
    if not k.any():
        return (np.nan,) * 4
    lo, hi = (v[k] for v in d["r"][kind])
    y, w = d["y"][k], equal_regions(d["region"][k], d["w"][k])
    w = w / w.sum()
    up, dn = y > hi, y < lo
    score = (hi - lo + PENALTY * (np.maximum(y - hi, 0) + np.maximum(lo - y, 0))) / d["mid"][k]
    return float(w @ ~(up | dn)), float(w @ up), float(w @ dn), float(w @ score)


def redraw(c, table, win, n=DRAWS, seed=SEED):
    """Whole 10-day blocks within each winter, everything refitted: {kind: (n, 4)}, and the all-winter fit (n, 4)."""
    draws = es.block_draws(table, (win,), n, seed)
    w = np.array([draws[int(s), int(b)] for s, b in zip(c.season, c.block)]).T
    res, fits = {k: [] for k in KINDS}, []
    for row in w:
        d = ranges(c, row)
        for k in KINDS:
            res[k].append(tally(d, k))
        fits.append(whole_fit(d))
    return {k: np.array(v) for k, v in res.items()}, np.array(fits)


def whole_fit(d):
    lo, hi = d["r"]["as is"]
    return fit(d["mid"], lo, hi, d["y"], equal_regions(d["region"], d["w"]))


# ---------- the readings, in section 16's words ----------
def read_width(share, r95):
    if share <= .75 and r95[1] < .80:
        return "Too narrow"
    if share >= .85 and r95[0] > .80:
        return "Too wide"
    if r95[0] >= .72 and r95[1] <= .88:
        return "About right"
    return "Not settled"


def read_fix(share, by_winter, gain95):
    """Does a widened range work on winters it was not fitted on? gain95: as-is score minus the widened range's."""
    held = .72 <= share <= .88 and all(s >= .55 for s in by_winter)
    if held and gain95[0] > 0:
        return "Works"
    return "Holds, not shown better" if held else "Does not hold"


def read_spread(diff95):
    """diff95: fixed share's score minus stretched's."""
    if diff95[0] > 0:
        return "Follow the day's spread"
    if diff95[1] < 0:
        return "Use a fixed share"
    return "Not decided"


def pct(v, qs=(2.5, 97.5)):
    return [float(x) for x in np.percentile(v, qs)]


def p0(x):
    return f"{100 * x:.0f}%"


def storms(c, d, days):
    """Region storms with a wet window, one per 5 days either side."""
    n = 0
    for g in range(len(es.REGIONS)):
        best = {}
        for i, m in zip(d["row"][d["region"] == g], d["mid"][d["region"] == g]):
            best[days[i]] = max(best.get(days[i], 0), float(m))
        n += len(es.one_vote(best))
    return n


def past(data, ours=None, seasons=es.NEW, old=es.OLD, n=DRAWS):
    ours = ours or {}
    table, _ = es.load(data, old + seasons)
    L = ["# How wide should a range be? Past winters", "",
         "Rules: `research/PLAN.md` section 16. Script: `pipeline/range_width.py`. Water at gauges, not snow. Windows whose middle was 0.50\"+; an honest 80% range holds 80%.", ""]
    for name, ss in (("Winters 2023-24 to 2025-26 (the reading)", seasons), ("Winters 2020-21 to 2022-23 (a check, no reading)", old)):
        t = {k: es.era(r, ss) for k, r in table.items()}
        L += [f"## {name}", "",
              "| Days | Wet windows / storms | Range | Held | 95% range | Above / below | By winter | Utah / Jackson / Colorado | Score | Reading |", "|---|---|---|---|---|---|---|---|---|---|"]
        tail = []
        for win in es.WINDOWS:
            c = Pool(t, win)
            days = [d for p in es.PLACES for d in t[p, win].day]
            d = ranges(c)
            rd, rf = redraw(c, t, win, n)
            got = {k: tally(d, k) for k in KINDS}
            for k in KINDS:
                g, r95 = got[k], pct(rd[k][:, 0])
                wins = [tally(d, k, d["season"] == s)[0] for s in ss]
                regs = [tally(d, k, d["region"] == i)[0] for i in range(len(es.REGIONS))]
                word = read_width(g[0], r95) if k == "as is" else read_fix(g[0], wins, pct(rd["as is"][:, 3] - rd[k][:, 3]))
                L.append(f"| {win} | {len(d['y'])} / {storms(c, d, days)} | {k} | {p0(g[0])} | {p0(r95[0])} to {p0(r95[1])} | {p0(g[1])} / {p0(g[2])} | {' / '.join(map(p0, wins))} | "
                         f"{' / '.join(map(p0, regs))} | {g[3]:.2f} | {word if ss == seasons else ''} |")
            diff = pct(rd["fixed share"][:, 3] - rd["stretched"][:, 3])
            f, f95 = whole_fit(d), [pct(rf[:, i]) for i in range(4)]
            lo, hi = d["r"]["as is"]
            rel = (hi - lo) / d["mid"]
            cut = np.percentile(rel, (33.3, 66.7))
            thirds = []
            for pick in (rel <= cut[0], (rel > cut[0]) & (rel <= cut[1]), rel > cut[1]):
                w = equal_regions(d["region"][pick], d["w"][pick])
                r = d["y"][pick] / d["mid"][pick]
                thirds.append(f"{-wquant(-r, w, .9):.2f} to {wquant(r, w, .9):.2f}")
            fa, i = d["fac"], d["row"]
            allw = equal_regions(d["region"], d["w"]) / len(np.unique(d["region"]))
            out = allw @ ((d["y"] > c.hi[i] * fa) | (d["y"] < c.lo[i] * fa))
            split = (np.abs(c.e - c.g)[i] * fa >= es.SPLIT_GAP) & (np.maximum(c.e, c.g)[i] >= es.SPLIT_RATIO * np.minimum(c.e, c.g)[i])
            tail.append((win, f, f95, np.median(lo / d["mid"]), np.median(hi / d["mid"]), diff, read_spread(diff), thirds, out,
                         split, tally(d, "as is", split)[0], tally(d, "fixed share", split)[0]))
        L += ["", "### The widths, as shares of the middle", "",
              "| Days | As is, typical | What 80% of windows did | 95% range of each end | Our briefs' typical range | Low side / high side | Stretch needed, below / above |", "|---|---|---|---|---|---|---|"]
        for win, f, f95, a, b, *_ in tail:
            v = np.median(ours[win], axis=0) if ours.get(win) and ss == seasons else None
            mine = " | " if v is None else (f"{v[0]:.2f} to {v[1]:.2f} ({len(ours[win])}) | "
                                            f"{read_side(v[0], f95[2], True)} / {read_side(v[1], f95[3], False)}")
            L.append(f"| {win} | {a:.2f} to {b:.2f} | **{f[2]:.2f} to {f[3]:.2f}** | {f95[2][0]:.2f} to {f95[2][1]:.2f}; {f95[3][0]:.2f} to {f95[3][1]:.2f} | {mine} | {f[0]:.2f} / {f[1]:.2f} |")
        L += ["", "### Does a wide day mean a less certain day?", "",
              "| Days | Fixed share's score minus stretched's, 95% | Reading | What 80% did: tightest third / middle / widest | Outside all 82 members (2.4% if honest) | On split days: windows, as is, fixed share |", "|---|---|---|---|---|---|"]
        for win, _, _, _, _, diff, word, th, out, split, a, b in tail:
            L.append(f"| {win} | {diff[0]:+.2f} to {diff[1]:+.2f} | {word if ss == seasons else ''} | {' / '.join(th)} | {p0(out)} | {int(split.sum())}, {p0(a)}, {p0(b)} |")
        L += ["", "### One family alone, as is (its own factor; a description)", "", "| Days | ECMWF held | GEFS held |", "|---|---|---|"]
        for win in es.WINDOWS:
            cell = [ranges(Pool(t, win, (f,))) for f in es.FAMILIES]
            L.append(f"| {win} | " + " | ".join(f"{p0(tally(d, 'as is')[0])} of {len(d['y'])}" for d in cell) + " |")
        L.append("")
    return "\n".join(L)


def counts(data):
    """Wet windows by raw middle: no gauge, so no factor. A rough floor for how many the test will have."""
    import gzip
    print("raw pool middle 0.50\"+ before any factor (issue-day windows / 10-day blocks)")
    for ss in (es.NEW, es.OLD):
        n = {}
        for s in ss:
            rows = {}
            for f in es.FAMILIES:
                with gzip.open(data / f"ensembles/{s}-{f}.csv.gz", "rt") as fh:
                    rd = csv.reader(fh)
                    next(rd)
                    for issue, p, win, *v in rd:
                        if p in es.PLACES and "" not in v:
                            rows.setdefault((issue, p, win), []).append(np.array(v, float))
            for (issue, p, win), v in rows.items():
                if len(v) == 2 and quant(np.concatenate(v)[None], (.5,))[0, 0] >= WET:
                    n.setdefault((win, list(es.REGIONS)[REG[p]]), []).append((s, dt.date.fromisoformat(issue).toordinal() // 10))
        for win in es.WINDOWS:
            print(f"{ss[0]}-{ss[-1] + 1} days {win}: " + ", ".join(f"{g} {len(n.get((win, g), []))} / {len(set(n.get((win, g), [])))}" for g in es.REGIONS))


# ---------- our own logged ranges ----------
def briefs(path):
    """{window: [(low, high) over most likely]} by the first report morning (MORNINGS); most likely 3"+. Widths only: no report is read."""
    rows = [r for r in csv.DictReader(x for x in open(path) if not x.startswith("#")) if r.get("source") in ("system", "")]
    got = {}
    for r in rows:
        try:
            ml, lo, hi = (float(r[k]) for k in ("snow_ml", "snow_lo", "snow_hi"))
            lead = (dt.date.fromisoformat(r["snow_from"]) - dt.date.fromisoformat(r["issued"][:10])).days
        except (ValueError, KeyError, TypeError):
            continue
        if ml >= 3:
            w = next((w for w, (a, b) in MORNINGS.items() if a <= lead <= b), None)
            if w:
                got.setdefault(w, []).append((lo / ml, hi / ml))
    return got


def read_side(ours, r95, low):
    """One end of our median range against the 95% range of the fixed share's same end."""
    if r95[0] <= ours <= r95[1]:
        return "in line"
    return "narrower" if (ours > r95[1]) == low else "wider"


def rule(data):
    """The drafted starting ranges against 0.50 to 1.70 of the middle for every window: held, above, below, score. 13:1 snow for the size."""
    import band_score as bs
    table, _ = es.load(data, es.OLD + es.NEW)
    print("| Winters | Days | Size of the middle | Drafted rule: held, above / below, score | 0.50 to 1.70: held, above / below, score |\n|---|---|---|---|---|")
    for ss in (es.NEW, es.OLD):
        t = {k: es.era(r, ss) for k, r in table.items()}
        for win in ("3-5", "6-8"):
            d = ranges(Pool(t, win))
            s = np.array([bs.start_shares(max(m * 13, bs.START_MIN), MORNINGS[win][0]) for m in d["mid"]]).T
            d["r"] = {"rule": s * d["mid"], "usual": np.outer((.5, 1.7), d["mid"])}
            for name, pick in (("all", None), ('0.50 to 1.00"', d["mid"] < 1), ('1.00"+', d["mid"] >= 1)):
                cell = [f"{p0(g[0])}, {p0(g[1])} / {p0(g[2])}, {g[3]:.2f}" for g in (tally(d, k, pick) for k in ("rule", "usual"))]
                print(f"| {ss[0]}-{(ss[-1] + 1) % 100} | {win} | {name} | {cell[0]} | {cell[1]} |")


# ---------- this winter's Utah ranges ----------
def utah_rows(folder):
    """[(start date, k, {"water"/"snow": (P10, P50, P90)}, run)]. Totals from the run's start are the only true percentiles on the page. A 12z run
    starts at the stake's day (1 h late). A 00z run counts only if its wettest member had under DRY_IN by 12z; its total is then the same."""
    out = []
    for f in sorted(pathlib.Path(folder).glob("utah/alta/*.json")):
        t = json.loads(f.read_text())
        run = dt.datetime.strptime(t["run"], "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)
        w, s = t["tables"]["water_total"], t["tables"]["snow_total"]
        at = {dt.datetime.fromisoformat(x.replace("Z", "+00:00")): i for i, x in enumerate(w["times"])}
        start = run if run.hour == 12 else run + dt.timedelta(hours=12)
        if run.hour == 0 and (start not in at or w["rows"]["Max"][at[start]] is None or w["rows"]["Max"][at[start]] >= DRY_IN):
            continue
        for k in K_MORNINGS:
            i = at.get(start + dt.timedelta(days=k))
            v = {} if i is None else {n: tuple(x["rows"][p][i] for p in ("P10", "P50", "P90")) for n, x in (("water", w), ("snow", s))}
            if v and None not in v["water"] + v["snow"] and v["water"][1] >= WET:
                out.append((start.date(), k, v, t["run"]))
    return out


def votes(rows, k):
    """First come, first kept: windows of k mornings that share no morning. Of two runs starting the same day, the later run."""
    by = {}
    for r in sorted((r for r in rows if r[1] == k), key=lambda r: r[3]):
        by[r[0]] = r
    out = []
    for d in sorted(by):
        if not out or (d - out[-1][0]).days >= k:
            out.append(by[d])
    return out


def tail_p(n, x, p=.8):
    """Chance of x or fewer of n inside, if the range really holds 80%."""
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(x + 1))


def read_utah(n, x):
    if n < MIN_VOTES:
        return "Too few"
    if tail_p(n, x) < .05:
        return "Too narrow"
    if x and 1 - tail_p(n, x - 1) < .05:
        return "Too wide"
    return "Not settled"


def utah(folder, daily=None, today=None):
    rows = utah_rows(folder)
    if daily is None:
        for k in K_MORNINGS:
            print(f"totals through morning {k}: {sum(r[1] == k for r in rows)} wet runs, {len(votes(rows, k))} separate windows (counts only until {READ_ON})")
        return
    if (today or dt.datetime.now(dt.timezone.utc).date()) < READ_ON:
        sys.exit(f"not before {READ_ON}: section 16 reads this once, at season's end")
    fell = {}
    with open(daily) as f:
        for r in csv.DictReader(f):              # row D covers 04:00 MST on D to 04:00 on D+1
            if r["new_snow"] != "" and r["new_water"] != "":
                fell[dt.date.fromisoformat(r["date"])] = {"snow": float(r["new_snow"]), "water": float(r["new_water"])}
    print("| Through morning | Measure | Windows | Inside | Above / below | Reading |\n|---|---|---|---|---|---|")
    for k in K_MORNINGS:
        full = [r for r in rows if all(r[0] + dt.timedelta(i) in fell for i in range(k))]
        use = votes(full, k)
        for m, tol in (("snow", .5), ("water", .005)):
            y = [sum(fell[r[0] + dt.timedelta(i)][m] for i in range(k)) for r in use]
            up = sum(v > r[2][m][2] + tol for v, r in zip(y, use))
            dn = sum(v < r[2][m][0] - tol for v, r in zip(y, use))
            n = len(use)
            print(f"| {k} | {m} | {n} | {n - up - dn} | {up} / {dn} | {read_utah(n, n - up - dn)} |")


def main(a):
    if len(a) == 2 and a[0] == "counts":
        counts(pathlib.Path(a[1]))
    elif len(a) == 2 and a[0] == "rule":
        rule(pathlib.Path(a[1]))
    elif len(a) >= 4 and a[0] == "past":
        if a[4:] != ["--reviewed"]:
            sys.exit("the rules and this code are reviewed before any result is read (section 16): add --reviewed once they are")
        pathlib.Path(a[3]).write_text(past(pathlib.Path(a[1]), briefs(a[2])))
    elif len(a) == 2 and a[0] == "briefs":
        for w, v in sorted(briefs(a[1]).items()):
            m = np.median(v, axis=0)
            print(f"days {w}: {len(v)} ranges, median {m[0]:.2f} to {m[1]:.2f} of the most likely")
    elif a and a[0] == "utah" and (len(a) == 2 or (len(a) == 4 and a[3] == "--read")):
        utah(a[1], a[2] if len(a) == 4 else None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
