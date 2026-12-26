#!/usr/bin/env python3
"""Would the 15-day chart read right at Jackson if its water were raised to Rendezvous Bowl instead of the gauge on Teton Pass?
Rules, readings and limits: research/PLAN.md section 45. One-off, on the code of sections 41 and 42 (our_start.py, chart_level.py).

Usage:
    jackson_bowl.py step   DATA                 the Bowl's snow for each inch of the gauge's water, winter by winter, and the step up it makes: reports and gauge, then forecasts, never one beside the other
    jackson_bowl.py counts DATA RUNS            windows, and how far apart the levels are: opens no report beside a forecast
    jackson_bowl.py trial  DATA RUNS            how often each reading comes up on invented reports
    jackson_bowl.py score  DATA RUNS OUT.md --reviewed
    jackson_bowl.py after  DATA RUNS OUT.md --reviewed     written after the result, no reading: storm totals by temperature, and one morning's odds
    jackson_bowl.py headline DATA RUNS REPORTS OUT.md --reviewed     the same ranges beside the resort's own headline; REPORTS: private/resort_daily_snow_wy_ut.csv, read where it is; writes shares and counts only

DATA is a research-data checkout with our-start/, our-start/far/, backtest/obs/, rendezvous-bowl/, ensembles/daily/, blend/asnow/, west-snow/. RUNS is a runs-<season> checkout with utah/<name>-fam.
"""
import collections
import csv
import datetime as dt
import functools
import gzip
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HOME = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HOME), str(HOME.parent / "pipeline")]
import chart_level as cl  # noqa: E402
import ens_score as es  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

HERE, GAUGE, FAMS = "JHRV", o.GAUGE["JHRV"], tuple(o.FAMS)
WINTERS = p15.OLD + p15.NEW
FIRST = 1995                                                                      # the first winter with the gauge whole; today's "usual" starts there too
SEASON = ((11, 15), (4, 15))                                                      # the dates the past runs reach
MID = -11                                                                         # C, the chart's average storm there: where the tilt turns
COLD, MILD = -20, -4                                                              # the tilt is flat past these
VIEWS = ("the whole run, mornings 2 to 14", "three mornings, first due 3 to 7", "three mornings, first due 10 to 12")
WHOLE = VIEWS[0]
SINGLE = (2024, 2025)                                                             # the winters whose snow ratios are whole for the single run's first hours
MISS = .05                                                                        # how much larger the average miss may be
TODAY = {"European": 1.25, "European AI": 1.25, "American": 1.18, "European deterministic": 1.24}      # the chart's factors there on the day of the test, and its "normal 15 days", inches
USUAL = 35
NAMES = {"gauge": "today's (the gauge)", "utah": "Utah's", "bowl": "the Bowl's", "tilt": "the Bowl's, tilted"}


# ---------- the step from the gauge to the Bowl ----------
def in_season(d):
    return (d.month, d.day) >= SEASON[0] or (d.month, d.day) <= SEASON[1]


def link(data):
    """{winter: (days, the Bowl's inches, the gauge's inches of water on the same days)}. The Bowl's day ends at 11 am on its date, the gauge's at midnight: only the sums are used."""
    gauge, bowl, out = es.gauge_days(data / "backtest/obs")[GAUGE], o.reports(data)[HERE], collections.defaultdict(lambda: np.zeros(3))
    for d, y in bowl.items():
        w = gauge.get(d - p15.D1)
        if w is not None and in_season(d) and FIRST <= p15.winter(d) < p15.NOW:
            out[p15.winter(d)] += (1, y, w)
    return dict(out)


def snow_ratio(rows):
    """The chart's own inches of snow to one of water there, both models and six winters: forecasts only."""
    snow, water = np.sum([[v["chart"].mean(1).sum(), v["water"].mean(1).sum()] for v in rows], 0)
    return snow / water


def step(links, ratio, without=None):
    """What today's factors are multiplied by: the Bowl's snow for each inch of the gauge's water, over what the chart makes of an inch; one winter can be left out."""
    n = np.sum([v for w, v in links.items() if w != without], 0)
    return n[1] / n[2] / ratio


# ---------- the tilt ----------
def tilted(snow, temp, b):
    """Members' snow [morning, member] with more in the cold and less in the mild: e to the b for each C above MID. temp: the same shape, C 400 m above the stake."""
    return snow * np.exp(b * (np.clip(temp, COLD, MILD) - MID))


