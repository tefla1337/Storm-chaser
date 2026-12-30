#!/usr/bin/env python3
"""Does the range learned on Colorado's next mornings also mend tomorrow's odds at Alta and Jackson? Rules, words and limits: research/PLAN.md section 100. One-off, on the code of section 99 (colorado_odds.py).

Usage:
    west_odds.py counts DATA                     calls and ten-day blocks: whether a report exists, never what it says
    west_odds.py tries  DATA                     how often each word comes up on invented reports; opens no amount
    west_odds.py read   DATA OUT.md --reviewed   the one read

DATA is a research-data checkout: blend/asnow1h/, hrrr/, backtest/obs/, rendezvous-bowl/. Both report series are public. Nothing from July 1 2026 on is opened (colorado_misses.LOCK). Needs numpy. Tests: pipeline/test_west_odds.py.
"""
import collections
import datetime as dt
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import band_score as bs  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_odds as co  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402
import our_start as o  # noqa: E402

COL = "Colorado's"
PLACES = ("Alta", "Jackson")                                                      # Collins; Rendezvous Bowl
POINT = {"Alta": "CLN-STAKE", "Jackson": "R-JACKSON"}
END = {"Alta": 11, "Jackson": 18}                                                 # the report's 24 hours end at this hour UTC (section 41): 4 and 11 am MST
WINTERS, SEASON = (2022, 2023, 2024, 2025), ((11, 15), (4, 15))                   # winters by the year they start; report mornings, section 41's dates
LINES, SIZES = (6., 12.), (2, 15)                                                 # the lines graded; the most likely the curve is used for
CURVE = np.array([2.344, 2.009, -2.947])                                          # section 99's next morning, taught in Colorado on every winter: frozen
HABITS = {"narrow": (.6, 1.5), "wide": (.33, 2.)}                                 # low and high as shares of the most likely: section 99's, and our two rows for Jackson of Dec 26 2026


def numbers(data):
    """{(place, report morning): inches} said the day before: at Alta the average of NBM's and HRRR's 12z runs, at the Bowl NBM's 18z run alone (HRRR's 18z isn't saved at the hours the Bowl's day needs)."""
    store = hs.same_load(data, set(POINT.values())) or {"vals": {}, "named": {}}
    totals, out = hs.load_totals(data, "hrrr", [hs.season_name(y) for y in WINTERS], {}), {}
    for y in WINTERS:
        for k in range((dt.date(y + 1, *SEASON[1]) - dt.date(y, *SEASON[0])).days + 1):
            m = dt.date(y, *SEASON[0]) + k * cm.D1
            for p in PLACES:
                end = dt.datetime(m.year, m.month, m.day, END[p], tzinfo=hf.UTC)
                if p == "Alta":
                    run, a, b = hf.forecast_window(end, "first24")
                    n, h = hs.same_value(store, POINT[p], end, "W1")[0], hf.window_total(totals, f"{run:%Y%m%d%H}", hs.pkey(POINT[p], (0, 0)), "asnow", a, b)
                    v = None if n is None or h is None else (n + h / hs.MM) / 2
                else:
                    v = hs.same_sum(store, POINT[p], (end - cm.D1).replace(tzinfo=None), 0, 24)[0]
                if v is not None:
                    out[p, m] = v
    return out


def calls(data, amounts):
    have = {p: {d: v for d, v in days.items() if d < cm.LOCK} for p, days in zip(PLACES, (o.reports(data)[k] for k in ("CLN", "JHRV")))}
    rows = [(PLACES.index(p), cm.winter(m), 1, m.toordinal(), 1, f, have[p][m] if amounts else np.nan) for (p, m), f in sorted(numbers(data).items())
            if m in have[p] and SIZES[0] <= co.whole(f) <= SIZES[1]]
    a = np.array(rows, float).T
    return co.Calls(*(x.astype(int) for x in a[:5]), a[5], co.whole(a[5]), np.zeros(a.shape[1]), np.full((a.shape[1], 2), np.nan), a[6])


# ---------- the ranges, and the odds method.md section 4 makes of them ----------
def habit(c, low, high):
    return np.column_stack([co.whole(c.ml * low), np.maximum(co.whole(c.ml * high), c.ml + 1)])


def held(c, e):
    """As the live change has it: the low held to 1\"."""
    return np.column_stack([np.maximum(e[:, 0], 1), np.maximum(e[:, 1], c.ml + 1)])


def colorado(c):
    return held(c, co.ends(c, CURVE, "B"))


def own(c):
    """Taught here instead, each winter's from the other three."""
    return held(c, co.learned(c, LINES, "B")[1])


