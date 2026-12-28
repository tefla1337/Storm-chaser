#!/usr/bin/env python3
"""Which kinds of storm does our computed snow number miss the same way at Alta and Jackson? Rules, readings and limits: research/PLAN.md section 78. No number of ours comes from here.

Usage (DATA: a checkout of research-data with past-storms/, our-start/, ensembles/daily/, backtest/obs/, rendezvous-bowl/):
    miss_patterns.py counts DATA                      how many totals and storms there are in each group, and the older winters' stand-in beside our number; no snow report is opened (gauge water is, for the chart's own factors)
    miss_patterns.py trial  DATA                      how often each word comes up on invented reports: opens no report
    miss_patterns.py score  DATA OUT.md --reviewed    the one read

A case is a run of past_storms.py's file (five members of the American ensemble, 00z every other day) and a total of 2 report mornings, first due 4, 5 or 6 days after the run's date, where our number is 6" or more.
Another place (runs.npz also holds CABTP, SCEC2 and STORM): a line in CLOCK, LINES and NAMES, then `table(data, place, ours, fit)` with its own past numbers and snow ratio, and `page` with its reports. Tests: pipeline/test_miss_patterns.py.
"""
import collections
import datetime as dt
import multiprocessing
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import big_odds as bo  # noqa: E402
import look_on_our_start as l  # noqa: E402
import our_start as o  # noqa: E402
import past_storms as past  # noqa: E402
import regrade as rg  # noqa: E402

D1, RECENT = dt.timedelta(1), l.RECENT
N, FIRSTS, FLOOR = 2, (4, 5, 6), rg.FLOOR
CLOCK = {"CLN": 12, "JHRV": 18}                                   # hour UTC a report's 24 h start in the 6-hour steps: Alta's is 11, an hour off; Rendezvous Bowl's 18 (PLAN section 12), so a total first due 6 days out runs past the file there and is left out
NAMES = {"CLN": "Alta", "JHRV": "Jackson"}
# Two lines a feature make three groups; the test is the last group over the first. Direction and time of winter by what they mean, the rest near the thirds of these forecasts, rounded (Dec 27 2026, no report opened).
LINES = {"CLN": {"temperature": (-9, -6.5), "direction": (245, 275), "wind": (7, 9.5), "winter": (1, 3), "size": (9, 14), "bunched": (.45, .6), "apart": (.35, .6)},
         "JHRV": {"temperature": (-10, -7), "direction": (235, 255), "wind": (9, 12), "winter": (1, 3), "size": (8, 11), "bunched": (.4, .5), "apart": (.3, .5)}}
ENDS = {"temperature": ("cold", "mild"), "direction": ("southerly", "northerly"), "wind": ("light", "strong"), "winter": ("to December 31", "from March 1"), "size": ("small", "big"),
        "bunched": ("spread out", "in one burst"), "apart": ("members agree", "members far apart")}
UNITS = {"temperature": "C at 700 mb", "direction": "degrees at 700 mb", "wind": "m/s at 700 mb", "winter": "month of the first report", "size": "inches, our number", "bunched": "of the water in the wettest 12 h", "apart": "members' spread over their average"}
KNOWN = "temperature"                                             # printed to show the test can see a pattern; its mends wait for April 30 (PLAN section 46)
LEANS = np.round(np.arange(-.15, .0501, .005), 3)                 # snow for each inch we say, a degree C warmer: the one that levels the temperature groups is taken out before the other six are read (section 46's shape, bo.lean)
HALF, GAIN = .5, l.GAIN                                           # the recent winters have to show this much of the older ones' size, on the log scale; section 73's bar for a correction
TIMES = np.round(np.arange(.5, 1.601, .05), 2)                    # what the start of a group is multiplied by
LOW, DRAWS, SEED = .55, 10_000, 20261227


# ---------- the cases ----------
def steps(place, first):
    """Which 6-hour steps of a run make the total, or None when the file ends before it does."""
    wet, start = np.array(past.WET), 24 * (first - 1) + CLOCK[place]
    k = (wet > start) & (wet <= start + 24 * N)
    return k if k.sum() == 4 * N else None


