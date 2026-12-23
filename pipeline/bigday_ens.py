#!/usr/bin/env python3
"""Do ECMWF and GEFS together warn of big days NBM misses? Rules, readings and limits: research/PLAN.md section 17. One-off.

Usage:
    bigday_ens.py counts <research-data checkout>                       how many rows; gauges enter only through the seasonal factors
    bigday_ens.py power  <research-data checkout>                       real forecasts, invented reports: how big an effect would show
    bigday_ens.py score  <research-data checkout> <out.md> --reviewed   the one run
    bigday_ens.py carry  <research-data checkout>                       the same warning on NBM's own snow at Alta ("Carry-over", section 17)

Needs numpy. Reads ensembles/ and backtest/obs/ through ens_score.py, and blend/core/. Writes aggregates only.

Terms (section 17). A row is one region and issue day: N, E, Y are the averages over its gauges of factored NBM, factored ensembles (the
plain average of the two family means) and gauge water. In the test: N 0.25" to under 1.00". Warned: E at least 1.25 times N. Cell: region
by N under or over 0.50". Lift: warned Y over N, divided by the same for unwarned rows given the warned rows' mix of cells.
"""
import collections
import csv
import datetime as dt
import gzip
import os
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # power runs one process a core; more threads each make it far slower
import numpy as np  # noqa: E402

import ens_score as es  # noqa: E402

WINDOWS = ("1-2", "3-5")                                # the main one, then the supporting one
SITE = {"CLN": "CLN", "689:WY:SNTL": "JHRV", "825:CO:SNTL": "STORM", "335:CO:SNTL": "CABTP", "505:CO:SNTL": "SCEC2", "415:CO:SNTL": "CO070"}
SEASONS = es.OLD + es.NEW
REG = [[es.PLACES.index(p) for p in ps] for ps in es.REGIONS.values()]
FAR = ("689:WY:SNTL", "825:CO:SNTL")                    # NBM read 8.9 km from Phillips Bench, 10.2 km from Tower
NEAR = [[p for p in ps if es.PLACES[p] not in FAR] for ps in REG]
LO, HI, HALF, WARN, MIN_REST, MIN_BLOCKS = .25, 1.0, .50, 1.25, 5, 20
BIG, BIG_BY = 1.5, .30
USEFUL, TOPS_OUT = 1.10, 1.15
DRAWS, SEED, CHUNK, EPS = 10_000, 20261224, 500, 1e-9
SCATTER = {"1-2": (.50, .65), "3-5": (.65, .85)}        # log sd, from section 16's published widths
PULLS, TRIES, POWER_DRAWS = (0, .25, .5), 400, 400
LABELS = ("They warn", "No useful warning", "Not decided", "Too thin")

# One window. Arrays are (place, issue day), 0 where not ok; e is (family, place, day). blk numbers the winter-blocks, bs their winters.
Win = collections.namedtuple("Win", "day season block blk bs n e y ok gaps")
# Flat rows in the test. i: which redraw; w: how often its block was drawn; r: region; j: issue day.
Row = collections.namedtuple("Row", "i w r j n e y")


# ---------- reading ----------
def read_nbm(data, seasons=SEASONS):
    """{(site, run date, period end): inches in the 6 h}"""
    out = {}
    for s in seasons:
        with open(data / f"blend/core/{s}-{(s + 1) % 100}.csv") as f:
            for r in csv.DictReader(f):
                if r["apcp_6h_mm"]:
                    out[r["site"], r["run_date"], r["valid_end"]] = float(r["apcp_6h_mm"]) / 25.4
    return out


def nbm_periods(place, day, win, shift=None):
    """[(period end, share)] of the window's 6 h periods. shift None, the test: split by hours onto the gauge day, 11z at Alta and 08z at a
    SNOTEL gauge. A number, descriptions only: whole periods from the nearest edge (12z, 06z), moved that many 6 h steps, + is later."""
    a, b = map(int, win.split("-"))
    alta, n = place == "CLN", 4 * (b - a + 1)
    if shift is None:                                    # both gauge hours fall in the 06z to 12z period: late is how many hours into it
        first, late = 6, 5 if alta else 2
        share = [(6 - late) / 6] + [1.0] * (n - 1) + [late / 6]
    else:
        first, share = (12 if alta else 6) + 6 * shift, [1.0] * n
    t = dt.datetime.combine(day + a * es.D1, dt.time())
    return [(f"{t + dt.timedelta(hours=first + 6 * (k + 1)):%Y-%m-%dT%HZ}", v) for k, v in enumerate(share)]