def odds(c, e):
    return co.through(c, e, LINES)


# ---------- the marks ----------
def cost(c, e, dr, was, m=None):
    g, r = co.ratio(co.cost(c, e), co.cost(c, was), dr, m)
    return 1 - g, (1 - r[1], 1 - r[0])


def judge(c, new, dr, m=None):
    """Which marks the range `new` fails, on the calls m, and the figures against each habit."""
    if m is not None and not m.all():
        c, new = co.some(c, m), new[m]
        dr = co.redraws(c, dr.times.shape[0])
    y, p, narrow, wide = co.came(c, LINES), odds(c, new), habit(c, *HABITS["narrow"]), habit(c, *HABITS["wide"])
    fails, d = co.judge(p, odds(c, narrow), c, LINES, dr)
    d["wide"] = co.gain(p, odds(c, wide), y, dr)
    d["score"], d["score wide"] = cost(c, new, dr, narrow), cost(c, new, dr, wide)
    worst = lambda e: max((c.y > e[:, 1]).mean(), (c.y < e[:, 0]).mean())  # noqa: E731
    fails += [] if d["wide"][0] >= 0 else ["the wide habit's odds"]
    fails += [] if d["score"][0] >= 0 and d["score wide"][0] >= 0 else ["the range score"]
    fails += [] if worst(new) <= max(co.ENDS_OK, worst(narrow)) else ["the ends"]
    return fails, d


def word(fails):
    return "Use it" if not fails else "A lean" if fails == ["the odds score"] else "Not shown"


def verdict(c, new, dr):
    """(word, where): both mountains together, if neither loses by itself; else the one that passes alone."""
    alone = {p: judge(c, new, dr, c.place == i) for i, p in enumerate(PLACES)}
    fails, d = judge(c, new, dr)
    if all(a[1]["gain"] > 0 for a in alone.values()):
        return word(fails), "both", fails, d, alone
    for p, (f, e) in alone.items():
        if not f:
            return "Use it", p, f, e, alone
    return "Not shown", "both", [*fails, "a mountain loses"], d, alone


# ---------- the pages ----------
def counts(data):
    c = calls(data, False)
    dr = co.redraws(c, 1)
    print(f"{len(c.ml)} calls, {dr.times.shape[1]} ten-day blocks; report amounts opened: {int((~np.isnan(c.y)).sum())}")
    for name, m in {**{p: c.place == i for i, p in enumerate(PLACES)}, 'said 2 to 5"': c.ml < 6, 'said 6 to 11"': (c.ml >= 6) & (c.ml < 12), 'said 12 to 15"': c.ml >= 12}.items():
        print(f"  {name}: {m.sum()} calls, by winter {[int((m & (c.winter == w)).sum()) for w in WINTERS]}, said {c.ml[m].mean():.1f}\"; " + "; ".join(
            f'{k} {e[m, 0].mean():.1f} to {e[m, 1].mean():.1f}", 6"+ {odds(c, e)[m, 0].mean():.0%}, 12"+ {odds(c, e)[m, 1].mean():.0%}'
            for k, e in (("narrow", habit(c, *HABITS["narrow"])), ("wide", habit(c, *HABITS["wide"])), ("Colorado's", colorado(c)))))


def invent(c, e, rng, block, level=1.):
    """Reports drawn from the range e, its luck shared by a ten-day block (a third of it) and the rest each call's own. Whole inches, cut down (section 99)."""
    z = np.sqrt(1 / 3) * rng.normal(size=block.max() + 1)[block] + np.sqrt(2 / 3) * rng.normal(size=len(block))
    side = np.where(z > 0, np.log(e[:, 1] / c.ml), np.log(c.ml / np.maximum(e[:, 0], .5))) / bs.Z90
    return np.floor(c.ml * level * np.exp(z * side))


WORLDS = {"the narrow habit is right": ("narrow", 1.), "the wide habit is right": ("wide", 1.), "Colorado's range is right": ("colorado", 1.), "Colorado's, snow a fifth over": ("colorado", 1.2), "Colorado's, a fifth under": ("colorado", .8)}


def world(args):
    c, dr, (which, level), k = args
    e = colorado(c) if which == "colorado" else habit(c, *HABITS[which])
    c = c._replace(y=invent(c, e, np.random.default_rng([cm.SEED, k]), dr.block, level))
    w, where, *_ = verdict(c, colorado(c), dr)
    return f"{w}, {where}" if w == "Use it" else w


