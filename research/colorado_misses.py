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
WHERE = [*SHORT.values(), "All of them"]
WEATHER_AT = {"STORM": "STORM", "CABTP": "CABTP", "CO070": "SCEC2", "SCEC2": "CABTP", "SMASS": "SCEC2", "HIGH": "SCEC2"}      # temperature, the nearest point; storm-ski/gefs.csv.gz: its "SCEC2" is 39.48 N 106.15 W, by Copper, 29 km from A-Basin; Berthoud's is 21
WIND_AT = "STORM"                                                                 # wind, for every resort: at the other two points 700 mb is down in the model's ground and hardly moves
SIX = tuple(range(2020, 2026))                                                    # winters by the year they start
WET = 1.0                                                                         # inches forecast: a morning counts from here
BANDS = (3.0, 6.0)                                                                # 1 to 3, 3 to 6, 6"+
BLOCK = 10                                                                        # days in a block that is redrawn whole
SHIFTS, DRAWS, SEED = 2000, 2000, 20261228
# What Utah's own chart lines give over the raw rebuild, mornings 3 to 9 of the 38 runs of 00z Nov 17 to Dec 27 2026 (colorado_far.py level). Forecasts only, no report.
LEVEL = {("STORM", "ecmwf"): 1.64, ("STORM", "gefs"): 1.65, ("CABTP", "ecmwf"): 1.75, ("CABTP", "gefs"): 1.85, ("CO070", "ecmwf"): 1.28, ("CO070", "gefs"): 1.40,
         ("SCEC2", "ecmwf"): 1.46, ("SCEC2", "gefs"): 1.58, ("SMASS", "ecmwf"): 1.45, ("SMASS", "gefs"): 1.44}
BIG = 1.15                                                                        # a slice is worth a word from 15% more, or as much less, than the other days bring
ANY = .025                                                                        # chance of one as far off anywhere on the list, under which it is a steady miss: with nothing there, about 1 page in 20 then holds one (section 76; the turned weather is a little too kind)
CALM, OUR, HOLDS, ALTA = "Not shown", ("Steady miss", "Lead"), "Holds in older winters", "Alta's pattern"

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


def exists(have):
    """The same with every amount taken out, for whatever runs before the read: whether a report exists, and nothing of what it says."""
    return {c: dict.fromkeys(days, np.nan) for c, days in have.items()}


def over_day(hours):
    """Each hour's share of the time they span, for an average: the run keeps every 6 hours at first, then every 12."""
    half = np.diff(hours) / 2
    w = np.append(half, 0) + np.append(0, half)
    return w / w.sum()


