#!/usr/bin/env python3
"""ECMWF or GEFS: which ensemble's water was closer at the gauges? Rules, readings and limits: research/PLAN.md section 14.

Usage: ens_score.py <research-data checkout> <out.md>

Reads ensembles/<season>-<family>.csv.gz (ens_archive.py) and backtest/obs/. Needs numpy. Writes aggregates only.

Terms (section 14): a row is one place, window and issue day. A family's factor for a place, window and winter is gauge
total over forecast total in the era's other winters. A miss is |family mean x factor - gauge|, inches. A place's average miss
is divided by its average gauge water; the regions count a third each. Gain: above 0, ECMWF closer; below, GEFS closer.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

WINDOWS = ("1-2", "3-5", "6-8")
MAIN_WINDOW, SPLIT_WINDOWS = "3-5", ("3-5", "6-8")
NEW, OLD = (2023, 2024, 2025), (2020, 2021, 2022)      # ECMWF's ensemble went to 9 km on Jun 27 2023
FAMILIES = ("ecmwf", "gefs")
REGIONS = {"Utah": ("CLN",), "Jackson": ("689:WY:SNTL",),
           "Colorado": ("825:CO:SNTL", "335:CO:SNTL", "505:CO:SNTL", "415:CO:SNTL")}
SECOND = ("766:UT:SNTL", "542:CO:SNTL")                 # printed, never in the verdict
NAMES = {"CLN": "Alta, Collins stake", "689:WY:SNTL": "Jackson, Phillips Bench", "825:CO:SNTL": "Steamboat, Tower",
         "335:CO:SNTL": "Winter Park, Berthoud Summit", "505:CO:SNTL": "A-Basin, Grizzly Peak",
         "415:CO:SNTL": "Copper, Copper Mountain", "766:UT:SNTL": "Snowbird gauge (second read)",
         "542:CO:SNTL": "Aspen, Independence Pass (second read)"}
PLACES = tuple(p for r in REGIONS.values() for p in r)
DRAWS, SEED, BLOCK_DAYS, CHUNK = 10_000, 20261222, 10, 1000
CLOSER, MUCH, SAME = 0.05, 0.15, 0.10
SPLIT_RATIO, SPLIT_GAP, STORM_DAYS, MIN_STORMS = 1.5, 0.30, 5, 20
WET = 0.50
D1 = dt.timedelta(days=1)

# One place and window: arrays by row. x[family] is (row, member) raw inches; m[family] its mean; base[family] what its
# factor is fitted on (its own mean, by the rules), or None for no factor.
Rows = collections.namedtuple("Rows", "day season block y x m base")


# ---------- reading ----------
def gauge_days(obs_dir):
    """{place: {date: that day's inches}}. A total that falls leaves that day out; so does a missing day either side."""
    out = collections.defaultdict(dict)
    prec = collections.defaultdict(dict)
    with open(obs_dir / "snotel_daily.csv") as f:
        for r in csv.DictReader(f):
            if r["prec"]:
                prec[r["triplet"]][dt.date.fromisoformat(r["date"])] = float(r["prec"])
    for p, days in prec.items():
        for d, v in days.items():                      # a date's value is the total at its end (snotel_clock.md)
            if d - D1 in days and v >= days[d - D1]:
                out[p][d] = v - days[d - D1]
    with open(obs_dir / "alta_collins_daily.csv") as f:
        for r in csv.DictReader(f):                    # row D covers 11z D to 11z D+1
            if r["new_water"] not in ("", None):
                out["CLN"][dt.date.fromisoformat(r["date"])] = float(r["new_water"])
    return out


def load(data_dir, seasons):
    """({(place, window): Rows}, {(place, window): {reason: n}})"""
    gauge = gauge_days(data_dir / "backtest/obs")
    fc = {}
    for fam in FAMILIES:
        for s in seasons:
            with gzip.open(data_dir / f"ensembles/{s}-{fam}.csv.gz", "rt") as f:
                rd = csv.reader(f)
                next(rd)
                for issue, place, win, *v in rd:
                    fc.setdefault((place, win, s, dt.date.fromisoformat(issue)), {})[fam] = v
    keep, gaps = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for (place, win, s, day), v in sorted(fc.items()):
        a, b = map(int, win.split("-"))
        due = [gauge[place].get(day + k * D1) for k in range(a, b + 1)]
        if len(v) < 2:
            gaps[place, win]["a family's run missing"] += 1
        elif "" in v["ecmwf"] or "" in v["gefs"]:
            gaps[place, win]["a member blank"] += 1
        elif None in due:
            gaps[place, win]["gauge gap"] += 1
        else:
            keep[place, win].append((day, s, sum(due), v))
    first = {}
    for rows in keep.values():
        for day, s, *_ in rows:
            first[s] = min(first.get(s, day), day)
    return {k: make_rows(r, first) for k, r in keep.items()}, gaps


def make_rows(rows, first):
    x = {f: np.array([r[3][f] for r in rows], float) for f in FAMILIES}
    m = {f: v.mean(axis=1) for f, v in x.items()}
    return Rows([r[0] for r in rows], np.array([r[1] for r in rows]),
                np.array([(r[0] - first[r[1]]).days // BLOCK_DAYS for r in rows]),
                np.array([r[2] for r in rows], float), x, m, dict(m))


def era(rows, seasons):
    k = np.isin(rows.season, seasons)
    return Rows([d for d, i in zip(rows.day, k) if i], rows.season[k], rows.block[k], rows.y[k],
                {f: v[k] for f, v in rows.x.items()}, {f: v[k] for f, v in rows.m.items()}, {f: v[k] for f, v in rows.base.items()})


def refit(table, how):
    """Written after the result was seen: 'none' = no factor; 'shared' = one factor for both families, fitted on their average,
    the nearest thing here to the charts' one terrain step for both."""
    def base(r):
        return dict.fromkeys(FAMILIES, None if how == "none" else (r.m["ecmwf"] + r.m["gefs"]) / 2)
    return {k: r._replace(base=base(r)) for k, r in table.items()}


# ---------- the score ----------
def factors(rows, fam, weight=None):
    """Factor for each row, from the era's other winters only. weight: (draw, row) counts, or None for the data as it is."""
    w = np.ones((1, len(rows.y))) if weight is None else weight
    if rows.base[fam] is None:
        return np.ones(w.shape)
    out = np.empty(w.shape)
    for s in np.unique(rows.season):
        other = rows.season != s
        out[:, ~other] = ((w[:, other] @ rows.y[other]) / (w[:, other] @ rows.base[fam][other]))[:, None]
    return out


def fair_crps(x, y):
    """Fair CRPS of each row's members against y: no reward for having more members."""
    m = x.shape[1]
    s = np.sort(x, axis=1)
    spread = (s * (2 * np.arange(1, m + 1) - m - 1)).sum(axis=1) / (m * (m - 1))
    return np.abs(x - y[:, None]).mean(axis=1) - spread


def gain(e, g):
    """1 - ECMWF/GEFS where ECMWF's miss is smaller, else -(1 - GEFS/ECMWF)."""
    e, g = np.asarray(e, float), np.asarray(g, float)
    return np.where(e <= g, 1 - e / g, -(1 - g / e))


def region_mean(by_place, regions=REGIONS):
    return sum(sum(by_place[p] for p in ps) / len(ps) for ps in regions.values()) / len(regions)


def pooled(table, win, regions=REGIONS, crps=False, pick=None):
    """Point gain. pick(rows, factored means) may choose rows; the factors always come from every row."""
    miss = {f: {} for f in FAMILIES}
    for p in (p for ps in regions.values() for p in ps):
        r = table[p, win]
        fac = {f: factors(r, f)[0] for f in FAMILIES}
        k = np.ones(len(r.y), bool) if pick is None else pick(r, {f: r.m[f] * fac[f] for f in FAMILIES})
        if not k.any():
            return float("nan")
        for f in FAMILIES:
            err = fair_crps(r.x[f] * fac[f][:, None], r.y) if crps else np.abs(r.m[f] * fac[f] - r.y)
            miss[f][p] = err[k].mean() / r.y.mean()
    return float(gain(region_mean(miss["ecmwf"], regions), region_mean(miss["gefs"], regions)))


def block_draws(table, wins, n=DRAWS, seed=SEED):
    """[{(season, block): (n,) counts}] as one dict: whole blocks redrawn within each winter, the same draw for every place."""
    blocks = collections.defaultdict(set)
    for (p, w), r in table.items():
        if w in wins:
            for s, b in zip(r.season, r.block):
                blocks[int(s)].add(int(b))
    rng = np.random.default_rng(seed)
    out = {}
    for s in sorted(blocks):
        ids = sorted(blocks[s])
        pick = rng.integers(0, len(ids), (n, len(ids)))
        for i, b in enumerate(ids):
            out[s, b] = (pick == i).sum(axis=1).astype(float)
    return out


def redraw_gain(table, win, draws, regions=REGIONS):
    n = len(next(iter(draws.values())))
    res = []
    for lo in range(0, n, CHUNK):
        miss = {f: {} for f in FAMILIES}
        for p in (p for ps in regions.values() for p in ps):
            r = table[p, win]
            w = np.array([draws[int(s), int(b)][lo:lo + CHUNK] for s, b in zip(r.season, r.block)]).T
            for f in FAMILIES:
                # mean miss over mean gauge water: the row counts cancel
                miss[f][p] = (w * np.abs(factors(r, f, w) * r.m[f] - r.y)).sum(axis=1) / (w @ r.y)
        res.append(gain(region_mean(miss["ecmwf"], regions), region_mean(miss["gefs"], regions)))
    return np.concatenate(res)


def pct(v, *q):
    return [float(x) for x in np.percentile(v, q)]


def label(g, r95, r80, winters, old95, crps):
    """The first that fits, top down. All arguments are signed: above 0 is ECMWF closer."""
    for who, s in (("ECMWF", 1), ("GEFS", -1)):
        lo, old_hi = min(s * v for v in r95), max(s * v for v in old95)
        if lo > 0 and s * g >= CLOSER and sum(s * v > 0 for v in winters) >= 2 and old_hi >= 0 and s * crps > 0:
            return f"{who} much closer" if s * g >= MUCH else f"{who} closer"
    if max(abs(v) for v in r95) <= SAME:
        return "About the same"
    for who, s in (("ECMWF", 1), ("GEFS", -1)):
        if min(s * v for v in r80) > 0 and all(s * v > 0 for v in winters) and s * crps > 0:
            return f"Leans {who}, not shown"
    return "Not decided"


# ---------- when they split ----------
def one_vote(days):
    """days: {date: width}. Widest first (ties to the earlier day); others within STORM_DAYS either side drop."""
    left, out = dict(days), []
    while left:
        d = min(left, key=lambda k: (-left[k], k))
        out.append(d)
        left = {k: v for k, v in left.items() if abs((k - d).days) > STORM_DAYS}
    return sorted(out)


def split_storms(table, win, regions=REGIONS):
    """[(region, day, season, block, {who: factored miss}, {who: raw miss})], who = ecmwf, gefs, middle."""
    out = []
    for region, ps in regions.items():
        by_day = collections.defaultdict(list)
        for p in ps:
            r = table[p, win]
            fac = {f: factors(r, f)[0] * r.m[f] for f in FAMILIES}
            for i, d in enumerate(r.day):
                e, g = fac["ecmwf"][i], fac["gefs"][i]
                if abs(e - g) >= SPLIT_GAP and max(e, g) >= SPLIT_RATIO * min(e, g):
                    by_day[d].append((abs(e - g), r.season[i], r.block[i], misses(e, g, r.y[i]),
                                      misses(r.m["ecmwf"][i], r.m["gefs"][i], r.y[i])))
        for d in one_vote({d: float(np.mean([v[0] for v in vs])) for d, vs in by_day.items()}):
            vs = by_day[d]
            out.append((region, d, int(vs[0][1]), int(vs[0][2]),
                        *({k: float(np.mean([v[c][k] for v in vs])) for k in vs[0][c]} for c in (3, 4))))
    return out


def misses(e, g, y):
    return {"ecmwf": abs(e - y), "gefs": abs(g - y), "middle": abs((e + g) / 2 - y)}


def split_reading(storms, draws):
    """(label, {who: mean miss}, {who: raw mean miss}, {(a, b): 95% range of a's miss minus b's})"""
    who = ("ecmwf", "gefs", "middle")
    if not storms:
        return "Counts only", {}, {}, {}
    fac, raw = ({k: float(np.mean([s[c][k] for s in storms])) for k in who} for c in (4, 5))
    n = np.array([draws[s[2], s[3]] for s in storms])
    ok = n.sum(axis=0) > 0
    rng = {}
    for a in who:
        for b in who:
            if a != b:
                diff = np.array([s[4][a] - s[4][b] for s in storms])
                rng[a, b] = pct((diff @ n)[ok] / n.sum(axis=0)[ok], 2.5, 97.5)
    if len(storms) < MIN_STORMS:
        return "Counts only", fac, raw, rng
    for a, b in (("ecmwf", "gefs"), ("gefs", "ecmwf")):
        if rng[a, b][1] < 0 and rng[a, "middle"][1] < 0 and raw[a] <= raw[b]:
            return f"Follow {a.upper()} on a split", fac, raw, rng
    if rng["middle", "ecmwf"][1] < 0 and rng["middle", "gefs"][1] < 0 and raw["middle"] <= min(raw["ecmwf"], raw["gefs"]):
        return "Use the middle", fac, raw, rng
    return "Not decided", fac, raw, rng


# ---------- the page ----------
def wet_days(r, fac):
    return (fac["ecmwf"] + fac["gefs"]) / 2 >= WET


def wet_storms(table, win):
    n = 0
    for ps in REGIONS.values():
        days = {}
        for p in ps:
            r = table[p, win]
            mid = sum(factors(r, f)[0] * r.m[f] for f in FAMILIES) / 2
            for d, v in zip(r.day, mid):
                if v >= WET:
                    days[d] = max(days.get(d, 0), float(v))
        n += len(one_vote(days))
    return n


def odds_table(table, win):
    """Per family: Brier score and [(bin, n, mean odds, share that happened)] for WET or more, factored members, places pooled."""
    out = {}
    for f in FAMILIES:
        q, hit = [], []
        for p in PLACES:
            r = table[p, win]
            q += list((r.x[f] * factors(r, f)[0][:, None] >= WET).mean(axis=1))
            hit += list(r.y >= WET)
        q, hit = np.array(q), np.array(hit, float)
        bins = []
        for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
            k = (q >= lo) & (q < hi)
            bins.append((lo, min(hi, 1), int(k.sum()), q[k].mean() if k.any() else np.nan, hit[k].mean() if k.any() else np.nan))
        out[f] = (float(((q - hit) ** 2).mean()), bins)
    return out


def pc(v):
    return f"{100 * v:+.0f}%"


def rg(r):
    return f"{pc(r[0])} to {pc(r[1])}"


def report(table, gaps):
    new = {k: era(r, NEW) for k, r in table.items()}
    old = {k: era(r, OLD) for k, r in table.items()}
    L = ["# ECMWF against GEFS on past storms", "",
         "Rules: `research/PLAN.md` section 14. Script: `pipeline/ens_score.py`. Water at gauges, not snow. A gain above 0 means ECMWF was closer, below 0 GEFS.", "",
         "## Verdict, winters 2023-24 to 2025-26", "",
         "| Window | Reading | Gain | 95% range | 80% range | 2023-24 / 2024-25 / 2025-26 | Older winters, 95% range | Whole-spread (CRPS) gain | Rows | 10-day blocks | Wet storms |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for w in WINDOWS:
        dn, do = block_draws(new, (w,)), block_draws(old, (w,))
        v, vo = redraw_gain(new, w, dn), redraw_gain(old, w, do)
        g, r95, r80, o95 = pooled(new, w), pct(v, 2.5, 97.5), pct(v, 10, 90), pct(vo, 2.5, 97.5)
        win = [pooled(new, w, pick=lambda r, _, s=s: r.season == s) for s in NEW]
        c = pooled(new, w, crps=True)
        name = label(g, r95, r80, win, o95, c)
        L.append(f"| Days {w.replace('-', ' to ')}{'' if w == MAIN_WINDOW else ' (supporting)'} | **{name}** | {pc(g)} | {rg(r95)} | {rg(r80)} | "
                 f"{' / '.join(pc(x) for x in win)} | {pc(pooled(old, w))}, {rg(o95)} | {pc(c)} | {sum(len(new[p, w].y) for p in PLACES)} | {len(dn)} | {wet_storms(new, w)} |")
    L += ["", f"Wet storms: region storms where the two families averaged {WET:.2f}\"+ at a place, one per {STORM_DAYS} days either side. One weather system can count once in each region.", "",
          "## When they split", "", f"A split: {SPLIT_RATIO}+ times and {SPLIT_GAP:.2f}\"+ apart after the factors. Average miss in inches of water; one vote a storm.", "",
          "| Window | Reading | Storms (Utah / Jackson / Colorado) | Miss: ECMWF / GEFS / middle | Without factors | Nearest: ECMWF / GEFS / middle | Without factors | ECMWF minus GEFS, 95% | ECMWF minus middle | GEFS minus middle |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for w in SPLIT_WINDOWS:
        st = split_storms(new, w)
        name, fac, raw, rng = split_reading(st, block_draws(new, (w,)))
        if not st:
            L.append(f"| Days {w.replace('-', ' to ')} | Counts only | 0 | | | | | | | |")
            continue
        near = [collections.Counter(min(s[c], key=s[c].get) for s in st) for c in (4, 5)]
        who = ("ecmwf", "gefs", "middle")
        ins = [f"{rng[p][0]:+.2f} to {rng[p][1]:+.2f}" for p in (("ecmwf", "gefs"), ("ecmwf", "middle"), ("gefs", "middle"))]
        L.append(f"| Days {w.replace('-', ' to ')} | **{name}** | {len(st)} ({' / '.join(str(sum(s[0] == r for s in st)) for r in REGIONS)}) | "
                 + " | ".join([" / ".join(f"{fac[k]:.2f}" for k in who), " / ".join(f"{raw[k]:.2f}" for k in who),
                               *(" / ".join(str(n[k]) for k in who) for n in near), *ins]) + " |")
    L += ["", "## Which runs wetter (raw forecast over gauge; a description)", "",
          "| Place | " + " | ".join(f"Days {w}: ECMWF / GEFS (ECMWF over GEFS)" for w in WINDOWS) + " |", "|---|" + "---|" * len(WINDOWS)]
    for p in PLACES + SECOND:
        cells = []
        for w in WINDOWS:
            r = new[p, w]
            e, g = (r.m[f].sum() / r.y.sum() for f in FAMILIES)
            cells.append(f"{e:.2f} / {g:.2f} ({e / g:.2f})")
        L.append(f"| {NAMES[p]} | " + " | ".join(cells) + " |")
    L += ["", "## Beside, no verdict", "", "| Cut | " + " | ".join(f"Days {w}" for w in WINDOWS) + " |", "|---|" + "---|" * len(WINDOWS)]
    for reg, ps in list(REGIONS.items()) + [(NAMES[p], (p,)) for p in SECOND]:
        one = {reg: ps}
        L.append(f"| {reg} alone, 95% | " + " | ".join(f"{pc(pooled(new, w, one))}, {rg(pct(redraw_gain(new, w, block_draws(new, (w,)), one), 2.5, 97.5))}" for w in WINDOWS) + " |")
    L.append(f"| Only windows averaging {WET:.2f}\"+ (forecast) | " + " | ".join(
        f"{pc(pooled(new, w, pick=wet_days))}, n={sum(int(wet_days(new[p, w], {f: factors(new[p, w], f)[0] * new[p, w].m[f] for f in FAMILIES}).sum()) for p in PLACES)}" for w in WINDOWS) + " |")
    L += ["", f"## Odds of {WET:.2f}\"+ in the window, against how often it happened", "",
          "Six places pooled, factored members. Each cell: average odds given, then how often it happened (n rows).", "",
          "| Window | Family | Brier score (lower is better) | 0-10% | 10-30% | 30-50% | 50-70% | 70-90% | 90-100% |", "|---|---|---|---|---|---|---|---|---|"]
    for w in WINDOWS:
        for f, (b, bins) in odds_table(new, w).items():
            L.append(f"| Days {w} | {f} | {b:.4f} | " + " | ".join("none" if not n else f"{100 * q:.0f}% / {100 * h:.0f}% ({n})" for _, _, n, q, h in bins) + " |")
    L += ["", "## After the result was seen: the same gain with other corrections (stress check, no verdict)", "",
          "| Correction | Region | " + " | ".join(f"Days {w}, 95%" for w in WINDOWS) + " |", "|---|---|" + "---|" * len(WINDOWS)]
    for how, name in (("shared", "One factor for both families"), ("none", "None, raw grid output")):
        t = refit(new, how)
        for reg, one in [("All", REGIONS)] + [(k, {k: v}) for k, v in REGIONS.items()]:
            L.append(f"| {name} | {reg} | " + " | ".join(f"{pc(pooled(t, w, one))}, {rg(pct(redraw_gain(t, w, block_draws(t, (w,)), one), 2.5, 97.5))}" for w in WINDOWS) + " |")
    L += ["", "Split storms with one shared factor: average miss in inches, ECMWF / GEFS / middle."]
    for w in SPLIT_WINDOWS:
        t = refit(new, "shared")
        st = split_storms(t, w)
        _, fac, _, r = split_reading(st, block_draws(t, (w,)))
        L.append(f"- Days {w}: {len(st)} storms, " + (" / ".join(f"{fac[k]:.2f}" for k in ("ecmwf", "gefs", "middle"))
                 + f"; ECMWF minus GEFS {r['ecmwf', 'gefs'][0]:+.2f} to {r['ecmwf', 'gefs'][1]:+.2f}, GEFS minus middle {r['gefs', 'middle'][0]:+.2f} to {r['gefs', 'middle'][1]:+.2f}, "
                 f"ECMWF minus middle {r['ecmwf', 'middle'][0]:+.2f} to {r['ecmwf', 'middle'][1]:+.2f}" if st else "none"))
    L += ["", "## Windows left out (all six winters)", ""]
    L += [f"- {NAMES[p]}, days {w}: " + ", ".join(f"{k} {n}" for k, n in sorted(c.items())) for (p, w), c in sorted(gaps.items()) if c] or ["None."]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    table, gaps = load(pathlib.Path(argv[0]), OLD + NEW)
    pathlib.Path(argv[1]).write_text(report(table, gaps))


if __name__ == "__main__":
    main(sys.argv[1:])