def features(x, place, first):
    """What the forecast says of one total, weighed by water over the five members, or None when none of them has any. Direction runs from 90 to 450 degrees, so a wind from just east of north goes with the northerly ones."""
    k, i, mid = steps(place, first), list(past.PTS).index(place), np.array(past.WET) - 3
    p, t, _ = (v[:, k] for v in l.fields(x, place))
    u, v = (np.array([np.interp(mid, past.AIR, m) for m in x[w][:, :, i]])[:, k] for w in "uv")
    wet, by, each = p.sum(), p.mean(0), p.sum(1)
    if wet <= 0:
        return None
    over = lambda z: float((p * z).sum() / wet)          # noqa: E731
    return {"temperature": over(t), "direction": float((np.degrees(np.arctan2(-over(u), -over(v))) - 90) % 360 + 90), "wind": over(np.hypot(u, v)),
            "bunched": float((by[1:] + by[:-1]).max() / by.sum()), "apart": float(each.std() / each.mean())}


def made(x, place, first, fit):
    """The average member's inches at Utah's ratio, before any level."""
    k = steps(place, first)
    p, t, wind = (v[:, k] for v in l.fields(x, place))
    return float((p * np.clip(fit[0] + fit[1] * t + fit[2] * wind, 2, 35)).sum(1).mean())


def our_numbers(rows, own=False):
    """{(run date, first morning): (our number, C 400 m above the stake)} from section 51's rows: m14, which is what runs. own: its warm line read by the model's own temperature, not the one read back from the chart."""
    return {(r.day, r.first): (rg.m14(r._replace(read=r.warm) if own else r), r.warm) for r in rows if r.n == N and r.first in FIRSTS}


def month(d):
    """0 to December 31, then the month: so (1, 3) cuts at January 1 and March 1."""
    return 0 if d.month > 7 else d.month


def groups(place, f):
    """{feature: 0, 1 or 2 for each case}"""
    return {k: np.searchsorted(np.array(v, float), f[k], side="right") for k, v in LINES[place].items()}


Table = collections.namedtuple("Table", "place day first winter number ours made f group lift leans how")
# number: what the storms are picked and first graded by (ours on the recent winters, on the older ones the stand-in at one level); lift: {feature: the stand-in's level in each group}, which make `start`; leans: (LEANS, case)


def table(data, place, ours, fit=None):
    """Every case of a place, with nothing of what fell. ours: our_numbers' for the recent winters. fit: the snow ratio's line from 700 mb (l.ratio_fit's), for a place our-start/older doesn't have."""
    runs, how = dict(past.saved(data / "past-storms")), {}
    if fit is None:
        fit, how = l.ratio_fit(data, runs, place)
    rows = []
    for d, x in sorted(runs.items()):
        for first in (m for m in FIRSTS if steps(place, m) is not None):
            w, got = past.ski.winter(d), ours.get((d, first))
            f = features(x, place, first)
            if f and (w < RECENT or got):
                rows.append((d, first, w, *(got or (np.nan, np.nan)), made(x, place, first, fit), f))
    rg.unlocked([d + D1 * (first + N - 1) for d, first, *_ in rows])
    day, first, winter, number, warm, raw = ([r[i] for r in rows] for i in range(6))
    first, winter, number, warm, raw = (np.array(v, float) for v in (first, winter, number, warm, raw))
    f = {k: np.array([r[6][k] for r in rows]) for k in rows[0][6]} | {"winter": np.array([month(d + D1 * int(m)) for d, m in zip(day, first)], float)}
    return lay_out(place, day, first, winter, number, warm, raw, f, how)


def lay_out(place, day, first, winter, number, warm, raw, f, how=None):
    """The Table: the stand-in's levels from the recent winters' forecasts, the cases at FLOOR or more, their groups and the lean."""
    seen = ~np.isnan(number)
    ratio = lambda q: number[q].sum() / raw[q].sum()          # noqa: E731
    both = seen & (np.nan_to_num(number) + ratio(seen) * raw >= 2 * FLOOR)          # by both, so that neither picks the storms the levels are made on
    flat = ratio(both)
    start = np.where(seen, number, flat * raw)
    f = f | {"size": start}
    g = groups(place, f)
    lift = {k: np.array([ratio(both & (v == i)) if k != "size" and (both & (v == i)).any() else flat for i in range(3)]) for k, v in g.items()}          # not by size: storms put together because our number is big have a small stand-in for it, by that alone
    shift = float(np.mean((warm - f["temperature"])[both]))                  # 700 mb to 400 m above the stake
    keep = start >= FLOOR
    how = (how or {}) | {"flat": float(flat), "shift": shift, "same": float(np.corrcoef(number[seen], raw[seen])[0, 1]), "apart": float(np.mean(np.abs(flat * raw - number)[both] / number[both]))}
    cut = lambda v: v[keep]          # noqa: E731
    leans = np.array([bo.lean(cut(f["temperature"]) + shift, b) for b in LEANS])
    return Table(place, [d for d, k in zip(day, keep) if k], cut(first).astype(int), cut(winter).astype(int), cut(start), cut(seen), cut(raw), {k: cut(v) for k, v in f.items()}, {k: cut(v) for k, v in g.items()}, lift, leans, how)