def weather(data, last=LOCK):
    """f(place, issue date, report morning) -> (t, u, v) forecast at 700 mb over the report's 24 hours (12z to 12z), from the American control run of the issue date, or the day before it; None without one. Temperature is the nearest point's, wind Steamboat's.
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
                hours = sorted(h for h in {h for _, h in runs[run]} if end - 24 <= h <= end)
                if len(hours) >= 2 and max(hours) >= end - 6:
                    got = tuple(float(over_day(hours) @ [runs[run][k, h][q] for h in hours]) for k, q in zip("tuv", (WEATHER_AT[place], WIND_AT, WIND_AT)))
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


PARTS = {"November and December": (11, 12), "January and February": (1, 2), "March and April": (3, 4)}
WEST = 180, 350                                                                   # degrees the wind blows from on the west side: nearly every snowy morning; the rest is the east side


def cuts(rs):
    """{place: (temperatures, wind speeds, directions on the west side)}, each the two that split its forecast mornings in thirds: forecasts only."""
    sp, d, out = np.hypot(rs.u, rs.v), bearing(rs.u, rs.v), {}
    west = (d >= WEST[0]) & (d < WEST[1])
    for p in np.unique(rs.place):
        m = rs.place == p
        out[p] = tuple(np.nanquantile(x, [1 / 3, 2 / 3]) for x in (rs.t[m], sp[m], d[m & west]))
    return out


def by_weather(rs, cut=None):
    """{slice: 1 in it, 0 not, -1 no weather}, the six that the weather sorts."""
    cut, sp, d = cut or cuts(rs), np.hypot(rs.u, rs.v), bearing(rs.u, rs.v)
    (cold, mild), (_, fast), (south, north) = np.array([cut[p] for p in rs.place]).reshape(-1, 3, 2).transpose(1, 2, 0)
    west = (d >= WEST[0]) & (d < WEST[1])
    out = {"coldest third": rs.t <= cold, "mildest third": rs.t >= mild, "windiest third": sp >= fast,
           "southwest side": west & (d <= south), "northwest side": west & (d >= north), "east side": ~west}
    return {n: np.where(np.isnan(rs.t), -1, x.astype(int)) for n, x in out.items()}


def slices(rs, cut=None):
    """{slice: 1 in it, 0 not, -1 not known}: the six the weather sorts and three parts of the winter. All nine are known when the forecast is made, and none is picked by its size."""
    month = np.array([dt.date.fromordinal(d).month for d in rs.day])
    return by_weather(rs, cut) | {n: np.isin(month, m).astype(int) for n, m in PARTS.items()}


MILD = "mild beside cold"


def with_mild(sl):
    """The nine and one more: the mildest third (1) beside the coldest (0) and nothing else (2)."""
    return sl | {MILD: np.where(sl["mildest third"] == 1, 1, np.where(sl["coldest third"] == 1, 0, np.where(sl["coldest third"] < 0, -1, 2)))}


# ---------- one slice against the resort's other days ----------
def index(rs, s, w=None, sized=True):
    """[place + 1, winter + 1]: what fell on the slice's mornings over what would have fallen had the number missed there as it does on the resort's other mornings of that size, in that winter. The last row is all resorts, the last column all winters.
    s: 1 in, 0 the other mornings, -1 left out. w: weights (a redraw). sized=False: the other mornings of every size."""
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


def once(rs):
    """(each row's morning, each morning's place and winter as one number): a morning counts once, however many runs reached it."""
    first, k = np.unique(rs.place * 10_000_000 + rs.day, return_index=True, return_inverse=True)[1:]
    return k, (rs.place * len(SIX) + rs.winter - SIX[0])[first]


def mornings(rs, m, each=None):
    """[place + 1, winter + 1]: how many report mornings the rows m hold. each: once(rs), when asked many times."""
    k, at = each or once(rs)
    n = np.bincount(at[np.bincount(k, m, len(at)) > 0], minlength=len(PLACES) * len(SIX)).reshape(len(PLACES), len(SIX))
    n = np.pad(n, (0, 1))
    n[-1], n[:, -1] = n.sum(0), n.sum(1)
    n[-1, -1] = n[:-1, -1].sum()
    return n


def by_winter(rs, s, each=None):
    """index(rs, s), a winter with fewer than three mornings in the slice, or beside it, left blank."""
    out = index(rs, s)
    out[:, :-1][np.minimum(mornings(rs, s == 1, each), mornings(rs, s == 0, each))[:, :-1] < 3] = np.nan
    return out


def turned(rs, sl, n=SHIFTS, seed=SEED):
    """[shift, slice, place + 1, winter + 1]: the slices with the winter's weather and dates turned round by some mornings against its snow, so that only chance ties them. Every resort, lead and slice turns together, so storms and spells keep their runs."""
    rng, names = np.random.default_rng(seed), list(sl)
    days, k = np.unique(rs.day, return_inverse=True)
    of = np.array([winter(dt.date.fromordinal(d)) for d in days])
    P, L = len(PLACES), rs.lead.max() + 1
    table = np.full((len(names), P, L, len(days)), -1)
    for i, s in enumerate(names):
        table[i, rs.place, rs.lead, k] = sl[s]
    # a turned morning may land where this resort or lead had no forecast of 1"+: it takes the shortest lead's there, then another resort's
    first = lambda t: np.where((t >= 0).any(0), np.take_along_axis(t, (t >= 0).argmax(0)[None], 0)[0], -1)  # noqa: E731
    for i in range(len(names)):
        for t in table[i]:
            t[:] = np.where(t >= 0, t, first(t))
        table[i] = np.where(table[i] >= 0, table[i], first(table[i]))
    out, each = np.full((n, len(names), P + 1, len(SIX) + 1), np.nan), once(rs)
    for j in range(n):
        turn = np.arange(len(days))
        for y in np.unique(of):
            at = np.flatnonzero(of == y)
            if len(at) > 12:
                turn[at] = np.roll(at, rng.integers(5, len(at) - 5))
        for i in range(len(names)):
            out[j, i] = by_winter(rs, table[i, rs.place, rs.lead, turn[k]], each)
    return out


Draws = collections.namedtuple("Draws", "times block")                             # times: [draw, block] how often each ten-day block counts; block: each row's


def blocks(rs):
    return rs.winter * 1000 + (rs.day - np.array([dt.date(y, 10, 1).toordinal() for y in rs.winter])) // BLOCK