def build(table, nbm, win, shift=None):
    key = sorted({(int(s), d, int(b)) for p in es.PLACES for s, d, b in zip(table[p, win].season, table[p, win].day, table[p, win].block)})
    at = {d: j for j, (_, d, _) in enumerate(key)}
    ids = sorted({(s, b) for s, _, b in key})
    n, y = np.zeros((2, len(es.PLACES), len(key)))
    e, ok, gaps = np.zeros((2, *n.shape)), np.zeros(n.shape, bool), collections.Counter()
    for i, p in enumerate(es.PLACES):
        r = table[p, win]
        for k, d in enumerate(r.day):
            v = [(nbm.get((SITE[p], str(d), t)), share) for t, share in nbm_periods(p, d, win, shift)]
            if any(x is None for x, _ in v):
                gaps[p] += 1
                continue
            j = at[d]
            ok[i, j], n[i, j], y[i, j], e[:, i, j] = True, sum(x * share for x, share in v), r.y[k], [r.m[f][k] for f in es.FAMILIES]
    return Win([d for _, d, _ in key], np.array([s for s, _, _ in key]), np.array([b for _, _, b in key]),
               np.array([ids.index((s, b)) for s, _, b in key]), np.array([s for s, _ in ids]), n, e, y, ok, gaps)


# ---------- rows and the two numbers ----------
def draws(d, n=DRAWS, seed=SEED):
    """(n, blocks): how often each 10-day block is drawn, whole blocks within each winter, the same for all regions."""
    got = es.block_draws({("all", "w"): d}, ("w",), n, seed)
    return np.array([got[k] for k in sorted(got)]).T


def factors(d, x, w):
    """(draw, place, winter): gauge total over forecast total in all winters of the same era, its own included. x: (place, day)"""
    win = np.array(SEASONS)
    use = np.isin(win, es.NEW)[:, None] == np.isin(d.bs, es.NEW)
    tot = [np.array([np.bincount(d.blk, v, len(d.bs)) for v in a]) for a in (d.y, x)]
    top, low = (np.einsum("bk,sk,pk->bps", w, use, t, optimize=True) for t in tot)
    return top / np.maximum(low, 1e-9)


def rows(d, w=None, fams=(0, 1), lo=LO, hi=HI, reg=REG, raw=False):
    """raw: NBM as issued, with no factor (the carry-over)."""
    w = np.ones((1, len(d.bs))) if w is None else w
    x = d.e[list(fams)].mean(axis=0)
    fe = factors(d, x, w)
    fn = np.ones(fe.shape) if raw else factors(d, d.n, w)
    s = np.searchsorted(SEASONS, d.season)
    out = []
    for r, ps in enumerate(reg):                         # a region row needs every one of its gauges
        if not ps:
            continue
        j = np.flatnonzero(d.ok[ps].all(axis=0) & ((d.n[ps] * fn[:, ps].max(axis=0)[:, s]).mean(axis=0) >= lo - EPS))
        n = sum(d.n[p, j] * fn[:, p][:, s[j]] for p in ps) / len(ps)
        i, k = np.nonzero((n >= lo - EPS) & (n < hi - EPS) & (w[:, d.blk[j]] > 0))
        jj = j[k]
        out.append((i, w[i, d.blk[jj]], np.full(len(i), r), jj, n[i, k], sum(x[p, jj] * fe[i, p, s[jj]] for p in ps) / len(ps), d.y[ps].mean(axis=0)[jj]))
    return Row(*map(np.concatenate, zip(*out)))


def take(q, k):
    return Row(*(v[k] for v in q))