def fit_tilt(y, x, t):
    """(b, level): so that forecasts times level times exp(b (t - MID)) carry the reports' total and their total weighed by temperature; the level then goes back to the untilted total's. y, x, t: one value a run, morning and model."""
    z, lo, hi = np.clip(t, COLD, MILD) - MID, -.3, .3

    def off(b):
        f = x * np.exp(b * z)
        return (z * y).sum() / y.sum() - (z * f).sum() / f.sum()
    for _ in range(40):
        b = (lo + hi) / 2
        lo, hi = (b, hi) if off(b) > 0 else (lo, b)
    return b, x.sum() / (x * np.exp(b * z)).sum()


# ---------- the levels ----------
@functools.cache
def forecasts(data):
    """The two pulls: mornings 2 to 9, and 10 to 14."""
    return o.load(data, WINTERS), o.load(data, WINTERS, folder="our-start/far", mornings=cl.FAR)


@functools.cache
def utah_level(data, runs_):
    return o.utah_level(data, runs_)[0]


def temperatures(warm, water):
    """C 400 m above the stake by morning and member; a member with next to no water takes the morning's."""
    whole = np.divide(warm.sum(1), water.sum(1), out=np.full(len(water), float(MID)), where=water.sum(1) > 0)
    return np.where(water > .005, warm / np.maximum(water, .005), whole[:, None])


def runs(data, runs_, clock=HERE, steps=None):
    """[(place, issue date, {level: {family: (mornings 2 to 14, member)}}, {family: temperatures})] at Jackson, tilt left out; steps: {winter: the step up made without it}."""
    level, factors, (near, far), steps, out = utah_level(data, runs_), o.water_factors(data), forecasts(data), steps or made(data), []
    for d in sorted({k[2] for k in near if k[1] == clock}):
        if not all((f, clock, d) in x for f in FAMS for x in (near, far)):
            continue
        s, got, temp = p15.winter(d), {"gauge": {}, "utah": {}, "bowl": {}}, {}
        for f in FAMS:
            v = {w: np.concatenate([near[f, clock, d][w], far[f, clock, d][w]]) for w in ("chart", "water", "warm")}
            now = v["chart"] * factors[HERE, f, s]
            got["gauge"][f], got["bowl"][f] = now, now * steps[s]
            got["utah"][f] = cl.at_utahs(now, near[f, clock, d]["utah"].mean(1) * level[HERE, f])
            temp[f] = temperatures(v["warm"], v["water"])
        out.append((HERE, d, got, temp))
    return out


def made(data):
    """{winter: the step up made without it}, and None: all of them, the one the app would use."""
    ratio, links = snow_ratio([v for x in forecasts(data) for k, v in x.items() if k[1] == HERE]), link(data)
    return {w: step(links, ratio, w) for w in (*WINTERS, None)}


def add_tilt(rows, have):
    """Puts the tilted level into the rows, each winter's fitted on the other five; returns {winter: (b, level)}, None: all six."""
    seen = []
    for _, d, got, temp in rows:
        for m in range(2, 15):
            y = have.get(d + dt.timedelta(days=m))
            if y is not None:
                for f in FAMS:
                    x = got["bowl"][f][m - 2]
                    if x.sum() > 0:
                        seen.append((p15.winter(d), y, x.mean(), (x * temp[f][m - 2]).sum() / x.sum()))
    w, y, x, t = np.array(seen).T
    fits = {s: fit_tilt(*(v[w != s] for v in (y, x, t))) for s in WINTERS} | {None: fit_tilt(y, x, t)}
    for _, d, got, temp in rows:
        b, k = fits[p15.winter(d)]
        got["tilt"] = {f: k * tilted(got["bowl"][f], temp[f], b) for f in FAMS}
    return fits


# ---------- the windows ----------
def windows(rows, have, view, by=("gauge", "utah", "bowl")):
    """As chart_level.windows, the levels in `by` picking the storms together, none alone. have None leaves the reports out."""
    firsts, n, least = cl.VIEWS[view]
    out = []
    for _, d, got, *_ in rows:
        for m in firsts:
            sums = {k: {f: x[m - 2:m - 2 + n].sum(0) for f, x in v.items()} for k, v in got.items()}
            if np.mean([x.mean() for k in by for x in sums[k].values()]) < least:
                continue
            y = [0] if have is None else [have.get(d + dt.timedelta(days=m + i)) for i in range(n)]
            if None not in y:
                out.append((d, sum(y), sums))
    return out