def start(t, k):
    """Our number for a feature's test: ours where we have it, else the stand-in at that group's own level, so that what our number already does about the feature isn't taken for a miss."""
    return np.where(t.ours, t.number, t.lift[k][t.group[k]] * t.made)


def even(t, y, s):
    """(s with the lean with temperature taken out, {recent or not: that lean}): the one that leaves the mild storms and the cold ones level, for each group of winters, so that a pattern can't be temperature in disguise."""
    g, out, by = t.group[KNOWN], s.copy(), {}
    for ours in (False, True):
        a, b = (t.ours == ours) & (g == 2), (t.ours == ours) & (g == 0)
        if y[a].sum() <= 0 or y[b].sum() <= 0:
            by[ours] = 0.
            continue
        off = np.log(y[a].sum() / (t.leans[:, a] @ s[a])) - np.log(y[b].sum() / (t.leans[:, b] @ s[b]))
        i = int(np.argmin(np.abs(off)))
        out, by[ours] = np.where(t.ours == ours, s * t.leans[i], out), float(LEANS[i])
    return out, by


def tables(data, places=("CLN", "JHRV"), own=False):
    rows = rg.gather(data)
    return {c: table(data, c, our_numbers(rows[c], own)) for c in places}


def kept(t, q):
    """The Table without the cases q leaves out."""
    return t._replace(day=[d for d, k in zip(t.day, q) if k], f={k: v[q] for k, v in t.f.items()}, group={k: v[q] for k, v in t.group.items()}, leans=t.leans[:, q], **{k: getattr(t, k)[q] for k in ("first", "winter", "number", "ours", "made")})


def reported(t, have):
    """(the Table's cases with a report on every morning, what fell). Before 2019-20 Alta's file lists only days with snow, so a day not in it is 0 (PLAN section 26)."""
    y = [[have.get(d + D1 * int(m + i), 0. if t.place == "CLN" and w < 2019 else None) for i in range(N)] for d, m, w in zip(t.day, t.first, t.winter)]
    q = np.array([None not in v for v in y], bool)
    return kept(t, q), np.array([sum(v) for v in y if None not in v], float)


def storms(t, q=None):
    """The most of these totals with first mornings five days or more apart."""
    q = np.ones(len(t.day), bool) if q is None else q
    n, last = 0, dt.date.min
    for d in sorted({d + D1 * int(m) for d, m, k in zip(t.day, t.first, q) if k}):
        if (d - last).days >= rg.APART:
            n, last = n + 1, d
    return n


# ---------- the readings ----------
def told(y, s, g, dr=None):
    """What fell over the start in the last group, over the same in the first; and its 95% range with whole winters redrawn."""
    cols = [v * (g == i) for i, v in ((2, y), (2, s), (0, y), (0, s))]
    if dr is None:
        a, b, c, d = (v.sum() for v in cols)
        return float(a / b / (c / d)) if min(b, c, d) > 0 else np.nan
    (a, aa), (b, bb), (c, cc), (d, dd) = dr.sums(*cols)
    with np.errstate(invalid="ignore", divide="ignore"):
        return float(a / b / (c / d)), tuple(float(v) for v in np.nanpercentile(aa / bb / (cc / dd), (2.5, 97.5)))


def pattern(older, r, recent):
    """Is it there on the older winters, and again where the number is really ours?"""
    if not (r[0] > 1 or r[1] < 1) or not recent > 0:
        return "Not shown"
    return "A miss of its own" if np.log(recent) / np.log(older) >= HALF else "Not shown"


def sides(t):
    return ~t.ours, t.ours