def warned(q, cut=WARN):
    """cut under 1 is the mirror case: E at that share of N or less."""
    return q.e >= cut * q.n - EPS if cut > 1 else q.e <= cut * q.n + EPS


def big(q, by=BIG_BY):
    return (q.y >= BIG * q.n - EPS) & (q.y >= q.n + by - EPS)


def measure(q, n=1, cut=WARN, half=HALF, by=BIG_BY):
    """{lift, big, share (of warned rows, big misses), mid}: one value a redraw, and kept: the rows whose cell stays. mid: halfway number's average miss minus N's, warned rows."""
    g, cell = warned(q, cut), q.r * 2 + (q.n >= half - EPS)
    mid = np.abs((q.n + q.e) / 2 - q.y) - np.abs(q.n - q.y)
    c, y, nb, b, m = (np.bincount(q.i * 12 + cell * 2 + g, q.w * v, n * 12).reshape(n, 6, 2) for v in (np.ones(len(q.n)), q.y, q.n, big(q, by), mid))
    keep = (c[:, :, 1] > 0) & (c[:, :, 0] >= MIN_REST)
    nw = c[:, :, 1] * keep
    with np.errstate(divide="ignore", invalid="ignore"):
        def rest(v):                                     # unwarned cell averages, times how many warned rows the cell has
            return (nw * v[:, :, 0] / np.maximum(c[:, :, 0], 1)).sum(axis=1)

        def hit(v):
            return (v[:, :, 1] * keep).sum(axis=1)
        return {"lift": hit(y) / hit(nb) / (rest(y) / rest(nb)), "big": (hit(b) - rest(b)) / nw.sum(axis=1), "mid": hit(m) / nw.sum(axis=1),
                "share": hit(b) / nw.sum(axis=1), "kept": keep[q.i, cell], "g": g}


def redraw(d, w, parts, fams=(0, 1), reg=REG):
    """{name: {lift, big, mid: (n,)}} for parts {name: (pick(row), cut)}; factors refitted and rows re-sorted each time."""
    got = {k: collections.defaultdict(list) for k in parts}
    for lo in range(0, len(w), CHUNK):
        ww = w[lo:lo + CHUNK]
        q = rows(d, ww, fams, reg=reg)
        for k, (pick, cut) in parts.items():
            for what, v in measure(q if pick is None else take(q, pick(q)), len(ww), cut).items():
                if what in ("lift", "big", "mid"):
                    got[k][what].append(v)
    return {k: {a: np.concatenate(b) for a, b in v.items()} for k, v in got.items()}


def r95(v):
    v = v[np.isfinite(v)]
    return es.pct(v, 2.5, 97.5) if len(v) else [np.nan, np.nan]


# ---------- the reading, in section 17's words ----------
def size(d, q, m):
    """(warned rows, their blocks), kept cells only."""
    k = m["kept"] & m["g"]
    return int(k.sum()), len(set(d.blk[q.j[k]]))


def point(d, fams=(0, 1)):
    """The point values: rows, all-winter numbers, [(rows, blocks, lift)] by winter, the three newest winters' lift."""
    q = rows(d, fams=fams)
    by = []
    for s in SEASONS:
        t = take(q, d.season[q.j] == s)
        m = measure(t)
        by.append((*size(d, t, m), float(m["lift"][0])))
    return q, measure(q), by, float(measure(take(q, np.isin(d.season[q.j], es.NEW)))["lift"][0])


def label(blocks, lift, rng, winters, new, more_big):
    count = [w[2] for w in winters if w[0] >= 5 and w[1] >= 3]
    if blocks < MIN_BLOCKS:
        return "Too thin"
    if rng[0] > 1 and lift >= USEFUL and len(count) >= 4 and sum(v > 1 for v in count) >= 4 and new > 1 and more_big > 0:
        return "They warn"
    return "No useful warning" if rng[1] < TOPS_OUT else "Not decided"


def read(d, w):
    q, m, by, new = point(d)
    got = redraw(d, w, {"all": (None, WARN)})["all"]
    return label(size(d, q, m)[1], m["lift"][0], r95(got["lift"]), by, new, m["big"][0]), q, m, by, new, got


