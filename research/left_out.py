#!/usr/bin/env python3
"""Three findings that never reached the forecast, tested as they would go live: more weight for the European in Colorado, its single run beside our start, and Jackson's lean with temperature without the raise it was tied to.
Rules, marks and limits: research/PLAN.md section 94. One-off.

Usage:
    left_out.py counts DATA REPORTS                      how many totals, blocks and wide gaps; whether a report exists, never what it says
    left_out.py tries  DATA REPORTS                      how often each mark passes on invented reports; opens no amount
    left_out.py read   DATA REPORTS OUT.md --reviewed    the one read
    left_out.py after  DATA REPORTS OUT.md --reviewed    written after the result, no reading: part 1 against the start as it runs live (the east-wind cut at Winter Park and the split's rounding in both), other weights, and the single run on top of the new weight

DATA is a research-data checkout: alta-or-home/, single-run-snow/, storm-ski/, colorado-misses/ (after only), our-start/, ensembles/daily/, backtest/obs/, rendezvous-bowl/, chase-bar/reforecast/. REPORTS is the private Colorado report file, read where it is and never copied; only totals and shares leave.
Nothing from July 1 2026 on is opened (colorado_misses.LOCK, regrade.unlocked). Needs numpy. Tests: pipeline/test_left_out.py.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import big_odds as bo  # noqa: E402
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_wind as cw  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402
import regrade as rg  # noqa: E402
import single_run_snow as sr  # noqa: E402

D1 = dt.timedelta(1)
FIVE = tuple(c for c in cm.PLACES if c != "HIGH")                 # Highlands has no number of its own here: it is read against Snowmass's
MORE = .7                                                         # the European's weight that is tried; today .5
FLOOR = 3.                                                        # inches: a total counts when the two starts being compared average this much
SPLIT_TIMES, SPLIT_IN = 1.5, 4.                                   # fam_total.py's split, and how far over our start a single run is called far over
SINGLE_AT, SINGLE_FIRSTS, SINGLE_WINTERS = tuple(sr.SITES), (3, 4, 5, 6), (2024, 2025)
SMALLEST = -.01                                                   # the smallest gain worth showing, parts 1 and 3; a miss this much smaller that fails only on its range is a lean
SMALLEST_FAR = -.05                                               # and in part 2, which touches about one total in twelve
WINDY_MORE = .10                                                  # part 4: how much more often half again as much has to come
KEEP, LOSE = .9, .02                                              # right calls that have to stay, and how much the share right may fall
LEAN = -.03                                                       # snow a degree C warmer, from section 46's older winters; turns at bo.TURN
DRAWS = 5000

Totals = collections.namedtuple("Totals", "place winter lead day n e g y s")      # place: index in cm.PLACES; day: ordinal of the first report morning; e, g: each family's inches; y: reported; s: the single run's


# ---------- Colorado: the totals ----------
def singles(data):
    """{(place, run's date): [inches of morning 1 to 10]}: the European single run at Kuchera's ratio, 00z."""
    water, ratio = sr.read_water(data / "single-run-snow"), sr.read_ratio(data / "single-run-snow")
    out = {}
    for c in SINGLE_AT:
        for w in SINGLE_WINTERS:
            runs, snow = sr.mornings(water, ratio, c, w)
            out |= {(c, d): v[:, 1] for d, v in zip(runs, snow)}
    return out


def totals(number, have, single=None):
    """Totals of 2 and 3 mornings in fam_total.py's windows with a report on every morning. number: colorado_far.numbers'; single: singles', nan where there is none."""
    code, rows = list(cm.PLACES), []
    for c, d in sorted({(c, d) for c, d, _ in number.european if c in FIVE}):
        run = (single or {}).get((c, d))
        for n, firsts in o.WINDOWS.items():
            for m in firsts:
                days = [d + D1 * (m + i) for i in range(n)]
                if days[-1] >= cm.LOCK or not all(x in have[c] for x in days):
                    continue
                e, g = (sum(t[c, d, x] for x in days) for t in (number.european, number.american))
                rows.append((code.index(c), cm.winter(days[0]), m, days[0].toordinal(), n, e, g, sum(have[c][x] for x in days), np.nan if run is None else run[m - 1:m - 1 + n].sum()))
    a = np.array(rows, float).T
    return Totals(*(x.astype(int) for x in a[:5]), *a[5:])


def some(t, q):
    return Totals(*(x[q] for x in t))


def split(t):
    lo, hi = np.minimum(t.e, t.g), np.maximum(t.e, t.g)
    return (hi >= SPLIT_TIMES * lo) & (hi - lo >= SPLIT_IN)


def redraws(t, n=DRAWS):
    """Ten-day blocks redrawn whole within each winter, every resort and lead together (colorado_misses.redraws)."""
    return cm.redraws(cm.Rows(t.place, t.winter, t.lead, t.day, *(t.e,) * 5), n)


def change(new, old, t, dr, q=None):
    """(share the average miss grows by, 95% range)"""
    a, b = np.abs(new - t.y), np.abs(old - t.y)
    q = np.ones(len(t.y), bool) if q is None else q
    if not q.any():
        return np.nan, (np.nan, np.nan)
    over = cm.total(a, dr, q) / np.maximum(cm.total(b, dr, q), 1e-9) - 1
    return a[q].sum() / b[q].sum() - 1, tuple(np.quantile(over, [.025, .975]))


def by_winter(new, old, t):
    return {int(w): float(np.abs(new - t.y)[t.winter == w].sum() / np.abs(old - t.y)[t.winter == w].sum() - 1) for w in np.unique(t.winter)}


def evened(f, t):
    """A start times one factor a resort, the one that leaves half the reports above it in the other winters: so that a start can't win by its level."""
    out = f.copy()
    for p in np.unique(t.place):
        for w in np.unique(t.winter):
            m, rest = (t.place == p) & (t.winter == w), (t.place == p) & (t.winter != w)
            out[m] *= np.median(t.y[rest] / np.maximum(f[rest], .5))
    return out


def calls(f, y, bar):
    """(said, came, both, share right: both over either)"""
    said, came, both = cm.said_came(f, y, bar)
    return said, came, both, both / max(said + came - both, 1)


def weigh(t, w=MORE):
    return w * t.e + (1 - w) * t.g


def european(t, dr):
    """Part 1's marks for the European at MORE against the middle: (which failed, figures). t: the totals that count."""
    new, old = weigh(t), weigh(t, .5)
    g, r = change(new, old, t, dr)
    wins = by_winter(new, old, t)
    level = change(evened(new, t), evened(old, t), t, dr)[0]
    fails = [] if r[1] < 0 else ["the miss"]
    fails += [] if g <= SMALLEST else ["too small to show"]
    fails += [] if sum(v < 0 for v in wins.values()) >= 4 else ["the winters"]
    fails += [] if level < 0 else ["the miss with levels evened"]
    bars = {b: (calls(old, t.y, b), calls(new, t.y, b)) for b in (6, 12)}
    fails += [f'{b}"+ calls' for b, (x, z) in bars.items() if z[2] < KEEP * x[2] or z[3] < x[3] - LOSE]
    return fails, dict(change=g, range=r, winters=wins, level=level, bars=bars)


def word(fails, v):
    return "Give the European more" if not fails else "A lean to the European" if fails == ["the miss"] else "The middle stays"


def counting(t):
    """Totals that count in part 1."""
    return (weigh(t) + weigh(t, .5)) / 2 >= FLOOR


def beside(t):
    """(totals that count in part 2, those where the single run is far over our start)"""
    start = weigh(t, .5)
    q = np.isin(t.lead, SINGLE_FIRSTS) & ~np.isnan(t.s) & (np.nan_to_num(t.s) + start >= 2 * FLOOR)
    return q, q & (np.nan_to_num(t.s) >= SPLIT_TIMES * start) & (np.nan_to_num(t.s) - start >= SPLIT_IN)


def single(t, dr, q):
    """Part 2's marks on the totals q where the single run is far over: halfway up to it against our start: (which failed, figures)"""
    start = weigh(t, .5)
    half = np.where(q, (start + t.s) / 2, start)
    g, r = change(half, start, t, dr, q)
    wins = {int(w): change(half, start, t, dr, q & (t.winter == w))[0] for w in SINGLE_WINTERS}
    fails = ([] if r[1] < 0 else ["the miss"]) + ([] if g <= SMALLEST_FAR else ["too small to show"]) + ([] if all(v < 0 for v in wins.values()) else ["the winters"])
    return fails, dict(change=g, range=r, winters=wins)


# ---------- Jackson ----------
def jackson(data, folder):
    """{group: big_odds calls of 6"+ at Jackson, without reports}. Utah's level is regrade.py's, written down, so no run of this winter is opened."""
    was, o.utah_level = o.utah_level, lambda *_: (rg.LEVEL, [])
    try:
        levels = bo.old_levels(data, None)
        got = {"older": bo.older(data, folder, levels), "recent, five members": bo.recent(data, None, levels), "recent": bo.recent(data, None)}
    finally:
        o.utah_level = was
    return {k: v["JHRV"] for k, v in got.items()}


def tilt(c):
    return c.now * float(bo.lean(c.warm, LEAN)) if not np.isnan(c.warm) else c.now


def leaned(groups, n=o.DRAWS):
    """Part 3's marks. groups: {"older", "recent": calls with reports}. The calls are the ones today's start asks for, 6\"+."""
    col = lambda v, f: np.array([f(c) for c in v], float)  # noqa: E731
    out = {}
    for k, v in groups.items():
        now, new, y, first, season = (col(v, f) for f in (lambda c: c.now, tilt, lambda c: c.y, lambda c: c.first, lambda c: c.season))
        first = first.astype(int)
        came = (y[:, None] >= bo.LINES).astype(np.float32)
        p, q = bo.chances(new, first), bo.chances(now, first)
        lo, _, hi = bo.spread(new, first)
        lo0, _, hi0 = bo.spread(now, first)
        out[k] = dict(p=p, q=q, came=came, season=season, y=y, now=now, new=new, warm=col(v, lambda c: c.warm), gain=bo.gain(p, q, came, bo.Whole(season, n)),
                      winters={int(s): float(1 - bo.wrong(p, came)[season == s].mean() / bo.wrong(q, came)[season == s].mean()) for s in np.unique(season)},
                      miss=(np.abs(np.floor(now + .5) - y).mean(), np.abs(np.floor(new + .5) - y).mean()), ends=((y > hi).mean(), (y < lo).mean()), ends0=((y > hi0).mean(), (y < lo0).mean()),
                      off=[(float((came[:, i] - q[:, i]).mean()), float((came[:, i] - p[:, i]).mean())) for i in range(2)])
    a, b = out["older"], out["recent"]
    joined = {k: np.concatenate([a[k], b[k]]) for k in ("p", "q", "came", "season")}
    both = bo.gain(joined["p"], joined["q"], joined["came"], bo.Whole(joined["season"], n))
    fails = [] if both[1][0] > 0 else ["the odds score, all winters"]
    fails += [] if both[0] >= -SMALLEST else ["too small to show"]
    fails += [] if a["gain"][0] >= 0 else ["the odds score, older winters"]
    fails += [] if sum(v > 0 for v in b["winters"].values()) >= bo.WINTERS else ["the winters"]
    fails += [f"the miss, {k}" for k, x in (("older", a), ("recent", b)) if x["miss"][1] > 1.01 * x["miss"][0]]
    fails += [] if max(b["ends"]) <= bo.ENDS_OK else ["the ends"]
    return fails, out, both


KINDS = {"cold: -11 C or colder": lambda t: t <= -11, "in between": lambda t: (t > -11) & (t < -7), "mild: -7 C or milder": lambda t: t >= -7}


# ---------- the words ----------
WORDS = ["Reports above the number", "Half again as much or more", "Under half of it", "Fell over said"]


def words(f, y, m):
    r = y[m] / f[m]
    return [f"{100 * (r > 1).mean():.0f}%", f"{100 * (r >= 1.5).mean():.0f}%", f"{100 * (r < .5).mean():.0f}%", f"{y[m].sum() / f[m].sum():.2f}"]


pct = lambda x: f"{100 * x:+.1f}%"  # noqa: E731
span = lambda g, r: f"{pct(g)} ({100 * r[0]:+.1f} to {100 * r[1]:+.1f})"  # noqa: E731


def ready(data, private, amounts):
    have = cm.reports(private)
    return totals(far.numbers(data), have if amounts else cm.exists(have), singles(data))


def counts(data, private):
    t = ready(data, private, False)
    q, (r, wide) = counting(t), beside(t)
    n = lambda m: f"{m.sum()} / {len(np.unique(cm.blocks(cm.Rows(t.place, t.winter, t.lead, t.day, *(t.e,) * 5))[m]))}"  # noqa: E731
    print("totals / ten-day blocks: counting, split, beside a single run, far over our start")
    for i, c in enumerate(cm.PLACES):
        if c in FIVE:
            print(f"  {cm.PLACES[c]}: {n(q & (t.place == i))}, {n(q & split(t) & (t.place == i))}, {n(r & (t.place == i))}, {n(wide & (t.place == i))}")
    print(f"  all: {n(q)}, {n(q & split(t))}, {n(r)}, {n(wide)}; the European over the American {t.e[q].sum() / t.g[q].sum():.2f}")
    for k, v in jackson(data, data / "our-start/older").items():
        v = bo.asked(v)
        w, x, z = (np.array([f(c) for c in v]) for f in (lambda c: c.warm, tilt, lambda c: c.now))
        print(f"  Jackson, {k}: {len(v)} calls of 6\"+, {len({c.season for c in v})} winters; " + ", ".join(f"{name} {m(w).mean():.0%}, moved {x[m(w)].sum() / z[m(w)].sum():.2f}" for name, m in KINDS.items()) + f"; all moved {x.sum() / z.sum():.3f}")


def invent(t, center, rng, block, apart=.45, single_=.35):
    """Reports round a center: a miss shared by a ten-day block and one of each total's own, in the spread the real ones have (logs)."""
    b = rng.normal(0, apart, block.max() + 1)[block]
    return center * np.exp(b + rng.normal(0, single_, len(center)))


def tries(data, private, n=200):
    t, rng = ready(data, private, False), np.random.default_rng(cm.SEED)
    q = some(t, counting(t))
    dr = redraws(q, 1000)
    for truth in (.5, .7, .85, 1.):
        got = collections.Counter(word(*european(q._replace(y=invent(q, weigh(q, truth), rng, dr.block)), dr)) for _ in range(n))
        print(f"part 1, the truth at {truth:.0%} European: " + ", ".join(f"{k} {v / n:.0%}" for k, v in got.most_common()), flush=True)
    r, wide = beside(t)
    s, w = some(t, r), wide[r]
    dr = redraws(s, 1000)
    for truth in (0., .25, .5, 1.):
        c = np.where(w, weigh(s, .5) * (1 - truth) + truth * np.nan_to_num(s.s), weigh(s, .5))
        got = [single(s._replace(y=invent(s, c, rng, dr.block)), dr, w)[0] for _ in range(n)]
        print(f"part 2, the truth {truth:.0%} of the way up to the single run: passed {np.mean([not f for f in got]):.0%}", flush=True)
    groups = {k: bo.asked(v) for k, v in jackson(data, data / "our-start/older").items() if k != "recent, five members"}
    for name, center in (("no lean", lambda c: c.now), ("the lean", tilt), ("twice the lean", lambda c: tilt(c) ** 2 / c.now)):
        got = []
        for _ in range(n // 2):
            fake = {}
            for k, v in groups.items():
                block = np.unique([(c.season, (c.day - dt.date(c.season, 10, 1)).days // cm.BLOCK) for c in v], axis=0, return_inverse=True)[1].ravel()
                y = invent(v, np.array([center(c) for c in v]), rng, block)
                fake[k] = [c._replace(y=float(x)) for c, x in zip(v, y)]
            got.append(leaned(fake, 1000)[0])
        print(f"part 3, the truth has {name}: passed {np.mean([not f for f in got]):.0%}; failed on " + ", ".join(f"{k} {v / len(got):.0%}" for k, v in collections.Counter(x for f in got for x in f).most_common()), flush=True)


def read(data, private):
    t = ready(data, private, True)
    q = some(t, counting(t))
    dr = redraws(q)
    L = ["# Findings that never reached the forecast, tested as they would go live", "", "Rules: `research/PLAN.md` section 94. Script: `research/left_out.py`. Totals and shares only. Brackets: 95%.", "", "## 1. The European at 70% in Colorado", ""]
    fails, v = european(q, dr)
    L += [f"**{word(fails, v)}**" + (f" (failed: {', '.join(fails)})" if fails else ""), "",
          "| Totals | Average miss, the middle | 70% European | Larger or smaller by | The European alone | Totals / blocks |", "|---|---|---|---|---|---|"]
    old, new, sp = weigh(q, .5), weigh(q), split(q)
    every = np.ones(len(q.y), bool)
    groups = {"All five": every, **{cm.PLACES[c]: q.place == i for i, c in enumerate(cm.PLACES) if c in FIVE}, "Split": sp, "Split, the European the higher": sp & (q.e > q.g), "Split, the American the higher": sp & (q.g > q.e),
              "Split at Steamboat": sp & (q.place == 0), "First due 3 to 5 out": q.lead <= 5, "First due 6 to 8 out": q.lead > 5, "Middle of 6\"+": old >= 5.5}
    miss = lambda f, m: np.abs(f - q.y)[m].mean()  # noqa: E731
    L += [f"| {k} | {miss(old, m):.2f}\" | {miss(new, m):.2f}\" | {span(*change(new, old, q, dr, m))} | {span(*change(q.e, old, q, dr, m))} | {m.sum()} / {len(np.unique(dr.block[m]))} |" for k, m in groups.items() if m.sum() >= 20]
    L += ["", "By winter: " + ", ".join(f"{w}-{(w + 1) % 100:02d} {pct(x)}" for w, x in v["winters"].items()) + f". With levels evened: {pct(v['level'])}.", "", "| Calls | The middle: said / came / both, share right | 70% European |", "|---|---|---|"]
    L += [f"| {b}\"+ | " + " | ".join(f"{x[0]} / {x[1]} / {x[2]}, {100 * x[3]:.0f}%" for x in pair) + " |" for b, pair in v["bars"].items()]
    L += ["", "| Split totals | " + " | ".join(WORDS) + " |", "|---|" + "---|" * len(WORDS)]
    L += [f"| {k}, against {name} | " + " | ".join(words(f, q.y, groups[k])) + " |" for k in ("Split, the European the higher", "Split, the American the higher") if groups[k].sum() >= 20 for name, f in (("the middle", old), ("the European", q.e), ("the American", q.g))]
    r, wide = beside(t)
    s, w = some(t, r), wide[r]
    dr = redraws(s)
    start = weigh(s, .5)
    half, quarter = (start + s.s) / 2, .75 * start + .25 * s.s
    fails, v = single(s, dr, w)
    L += ["", "## 2. The European single run, at Kuchera's ratio, far over our start", "", f"**{'A reason to go up' if not fails else 'Not by itself a reason to go up'}**" + (f" (failed: {', '.join(fails)})" if fails else "") + f". Halfway up to it against our start: {span(v['change'], v['range'])}; " + ", ".join(f"{y}-{(y + 1) % 100:02d} {pct(x)}" for y, x in v["winters"].items()) + ".", "",
          "| Totals | " + " | ".join(WORDS) + " | Our start, the single run, came (averages) | Miss: our start / halfway / the single run | Totals / blocks |", "|---|" + "---|" * (len(WORDS) + 3)]
    near = ~w & (start >= FLOOR)
    rows = {"Far over, all four": w, "Far over, Steamboat": w & (s.place == 0), "Far over, the other three": w & (s.place != 0), "Far over, first due 3 or 4 out": w & (s.lead <= 4), "Far over, first due 5 or 6 out": w & (s.lead > 4),
            "Far over, the European average over the American by a split": w & split(s) & (s.e > s.g), "Far over, the American average over the European by a split": w & split(s) & (s.g > s.e), "Far over, no split": w & ~split(s), "Far over, Steamboat, a split": w & split(s) & (s.place == 0), "Far over, Steamboat, no split": w & ~split(s) & (s.place == 0), "The rest, our start 3\"+": near, "The rest, Steamboat": near & (s.place == 0)}
    L += [f"| {k} | " + " | ".join(words(np.maximum(start, .1), s.y, m)) + f" | {start[m].mean():.1f}, {s.s[m].mean():.1f}, {s.y[m].mean():.1f}\" | " + " / ".join(f"{np.abs(f - s.y)[m].mean():.2f}\"" for f in (start, half, s.s)) + f" | {m.sum()} / {len(np.unique(dr.block[m]))} |" for k, m in rows.items() if m.sum() >= 10]
    L += ["", f"A quarter of the single run mixed into every start: {span(*change(quarter, start, s, dr))}; at Steamboat {span(*change(quarter, start, s, dr, s.place == 0))}."]
    have = {k: v for k, v in o.reports(data)["JHRV"].items() if k < cm.LOCK}
    calls_ = {k: bo.reported(bo.asked(x), have) for k, x in jackson(data, data / "our-start/older").items()}
    rg.unlocked([c.day + D1 * (c.first + c.n - 1) for x in calls_.values() for c in x])
    fails, v, both = leaned(calls_)
    L += ["", "## 3. Jackson's lean with temperature, without a raise", "", f"**{'Passes' if not fails else 'Does not pass'}**" + (f" (failed: {', '.join(fails)})" if fails else "") + f". Odds score on all winters, older and recent: {span(*both)} better.", "",
          "| Winters | Odds score, better by | Winters better | 12\"+: today / leaned / came | 18\"+ | Average miss, today / leaned | Over the top / under the bottom, today | leaned | Calls |", "|" + "---|" * 9]
    for k, x in v.items():
        odd = " | ".join(f"{100 * x['q'][:, i].mean():.0f}% / {100 * x['p'][:, i].mean():.0f}% / {100 * x['came'][:, i].mean():.0f}%" for i in range(2))
        L.append(f"| {k} | {span(*x['gain'])} | {sum(a > 0 for a in x['winters'].values())} of {len(x['winters'])} | {odd} | {x['miss'][0]:.2f}\" / {x['miss'][1]:.2f}\" | " + " | ".join(f"{100 * a:.0f}% / {100 * b:.0f}%" for a, b in (x["ends0"], x["ends"])) + f" | {len(x['y'])} |")
    L += ["", "| Storms, 400 m above the stake | Winters | Today's start: " + " | ".join(WORDS) + " | 12\"+: today / leaned / came | Average miss, today / leaned | Calls |", "|" + "---|" * 9]
    for name, f in KINDS.items():
        for k, x in v.items():
            m = f(x["warm"])
            L.append(f"| {name} | {k} | " + " | ".join(words(x["now"], x["y"], m)) + f" | {100 * x['q'][m, 0].mean():.0f}% / {100 * x['p'][m, 0].mean():.0f}% / {100 * x['came'][m, 0].mean():.0f}% | " + " / ".join(f"{np.abs(z - x['y'])[m].mean():.2f}\"" for z in (x["now"], x["new"])) + f" | {m.sum()} |")
    num = far.numbers(data)
    rs = cm.rows({k: x for k, x in num.ours.items() if k[0] == "CABTP" and (k[2] - k[1]).days in far.SINGLES}, cm.reports(private), cm.weather(data))
    speed, windy = np.hypot(rs.u, rs.v), cm.slices(rs)["windiest third"]
    east = cm.slices(rs)["east side"] == 1
    q = rs.f >= 1.5
    in_, out = (windy == 1) & ~east & q, (windy == 0) & ~east & q
    more = [(rs.r[m] >= 1.5 * rs.f[m]).mean() for m in (in_, out)]
    L += ["", "## 4. Winter Park's windiest storms, 3 to 8 mornings out (a description)", "", f"**{'The words are offered' if more[0] - more[1] >= WINDY_MORE else 'No words'}**: half again as much or more came {100 * (more[0] - more[1]):+.0f} points more often. From 2\" said, east-side mornings left out. The windiest third starts at {speed[windy == 1].min() * 1.944:.0f} knots at 700 mb over Steamboat.", "",
          "| Mornings | " + " | ".join(WORDS) + " | 6\"+ came | Mornings / blocks |", "|---|" + "---|" * 6]
    b = cm.blocks(rs)
    L += [f"| {name} | " + " | ".join(words(rs.f, rs.r, m)) + f" | {100 * (rs.r[m] >= 6).mean():.0f}% | {m.sum()} / {len(np.unique(b[m]))} |" for name, m in (("windiest third", in_), ("the others", out))]
    return "\n".join(L) + "\n"


# ---------- after the result ----------
def cut(data, number, have):
    """{(run's date, report morning)} at Winter Park with the American ensemble's average wind on the east side: model-trust.md's card halves the ensembles' number there."""
    with gzip.open(data / "colorado-misses/gefs-average.csv.gz", "rt") as h:
        saved = {(dt.date.fromisoformat(r["run"]), int(r["hour"])): (float(r["u_kt"]), float(r["v_kt"])) for r in csv.DictReader(h)}
    rs = cm.rows({k: v for k, v in number.ours.items() if k[0] == "CABTP" and (k[2] - k[1]).days in far.SINGLES}, have, cm.weather(data))
    named = cw.is_east(np.nan_to_num(cw.average(saved, cw.held(data), rs), nan=270.))
    return {k for k, q in zip(cw.dates(rs), named) if q}


def halved(number, named):
    """The families with half on Winter Park's named mornings."""
    side = lambda t: {k: v / 2 if k[0] == "CABTP" and k[1:] in named else v for k, v in t.items()}  # noqa: E731
    return number._replace(european=side(number.european), american=side(number.american))


def live(t, whole):
    """Today's start as fam_total.py gives it: the middle, on a split in whole inches on the European's side. whole: the same totals before the cut, which the split check reads."""
    mid = weigh(t, .5)
    return np.where(split(whole), np.where(whole.e > whole.g, np.ceil(mid.round(2)), np.floor(mid.round(2))), mid)


def after(data, private):
    have, number, runs = cm.reports(private), far.numbers(data), singles(data)
    named = cut(data, number, have)
    whole, t = totals(number, have, runs), totals(halved(number, named), have, runs)
    m = counting(whole)
    touched = np.array([w == "CABTP" and any((dt.date.fromordinal(d - k), dt.date.fromordinal(d + i)) in named for i in range(n)) for w, d, k, n in zip(np.array(list(cm.PLACES))[whole.place], whole.day, whole.lead, whole.n)])[m]
    whole, t = some(whole, m), some(t, m)
    dr, old, new, sp = redraws(t), live(t, whole), weigh(t), split(whole)
    miss = lambda f, q: np.abs(f - t.y)[q].mean()  # noqa: E731
    a = sp & (whole.g > whole.e)
    groups = {"All five": sp | True, "Winter Park": t.place == 1, "Winter Park, no morning cut": (t.place == 1) & ~touched, "Split": sp, "Split, the American the higher": a, "The same, no morning cut": a & ~touched, "The same, without Winter Park": a & (t.place != 1),
              "Split, the European the higher": sp & ~a, "No split": ~sp, **{f"{k}, {w}-{(w + 1) % 100:02d}": z & (t.winter == w) for k, z in (("Split", sp), ("The American the higher", a)) for w in np.unique(t.winter)}}
    said = lambda f, q, b: "{} / {} / {}, {:.0f}%".format(*(x := calls(f[q], t.y[q], b))[:3], 100 * x[3])  # noqa: E731
    L = ["# After the result: the European at 70% against the start as it runs live", "", "Script: `research/left_out.py after`. No reading. Both starts have Winter Park's east-wind cut; today's has the split's rounding to the European's side.", "",
         "| Totals | Average miss, today's / 70% | Larger or smaller by (95%) | The European alone (95%) | Said, today's / 70% / came (averages) | Totals / blocks |", "|---|---|---|---|---|---|"]
    L += [f"| {k} | {miss(old, q):.2f}\" / {miss(new, q):.2f}\" | {span(*change(new, old, t, dr, q))} | {span(*change(t.e, old, t, dr, q))} | {old[q].mean():.1f} / {new[q].mean():.1f} / {t.y[q].mean():.1f}\" | {q.sum()} / {len(np.unique(dr.block[q]))} |" for k, q in groups.items()]
    L += ["", "By winter: " + ", ".join(f"{w}-{(w + 1) % 100:02d} {pct(x)}" for w, x in by_winter(new, old, t).items()) + ".", "", "| Calls | Today's: said / came / both, share right | 70% European |", "|---|---|---|"]
    for name, q in (("all five", sp | True), *((cm.PLACES[c], t.place == i) for i, c in enumerate(cm.PLACES) if c in FIVE)):
        L += [f"| {b}\"+, {name} | " + " | ".join(f"{x[0]} / {x[1]} / {x[2]}, {100 * x[3]:.0f}%" for x in (calls(f[q], t.y[q], b) for f in (old, new))) + " |" for b in (6, 12)]
    L += ["", "| The European's share | Miss against today's | On splits | 6\"+: said / came / both, share right | 12\"+ | 12\"+ on splits |", "|---|---|---|---|---|---|"]
    L += [f"| {100 * w:.0f}% | {pct(change(weigh(t, w), old, t, dr)[0])} | {pct(change(weigh(t, w), old, t, dr, sp)[0])} | {said(weigh(t, w), sp | True, 6)} | {said(weigh(t, w), sp | True, 12)} | {said(weigh(t, w), sp, 12)} |" for w in (.5, .6, .7, .8, .9, 1.)]
    asked = np.where(a, t.e, new)
    L += ["", "**As proposed:** 70% European, and the European's own number on a split where the American is the higher.", "", "| Totals | Average miss, today's / proposed | Larger or smaller by (95%) | 6\"+, today's: said / came / both, share right | proposed | 12\"+, today's | proposed |", "|---|---|---|---|---|---|---|"]
    L += [f"| {k} | {miss(old, q):.2f}\" / {miss(asked, q):.2f}\" | {span(*change(asked, old, t, dr, q))} | " + " | ".join(said(f, q, b) for b in (6, 12) for f in (old, asked)) + " |"
          for k, q in {"All five": sp | True, **{cm.PLACES[c]: t.place == i for i, c in enumerate(cm.PLACES) if c in FIVE}, "Split, the American the higher": a, **{f"The same, {cm.PLACES[c]}": a & (t.place == i) for i, c in enumerate(cm.PLACES) if c in FIVE}, "The same, first due 3 to 5 out": a & (t.lead <= 5), "The same, first due 6 to 8 out": a & (t.lead > 5)}.items()]
    L += ["", "By winter: " + ", ".join(f"{w}-{(w + 1) % 100:02d} {pct(x)}" for w, x in by_winter(asked, old, t).items()) + ".", "", "| A split, the American the higher, against | " + " | ".join(WORDS) + " |", "|---|" + "---|" * len(WORDS)]
    L += [f"| {k} | " + " | ".join(words(f, t.y, z)) + " |" for k, f, z in (("today's", old, a), ("70%", new, a), *((f"70%, {cm.PLACES[c]}", new, a & (t.place == i)) for i, c in enumerate(cm.PLACES) if c in FIVE), *((f"today's, {w}-{(w + 1) % 100:02d}", old, a & (t.winter == w)) for w in np.unique(t.winter)), ("the European", t.e, a), ("the American", t.g, a))]
    q, wide = beside(t)
    s, far_ = some(t, q), wide[q]
    dr, base = redraws(s), weigh(s)
    mixed, below = .75 * base + .25 * s.s, s.s < base - 1
    L += ["", "The single run on top of the new weight, two winters, 3 to 6 out. A quarter of it mixed in: " + "; ".join(f"{k} {span(*change(mixed, base, s, dr, z))}, {z.sum()} totals" for k, z in (("all four", far_ | True), ("where it is lower by an inch or more", below), ("elsewhere", ~below), *((f"{w}-{(w + 1) % 100:02d}", s.winter == w) for w in SINGLE_WINTERS))) + ".", ""]
    z = far_ & (s.place == 0)
    L += [f"Steamboat, the single run far over today's start ({z.sum()} totals): averages {weigh(s, .5)[z].mean():.1f}\" today's, {base[z].mean():.1f}\" at 70%, {s.s[z].mean():.1f}\" the single run, {s.y[z].mean():.1f}\" came; miss {np.abs(weigh(s, .5) - s.y)[z].mean():.2f}, {np.abs(base - s.y)[z].mean():.2f} and {np.abs(s.s - s.y)[z].mean():.2f}\"; the single run or more came {100 * (s.y >= s.s)[z].mean():.0f}% of the time."]
    return "\n".join(L) + "\n"


def main(a):
    if len(a) < 3 or a[0] not in ("counts", "tries", "read", "after"):
        sys.exit(__doc__)
    data, private = map(pathlib.Path, a[1:3])
    if a[0] in ("read", "after"):
        if "--reviewed" not in a:
            sys.exit("read only once the rules and code are reviewed: --reviewed")
        pathlib.Path(a[3]).write_text({"read": read, "after": after}[a[0]](data, private))
    else:
        {"counts": counts, "tries": tries}[a[0]](data, private)


if __name__ == "__main__":
    main(sys.argv[1:])