def draws(t, n=DRAWS):
    """Whole winters redrawn, the older ones."""
    return bo.Whole(t.winter[~t.ours], n)


def look(t, y, k, held, dr):
    """(told on the older winters, its range, told on the recent ones, the word) for one feature. held: with the lean with temperature taken out."""
    (old, new), s, g = sides(t), start(t, k), t.group[k]
    if held:
        s, _ = even(t, y, s)
    a, r = told(y[old], s[old], g[old], dr)
    b = told(y[new], s[new], g[new])
    return a, r, b, pattern(a, r, b)


def end(t, y, k):
    """(the end group to correct, whether it brings more than the rest): the one whose older winters stand further from all the other storms there, with the lean with temperature taken out."""
    old, _ = sides(t)
    s, g = even(t, y, start(t, k))[0], t.group[k]
    level = lambda q: np.log(max(y[q].sum(), .1) / s[q].sum())          # noqa: E731
    off = {i: level(old & (g == i)) - level(old & (g != i)) for i in (0, 2)}
    i = max(off, key=lambda j: abs(off[j]))
    return i, off[i] > 0


def correct(t, y, k, n=DRAWS):
    """One multiplier for the end group. It is chosen with the lean with temperature taken out, by section 73's own fit (each winter's without it, and one level for each group of winters on both sides, so a gain is never just a start that runs high or low).
    Then that multiplier alone, on our number as it is, lean and all, since that is what would go live: on each group of winters (`live`), the recent six where the number is ours, the older ones where it is the stand-in."""
    (i, more), raw, w = end(t, y, k), start(t, k), t.winter.astype(float)
    s, moved = even(t, y, raw)[0], t.group[k] == i
    alone, new, _, chosen, whole = l.fitted(y, (s, np.where(moved, TIMES[:, None], 1.)), w, t.ours, TIMES)
    times = whole[0]                                                       # fitted on all the winters together: the one that would go live
    a, b = np.abs(alone - y), np.abs(new - y)
    each = [(a[q].sum(), b[q].sum()) for x in sorted(set(w)) if (q := moved & (w == x)).any()]
    was, now = np.abs(raw - y), np.abs(np.where(moved, times, 1.) * raw - y)
    live = {ours: float(1 - now[q].sum() / was[q].sum()) for ours in (False, True) if (q := moved & (t.ours == ours)).any()}
    g, r = bo.Whole(w[moved], n).ratio(b[moved], a[moved])
    ahead = sum(q < p for p, q in each)
    ok = 1 - g >= GAIN and ahead > len(each) / 2 and len(live) == 2 and min(live.values()) > 0 and (times > 1) == more and times != 1
    return {"word": "Worth a correction" if ok else "Real, too little to use", "end": ENDS[k][i // 2], "times": times, "chosen": chosen, "gain": float(1 - g), "range": (1 - r[1], 1 - r[0]),
            "miss": (float(a[moved].mean()), float(b[moved].mean())), "ahead": ahead, "winters": len(each), "live": live}


def middle(y, s):
    """What s is multiplied by so that half of the reports beat it."""
    return float(np.median(y / s))


def least(y, s):
    """What s is multiplied by to miss by the least on average."""
    return float(l.BASE[int(np.argmin([np.abs(b * s - y).mean() for b in l.BASE]))])


def without(y, s, w, how):
    """how's factor for each case, made on the other winters."""
    by = {x: how(y[w != x], s[w != x]) for x in set(w)}
    return np.array([by[x] for x in w])


def level(y, s, w, n=DRAWS):
    """How one group of winters sits: reports above our number, with whole winters redrawn; the factors for the middle and for the least miss, each tried on a winter it never saw; and forecast over what fell, now and with half of the reports above."""
    dr = bo.Whole(w, n)
    above, r = dr.ratio((y > s) * 1., np.ones(len(y)))
    a, b = without(y, s, w, middle), without(y, s, w, least)
    miss = lambda x: float(np.abs(x - y).mean())          # noqa: E731
    return dict(n=len(y), above=above, range=r, over=s.sum() / y.sum(), middle=middle(y, s), least=least(y, s), centered=(a * s).sum() / y.sum(), above_centered=float((y > a * s).mean()), miss=(miss(s), miss(a * s), miss(b * s)))


def offered(old, new, word):
    """What a word on the level leads to. old, new: (reports, our number) of each group of winters. The factor is made on the recent six, where the number is ours, to the nearest 0.05, and that same factor is tried on both."""
    if not word.startswith("Runs"):
        return ""
    k = max(.05, round(20 * middle(*new)) / 20)
    miss = [(np.abs(s - y).mean(), np.abs(k * s - y).mean()) for y, s in (old, new)]
    ok = k != 1 and all(b <= a for a, b in miss)
    return (f"The one factor that would go live, made on the recent six: {k:.2f}. Average miss without and with it: older winters {miss[0][0]:.2f}\" and {miss[0][1]:.2f}\", recent six {miss[1][0]:.2f}\" and {miss[1][1]:.2f}\". "
            + ("It goes on to section 51's regrade." if ok else "It misses by more on one of them, or is 1, so no number is proposed."))


def spread(y, s, w, n=2000):
    """95% range of how much more a forecast over what fell reads once half of the reports are above it, whole winters redrawn and the middle found anew in each draw."""
    by = [(y[w == x], s[w == x]) for x in sorted(set(w))]
    g, out = np.random.default_rng(SEED), []
    for _ in range(n):
        a, b = (np.concatenate(v) for v in zip(*(by[i] for i in g.integers(0, len(by), len(by)))))
        out.append((middle(a, b) - 1) * b.sum() / a.sum())
    return tuple(float(v) for v in np.percentile(out, (2.5, 97.5)))


def explains(over, centered, r):
    """What a forecast over what fell means, once we know what it would read with half of the reports above. r: the range of the second less the first."""
    said = f"Forecast over what fell is {over:.2f}; with half of the reports above our number it would be {centered:.2f} ({centered - over:+.2f}, {r[0]:+.2f} to {r[1]:+.2f} with whole winters redrawn). "
    return said + ("So part of the gap to 1 is a number that sits low." if r[0] > 0 else "So our number sits above the middle." if r[1] < 0 else f"So {over:.2f} can't be told from what a centered number shows.")


def sits(old, r, new):
    if old >= LOW and r[0] > .5 and new >= LOW:
        return "Runs low"
    if old <= 1 - LOW and r[1] < .5 and new <= 1 - LOW:
        return "Runs high"
    return "Centered" if all(1 - LOW < v < LOW for v in (old, new)) else "Not settled"


# ---------- the runs ----------
def bounds(place, k):
    a, b = LINES[place][k]
    if k == "winter":
        return "to December 31, January and February, from March 1"
    if k in ("bunched", "apart"):
        return f"under {a:.0%}, {a:.0%} to {b:.0%}, over"
    return f"under {a:g}, {a:g} to {b:g}, over"


def counts(data):
    ts, own = tables(data), tables(data, ("CLN",), own=True)["CLN"]
    for c, t in ts.items():
        (old, new), h = sides(t), t.how
        both = lambda q: f"{q.sum()} / {storms(t, q)}"          # noqa: E731,B023
        print(f"{NAMES[c]}, totals / storms: older winters {both(old)}, {len(set(t.winter[old]))} winters, {t.number[old].mean():.1f}\" on average; recent {both(new)}, {len(set(t.winter[new]))}, {t.number[new].mean():.1f}\"")
        print(f"  Utah's ratio from 700 mb, on {h['runs']} older runs: off by {h['off']:.2f}, its own spread {h['spread']:.2f}. The stand-in: level {h['flat']:.2f}, correlation with our number {h['same']:.2f}, {h['apart']:.0%} apart on storms of {FLOOR}\"+ by the two together; "
              f"400 m above the stake is {h['shift']:.1f} C from 700 mb")
        for k, g in t.group.items():
            print(f"  {k} ({UNITS[k]}; {bounds(c, k)}): older " + ", ".join(both(old & (g == i)) for i in range(3)) + "; recent " + ", ".join(both(new & (g == i)) for i in range(3))
                  + "; the stand-in's level " + ", ".join(f"{v / h['flat']:.2f}" for v in t.lift[k]) + (f"; correlation with temperature {np.corrcoef(t.f[k], t.f[KNOWN])[0, 1]:+.2f}" if k != KNOWN else ""))
    was = {(d, f): x for d, f, x, q in zip(ts["CLN"].day, ts["CLN"].first, ts["CLN"].number, ts["CLN"].ours) if q}
    pair = np.array([(x, was[d, f]) for d, f, x, q in zip(own.day, own.first, own.number, own.ours) if q and (d, f) in was])
    print(f"Alta, the warm line read by the model's own temperature: {own.ours.sum()} recent totals, another number on {(np.abs(pair[:, 0] - pair[:, 1]) > .05).sum()} of the {len(pair)} in both, {pair[:, 0].sum() / pair[:, 1].sum():.2f} times m14's in all")


def luck(t, g, swing):
    """One made-up set of luck: 0.6 on the log scale a total, most of it shared by totals due in the same five days or on the same mornings, whole winters swinging besides; its average is 1."""
    due = np.array([d.toordinal() + m for d, m in zip(t.day, t.first)])
    part = lambda ids: g.standard_normal(ids.max() + 1)[ids]          # noqa: E731
    spell, date, winter = (np.unique(v, return_inverse=True)[1] for v in (due // 5, due, t.winter))
    return np.exp(.6 * (.8 * part(spell) + .5 * part(date) + .33 * g.standard_normal(len(due))) - .18 + swing * part(winter))


APART = 1.25                                                      # an average gap as a share, to a spread on the log scale
SHOWN = ("pattern", "both", "centered")                           # what is put in that a find should show
CORRECTED = 100                                                   # tries of each kind with a pattern in it that go on to a correction: the slow part


def tried(job):
    """How often each word comes up over tries of made-up reports: {feature: Counter}, and in how many tries one of the six or more did. name: what is put in the last group, or everywhere, by size."""
    t, name, size, swing, tries, n = job
    dr, old, out, hits = draws(t, n), ~t.ours, {k: collections.Counter() for k in LINES[t.place]}, 0
    leaned, sd = lambda b: t.leans[int(np.argmin(np.abs(LEANS - b)))], APART * t.how["apart"]          # noqa: E731
    _, run = np.unique([d.toordinal() for d in t.day], return_inverse=True)
    gap = lambda g: np.where(old, np.exp(sd * g.standard_normal(run.max() + 1)[run] - sd ** 2 / 2), 1)          # noqa: E731          the stand-in's own distance from our number, which the older reports would follow
    for j in range(tries):
        x, hit = luck(t, np.random.default_rng(1000 + j), swing), False
        for k in out:
            last = t.group[k] == 2
            put = {"nothing": 1, "pattern": np.where(last, size, 1), "stand-in": np.where(last & old, size, 1), "temperature": leaned(size), "both": np.where(last, size, 1) * leaned(-.06), "centered": np.where(last, size, 1) * np.exp(.18 + np.where(old, sd ** 2 / 2, 0))}[name]
            y = np.floor(start(t, k) * x * put * gap(np.random.default_rng(5000 + j)) + .5)
            w = look(t, y, k, k != KNOWN, dr)[3]
            out[k][w] += 1
            if w != "Not shown" and k != KNOWN:
                hit = True
                if name not in SHOWN or j < CORRECTED:
                    out[k][correct(t, y, k, 2)["word"]] += 1
        hits += hit
    return job, out, hits


def seated(job):
    """How often each word on the level comes up when a report's middle is `by` times our number, and what forecast over what fell reads then."""
    t, by, swing, tries, n = job
    (old, new), words, over = sides(t), collections.Counter(), []
    dr = draws(t, n)
    for j in range(tries):
        y = np.floor(by * np.exp(.18) * t.number * luck(t, np.random.default_rng(1000 + j), swing) + .5)
        a, r = dr.ratio((y[old] > t.number[old]) * 1., np.ones(old.sum()))
        words[sits(a, r, (y[new] > t.number[new]).mean())] += 1
        over.append(t.number[new].sum() / y[new].sum())
    return job, words, np.percentile(over, (5, 50, 95))


def trial(data, tries=1000, n=1000):
    ts = tables(data)
    jobs = [(t, *what, tries, n) for t in ts.values() for what in [("nothing", 1, .15), ("nothing", 1, .2), ("temperature", -.03, .15), ("temperature", -.06, .15), ("stand-in", .8, .15), *(("pattern", x, .15) for x in (.85, .8, .75, .7, 1.25, 1.4)), ("both", .75, .15), *(("centered", x, .15) for x in (.75, 1.25, 1.4))]]
    say = {"nothing": "nothing to find", "temperature": "a lean of {:.0%} a degree warmer, nothing else", "stand-in": "only the stand-in off: the older storms of the last group bring {}", "pattern": "the last group brings {} of our number", "both": "the same {}, and a lean of 6% a degree warmer besides", "centered": "the last group brings {}, and half of the other reports beat our number"}
    with multiprocessing.Pool(3) as pool:
        for (t, name, size, swing, *_), out, hits in pool.imap(tried, jobs):
            six = [k for k in out if k != KNOWN]
            worth, little = (sum(out[k][w] for k in six) for w in ("Worth a correction", "Real, too little to use"))
            print(f"{NAMES[t.place]}, {say[name].format(size)}, winters swing {swing}: \"A miss of its own\" " + ", ".join(f"{k} {out[k]['A miss of its own'] / tries:.0%}" for k in out) + f"; the six on average {np.mean([out[k]['A miss of its own'] for k in six]) / tries:.1%}"
                  + (f"; of those in the first {CORRECTED} tries, worth a correction {worth} of {worth + little}" if name in SHOWN else f"; one of the six or more in {hits / tries:.0%} of tries; worth a correction {worth} of {worth + little}"), flush=True)
        for (t, by, swing, *_), words, over in pool.imap(seated, [(t, by, .15, tries, n) for t in ts.values() for by in (.8, 1, 1.1, 1.25, 1.4)]):
            print(f"{NAMES[t.place]}, half of the reports beat {by} times our number, winters swing {swing}: " + ", ".join(f"{w} {k / tries:.0%}" for w, k in words.most_common()) + f"; our number over what fell, the recent six: {over[1]:.2f} (nine tries in ten {over[0]:.2f} to {over[2]:.2f})", flush=True)


def page(ts, have, others=None):
    """The one read. ts: {place: Table}; have: {place: {morning: inches}}; others: {place: [(name, start, what fell, winters)]} for the level reading, no word."""
    pct, rg_ = lambda v: f"{100 * v:.0f}%", lambda r: f"{r[0]:.2f} to {r[1]:.2f}"          # noqa: E731
    L = ["# Which kinds of storm our number misses", "",
         f"Rules: `research/PLAN.md` section 78. Script: `research/miss_patterns.py`. Totals of {N} mornings first due {FIRSTS[0]} to {FIRSTS[-1]} days out where our number is {FLOOR}\"+; older winters stand on five members of the American ensemble brought to our number's level, the recent six are our own computed number. Ranges are 95%, whole winters redrawn.", ""]
    for c, t in ts.items():
        t, y = reported(t, have[c])
        old, new = sides(t)
        dr = draws(t)
        L += [f"## {NAMES[c]}", "", f"Older winters: {old.sum()} totals, {storms(t, old)} storms, {len(set(t.winter[old]))} winters. Recent: {new.sum()}, {storms(t, new)}, {len(set(t.winter[new]))}.", "",
              "| Storms: the last group against the first | Snow for each inch we said, last over first: older winters | The recent six | Reading | Before temperature's lean is taken out, older / recent | Reports above our number, first / middle / last group: older | Recent | Totals / storms, first and last: older | Recent | The stand-in's own level, last over first (six winters of forecasts; not in the range) |", "|---|---|---|---|---|---|---|---|---|---|"]
        found = []
        for k in LINES[c]:
            held = k != KNOWN
            a, r, b, word = look(t, y, k, held, dr)
            p, q, z, _ = look(t, y, k, False, dr)
            g, s = t.group[k], start(t, k)
            above = lambda side: " / ".join(pct((y > s)[side & (g == i)].mean()) if (side & (g == i)).any() else "none" for i in range(3))          # noqa: E731,B023
            size = lambda side: ", ".join(f"{(side & (g == i)).sum()} / {storms(t, side & (g == i))}" for i in (0, 2))          # noqa: E731,B023
            if held and word != "Not shown":
                found.append(k)
            L.append(f"| {k}: {ENDS[k][1]} against {ENDS[k][0]} ({UNITS[k]}: {bounds(c, k)}) | {a:.2f} ({rg_(r)}) | {b:.2f} | {word if held else word + ' (known: no correction)'} | " + (f"{p:.2f} ({rg_(q)}) / {z:.2f}" if held else "the same")
                     + f" | {above(old)} | {above(new)} | {size(old)} | {size(new)} | {t.lift[k][2] / t.lift[k][0]:.2f} |")
        by = even(t, y, start(t, KNOWN))[1]
        L += ["", f"The lean with temperature that is taken out for the other six (each is fitted on that feature's own starts; this is temperature's): {by[False]:+.1%} a degree C warmer on the older winters, {by[True]:+.1%} on the recent six.", ""]
        for k in found:
            r = correct(t, y, k)
            L += [f"- **{k}: {r['word']}.** {r['end'][0].upper() + r['end'][1:]} storms times {r['times']}: average miss there, temperature's lean out, {r['miss'][0]:.2f}\" to {r['miss'][1]:.2f}\" ({r['gain']:+.1%} smaller, {r['range'][0]:+.1%} to {r['range'][1]:+.1%}), smaller in {r['ahead']} of {r['winters']} winters. "
                  + "The multiplier alone on our number as it is, as it would go live: " + ", ".join(f"{'recent six' if o_ else 'older winters'} {v:+.1%} smaller" for o_, v in r["live"].items()) + ". Chosen winter by winter: "
                  + ", ".join(f"{v} in {n}" for v, n in sorted(collections.Counter(r["chosen"].values()).items())) + "."]
        L += [""] * bool(found) + ["**How our number sits**", "", "| Winters | Totals | Reports above our number (half is right) | Forecast over what fell | The same if half were above | Times this, half are above | Times this, the least miss | Average miss: now / centered / least, each factor made without the winter |", "|---|---|---|---|---|---|---|---|"]
        parts = [("older", old), ("recent six", new)]
        got = {name: level(y[q], t.number[q], t.winter[q]) for name, q in parts}
        for name, s, z, w in (others or {}).get(c, ()):
            got[name] = level(z, s, w)
        for name, v in got.items():
            L.append(f"| {name} | {v['n']} | {pct(v['above'])} ({pct(v['range'][0])} to {pct(v['range'][1])}) | {v['over']:.2f} | {v['centered']:.2f} | {v['middle']:.2f} | {v['least']:.2f} | " + " / ".join(f"{x:.2f}\"" for x in v["miss"]) + " |")
        cell = lambda side, i: (lambda q: f"{y[q].sum() / start(t, KNOWN)[q].sum():.2f} ({q.sum()} / {storms(t, q)})" if q.any() else "none")(side & (t.group[KNOWN] == 2) & (t.group["winter"] == i))          # noqa: E731,B023
        word = sits(got["older"]["above"], got["older"]["range"], got["recent six"]["above"])
        L += ["", f"**{word}.** " + offered((y[old], t.number[old]), (y[new], t.number[new]), word), "",
              *(f"{name[0].upper() + name[1:]}: {explains(got[name]['over'], got[name]['centered'], spread(z, s, w))}" for name, s, z, w in (others or {}).get(c, ())), "",
              "Beside it, no reading: snow for each inch we said in mild storms (totals / storms), " + "; ".join(f"{name} " + ", ".join(f"{m} {cell(q, i)}" for i, m in enumerate(("to December 31", "January and February", "from March 1"))) for name, q in parts) + ".", ""]
    return "\n".join(L)


def on_section_51(data, have):
    """{place: section 51's own totals on its newest version}, for the level lines that carry no word."""
    out = {}
    for c, rows in rg.gather(data, have).items():
        q = rg.stormy(rows)
        out[c] = [("recent six, section 51's totals", np.array([rg.m14(r) for r in q]), np.array([r.y for r in q], float), np.array([r.season for r in q]))]
    return out


def score(data):
    have = o.reports(data)
    text = page(tables(data), have, on_section_51(data, have))
    own = page({"CLN": tables(data, ("CLN",), own=True)["CLN"]}, have)
    return text + "\n# Beside it, no reading: Alta with the warm line read by the model's own temperature\n\n" + own.split("## Alta\n\n", 1)[1]


def main(a):
    if len(a) == 2 and a[0] in ("counts", "trial"):
        globals()[a[0]](pathlib.Path(a[1]))
    elif len(a) in (3, 4) and a[0] == "score":
        if a[3:] != ["--reviewed"]:
            sys.exit("The rules (research/PLAN.md section 78) are reviewed before any result is read: add --reviewed once they are.")
        text = score(pathlib.Path(a[1]))
        pathlib.Path(a[2]).write_text(text)
        print(text)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