# ---------- counts: forecasts and seasonal factors only ----------
def counts(data):
    table, gaps = es.load(data, SEASONS)
    nbm = read_nbm(data)
    for win in WINDOWS:
        d = build(table, nbm, win)
        q = rows(d)
        g, cell = warned(q), q.r * 2 + (q.n >= HALF - EPS)
        kept = measure(q)["kept"]
        print(f"\nDays {win}: rows in the test / warned rows / 10-day blocks with one / warned storms\n\n| | " + " | ".join(f"{s}-{(s + 1) % 100}" for s in SEASONS) + " | All |\n" + "|---" * 8 + "|")
        for name, r in [(k, [i]) for i, k in enumerate(es.REGIONS)] + [("All", [0, 1, 2])]:
            line = []
            for ss in [[s] for s in SEASONS] + [SEASONS]:
                k = np.isin(q.r, r) & np.isin(d.season[q.j], ss)
                st = sum(len(es.one_vote({d.day[j]: e - n for j, e, n in zip(*(v[k & g & (q.r == i)] for v in (q.j, q.e, q.n)))})) for i in r)
                line.append(f"{k.sum()} / {(k & g).sum()} / {len(set(d.blk[q.j[k & g]]))} / {st}")
            print(f"| {name} | " + " | ".join(line) + " |")
        print("\ncells, not warned / warned: " + ", ".join(f"{k} N {h} 0.50\" {(~g & (cell == 2 * i + b)).sum()} / {(g & (cell == 2 * i + b)).sum()}"
                                                      for i, k in enumerate(es.REGIONS) for b, h in enumerate(("under", "over"))))
        print(f"warned rows lost to the dropped-cell rule: {(g & ~kept).sum()}; by winter alone (left / blocks): " + ", ".join(f"{b[0]} / {b[1]}" for b in point(d)[2]))
        top = rows(d, lo=HI, hi=np.inf)
        print(f"N 1.00\"+: {len(top.n)} rows, {warned(top).sum()} warned. Mirror (E at 0.8 of N or less): {warned(q, .8).sum()}. Warned at 1.5: {warned(q, 1.5).sum()}")
        near = rows(d, reg=NEAR)
        far = warned(near) & measure(near)["kept"]
        print(f"Without Phillips Bench and Tower: {len(near.n)} rows, {warned(near).sum()} warned, {far.sum()} in {len(set(d.blk[near.j[far]]))} blocks after the dropped-cell rule.")
        print("region rows with every gauge: " + ", ".join(f"{k} {d.ok[ps].all(axis=0).sum()}" for k, ps in zip(es.REGIONS, REG))
              + f". Place windows lost: NBM period missing {sum(d.gaps.values())}, " + ", ".join(f"{k} {sum(gaps[p, win][k] for p in es.PLACES)}" for k in ("gauge gap", "a member blank", "a family's run missing")))


# ---------- power: invented reports ----------
def invent(d, win, pull, sd, rng):
    """d with invented gauge water: y = N (E/N)^pull times scatter averaging 1. Log variance: a third shared by the block, half by the region's
    storm, a sixth by gauge; the last two are averages of daily draws over the window, so overlapping issue days share what they overlap."""
    a, b = map(int, win.split("-"))
    o = np.array([x.toordinal() for x in d.day])
    o -= o.min()
    due = o[:, None] + np.arange(b - a + 1)
    storm, gauge = (rng.normal(size=(k, o.max() + 9))[:, due].sum(axis=2) / (b - a + 1) ** .5 for k in (len(REG), len(es.PLACES)))
    reg = [next(r for r, ps in enumerate(REG) if p in ps) for p in range(len(es.PLACES))]
    z = rng.normal(size=len(d.bs))[d.blk] * 3 ** -.5 + storm[reg] * .5 ** .5 + gauge * 6 ** -.5
    n, e = d.n.copy(), d.e.mean(axis=0)
    for ss in (es.OLD, es.NEW):                          # one factor a place and era, so no real winter-by-winter miss gets into the invented reports
        k = np.isin(d.season, ss)
        for x in (n, e):
            x[:, k] *= (d.y[:, k].sum(axis=1) / x[:, k].sum(axis=1))[:, None]
    return d._replace(y=np.round(n ** (1 - pull) * e ** pull * np.exp(sd * z - sd * sd / 2), 1) * d.ok)