Start = collections.namedtuple("Start", "place day first n season utah chart warm")


def starts(rows, data, runs_, level, clock=HERE):
    """Storm totals as section 41 has them, with the corrected start at one of our levels."""
    utah, near, out = utah_level(data, runs_), forecasts(data)[0], []
    for _, d, got, *_ in rows:
        v = {f: near[f, clock, d] for f in FAMS}
        for n, firsts in o.WINDOWS.items():
            for m in firsts:
                k = slice(m - 2, m - 2 + n)
                wet = sum(v[f]["water"][k].sum() for f in FAMS)
                out.append(Start(HERE, d, m, n, p15.winter(d), {f: float(v[f]["utah"][k].sum(0).mean() * utah[HERE, f]) for f in FAMS}, {f: float(got[level][f][k].sum(0).mean()) for f in FAMS},
                                 float(sum(v[f]["warm"][k].sum() for f in FAMS) / wet) if wet > 0 else np.nan))
    return out


# ---------- the readings ----------
def keep_tilt(v):
    """The tilt stays only if it clearly beats the plain step on storm totals: v is our_start.compare's, plain first."""
    return v["r_gain"][0] > 0 and v["closer"] >= o.WINTERS


def ends_off(v):
    """How far a level's possible range is from its aim at both ends together: v is chart_level.read's."""
    under, over, _ = v["possible ends"]
    return abs(under - .1) + abs(over - .1)


def beats(words, ends, misses):
    """Does the new level beat another? words: {view: "Better", "Worse" or "No difference shown"} on the share over the top; ends: (the other's ends_off on the whole run, the new one's);
    misses: by view, how much larger the new level's average miss is, as a share."""
    return words[WHOLE] == "Better" and "Worse" not in words.values() and ends[1] < ends[0] and max(misses) <= MISS


def chart_words(now, utah):
    """now, utah: does the Bowl's level beat today's, and Utah's?"""
    return "Not shown to be better than today's" if not now else "Use the Bowl's factor" if utah else "Better than today's, not shown better than Utah's level"


def both(ws, view, new, old, kind="possible", n=o.DRAWS, dr=None):
    """One level against another on the share of reports over the top of a range: chart_level.change's tuple and its word."""
    a, b = cl.read(ws, old), cl.read(ws, new)
    c = cl.change(a, b, kind, dr or cl.redraws(ws, view, n))
    return c, cl.verdict(c[4], c[5]), a, b


def judge(rows, have, new, n=o.DRAWS):
    """(words, {view: (windows, {old level: both()}, draws)}, whether Utah's level beats today's)"""
    got = {}
    for view in VIEWS:
        ws = windows(rows, have, view)
        dr = cl.redraws(ws, view, n)
        got[view] = ws, {old: both(ws, view, new, old, dr=dr) for old in ("gauge", "utah")}, dr
    ok = [beats({v: g[1][old][1] for v, g in got.items()}, [ends_off(x) for x in got[WHOLE][1][old][2:]], [b["miss"] / a["miss"] - 1 for g in got.values() for a, b in [g[1][old][2:]]]) for old in ("gauge", "utah")]
    utah = {v: both(ws, v, "utah", "gauge", dr=dr) for v, (ws, _, dr) in got.items()}
    ok.append(beats({v: x[1] for v, x in utah.items()}, [ends_off(x) for x in utah[WHOLE][2:]], [x[3]["miss"] / x[2]["miss"] - 1 for x in utah.values()]))
    return chart_words(*ok[:2]), got, ok[2]