def redraws(rs, n=DRAWS, seed=SEED):
    """Ten-day blocks redrawn whole within each winter, every resort and lead together."""
    rng, (names, k) = np.random.default_rng(seed), np.unique(blocks(rs), return_inverse=True)
    out = np.zeros((n, len(names)))
    for y in np.unique(names // 1000):
        at = np.flatnonzero(names // 1000 == y)
        for j, pick in enumerate(rng.integers(0, len(at), (n, len(at)))):
            out[j, at] = np.bincount(pick, minlength=len(at))
    return Draws(out, k)


def total(x, dr, m=None):
    """[draw]: the sum of x over the rows (those in m) in each redraw."""
    return dr.times @ np.bincount(dr.block if m is None else dr.block[m], x if m is None else x[m], dr.times.shape[1])


Slice = collections.namedtuple("Slice", "name place index range own whole winters same word mornings storms")
# index and its 95% range; own: how often chance alone gives one as far off; whole: how often the furthest of all nine slices at all the resorts is, by chance; winters: the index in each; same: how many went its way; storms: ten-day blocks


def enough(winters):
    """How many winters have to go the same way: all but one, and every one when there are four or fewer."""
    n = int(np.sum(~np.isnan(winters)))
    return n - (n > 4)


def spell(v, own, whole, winters):
    known = np.array(winters)[~np.isnan(winters)]
    same = int(np.sum((known > 1) == (v > 1)))
    fits = (v >= BIG or v <= 1 / BIG) and same >= enough(known) >= 3
    return (OUR[0] if fits and whole < ANY else OUR[1] if fits and own < .05 else CALM), same


def odds(shifts):
    """(f(logs of the index, [slice, place + 1]) -> own, whole): how often the turned winters are as far off, that slice alone and the furthest of them all."""
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.log(shifts[..., -1])
    x = np.where(np.isfinite(x), x, np.nan)
    mid, sd = np.nanmean(x, 0), np.nanstd(x, 0)
    zs = np.abs(x - mid) / sd
    far, zs = np.sort(np.nanmax(zs.reshape(len(zs), -1), 1)), np.sort(np.where(np.isnan(zs), -1, zs), 0)

    def at(v):
        z = np.abs(v - mid) / sd
        return np.array([[np.mean(zs[:, i, p] >= z[i, p]) for p in range(z.shape[1])] for i in range(z.shape[0])]), 1 - np.searchsorted(far, z) / len(far)
    return at


def read(rs, sl, dr, shifts):
    """[Slice]: the nine slices at every resort and all of them together, judged as one list."""
    names, P, code = list(sl), len(PLACES), WHERE
    real, held = (np.array([f(rs, x) for x in y]) for f, y in ((by_winter, sl.values()), (mornings, [x == 1 for x in sl.values()])))
    drawn = np.array([[index(rs, sl[s], w)[:, -1] for s in names] for w in dr.times[:, dr.block]])
    with np.errstate(invalid="ignore", divide="ignore"):
        own, whole = odds(shifts)(np.log(real[..., -1]))
    out, b = [], blocks(rs)
    for i, s in enumerate(names):
        for p in [P, *range(P)]:
            v = real[i, p]
            if held[i, p, -1] >= 20 and v[-1] > 0:
                word, same = spell(v[-1], own[i, p], whole[i, p], v[:-1])
                m = (sl[s] == 1) & ((rs.place == p) | (p == P))
                out.append(Slice(s, code[p], v[-1], tuple(np.nanquantile(drawn[:, i, p], [.025, .975])), own[i, p], whole[i, p], list(v[:-1]), same, word, int(held[i, p, -1]), len(np.unique(b[m]))))
    return out


def mild_cold(rs, sl, dr, n=SHIFTS, seed=SEED):
    """[Slice]: what the mildest third brought for each inch forecast beside the coldest third. The one thing asked with an answer in mind, since Alta's and Jackson's mild storms bring about 0.7 of what their cold ones do: so chance is one-sided, and the list isn't in it.
    The question is asked of all resorts together; a resort by itself is a lead when they don't show it."""
    s = with_mild(sl)[MILD]
    real, turn = by_winter(rs, s), turned(rs, {"": s}, n, seed)[:, 0, :, -1]
    drawn, held, b, out = np.array([index(rs, s, w)[:, -1] for w in dr.times[:, dr.block]]), mornings(rs, s == 1), blocks(rs), []
    for p in [len(PLACES), *range(len(PLACES))]:
        v, own = real[p], float(np.mean(turn[:, p] <= real[p, -1]))
        word, same = spell(v[-1], own, 1., v[:-1])
        word = CALM if word == CALM or v[-1] > 1 else ALTA if not out or out[0].word == ALTA else OUR[1]
        out.append(Slice(MILD, WHERE[p], v[-1], tuple(np.nanquantile(drawn[:, p], [.025, .975])), own, np.nan, list(v[:-1]), same, word, int(held[p, -1]), len(np.unique(b[(s == 1) & ((rs.place == p) | (p == len(PLACES)))]))))
    return out


def by_luck(rs, sl, shifts, tries=400):
    """(leads, steady misses) the page would hold on average were nothing there: each of some turned winters read as if it were the real one."""
    at, n = odds(shifts), collections.Counter()
    held = np.array([mornings(rs, x == 1)[:, -1] >= 20 for x in sl.values()])
    for t in shifts[:tries]:
        with np.errstate(invalid="ignore", divide="ignore"):
            own, whole = at(np.log(t[..., -1]))
        n.update(spell(t[i, p, -1], own[i, p], whole[i, p], t[i, p, :-1])[0] for i, p in np.argwhere(held))
    return n[OUR[1]] / min(tries, len(shifts)), n[OUR[0]] / min(tries, len(shifts))


# ---------- the resort's own level ----------
def above(f, r):
    """1 where the report is above the number in whole inches, a half for a tie."""
    said = np.floor(f + .5)
    return (r > said) + .5 * (r == said)


Level = collections.namedtuple("Level", "word share range ratio winters n storms")  # share of reports above the number, its 95% range, inches fallen over said, each winter's share


def level(rs, dr, m):
    """The number against the reports as they are, on the rows m."""
    a, y = above(rs.f, rs.r), rs.winter
    s, rng = a[m].mean(), np.nanquantile(total(a, dr, m) / np.maximum(total(np.ones(len(a)), dr, m), 1e-9), [.025, .975])
    each = [a[m & (y == q)].mean() if (m & (y == q)).sum() >= 10 else np.nan for q in SIX]
    low, high = int(np.sum(np.array(each) > .5)), int(np.sum(np.array(each) < .5))
    word = "Runs low" if s >= .6 and rng[0] > .5 and low >= enough(each) >= 3 else "Runs high" if s <= .4 and rng[1] < .5 and high >= enough(each) >= 3 else "About right" if rng[0] >= .4 and rng[1] <= .6 else "Not settled"
    return Level(word, s, tuple(rng), rs.r[m].sum() / rs.f[m].sum(), each, int(m.sum()), len(np.unique(dr.block[m])))


def kinds(rs, sizes, ahead=None):
    """{what: rows}: every size together, then by size and by days ahead. sizes: {name: (from, under)}, in inches as forecast; the lowest sets where a number starts to count. ahead: {name: leads}."""
    lo = min(a for a, _ in sizes.values())
    return {"every size": rs.f >= lo} | {n: (rs.f >= a) & (rs.f < b) for n, (a, b) in sizes.items()} | {n: (rs.f >= lo) & np.isin(rs.lead, list(k)) for n, k in (ahead or {}).items()}


def levels(rs, dr, sizes, ahead=None):
    """{(what, place): Level}, those with 20 forecasts or more."""
    return {(n, name): level(rs, dr, q) for n, m in kinds(rs, sizes, ahead).items() for p, name in enumerate(WHERE) if (q := m & ((rs.place == p) | (p == len(PLACES)))).sum() >= 20}


def said_came(f, r, bar):
    """(mornings or totals called at the bar, reported at it, both)."""
    a, b = f >= bar - .5, r >= bar
    return int(a.sum()), int(b.sum()), int((a & b).sum())


# ---------- would a correction have helped? ----------
TRIED = np.arange(.4, 3.01, .02)


def best(f, r):
    """The one factor that brings the average miss lowest."""
    return TRIED[np.abs(r[:, None] - f[:, None] * TRIED).mean(0).argmin()]


def own_factor(rs):
    """The number times its resort's own one factor, made without the winter it is used on: what a slice's factor has to beat."""
    out = rs.f.copy()
    for p in np.unique(rs.place):
        for y in np.unique(rs.winter[rs.place == p]):
            here, rest = (rs.place == p) & (rs.winter == y), (rs.place == p) & (rs.winter != y)
            out[here] *= best(rs.f[rest], rs.r[rest]) if rest.any() else 1
    return out


Fix = collections.namedtuple("Fix", "word factor gain range near winters over")   # gain: share the average miss shrinks by; over: the same against the resort's own one factor


def helps(rs, dr, m, own=None):
    """One factor for the rows m, made without the winter it is tried on: does it bring the number nearer? It only says whether a miss found elsewhere is worth mending, so it asks no second proof. own: own_factor's numbers, for a slice."""
    f, r, y, new = rs.f, rs.r, rs.winter, rs.f.copy()
    for q in np.unique(y[m]):
        rest = m & (y != q)
        new[m & (y == q)] *= best(f[rest], r[rest]) if rest.any() else 1
    miss = lambda x: np.abs(r - x)  # noqa: E731
    gain, rng = 1 - miss(new)[m].sum() / miss(f)[m].sum(), np.nanquantile(1 - total(miss(new), dr, m) / np.maximum(total(miss(f), dr, m), 1e-9), [.025, .975])
    near = [miss(new)[m & (y == q)].sum() < miss(f)[m & (y == q)].sum() for q in np.unique(y[m])]
    over = np.nan if own is None else 1 - miss(new)[m].sum() / miss(own)[m].sum()
    ok = gain > 0 and sum(near) > len(near) / 2 and not over <= 0
    return Fix("Helps" if ok else CALM, float(best(f[m], r[m])), gain, tuple(rng), int(sum(near)), len(near), over)


SAME = 1.10                                                                       # another forecast goes the same way from here, or 1 / 1.10


def same_way(index, other):
    return bool(other >= SAME if index > 1 else other <= 1 / SAME)


# ---------- the page ----------
Stretch = collections.namedtuple("Stretch", "name title number rs lv key sizes ahead bars others extra", defaults=(None,))
# rs: the slices' rows, single mornings of 1"+; lv: the level's, and key, what tells its mornings apart; sizes, ahead: as levels(); bars: inches for said and came
# others: {another forecast: (its rs, its lv, whether today's version is the same)}; extra: (headings, f(slice, place, goes up) -> cells) for checks of a slice only this stretch has
pct = lambda v: "–" if np.isnan(v) else f"{100 * v:.0f}%"  # noqa: E731
num = lambda v: "–" if np.isnan(v) else f"{v:.2f}"  # noqa: E731
odd = lambda v: "under 1%" if v < .01 else f"{100 * v:.0f}%"  # noqa: E731
row = lambda *cells: "| " + " | ".join(str(c) for c in cells) + " |"  # noqa: E731
head = lambda *cells: [row(*cells), "|" + "---|" * len(cells)]  # noqa: E731
bold = lambda w: w if w in (CALM, "About right", "Not settled") else f"**{w}**"  # noqa: E731
COLUMNS = ["stretch", "kind", "what", "where", "value", "low", "high", "chance_alone", "chance_any", *(f"w{y}" for y in SIX), "winters_same_way", "n", "blocks", "word"]


def follows(word, fix, today, older=""):
    """What section 76 says comes of a finding. today: a forecast that is the same version now shows it too. older: the 15 older winters' word."""
    if older == "Goes the other way":
        return "told, not proposed: older winters go the other way"
    if word == OUR[1] and older != HOLDS:
        return "told as a lead, beside the number chance gives"
    if fix != "Helps":
        return "told, nothing changes" if word.startswith("Runs") else "a named reason in the setup read, never a multiplier"
    return "put to Aybars" if today else "may be the old version's: a check on this winter's rows, Apr 30 2027"


def section(st, shifts=SHIFTS, draws=DRAWS):
    """(lines of the page, rows of the table) for one stretch."""
    rs, lv, sl, cut = st.rs, st.lv, slices(st.rs), cuts(st.rs)
    dr, dl, turn = redraws(rs, draws), redraws(lv, draws), turned(rs, sl, shifts)
    lev, got, luck = levels(lv, dl, st.sizes, st.ahead), read(rs, sl, dr, turn), by_luck(rs, sl, turn)
    ys = [j for j, y in enumerate(SIX) if (rs.winter == y).any()]
    years, lo = [f"{SIX[j]}-{(SIX[j] + 1) % 100:02d}" for j in ys], min(a for a, _ in st.sizes.values())
    L = [f"## {st.name}. {st.title}", "", st.number, "",
         f"**1. The level.** Share of reports above the number in whole inches, a tie counting half, from {lo + .5:.0f}\"+ said; 50% is right. Inches fallen over said, and said, came and both{' (these from 1\"+ said)' if lo < 2 else ''}, are beside it and decide nothing.", "",
         *head("Resort", "Word", "Above (95%)", *years, "Fell over said", *(f"{b}\"+ said / came / both" for b in st.bars), "Forecasts / blocks")]
    for p, name in enumerate(WHERE):
        if v := lev.get(("every size", name)):
            m = (lv.place == p) | (p == len(PLACES))
            L.append(row(name, bold(v.word), f"{pct(v.share)} ({100 * v.range[0]:.0f} to {100 * v.range[1]:.0f})", *(pct(v.winters[j]) for j in ys), num(v.ratio), *(" / ".join(map(str, said_came(lv.f[m], lv.r[m], b))) for b in st.bars), f"{v.n} / {v.storms}"))
    L += ["", "By the size said" + (", and by days ahead" if st.ahead else "") + ": share above (95%), and the word where it isn't settled as right or open.", "", *head("What", *WHERE)]
    for what in [*st.sizes, *(st.ahead or {})]:
        L.append(row(what, *(f"{pct(v.share)} ({100 * v.range[0]:.0f} to {100 * v.range[1]:.0f}){'' if v.word in ('About right', 'Not settled') else ' ' + bold(v.word)}" if (v := lev.get((what, w))) else "–" for w in WHERE)))
    count = collections.Counter(s.word for s in got)
    L += ["", f"**2. The slices.** {len(got)} read, single mornings of 1\"+. Steady misses: **{count[OUR[0]]}**, leads: **{count[OUR[1]]}**. Where there is nothing, a page like this holds {luck[1]:.2f} and {luck[0]:.1f} (its own weather turned round).", "",
          "Index: what fell in the slice over what would have fallen had the number missed there as on the resort's other mornings of that size, that winter; 1.00 is no difference. Chance: of one this far off in this slice at this place, and anywhere on the list.", "",
          *head("Slice", "Where", "Word", "Index (95%)", "Chance, alone / anywhere", *years, "Winters its way", "Mornings / blocks")]
    L += [row(s.name, s.place, bold(s.word), f"{s.index:.2f} ({s.range[0]:.2f} to {s.range[1]:.2f})", f"{odd(s.own)} / {odd(s.whole)}", *(num(s.winters[j]) for j in ys), f"{s.same} of {np.sum(~np.isnan(s.winters))}", f"{s.mornings} / {s.storms}") for s in got]

    alta = mild_cold(rs, sl, dr, shifts)
    deep = index(rs, np.where(np.isin([dt.date.fromordinal(d).month for d in rs.day], PARTS["January and February"]), with_mild(sl)[MILD], 2))[:, -1]
    L += ["", f"**Alta's pattern.** There, and at Jackson, mild storms bring about 0.7 of what cold ones do for each inch we say (section 75). The same here, asked by itself: the mildest third beside the coldest, same sizes, same winter. Under 1: mild ones bring less. Chance is of one this low. The question is asked of all of them together; a resort by itself, when they don't show it, is a lead, and with nothing there 1 page in 7 has one somewhere. A drift through the winter can pass for it, so January and February stand beside.", "",
          *head("Where", "Word", "Mild beside cold (95%)", "Chance", "January and February alone", *years, "Winters its way", "Mild mornings / blocks")]
    L += [row(s.place, bold(s.word), f"{s.index:.2f} ({s.range[0]:.2f} to {s.range[1]:.2f})", odd(s.own), num(deep[WHERE.index(s.place)]), *(num(s.winters[j]) for j in ys), f"{s.same} of {np.sum(~np.isnan(s.winters))}", f"{s.mornings} / {s.storms}") for s in alta]

    heads, cells = st.extra or ([], None)
    checks, fixes, own = [], [], own_factor(rs)
    for (what, where), v in lev.items():
        if v.word.startswith("Runs"):
            up, went, today = v.share > .5, [], False
            for name, (_, other, now) in st.others.items():
                m = levels(other, Draws(np.ones((1, 1)), np.zeros(len(other.f), int)), st.sizes, st.ahead).get((what, where))
                went.append("–" if m is None else pct(m.share))
                today |= now and m is not None and (m.share >= .55 if up else m.share <= .45)
            p = WHERE.index(where)
            fix = helps(lv, dl, kinds(lv, st.sizes, st.ahead)[what] & ((lv.place == p) | (p == len(PLACES))), None if what == "every size" else own_factor(lv))
            checks.append(row(f"{v.word}, {what}", where, pct(v.share), *went, *("–" for _ in heads), "Today's versions too" if today else "**May be the old version's**"))
            fixes.append((f"{v.word}, {what}", where, fix, follows(v.word, fix.word, today)))
    for s in [*got, *alta]:
        if s.word != CALM:
            p, went, today = WHERE.index(s.place), [], False
            for name, (other, _, now) in st.others.items():
                o = with_mild(slices(other, cut))[s.name]
                v, n = by_winter(other, o)[p], mornings(other, o == 1)[p, -1]
                known = v[:-1][~np.isnan(v[:-1])]
                went.append(f"{num(v[-1])}, {int(np.sum((known > 1) == (s.index > 1)))} of {len(known)} winters" if n >= 20 else "–")
                today |= bool(now and n >= 20 and same_way(s.index, v[-1]))
            more = cells(s.name, s.place, s.index > 1) if cells else []
            fix = helps(rs, dr, (with_mild(sl)[s.name] == 1) & ((rs.place == p) | (p == len(PLACES))), own)
            checks.append(row(f"{s.word}, {s.name}", s.place, num(s.index), *went, *more, "Today's versions too" if today else "**May be the old version's**"))
            fixes.append((f"{s.word}, {s.name}", s.place, fix, follows(s.word, fix.word, today, more[0].split(":")[0] if more else "")))
    now = " and ".join(k for k, v in st.others.items() if v[2])
    L += ["", f"**3. Checks on each.** The same in other forecasts, on their own mornings of that size: share above for a level (the same way from 55%, or 45% and under), the index for a slice ({SAME:.2f}, or {1 / SAME:.2f} and under). Unchanged since those winters: {now}.", ""]
    L += [*head("What", "Where", "Here", *st.others, *heads, "Reading"), *checks] if checks else ["Nothing to check."]
    L += ["", f"**4. Would a fix have helped?** One factor, made without the winter it is tried on. \"Helps\": the average miss is smaller, in more than half the winters, and by more than the resort's own one factor makes it.", ""]
    if fixes:
        L += head("What", "Where", "Word", "Factor", "Average miss smaller by (95%)", "Winters nearer", "Against the resort's own factor", "What follows")
        L += [row(a, b, bold(f.word), f"{f.factor:.2f}", f"{100 * f.gain:.1f}% ({100 * f.range[0]:.1f} to {100 * f.range[1]:.1f})", f"{f.near} of {f.winters}", "–" if np.isnan(f.over) else f"{100 * f.over:+.1f}%", then) for a, b, f, then in fixes]
    else:
        L.append("Nothing to fix.")
    r3 = lambda x: "" if np.isnan(x) else f"{x:.3f}"  # noqa: E731
    table = [[st.name, "level", what, where, *map(r3, (v.share, *v.range)), "", "", *map(r3, v.winters), "", v.n, v.storms, v.word] for (what, where), v in lev.items()]
    table += [[st.name, "slice", s.name, s.place, *map(r3, (s.index, *s.range, s.own, s.whole, *s.winters)), s.same, s.mornings, s.storms, s.word] for s in [*got, *alta]]
    return [*L, ""], table


def write(out, title, script, parts):
    """The page, and its rows beside it. parts: section()'s, or lines alone with no table."""
    lines = [f"# {title}", "", f"Rules: `research/PLAN.md` section 76. Script: `research/{script}`. Totals and shares only; no date and no report is listed. Brackets: 95%, ten-day blocks redrawn whole.", ""]
    out.write_text("\n".join(lines + [x for part, _ in parts for x in part]) + "\n")
    with out.with_suffix(".csv").open("w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([COLUMNS, *(r for _, table in parts for r in table)])


def counts(st):
    """Lines: report mornings / ten-day blocks by resort, winter and slice. No amount is needed."""
    rs, sl, cut, each, b = st.rs, slices(st.rs), cuts(st.rs), once(st.rs), blocks(st.rs)
    at = lambda m, p: m & ((rs.place == p) | (p == len(PLACES)))  # noqa: E731
    cell = lambda m, p: f"{mornings(rs, m, each)[p, -1]} / {len(np.unique(b[at(m, p)]))}"  # noqa: E731
    line = lambda name, m: row(name, *(cell(m, p) for p in range(len(WHERE))))  # noqa: E731
    L = [f"## {st.name}. {st.title}: mornings of 1\"+ forecast with a report / ten-day blocks", "", *head("", *WHERE), line("All", rs.f > 0)]
    L += [line(f"{y}-{(y + 1) % 100:02d}", rs.winter == y) for y in np.unique(rs.winter)] + [line(n, x == 1) for n, x in sl.items()]
    L += [row("With weather", *(pct(np.mean(~np.isnan(rs.t[at(rs.f > 0, p)]))) for p in range(len(WHERE)))), row("Temperature cuts, C", *(f"{cut[p][0][0]:.1f}, {cut[p][0][1]:.1f}" for p in range(len(PLACES))), ""), row("Windiest from, m/s", *(f"{cut[p][1][1]:.1f}" for p in range(len(PLACES))), ""),
          row("Direction cuts, degrees", *(f"{cut[p][2][0]:.0f}, {cut[p][2][1]:.0f}" for p in range(len(PLACES))), "")]
    L += ["", "The level's forecasts / ten-day blocks:", "", *head("", *WHERE)]
    L += [row(k, *(f"{(q := m & ((st.lv.place == p) | (p == len(PLACES)))).sum()} / {len(np.unique(blocks(st.lv)[q]))}" for p in range(len(WHERE)))) for k, m in kinds(st.lv, st.sizes, st.ahead).items()]
    return [*L, "", "Another forecast, its own mornings: " + "; ".join(f"{k} {mornings(o, o.f > 0)[-1, -1]}" for k, (o, _, _) in st.others.items()), ""]


# ---------- invented reports: what all this can see ----------
def invented(rs, g, sl=None, effect=1., only=None, slice_="coldest third", low=0., scatter=.7, swing=.2, key=0):
    """Reports, one a morning, whose middle is the average of that morning's forecasts, but for luck: a storm's own, shared by the resorts, a resort's own on the day, and a winter's level.
    effect: how many times more falls in one slice, at one resort (only) or all. low: how far the number sits under the middle. key: tells rows of one day apart that aren't the same morning (totals of two lengths)."""
    first, k = np.unique((rs.place * 10_000_000 + rs.day) * 10 + key, return_index=True, return_inverse=True)[1:]
    p, y, day, f = rs.place[first], rs.winter[first], rs.day[first], np.bincount(k, rs.f) / np.bincount(k)
    near = np.lexsort((rs.lead, k))[np.unique(np.sort(k), return_index=True)[1]]   # each morning's row from the newest run: its weather is the morning's
    storm, luck = np.unique(day // 3, return_inverse=True)[1], lambda i, sd: g.normal(0, sd, i.max() + 1)[i]
    e = luck(storm, scatter * .7) + g.normal(0, scatter * .7, len(f)) + luck(p * 10 + y - SIX[0], swing)
    m = np.zeros(len(f), bool) if sl is None else (sl[slice_][near] == 1) & ((p == only) | (only is None))
    return np.floor(f * np.exp(e) * np.where(m, effect, 1) / (1 - low) + .5)[k]


QUICK = 300                                                                       # shifts and redraws a try
Job = collections.namedtuple("Job", "rs lv key sizes ahead slice_ effect one low seeds")      # the first five as in Stretch; one: planted at one resort, each in turn


def tried(job):
    """How often each word comes up over some tries of one setting: a Counter of (what, where, word)."""
    q, n = job, collections.Counter()
    sl, dr, dl = slices(q.rs), redraws(q.rs, QUICK), redraws(q.lv, QUICK)
    few = Draws(dr.times[:2], dr.block)                                           # only for the printed ranges, which no word uses
    for k in q.seeds:
        g, at = np.random.default_rng(k), k % len(PLACES) if q.one else None
        rs = q.rs._replace(r=invented(q.rs, g, sl, q.effect, at, q.slice_, q.low))
        lv, n["tries"] = q.lv._replace(r=invented(q.lv, g, low=q.low, key=q.key)), n["tries"] + 1
        if not q.low:
            got, own = read(rs, sl, few, turned(rs, sl, QUICK, k)), own_factor(rs)
            n["pages with a steady miss"] += any(s.word == OUR[0] for s in got)
            for s in mild_cold(rs, sl, few, QUICK, k):
                if q.effect == 1 or not q.one or s.place in (WHERE[at], WHERE[-1]):
                    n["alta", "all" if s.place == WHERE[-1] else "one", s.word] += 1
            for s in got:
                p, where = WHERE.index(s.place), "all" if s.place == "All of them" else "one"
                if q.effect == 1 or s.name == q.slice_ and (not q.one or p in (at, len(PLACES))):
                    n["slice", where, s.word] += 1
                    fix = helps(rs, dr, (sl[s.name] == 1) & ((rs.place == p) | (p == len(PLACES))), own) if s.name == q.slice_ or k < 8 else None
                    if fix:
                        n["fix", where, fix.word] += 1
                        n["both", where, fix.word if s.word in OUR else "no word"] += 1
        if q.effect == 1:
            for (what, where), v in levels(lv, dl, q.sizes, q.ahead).items():
                kind = what if what == "every size" else "a size" if what in q.sizes else "days ahead"
                n["level", kind, "all" if where == "All of them" else "one", v.word] += 1
                if what == "every size" and where != "All of them":
                    n["level fix", helps(lv, dl, (lv.place == WHERE.index(where)) & (lv.f >= min(a for a, _ in q.sizes.values()))).word] += 1
    return n


def tries(ex, st, k=40, workers=4):
    """Lines of a page: how often each word comes up on invented reports, on the real forecasts and mornings."""
    def run(slice_="coldest third", effect=1., one=False, low=0., k=k):
        return sum(ex.map(tried, [Job(st.rs, st.lv, st.key, st.sizes, st.ahead, slice_, effect, one, low, range(i, k, workers)) for i in range(workers)]), collections.Counter())

    def of(n, *key):
        whole = max(1, sum(v for q, v in n.items() if q[:-1] == key and q != "tries" and not isinstance(q, str)))
        return lambda w: f"{n[(*key, w)] / whole:.0%}"
    none = run(k=3 * k)
    L = [f"## {st.name}. {st.title}", "", f"Nothing there, {none['tries']} tries: a page holds {sum(none['slice', w, OUR[0]] for w in ('one', 'all')) / none['tries']:.2f} steady misses and {sum(none['slice', w, OUR[1]] for w in ('one', 'all')) / none['tries']:.1f} leads; "
         f"{none['pages with a steady miss'] / none['tries']:.0%} of pages hold a steady miss. {ALTA} comes up in {of(none, 'alta', 'one')(ALTA)} at a resort, {of(none, 'alta', 'all')(ALTA)} at all together. A slice's fix \"helps\" in {of(none, 'fix', 'one')('Helps')} and {of(none, 'fix', 'all')('Helps')}.", "",
         "| Planted | Where | Steady miss / Lead at a resort that has it | The same at all of them together | Alta's pattern, at a resort / all | Its fix helps, at a resort / all | Word and fix, at a resort / all |", "|---|---|---|---|---|---|---|"]
    for slice_, effect in [("coldest third", x) for x in (1.25, 1.4, 1.6)] + [("northwest side", 1.4), ("northwest side", 1.6), ("November and December", 1.4)]:
        for one in (True, False):
            n = run(slice_, effect, one)
            L.append(f"| {slice_}, {effect:g} times | {'one resort' if one else 'every resort'} | " + " | ".join(" / ".join(of(n, "slice", w)(x) for x in OUR) for w in ("one", "all"))
                     + " | " + " / ".join(of(n, "alta", w)(ALTA) for w in ("one", "all")) + " | " + " | ".join(" / ".join(of(n, what, w)("Helps") for w in ("one", "all")) for what in ("fix", "both")) + " |")
    L += ["", "| The number is under the middle by | Where | Runs low | About right | Not settled | Runs high | A fix helps |", "|---|---|---|---|---|---|---|"]
    for low in (0, .1, .2, .3):
        n = none if not low else run(low=low)
        for kind, where in [("every size", "one"), ("every size", "all"), ("a size", "one"), ("a size", "all")] + [("days ahead", "one")] * bool(st.ahead):
            L.append(f"| {low:.0%} | {kind}, {'a resort' if where == 'one' else 'all of them'} | " + " | ".join(of(n, "level", kind, where)(w) for w in ("Runs low", "About right", "Not settled", "Runs high"))
                     + f" | {of(n, 'level fix')('Helps') if (kind, where) == ('every size', 'one') else ''} |")
    return L