def one_try(a):
    d, win, pull, sd, seed, n = a
    x = invent(d, win, pull, sd, np.random.default_rng(seed))
    got = read(x, draws(x, n, seed + 1))
    return got[0], float(got[2]["lift"][0])


def power(data, tries=TRIES, n=POWER_DRAWS):
    table, _ = es.load(data, SEASONS)
    nbm = read_nbm(data)
    print(f"Invented reports, {tries} tries a line, {n} redraws a try.\n\n| Days | Scatter (log sd) | True effect | " + " | ".join(LABELS) + " | Lift, typical (middle 80%) |\n" + "|---" * 8 + "|")
    with ProcessPoolExecutor() as ex:
        for win in WINDOWS:
            d = build(table, nbm, win)
            for sd in SCATTER[win]:
                for pull in PULLS:
                    got = list(ex.map(one_try, [(d, win, pull, sd, SEED + 10 * k, n) for k in range(tries)], chunksize=10))
                    c, v = collections.Counter(g[0] for g in got), es.pct([g[1] for g in got], 50, 10, 90)
                    print(f"| {win} | {sd} | {pull} | " + " | ".join(f"{100 * c[k] / tries:.0f}%" for k in LABELS) + f" | {v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f}) |", flush=True)


# ---------- score ----------
def report(table, nbm, n=DRAWS):
    L = ["# Do the ensembles warn of big days NBM misses?", "",
         "Rules: `research/PLAN.md` section 17. Script: `pipeline/bigday_ens.py`. Water at gauges. Lift 1.30: warned rows beat NBM by 30% more than unwarned ones."]

    def f(m, g):
        return (f"{m['lift'][0]:.2f} | {r95(g['lift'])[0]:.2f} to {r95(g['lift'])[1]:.2f} | {100 * m['big'][0]:+.0f} | {100 * r95(g['big'])[0]:+.0f} to {100 * r95(g['big'])[1]:+.0f} |")
    for win in WINDOWS:
        d = build(table, nbm, win)
        w = draws(d, n)
        word, q, m, by, new, got = read(d, w)
        clock = [float(point(build(table, nbm, win, k))[1]["lift"][0]) for k in (0, 1, -1)]
        tag = "" if win == WINDOWS[0] else " (supporting)"
        nw, blocks = size(d, q, m)
        L += ["", f"## Days {win}: {word}{tag}", "", f"{len(q.n)} rows in the test, {m['g'].sum()} warned; {nw} in {blocks} blocks after the dropped-cell rule ({(m['g'] & ~m['kept']).sum()} out). "
              f"Place windows lost to a missing NBM period: {sum(d.gaps.values())}."]
        if word == "Too thin":
            continue
        L += ["", "| | Lift | 95% | Big misses, points more | 95% |", "|---|---|---|---|---|", f"| **The test** | {f(m, got)}"]
        parts = {**{k: (lambda q, i=i: q.r == i, WARN) for i, k in enumerate(es.REGIONS)},
                 **{k: (lambda q, ss=ss: np.isin(d.season[q.j], ss), WARN) for k, ss in (("2020-21 to 2022-23", es.OLD), ("2023-24 to 2025-26", es.NEW))},
                 "Warned at 1.5 times": (None, 1.5), "Mirror: E at 0.8 of N or less": (None, .8)}
        for fams, ps, reg in (((0, 1), parts, REG), ((0,), {"ECMWF alone as E": (None, WARN)}, REG), ((1,), {"GEFS alone as E": (None, WARN)}, REG),
                              ((0, 1), {"Without Phillips Bench and Tower (NBM read 8.9 and 10.2 km away)": (None, WARN)}, NEAR)):
            qq, g = rows(d, fams=fams, reg=reg), redraw(d, w, ps, fams, reg)
            L += [f"| {k} | " + f(measure(qq if pick is None else take(qq, pick(qq)), cut=cut), g[k]) for k, (pick, cut) in ps.items()]
        b, g = big(q), m["g"]
        L += ["", "- By winter, lift (warned rows / blocks): " + ", ".join(f"{s}-{(s + 1) % 100} {v[2]:.2f} ({v[0]} / {v[1]})" for s, v in zip(SEASONS, by)) + f". Three newest pooled: {new:.2f}.",
              f"- NBM in whole 6 h periods from the edge nearest the gauge day: lift {clock[0]:.2f}; that window 6 h later / earlier: {clock[1]:.2f} / {clock[2]:.2f}. Descriptions only.",
              f"- Big misses: {(b & g).sum()} of {g.sum()} warned rows, {(b & ~g).sum()} of {(~g).sum()} others (all cells, not weighted; a description).",
              f"- Warned rows, the halfway number's average miss minus NBM's: {m['mid'][0]:+.3f}\" ({r95(got['mid'])[0]:+.3f} to {r95(got['mid'])[1]:+.3f}). "
              + ("A description only." if word != LABELS[0] else "\"Start at the middle\" may be proposed." if r95(got["mid"])[1] < 0 else "Only the odds or the high end may be touched."),
              f"- Warned rows with N 1.00\"+, not in the test: {warned(rows(d, lo=HI, hi=np.inf)).sum()}."]
    return "\n".join(L) + "\n"