def call(rows, five, data, runs_, have, level):
    """Section 41's reading at Jackson with the corrected start at one of our levels: (words, [(what, reading)])."""
    blend = o.nbm(data)

    def read(ts, by=1, mix=False):
        q = [(t, y) for t in ts if (y := o.fell(have, t)) is not None]
        now, up, y = np.array([o.today(t, by) for t, _ in q]), np.array([o.corrected(t) for t, _ in q]), np.array([y for _, y in q])
        if mix:
            k = [i for i, (t, _) in enumerate(q) if all(t.first + j in blend.get((HERE, t.day), {}) for j in range(t.n))]
            b = np.array([sum(blend[HERE, q[i][0].day][q[i][0].first + j] for j in range(q[i][0].n)) for i in k])
            q, now, up, y = [q[i] for i in k], (now[k] + b) / 2, (up[k] + b) / 2, y[k]
        return o.compare([t.day for t, _ in q], now, up, y)
    every = starts(rows, data, runs_, level)
    ts = o.storms(every)
    out = [("All (the reading)", read(ts))]
    main = out[0][1]
    levels = [(f"Utah's level times {by}", read(o.storms(every, by), by=by)) for by in o.LEVELS if by != 1]
    mixed = read(ts, mix=True)
    clock = read(o.storms(starts(five, data, runs_, level, clock="JHRV5")))
    cut = {k: (np.array(q), read([t for t, z in zip(ts, q) if z])) for k, q in o.slices(ts).items() if q.any()}
    high = [k for k, (_, r) in cut.items() if o.reads_high(r[1])]
    rest = read([t for i, t in enumerate(ts) if not any(cut[k][0][i] for k in high)]) if high else main
    words = o.final(main[0], [r[0] for _, r in levels], [(mixed[0].startswith("Switch"), "with NBM weighed in, a switch does not hold"), o.not_low(HERE, main[1]), (clock[0].startswith("Switch"), "on the 5 am clock a switch does not hold"),
                                                         (rest[0].startswith("Switch"), o.REST)], high)
    return words, out + levels + [("Each start averaged with NBM, to 6 mornings out", mixed), ("On the 5 am clock", clock)] + [(k[0].upper() + k[1:] + (": reads high" if k in high else ""), r) for k, (_, r) in cut.items()] + ([("Without the storms it reads high on", rest)] if high else [])


def ask(chart, start):
    """What the two readings together put to Aybars."""
    if chart != "Use the Bowl's factor":
        return "Utah's level for the chart at Jackson, as already on Aybars's card."
    if not start.startswith("Switch"):
        return "The chart at the Bowl's level with our call left where it is, about a tenth lower, and one line on why; or Utah's level, which matches the call. Never both."
    _, _, out = start.partition("; not for ")
    return "One set at Jackson: the chart at the Bowl's level, and our call starts from it" + (f", but not for {out}: two sets of numbers there." if out else ".")


# ---------- the commands ----------
def show_step(data):
    links, all_ = link(data), made(data)
    for w, (n, y, g) in sorted(links.items()):
        print(f"{w}-{(w + 1) % 100:02d}: {n:.0f} days, the Bowl {y:.0f}\", the gauge {g:.1f}\" of water, {y / g:.1f}\" an inch")
    v = np.array([links[w][1] / links[w][2] for w in sorted(links)])
    old = [w for w in links if w < WINTERS[0]]
    print(f"all {len(v)} winters {sum(x[1] for x in links.values()) / sum(x[2] for x in links.values()):.2f}, one winter's spread {v.std(ddof=1):.1f}; the {len(old)} before the six {sum(links[w][1] for w in old) / sum(links[w][2] for w in old):.2f}")
    print("the step up: all winters " + f"{all_[None]:.3f}; " + ", ".join(f"without {w}: {all_[w]:.3f}" for w in WINTERS) + f"; from the winters before the six alone {all_[None] * (sum(links[w][1] for w in old) / sum(links[w][2] for w in old)) / (sum(x[1] for x in links.values()) / sum(x[2] for x in links.values())):.3f}")
    print("factors with it: " + ", ".join(f"{n} {v * all_[None]:.2f} for {v}" for n, v in TODAY.items()))
    have = {d: y for d, y in o.reports(data)[HERE].items() if d.month in (12, 1, 2, 3) and FIRST <= p15.winter(d) < p15.NOW}
    print(f"an average 15 days, December to March: {15 * np.mean(list(have.values())):.0f}\" at the Bowl ({len(have)} days), {USUAL}\" on the page then")


def counts(data, runs_):
    rows = runs(data, runs_)
    for view in cl.VIEWS:
        ws = windows(rows, None, view)
        a = {k: np.mean([np.mean([x.mean() for x in w[2][k].values()]) for w in ws]) for k in ("gauge", "utah", "bowl")}
        print(f"{view}: {len(ws)} windows, {len(cl.redraws(ws, view, 1).blocks)} blocks, average " + ", ".join(f"{NAMES[k]} {v:.1f}\"" for k, v in a.items()))
    ts = o.storms(starts(rows, data, runs_, "bowl"))
    print(f"storm totals for the call: {len(ts)}, {len(p15.Draws([t.day for t in ts], n=1).blocks)} blocks, the Bowl's start over today's {sum(map(o.corrected, ts)) / sum(map(o.today, ts)):.2f}")