def tries(data, n=60):
    c = calls(data, False)
    dr = co.redraws(c, 300)
    with ProcessPoolExecutor(4) as ex:
        for name, setting in WORLDS.items():
            got = collections.Counter(ex.map(world, [(c, dr, setting, k) for k in range(n)]))
            print(f"{name}: " + ", ".join(f"{w} {v / n:.0%}" for w, v in got.most_common()), flush=True)


def read(data):
    c = calls(data, True)
    dr, y = co.redraws(c), co.came(c, LINES)
    new, mine = colorado(c), own(c)
    ranges = {"narrow habit": habit(c, *HABITS["narrow"]), "wide habit": habit(c, *HABITS["wide"]), COL: new, "taught here": mine}
    w, where, fails, d, alone = verdict(c, new, dr)
    w2, where2, fails2, d2, _ = verdict(c, mine, dr)
    here = c.place >= 0 if where == "both" else c.place == PLACES.index(where)
    more = co.gain(odds(c, mine), odds(c, new), y, dr, here)
    swap = w != "Not shown" and w2 == "Use it" and where2 == where and more[0] >= co.GAIN and more[1][0] > 0
    failed = lambda f: f" (failed: {', '.join(f)})" if f else ""  # noqa: E731
    L = ["# Tomorrow's odds at Alta and Jackson", "", "Rules: `research/PLAN.md` section 100. Script: `research/west_odds.py`. Brackets: 95%.", "",
         f"{len(c.ml)} calls in {dr.times.shape[1]} ten-day blocks, four winters.", "",
         f"**Colorado's range: {w}, {where}**{failed(fails)}. Odds score better than the narrow habit's by {co.span(d['gain'], d['range'])}, winters {', '.join(f'{k} {100 * v:+.1f}%' for k, v in d['winters'].items())}; than the wide one's by {co.span(*d['wide'])}. The range's own score, better than the narrow one's by {co.span(*d['score'])} and the wide one's by {co.span(*d['score wide'])}.", "",
         *(f"{p} alone: {word(f)}{failed(f)}, {co.span(e['gain'], e['range'])}; than the wide habit's {co.span(*e['wide'])}." for p, (f, e) in alone.items()), "",
         f"**Taught here instead: {w2}, {where2}**{failed(fails2)}; over Colorado's {co.span(*more)}. {'It takes the place of Colorado’s.' if swap else 'Colorado’s stays the one offered.'} Its weights on all four winters: {', '.join(f'{x:.3f}' for x in co.fit(c, 'B'))}.", ""]
    for name, e in ranges.items():
        p = odds(c, e)
        L.append(f"Said and came, {name}: " + "; ".join(f'{t:g}"+ {co.said_right(p[:, i], y[:, i], c, dr)}' for i, t in enumerate(LINES)) + ".")
    L += ["", "| Calls | 6\"+: narrow / wide / Colorado's / taught here / came | 12\"+: the same | Over the top, the same four | Under the bottom | Colorado's odds, better than narrow | than wide | Calls / blocks |", "|---|" + "---|" * 7]
    groups = {"All": c.ml > 0, **{p: c.place == i for i, p in enumerate(PLACES)}, **{f'said {a} to {b}"': (c.ml >= a) & (c.ml <= b) for a, b in ((2, 3), (4, 5), (6, 8), (9, 15))}, **{f"{int(k)}-{int(k) % 100 + 1}": c.winter == k for k in WINTERS}}
    P = {k: odds(c, e) for k, e in ranges.items()}
    for name, m in groups.items():
        if m.sum() < 20:
            continue
        L.append(f"| {name} | " + " | ".join(" / ".join(co.pc(x[m, i].mean()) for x in (*P.values(), y)) for i in range(2)) + " | " + " / ".join(co.pc((c.y > e[:, 1])[m].mean()) for e in ranges.values()) + " | "
                 + " / ".join(co.pc((c.y < e[:, 0])[m].mean()) for e in ranges.values()) + f" | {co.span(*co.gain(P[COL], P['narrow habit'], y, dr, m))} | {co.span(*co.gain(P[COL], P['wide habit'], y, dr, m))} | {m.sum()} / {len(np.unique(dr.block[m]))} |")
    return "\n".join(L) + "\n"


def main(a):
    if len(a) < 2 or a[0] not in ("counts", "tries", "read"):
        sys.exit(__doc__)
    data = pathlib.Path(a[1])
    if a[0] == "read":
        if len(a) != 4 or a[3] != "--reviewed":
            sys.exit("read only once the rules and code are reviewed: --reviewed")
        pathlib.Path(a[2]).write_text(read(data))
    else:
        {"counts": counts, "tries": tries}[a[0]](data)


if __name__ == "__main__":
    main(sys.argv[1:])