# ---------- carry-over: the same warning on NBM's own snow at Alta (section 17, "Carry-over to NBM snow at Alta"), inches of snow ----------
S_LO, S_HI, S_HALF, S_BY, S_SEED = 3.0, 12.0, 6.0, 4.0, 20261225


def snow_window(per, win):
    """Inches of snow 11z D+a to 11z D+b+1 from one 06z run's {(start h, end h): inches}: 1 h periods to f036, 6 h after, an edge by its share
    of hours. None if a period is missing."""
    a, b = map(int, win.split("-"))
    lo, hi = 24 * a + 5, 24 * (b + 1) + 5                # hours after 06z
    total = 0.0
    for s, e in [(h, h + 1) for h in range(36)] + [(h, h + 6) for h in range(36, 168, 6)]:
        share = (min(hi, e) - max(lo, s)) / (e - s)
        if share > 0:
            if per.get((s, e)) is None:
                return None
            total += per[s, e] * share
    return total


def carry_build(data, win, seasons=SEASONS):
    """(Win of one place, Alta, in inches of snow; e stays raw water; rows lost by reason)"""
    a, b = map(int, win.split("-"))
    with open(data / "backtest/obs/alta_collins_daily.csv") as f:
        fell = {r["date"]: float(r["new_snow"]) for r in csv.DictReader(f) if r["new_snow"] not in ("", None)}
    got, lost = [], collections.Counter()
    for s in seasons:
        per, ens, first = collections.defaultdict(dict), collections.defaultdict(dict), None
        with open(data / f"blend/asnow/{s}-{(s + 1) % 100}.csv") as f:
            for r in csv.DictReader(f):
                if r["site"] == "CLN" and r["cycle_utc"] == "06" and r["asnow"]:
                    per[r["run_date"]][int(r["lead_start_h"]), int(r["lead_end_h"])] = float(r["asnow"]) / .0254
        for fam in es.FAMILIES:
            with gzip.open(data / f"ensembles/{s}-{fam}.csv.gz", "rt") as f:
                for issue, place, w, *v in csv.reader(f):
                    if (place, w) == ("CLN", win) and "" not in v:
                        ens[issue][fam] = np.mean([float(x) for x in v])
        for issue in sorted(ens):
            day = dt.date.fromisoformat(issue)
            n, y = snow_window(per[issue], win), [fell.get(str(day + k * es.D1)) for k in range(a, b + 1)]
            why = "an ensemble blank or missing" if len(ens[issue]) < 2 else "NBM snow missing" if n is None else "stake report missing" if None in y else None
            if why:
                lost[why] += 1
                continue
            first = first or day
            got.append((day, s, (day - first).days // es.BLOCK_DAYS, n, sum(y), [ens[issue][f] for f in es.FAMILIES]))
    day, season, block, n, y, e = zip(*got)
    ids = sorted(set(zip(season, block)))
    return Win(list(day), np.array(season), np.array(block), np.array([ids.index(k) for k in zip(season, block)]), np.array([s for s, _ in ids]),
               np.array([n]), np.array(e).T[:, None, :], np.array([y]), np.ones((1, len(day)), bool), lost)


def carry_word(lift, low, more_big, blocks):
    return "HOLDS" if lift >= USEFUL and low > 1 and more_big > 0 and blocks >= MIN_BLOCKS else "DOES NOT CARRY OVER"


def carry_read(d, n=DRAWS, raw=True, new=False):
    """{rows, warned, blocks, lift, lift95, big, big95, share, rest, out}"""
    def one(w):
        q = rows(d, w, lo=S_LO, hi=S_HI, reg=[[0]], raw=raw)
        return q if not new else take(q, np.isin(d.season[q.j], es.NEW))
    q = one(None)
    m = measure(q, half=S_HALF, by=S_BY)
    w = draws(d, n, S_SEED)
    got = [measure(one(w[lo:lo + CHUNK]), len(w[lo:lo + CHUNK]), half=S_HALF, by=S_BY) for lo in range(0, n, CHUNK)]
    lift, more, share = (float(m[k][0]) for k in ("lift", "big", "share"))
    return {"rows": len(q.n), "warned": int(m["g"].sum()), "blocks": size(d, q, m)[1], "lift": lift, "lift95": r95(np.concatenate([g["lift"] for g in got])),
            "big": more, "big95": r95(np.concatenate([g["big"] for g in got])), "share": share, "rest": share - more, "out": int((m["g"] & ~m["kept"]).sum())}


def carry(data, n=DRAWS):
    L = []
    for win in WINDOWS:
        d = carry_build(data, win)
        got = {"The test": carry_read(d, n), "NBM corrected too": carry_read(d, n, raw=False), "Three newest winters": carry_read(d, n, new=True)}
        t = got["The test"]
        word = carry_word(t["lift"], t["lift95"][0], t["big"], t["blocks"]) if win == WINDOWS[0] else "a description"
        fac = factors(d, d.e.mean(axis=0), np.ones((1, len(d.bs))))[0, 0]
        L += [f"\n## Alta, days {win}: {word}\n", f"Issue days {len(d.day)}; lost: {dict(d.gaps)}. Inches of snow per inch of raw ensemble water: {fac[0]:.2f} (old era), {fac[-1]:.2f} (new).\n",
              "| | Rows / warned / blocks | Lift (95%) | Big misses, warned / not | Points more (95%) |", "|---|---|---|---|---|"]
        L += [f"| {k} | {v['rows']} / {v['warned']} / {v['blocks']} | {v['lift']:.2f} ({v['lift95'][0]:.2f} to {v['lift95'][1]:.2f}) | {100 * v['share']:.0f}% / {100 * v['rest']:.0f}% | "
              f"{100 * v['big']:+.0f} ({100 * v['big95'][0]:+.0f} to {100 * v['big95'][1]:+.0f}) |" + (f" {v['out']} warned rows out" if v["out"] else "") for k, v in got.items()]
    return "\n".join(L)


def main(a):
    if len(a) == 2 and a[0] == "carry":
        print(carry(pathlib.Path(a[1])))
    elif len(a) == 2 and a[0] in ("counts", "power"):
        {"counts": counts, "power": power}[a[0]](pathlib.Path(a[1]))
    elif len(a) >= 3 and a[0] == "score":
        if a[3:] != ["--reviewed"]:
            sys.exit("the rules and this code are reviewed before any result is read (section 17): add --reviewed once they are")
        data = pathlib.Path(a[1])
        pathlib.Path(a[2]).write_text(report(es.load(data, SEASONS)[0], read_nbm(data)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
