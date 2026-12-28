#!/usr/bin/env python3
"""Does our snow number miss in a steady way at a Colorado resort: by temperature, wind, storm size, time of winter or days ahead? Rules, words and limits: research/PLAN.md section 76.
What both halves share: the reports, the forecast weather, the slices, the tests, the words. The numbers themselves: colorado_near.py (the next morning to four mornings out), colorado_far.py (three to eight).
Nothing here reads this winter (LOCK). The resorts' reports are private: read where they are, never copied; only totals and shares leave. Needs numpy.
"""
import collections
import csv
import datetime as dt
import gzip

import numpy as np

D1 = dt.timedelta(days=1)
LOCK = dt.date(2026, 7, 1)                                                        # this winter's dated reads come first (Apr 30 2027)
PLACES = {"STORM": "Steamboat", "CABTP": "Winter Park", "CO070": "Copper Mountain", "SCEC2": "Arapahoe Basin", "SMASS": "Aspen Snowmass", "HIGH": "Aspen Highlands"}
SHORT = {"STORM": "Steamboat", "CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin", "SMASS": "Snowmass", "HIGH": "Highlands"}
WEATHER_AT = {"STORM": "STORM", "CABTP": "CABTP", "CO070": "SCEC2", "SCEC2": "SCEC2", "SMASS": "SCEC2", "HIGH": "SCEC2"}      # storm-ski/gefs.csv.gz: its "SCEC2" is 39.48 N 106.15 W, by Copper
SIX = tuple(range(2020, 2026))                                                    # winters by the year they start
WET = 1.0                                                                         # inches forecast: a morning counts from here
BANDS = (3.0, 6.0)                                                                # 1 to 3, 3 to 6, 6"+
BLOCK = 10                                                                        # days in a block that is redrawn whole
SHIFTS, DRAWS, SEED = 2000, 2000, 20261228
BIG = 1.15                                                                        # a slice is worth a word from 15% more, or as much less, than the other days bring
CALM, OUR = "Not shown", ("Steady miss", "Lead")

# one row a forecast morning: place, winter (its first year), lead (report mornings after the run's date), day (ordinal of the report morning), f inches forecast, r inches reported, t C and u, v m/s forecast at 700 mb
Rows = collections.namedtuple("Rows", "place winter lead day f r t u v")


def winter(d):
    return d.year if d.month > 6 else d.year - 1


def reports(private):
    """{place: {report morning: inches}}, estimated mornings out, nothing from LOCK on."""
    out, code = {c: {} for c in PLACES}, {n: c for c, n in PLACES.items()}
    with open(private) as h:
        for r in csv.DictReader(h):
            d = dt.date.fromisoformat(r["date"])
            if d < LOCK and r["resort"] in code and r["estimated"] == "no" and r["snow_in"] != "":
                out[code[r["resort"]]][d] = float(r["snow_in"])
    return out


def weather(data, last=LOCK):
    """f(place, issue date, report morning) -> (t, u, v) forecast at 700 mb over the report's 24 hours (12z to 12z), from the American control run of the issue date, or the day before it; None without one.
    One source for every number, so a slice means the same everywhere, and it is a forecast: what a storm turned out to be never sorts it."""
    runs = collections.defaultdict(dict)
    with gzip.open(data / "storm-ski/gefs.csv.gz", "rt") as h:
        for r in csv.DictReader(h):
            if r["kind"] != "p" and (d := dt.date.fromisoformat(r["run"])) < last:
                runs[d][r["kind"], int(r["hour"])] = {c: float(r[c]) if r[c] else np.nan for c in ("STORM", "CABTP", "SCEC2")}

    def at(place, issue, morning):
        for run in (issue, issue - D1):
            if run in runs:
                end = 24 * (morning - run).days + 12
                hours = [h for h in {h for _, h in runs[run]} if end - 24 <= h <= end]
                if len(hours) >= 2 and max(hours) >= end - 6:
                    got = tuple(float(np.mean([runs[run][k, h][WEATHER_AT[place]] for h in hours])) for k in "tuv")
                    if not np.isnan(got).any():
                        return got
        return None
    return at


def rows(numbers, have, sky):
    """Rows of {(place, issue date, report morning): inches forecast}, those with a report; weather nan where there is none."""
    out, order = [], {c: i for i, c in enumerate(PLACES)}
    for (c, issue, morning), f in sorted(numbers.items(), key=lambda q: (order[q[0][0]], *q[0][1:])):
        if morning >= LOCK:
            raise SystemExit("this winter is locked")
        if morning in have[c] and f >= WET:
            w = sky(c, issue, morning) or (np.nan,) * 3
            out.append((order[c], winter(morning), (morning - issue).days, morning.toordinal(), f, have[c][morning], *w))
    a = np.array(out, float).reshape(-1, 9).T
    return Rows(*(x.astype(int) for x in a[:4]), *a[4:])