def invent(rows, truth, k, swing, times=1.):
    """{date: inches}: reports that are one more member of one level, spells of five days hanging together and, with `swing`, whole winters. Each date's report comes from the run six mornings before."""
    g, out = np.random.default_rng(k), {}
    lift, spell = np.exp(swing * g.standard_normal(len(WINTERS))), collections.defaultdict(g.standard_normal)
    for _, d, got, *_ in rows:
        day = d + dt.timedelta(days=6)
        z = .8 * spell[day.toordinal() // 5] + .6 * g.standard_normal()
        q = .5 * (1 + math.erf(z / 2 ** .5))
        out[day] = times * float(cl.quantiles([got[truth][f][4] for f in FAMS], [q])[0]) * lift[p15.winter(d) - WINTERS[0]]
    return out


def tried(job):
    """One truth of the trial: the words that came up."""
    data, runs_, tries, draws, truth, swing, times = job
    rows, got, start, tilt = runs(data, runs_), collections.Counter(), collections.Counter(), 0
    for k in range(tries):
        have = invent(rows, truth, k, swing, times)
        add_tilt(rows, have)
        got[judge(rows, have, "bowl", draws)[0]] += 1
        plain, bent = ([(t, y) for t in starts(rows, data, runs_, x) if (y := o.fell(have, t)) is not None] for x in ("bowl", "tilt"))
        tilt += keep_tilt(against([(a, b, y) for (a, y), (b, _) in zip(plain, bent)], draws))
        ts = [(t, y) for t, y in plain if (o.today(t) + o.corrected(t)) / 2 >= o.STORM]
        start[o.compare([t.day for t, _ in ts], [o.today(t) for t, _ in ts], [o.corrected(t) for t, _ in ts], [y for _, y in ts], n=draws)[0]] += 1
    say = lambda c: ", ".join(f"{w} {n}" for w, n in c.most_common())  # noqa: E731
    return f"reports like {NAMES[truth]} level{f' times {times}' if times != 1 else ''}, winters swinging {swing}: {say(got)}; the call, main reading alone: {say(start)}; tilt kept {tilt} (of {tries})"


def trial(data, runs_, tries=30, draws=300):
    """How often each reading comes up when the truth is known. The call's reading is the main one alone, without section 41's checks."""
    with ProcessPoolExecutor(4) as ex:
        for line in ex.map(tried, [(data, runs_, tries, draws, *x) for x in (("gauge", .15, 1), ("utah", .15, 1), ("bowl", 0, 1), ("bowl", .15, 1), ("bowl", .15, 1.12))]):
            print(line, flush=True)


def against(trios, n=o.DRAWS):
    """The plain step and the tilted one on storm totals both average 5"+ on: our_start.compare's numbers, plain first. trios: (plain, tilted, what fell)."""
    q = [(a, b, y) for a, b, y in trios if (o.corrected(a) + o.corrected(b)) / 2 >= o.STORM]
    return o.compare([a.day for a, _, _ in q], [o.corrected(a) for a, _, _ in q], [o.corrected(b) for _, b, _ in q], [y for *_, y in q], n=n)[1]


def single(data, have, up):
    """The European single run's first hours at Jackson, two winters: (its snow at today's factor over what fell, at the new one, days)."""
    ratio, snow, fell, n = {}, 0., 0., 0
    with gzip.open(data / "west-snow/ec_ratio.csv.gz", "rt") as h:
        for name, t, utah, *_ in csv.reader(h):
            if name == "Jackson Hole":
                ratio[dt.datetime.fromisoformat(t)] = float(utah)
    with gzip.open(data / "west-snow/resort_water.csv.gz", "rt") as h:
        for r in csv.reader(h):
            if r[0] == "Jackson Hole" and "" not in r:
                d = dt.date.fromisoformat(r[1])
                noon = dt.datetime.combine(d, dt.time(12))                         # the half days run from noon to noon, UTC: 5 am to 5 am there
                at = [ratio.get(noon - dt.timedelta(hours=6 * k)) for k in range(5)]
                if None in at or np.isnan(at).any() or d not in have or not in_season(d) or p15.winter(d) not in SINGLE:
                    continue
                snow += float(r[2]) * np.mean(at[2:]) + float(r[3]) * np.mean(at[:3])
                fell, n = fell + have[d], n + 1
    one = TODAY["European deterministic"]
    return snow * one / fell, snow * one * up / fell, n


def pct(v):
    return f"{100 * v:.0f}%"


def rng(r):
    return f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"


def range_rows(got, new, kinds=("possible", "likely")):
    L = []
    for view, (ws, res, dr) in got.items():
        for kind in kinds:
            r = {old: res[old] if kind == "possible" else both(ws, view, new, old, kind, dr=dr) for old in ("gauge", "utah")}
            (g, rg, b, rb, _, _), (u, ru, *_) = r["gauge"][0], r["utah"][0]
            ends = [x[kind + " ends"] for x in (r["gauge"][2], r["utah"][2], r["gauge"][3])]
            inside = [x[kind].mean() for x in (r["gauge"][2], r["utah"][2], r["gauge"][3])]
            bold = "**" * (kind == "possible")
            L.append(f"| {bold}{view[0].upper() + view[1:]}{bold} | {kind}, {pct(1 - cl.AIMS[kind][1])} | {pct(g)} ({rng(rg)}) | {pct(u)} ({rng(ru)}) | {pct(b)} ({rng(rb)}) | {r['gauge'][1]} ({rng(r['gauge'][0][5])}) | {r['utah'][1]} ({rng(r['utah'][0][5])}) | "
                     f"{' / '.join(pct(e[0]) for e in ends)} | {' / '.join(map(pct, inside))} | {' / '.join(f'{e[2]:.0f}' for e in ends)} | {len(ws)} / {len(dr.blocks)} |")
    return L


HEAD = ["| Mornings | Range, and the share that should beat its top | Today's | Utah's level | The Bowl's | The Bowl's against today's | Against Utah's | Reports under it, today's / Utah's / Bowl's | Inside it | Width, inches | Windows / blocks |", "|---|---|---|---|---|---|---|---|---|---|---|"]


def average_rows(rows, have, levels, by=None):
    """The averages beside what fell, for every window: {level: over what fell, reports above, miss}, and 12"+ in three mornings."""
    L = [f"| Mornings | Average over what fell, {' / '.join(NAMES[k] for k in levels)} | Reports above the average | Average miss | Members with {cl.BIG}\"+, and how often it came |", "|---|---|---|---|---|"]
    for view in cl.VIEWS:
        ws = windows([r for r in rows if by is None or p15.winter(r[1]) == by], have, view)
        v = [cl.read(ws, k) for k in levels]
        big = f"{' / '.join(pct(x['said'].mean()) for x in v)}, came {pct((v[0]['y'] >= cl.BIG).mean())}" if cl.VIEWS[view][1] == 3 else "–"
        L.append(f"| {view[0].upper() + view[1:]} | {' / '.join(f'''{x['total']:.2f}''' for x in v)} | {' / '.join(pct(x['over']) for x in v)} | {' / '.join(f'''{x['miss']:.2f}''' for x in v)}\" | {big} |")
    return L


def odds(rows, have, level, view="three mornings, first due 10 to 12", big=cl.BIG):
    """The share of members with that much snow against how often it came, for the page's note."""
    ws = all_windows(rows, have, view)
    r = {"said": np.array([np.mean([(x >= big).mean() for x in w[2][level].values()]) for w in ws]), "y": np.array([w[1] for w in ws])}
    L = [f"| Members with {big}\"+ in {view} | Windows | It came |", "|---|---|---|"]
    for a, b in ((0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, 1.01)):
        q = (r["said"] >= a) & (r["said"] < b)
        if q.any():
            L.append(f"| {pct(a)} to {pct(min(b, 1))}, average {pct(r['said'][q].mean())} | {q.sum()} | {pct((r['y'][q] >= big).mean())} |")
    return L + [f"| All | {len(ws)} | {pct((r['y'] >= big).mean())} |"]


def all_windows(rows, have, view):
    """windows() with no least amount."""
    held, cl.VIEWS[view] = cl.VIEWS[view], (*cl.VIEWS[view][:2], 0)
    try:
        return windows(rows, have, view)
    finally:
        cl.VIEWS[view] = held


def chosen(data, runs_):
    """(rows on the Bowl's clock, on the 5 am one, the Bowl's reports, steps, tilts, plain against tilted, windows the tilt reads worse on, the level both readings use)."""
    steps, have = made(data), o.reports(data)[HERE]
    rows, five = (runs(data, runs_, clock=c, steps=steps) for c in (HERE, "JHRV5"))
    fits = add_tilt(rows, have)
    for _, d, got, temp in five:                                                  # the 5 am clock takes the main clock's tilt
        b, k = fits[p15.winter(d)]
        got["tilt"] = {f: k * tilted(got["bowl"][f], temp[f], b) for f in FAMS}
    bent = against([(a, b, y) for a, b in zip(starts(rows, data, runs_, "bowl"), starts(rows, data, runs_, "tilt")) if (y := o.fell(have, a)) is not None])
    worse = [v for v in VIEWS for ws in [windows(rows, have, v)] if both(ws, v, "tilt", "bowl")[1] == "Worse"]
    return rows, five, have, steps, fits, bent, worse, "tilt" if keep_tilt(bent) and not worse else "bowl"


def score(data, runs_):
    rows, five, have, steps, fits, bent, worse, new = chosen(data, runs_)
    words, got, utah = judge(rows, have, new)
    start, reads = call(rows, five, data, runs_, have, new)
    L = ["# The 15-day chart at Jackson, raised to Rendezvous Bowl", "", "Rules: `research/PLAN.md` section 45. Script: `research/jackson_bowl.py`. European and American, six winters, each scored with a step made without it. In brackets: 95%.", "",
         f"The step up: {steps[None]:.2f} from all winters; without each of the six in turn " + ", ".join(f"{steps[w]:.2f}" for w in WINTERS) + ".",
         f"The tilt: {'kept' if new == 'tilt' else 'not kept'}. {100 * (1 - math.exp(fits[None][0])):.1f}% less snow a degree C warmer (by winter left out " + ", ".join(f"{100 * (1 - math.exp(fits[w][0])):.1f}" for w in WINTERS) + f"); storm totals miss by {bent['miss'][0]:.2f}\" plain and {bent['miss'][1]:.2f}\" tilted, "
         f"{100 * bent['gain']:.1f}% less ({100 * bent['r_gain'][0]:.1f} to {100 * bent['r_gain'][1]:.1f}), closer in {bent['closer']} of 6 winters" + (f"; its ranges read worse on {', '.join(worse)}" if worse else "") + ".", "",
         f"**The chart: {words}.** **Our call: {start}.** **So: {ask(words, start)}**", "", f"Beside: Utah's level {'beats' if utah else 'is not shown to beat'} today's by the same rule.", "", "## The ranges", "", *HEAD, *range_rows(got, new), "", "## The averages", "", *average_rows(rows, have, ("gauge", "utah", "bowl", "tilt")), "",
         "Whole runs by winter, reports over the top of the possible range and the average over what fell, " + " / ".join(NAMES[k] for k in ("gauge", "utah", new)) + ":", "", "| Winter | Over the top | Average over what fell |", "|---|---|---|"]
    for w in WINTERS:
        ws = windows([r for r in rows if p15.winter(r[1]) == w], have, WHOLE)
        v = [cl.read(ws, k) for k in ("gauge", "utah", new)]
        L.append(f"| {w}-{(w + 1) % 100} | {' / '.join(pct(x['possible over'].mean()) for x in v)} | {' / '.join(f'''{x['total']:.2f}''' for x in v)} |")
    L += ["", "Each model alone at the new level, possible range over the top / inside: " + "; ".join(f"{view}: " + ", ".join(f"{o.FAMS[f]} {pct(r['possible over'].mean())} / {pct(r['possible'].mean())}, average {r['total']:.2f} of what fell" for f in FAMS for r in [cl.read(got[view][0], new, (f,))]) for view in VIEWS) + ".", "",
          "## Our call's start", "", *o.HEAD, *(o.line(f"**{k}**" if i == 0 else k, r[1], r[0]) for i, (k, r) in enumerate(reads)), "", "## Beside, deciding nothing", ""]
    with open(data / "rendezvous-bowl/rb_daily.csv") as h:
        ray = {dt.date.fromisoformat(r["date"]): float(r["raymer_in"]) for r in csv.DictReader(h) if r["raymer_in"] != ""}
    top = {d: max(y, ray[d]) for d, y in have.items() if d in ray}
    for name, y in (("Raymer", ray), ("The higher of the Bowl and Raymer, which the resort's headline has matched", top)):
        L += [f"**{name}:**", "", *HEAD, *range_rows(judge(rows, y, new)[1], new, ("possible",)), "", *average_rows(rows, y, ("gauge", "utah", new)), ""]
    a, b, n = single(data, have, steps[None])
    L += [f"**The European single run,** first hours, two winters, {n} days: {a:.2f} of what fell at today's factor, {b:.2f} with the step. NCAR's copy of the run, 1 to 12% wetter than the map's, so it leans high.", "", "**The page's note on big storms,** at the new level:", "", *odds(rows, have, new), ""]
    return "\n".join(L)


def after(data, runs_):
    """Storm totals (section 41's) by the forecast temperature 400 m above the stake, beside what fell. Every level's totals are the same ones: all four average 5"+."""
    rows, _, have, *_ = chosen(data, runs_)
    each = {k: starts(rows, data, runs_, k) for k in ("gauge", "bowl", "tilt")}
    q = [(t, o.today(t), *map(o.corrected, x), y) for t, *x in zip(each["gauge"], *each.values()) if (y := o.fell(have, t)) is not None and np.mean([o.today(t), *map(o.corrected, x)]) >= o.STORM]
    temp, v = np.array([x[0].warm for x in q]), np.array([x[1:] for x in q])
    L = ["# Jackson by the storm's temperature (written after the result, no reading)", "", f"{', '.join(['our start today (Utah)', *(NAMES[k] for k in each)])}, in that order.", "",
         "| 400 m above the stake | Totals / blocks | Start over what fell | Reports above it | Average miss |", "|---|---|---|---|---|"]
    for a, b, name in ((-99, -13, "Under -13 C"), (-13, -11, "-13 to -11 C"), (-11, -9, "-11 to -9 C"), (-9, -7, "-9 to -7 C"), (-7, 99, "-7 C and warmer")):
        k = (temp >= a) & (temp < b)
        s, y = v[k, :-1], v[k, -1:]
        L.append(f"| {name} | {k.sum()} / {len(p15.Draws([x[0].day for x, z in zip(q, k) if z], n=1).blocks)} | {' / '.join(f'{x:.2f}' for x in s.sum(0) / y.sum())} | {' / '.join(map(pct, (y > s).mean(0)))} | {' / '.join(f'{x:.2f}' for x in np.abs(s - y).mean(0))}\" |")
    for k in ("gauge", "bowl"):
        L += ["", f"One morning's odds at {NAMES[k]} level:", "", *odds(rows, have, k, "one morning, 10 to 14", 3)]
    return "\n".join(L) + "\n"


def headline(data, runs_, reports):
    """Section 43's ranges beside the resort's own number: shares and counts only, never a day's. Mornings the file marks as estimated are left out."""
    with open(reports) as h:
        have = {dt.date.fromisoformat(r["date"]): float(r["snow_in"]) for r in csv.DictReader(h) if r["resort"] == "Jackson Hole" and r["snow_in"] not in ("", None) and str(r.get("estimated", "")).strip().lower() == "no"}
    _, rows, bowl, *_, new = chosen(data, runs_)
    both_ = [d for d in have if d in bowl and in_season(d) and p15.winter(d) in WINTERS]
    L = ["# The same beside the resort's headline", "", f"The new level is {NAMES[new]}. Reported mornings only. On the {len(both_)} mornings both have, the headline adds up to {sum(have[d] for d in both_) / sum(bowl[d] for d in both_):.2f} times the Bowl.", "", *HEAD]
    got = {}
    for view in ("one morning, 2 to 9", "one morning, 10 to 14", "three mornings, first due 3 to 7", "three mornings, first due 10 to 12"):
        ws = windows(rows, have, view)
        dr = cl.redraws(ws, view, o.DRAWS)
        got[view] = ws, {old: both(ws, view, new, old, dr=dr) for old in ("gauge", "utah")}, dr
    L += range_rows(got, new, ("possible",)) + ["", "| Mornings | Average over the headline, today's / Utah's / the Bowl's |", "|---|---|"]
    L += [f"| {view[0].upper() + view[1:]} | " + " / ".join(f"{cl.read(g[0], k)['total']:.2f}" for k in ("gauge", "utah", new)) + " |" for view, g in got.items()]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "step":
        show_step(pathlib.Path(a[1]))
    elif len(a) == 3 and a[0] in ("counts", "trial"):
        globals()[a[0]](*map(pathlib.Path, a[1:]))
    elif len(a) == 5 and a[0] in ("score", "after") and a[4] == "--reviewed":
        pathlib.Path(a[3]).write_text(globals()[a[0]](*map(pathlib.Path, a[1:3])))
    elif len(a) == 6 and a[0] == "headline" and a[5] == "--reviewed":
        pathlib.Path(a[4]).write_text(headline(*map(pathlib.Path, a[1:4])))
    else:
        sys.exit(__doc__)