# ---------- the slices ----------
def bearing(u, v):
    return np.degrees(np.arctan2(-u, -v)) % 360


FLOW = {"southwest wind": (180, 245), "west wind": (245, 290), "northwest wind": (290, 350)}      # degrees it blows from; the rest is "north to southeast"
PARTS = {"November and December": (11, 12), "January and February": (1, 2), "March and April": (3, 4)}


def cuts(rs):
    """{place: the forecast temperatures and wind speeds that split its forecast mornings in thirds}: forecasts only."""
    sp = np.hypot(rs.u, rs.v)
    return {p: (np.nanquantile(rs.t[rs.place == p], [1 / 3, 2 / 3]), np.nanquantile(sp[rs.place == p], 2 / 3)) for p in np.unique(rs.place)}


def by_weather(rs, cut=None):
    """{slice: 1 in it, 0 not, -1 no weather}, the seven that the weather sorts."""
    cut, sp, d = cut or cuts(rs), np.hypot(rs.u, rs.v), bearing(rs.u, rs.v)
    lo, hi, fast = (np.array([q(cut[p]) for p in rs.place]) if len(rs.place) else np.array([]) for q in (lambda c: c[0][0], lambda c: c[0][1], lambda c: c[1]))
    out = {"coldest third": rs.t <= lo, "mildest third": rs.t >= hi, "windiest third": sp >= fast}
    out |= {n: (d >= a) & (d < b) for n, (a, b) in FLOW.items()}
    out["north to southeast wind"] = ~np.any(list(out.values())[3:], 0)
    return {n: np.where(np.isnan(rs.t), -1, x.astype(int)) for n, x in out.items()}


def by_date(rs, leads):
    """{slice: 1 or 0}: size of the forecast, part of the winter, days ahead. leads: {name: leads}."""
    month = np.array([dt.date.fromordinal(d).month for d in rs.day])
    size = np.digitize(rs.f, BANDS)
    out = {n: size == i for i, n in enumerate(('1 to 3" forecast', '3 to 6" forecast', '6"+ forecast'))}
    out |= {n: np.isin(month, m) for n, m in PARTS.items()} | {n: np.isin(rs.lead, list(m)) for n, m in leads.items()}
    return {n: x.astype(int) for n, x in out.items()}


# ---------- one slice against the resort's other days ----------
def index(rs, s, w=None, sized=True):
    """[place + 1, winter + 1]: what fell on the slice's mornings over what would have fallen had the number missed there as it does on the resort's other mornings of that size, in that winter. The last row is all resorts, the last column all winters.
    s: 1 in, 0 the other mornings, -1 left out. w: weights (a redraw). sized=False: the other mornings of every size, for slices by size."""
    w = np.ones(len(rs.f)) if w is None else w
    P, W = len(PLACES), len(SIX)
    band = np.digitize(rs.f, BANDS) if sized else np.zeros(len(rs.f), int)
    pb, pw, rest = rs.place * 3 + band, rs.place * W + rs.winter - SIX[0], (s == 0) * w
    add = lambda k, x, n: np.bincount(k, x, n)  # noqa: E731
    fell, said, n = (add(pb, rest * x, P * 3).reshape(P, 3) for x in (rs.r, rs.f, 1.))
    whole = (fell.sum(1) + 1) / (said.sum(1) + 1)
    k = np.where(n >= 10, (fell + 1) / (said + 1), whole[:, None]).ravel()[pb]     # under ten other mornings of a size: every size together
    level = (add(pw, rest * rs.r, P * W) + 5) / (add(pw, rest * rs.f * k, P * W) + 5)      # the winter's own level, held toward 1 by 5 inches
    in_ = (s == 1) * w
    got, due = (add(pw, in_ * x, P * W).reshape(P, W) for x in (rs.r, rs.f * k * level[pw]))
    got, due = (np.pad(x, (0, 1)) for x in (got, due))
    for x in (got, due):
        x[-1], x[:, -1] = x.sum(0), x.sum(1)
        x[-1, -1] = x[:-1, -1].sum()
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(due > 0, got / due, np.nan)


def turned(rs, slices, n=SHIFTS, seed=SEED):
    """[shift, slice, place + 1]: the index of each weather slice with the winter's weather turned round by some mornings against its snow, so that only chance ties them. Every resort and lead turns together, so storms and weather keep their runs."""
    rng, names = np.random.default_rng(seed), list(slices)
    days, k = np.unique(rs.day, return_inverse=True)
    of = np.array([winter(dt.date.fromordinal(d)) for d in days])
    P, L = len(PLACES), rs.lead.max() + 1
    table = np.full((len(names), P, L, len(days)), -1)
    for i, s in enumerate(names):
        table[i, rs.place, rs.lead, k] = slices[s]
    # a turned morning may land where this resort or lead had no forecast of 1"+: it takes the nearest lead's, then any resort's by the same place in the winter
    for i in range(len(names)):
        for p in range(P):
            have = table[i, p]
            best = np.where((have >= 0).any(0), np.take_along_axis(have, (have >= 0).argmax(0)[None], 0)[0], -1)
            table[i, p] = np.where(have >= 0, have, best)
        other = np.where((table[i] >= 0).any(0), np.take_along_axis(table[i], (table[i] >= 0).argmax(0)[None], 0)[0], -1)
        table[i] = np.where(table[i] >= 0, table[i], other)
    out = np.full((n, len(names), P + 1), np.nan)
    for j in range(n):
        turn = np.arange(len(days))
        for y in np.unique(of):
            at = np.flatnonzero(of == y)
            if len(at) > 12:
                turn[at] = np.roll(at, rng.integers(5, len(at) - 5))
        for i in range(len(names)):
            out[j, i] = index(rs, table[i, rs.place, rs.lead, turn[k]])[:, -1]
    return out


def redraws(rs, n=DRAWS, seed=SEED):
    """[draw, row]: how often each row counts when ten-day blocks are redrawn whole within each winter, every resort and lead together."""
    rng, key = np.random.default_rng(seed), rs.winter * 1000 + (rs.day - np.array([dt.date(y, 10, 1).toordinal() for y in rs.winter])) // BLOCK
    blocks, k = np.unique(key, return_inverse=True)
    out = np.zeros((n, len(blocks)), np.float32)
    for y in np.unique(blocks // 1000):
        at = np.flatnonzero(blocks // 1000 == y)
        pick = rng.integers(0, len(at), (n, len(at)))
        for j in range(n):
            out[j, at] = np.bincount(pick[j], minlength=len(at))
    return out[:, k]


Slice = collections.namedtuple("Slice", "name place index range own whole winters same word mornings storms")
# index and its 95% range; own: how often chance alone gives one as far off; whole: how often the furthest of all the slices looked at is, by chance; winters: the index in each; same: how many went its way


def enough(winters):
    """How many winters have to go the same way: all but one, and every one when there are four or fewer."""
    n = int(np.sum(~np.isnan(winters)))
    return n - (n > 4)


def spell(v, own, whole, winters):
    same = int(np.sum((np.array(winters) > 1) == (v > 1)))
    fits = (v >= BIG or v <= 1 / BIG) and same >= enough(winters) >= 3
    return (OUR[0] if fits and whole < .05 else OUR[1] if fits and own < .05 else CALM), same


def read(rs, slices, dr, shifts=None, sized=True):
    """[Slice]: every slice at every resort and all of them together. With shifts, chance is the weather turned round; without, the redraws about the value read."""
    names, P = list(slices), len(PLACES)
    real = np.array([index(rs, slices[s], sized=sized) for s in names])            # [slice, place + 1, winter + 1]
    drawn = np.array([[index(rs, slices[s], w, sized)[:, -1] for s in names] for w in dr])
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.log(real[:, :, -1])
        free = np.log(shifts) if shifts is not None else np.log(drawn) - x
        free = np.where(np.isfinite(free), free, np.nan)
        mid = np.nanmean(free, 0) if shifts is not None else 0
        sd = np.nanstd(free, 0)
        z, zs = np.abs(x - mid) / sd, np.abs(free - mid) / sd
    far, out = np.nanmax(zs.reshape(len(zs), -1), 1), []
    code = [*SHORT.values(), "All of them"]
    storm = rs.winter * 1000 + (rs.day - np.array([dt.date(y, 10, 1).toordinal() for y in rs.winter])) // BLOCK
    for i, s in enumerate(names):
        for p in [P, *range(P)]:
            m = (slices[s] == 1) & ((rs.place == p) | (p == P))
            if m.sum() < 20 or not np.isfinite(z[i, p]):
                continue
            by = [real[i, p, j] if (m & (rs.winter == y)).sum() >= 3 else np.nan for j, y in enumerate(SIX)]
            own, whole = float(np.mean(zs[:, i, p] >= z[i, p])), float(np.mean(far >= z[i, p]))
            word, same = spell(real[i, p, -1], own, whole, by)
            out.append(Slice(s, code[p], real[i, p, -1], tuple(np.nanquantile(drawn[:, i, p], [.025, .975])), own, whole, by, same, word, int(m.sum()), len(np.unique(storm[m]))))
    return out


def by_luck(rs, slices, shifts, tries=200):
    """How many leads and steady misses the turned weather gives on its own, on average: [leads, steady misses]."""
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.log(shifts)
    mid, sd = np.nanmean(x, 0), np.nanstd(x, 0)
    z = np.abs(x - mid) / sd
    far = np.nanmax(z.reshape(len(z), -1), 1)
    own = np.array([[np.mean(z[:, i, p][:, None] >= z[:tries, i, p][None], 0) for p in range(z.shape[2])] for i in range(z.shape[1])])      # [slice, place, try]
    whole = np.array([[np.mean(far[:, None] >= z[:tries, i, p][None], 0) for p in range(z.shape[2])] for i in range(z.shape[1])])
    fits = (np.abs(x[:tries]) >= np.log(BIG)).transpose(1, 2, 0)
    return float((fits & (own < .05) & (whole >= .05)).sum() / tries), float((fits & (whole < .05)).sum() / tries)      # before the winters are counted, so a ceiling


# ---------- the resort's own level ----------
def share_above(f, r, w):
    """Share of reports above the number in whole inches, a tie counting half."""
    said = np.floor(f + .5)
    return (w * ((r > said) + .5 * (r == said))).sum(-1) / w.sum(-1)


def level(f, r, y, dr):
    """The number against the reports as they are: (word, share above, its range, fell over said, each winter's share). dr: [draw, row]."""
    s, rng = share_above(f, r, np.ones(len(f))), np.nanquantile(share_above(f, r, dr), [.025, .975])
    each = [share_above(f[y == q], r[y == q], np.ones((y == q).sum())) if (y == q).sum() >= 10 else np.nan for q in SIX]
    low, high = (int(np.sum(np.array(each) > .5)), int(np.sum(np.array(each) < .5)))
    word = "Runs low" if s >= .6 and rng[0] > .5 and low >= enough(each) >= 3 else "Runs high" if s <= .4 and rng[1] < .5 and high >= enough(each) >= 3 else "About right" if rng[0] >= .4 and rng[1] <= .6 else "Not settled"
    return word, s, tuple(rng), r.sum() / f.sum(), each


def said_came(f, r, bar):
    """(mornings or totals called at the bar, reported at it, both)."""
    a, b = f >= bar - .5, r >= bar
    return int(a.sum()), int(b.sum()), int((a & b).sum())


# ---------- would a correction have helped? ----------
TRIED = np.arange(.4, 3.01, .02)


def best(f, r):
    """The one factor that brings the average miss lowest."""
    return TRIED[np.abs(r[:, None] - f[:, None] * TRIED).mean(0).argmin()]


def helps(f, r, y, dr, other=None):
    """A factor made without the winter it is tried on: (word, share the average miss shrinks by, its range, winters nearer, winters, the factor on all of them). other: a number it has to beat besides the number itself."""
    new = np.empty(len(f))
    for q in np.unique(y):
        new[y == q] = best(f[y != q], r[y != q]) * f[y == q]
    gain = lambda old, w: 1 - (w * np.abs(r - new)).sum(-1) / (w * np.abs(r - old)).sum(-1)  # noqa: E731
    out = []
    for old in [f] + ([] if other is None else [other]):
        g, rng = gain(old, np.ones(len(f))), np.nanquantile(gain(old, dr), [.025, .975])
        near = [np.abs(r - new)[y == q].mean() < np.abs(r - old)[y == q].mean() for q in np.unique(y)]
        ok = g >= .05 and rng[0] > 0 and sum(near) >= enough(np.ones(len(near))) >= 3
        out.append((ok, g, tuple(rng), int(sum(near)), len(near)))
    worst = min(out, key=lambda q: q[1])
    return ("Helps" if all(q[0] for q in out) else CALM, *worst[1:], float(best(f, r)))


# ---------- invented reports: what all this can see ----------
def invented(rs, g, slices, effect=1., only=None, slice_="coldest third", scatter=.7, swing=.2):
    """Reports that follow the forecast but for luck: a storm's own, shared by the resorts, a resort's own on the day, and a winter's level. effect: how many times more falls in one slice, at one resort (only) or all."""
    block = np.unique(rs.winter * 1000 + (rs.day - 700000) // 3, return_inverse=True)[1]
    day = np.unique(rs.place * 10_000_000 + rs.day, return_inverse=True)[1]
    each = lambda k, sd: g.normal(0, sd, k.max() + 1)[k]  # noqa: E731
    e = each(block, scatter * .7) + each(day, scatter * .7) + each(rs.place * 10 + rs.winter - SIX[0], swing)
    m = (slices[slice_] == 1) & ((rs.place == only) | (only is None))
    return np.floor(rs.f * np.exp(e - e.var() / 2) * np.where(m, effect, 1) + .5)
