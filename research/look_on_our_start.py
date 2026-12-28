#!/usr/bin/env python3
"""Do past storms that looked alike, or where a storm's center goes by, bring our own start at Alta closer 4 to 7 mornings out? Rules: research/PLAN.md section 73. No number of ours comes from here.

Usage (DATA: a checkout of research-data with past-storms/, storm-ski/, our-start/, ensembles/daily/, backtest/obs/, chase-bar/reforecast/):
    look_on_our_start.py counts DATA                the starts, how the older winters' stand-in was fitted, how many storms; no snow report is opened (gauge water is, for the chart's own factors)
    look_on_our_start.py trial  DATA                what the test can see, on made-up reports
    look_on_our_start.py score  DATA --reviewed     the one read

A run of date r covers the four report mornings r+4 to r+7, as in past_storms.py. Tests: pipeline/test_look_on_our_start.py.
"""
import collections
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import big_odds as bo  # noqa: E402
import how_far_south as south  # noqa: E402
import our_start as o  # noqa: E402
import past_storms as past  # noqa: E402
import regrade as rg  # noqa: E402

FIRST, N = 4, 4                                                   # first report morning, mornings in the total
STORM = 12                                                        # inches: our own start at this or more
NORTH = 39                                                        # section 61's line, on the forecast's own average map
RECENT = 2020
SHARES = np.round(np.arange(0, 1.01, .05), 2)                     # how much of what the matches say is taken
TIMES = np.round(np.arange(.5, 1.301, .05), 2)                    # what the start of a storm centered north is multiplied by
BASE = np.round(np.arange(.6, 1.601, .02), 2)                     # one factor an era for every storm, so a gain isn't just a start that runs high or low
GAIN = .03                                                        # of the average miss on the storms a correction can move: about a third of an inch
DRAWS, SEED, RANGE = 10_000, 20261227, 97.5
Case = collections.namedtuple("Case", "day winter start size north lat")


# ---------- the starts ----------
def recent(data):
    """{run date: inches} of section 51's newest version (the 15-day chart's middle, Utah's in warm storms) on the four mornings, winters 2020-21 to 2025-26."""
    keep, o.WINDOWS = o.WINDOWS, {N: (FIRST,)}
    try:
        return {r.day: rg.m14(r) for r in rg.gather(data)["CLN"]}
    finally:
        o.WINDOWS = keep


def fields(x, place="CLN"):
    """(member, 6 h) of one run at a place: inches of water, 700 mb temperature C and wind m/s in the middle of each step."""
    i, mid = list(past.PTS).index(place), np.array(past.WET) - 3
    t, u, v = (np.array([np.interp(mid, past.AIR, m) for m in x[k][:, :, i]]) for k in "tuv")
    return x["p"][:, :, i] / 25.4, t, np.hypot(u, v)


def ratio_fit(data, runs, place="CLN"):
    """(a, b, c): Utah's published ratio as section 46 rebuilt it on the older winters' heights, from the 700 mb temperature and wind saved for the matches; and how close the two are, on the dates both have. Weighed by water."""
    a, b, c = o.RATIO["ecmwf", place]
    rows, mid = [], np.array(past.WET) - 3
    for w in sorted({past.ski.winter(d) for d in runs if past.ski.winter(d) < RECENT}):
        for (at_place, d), v in bo.temps(data / "our-start/older", w).items():
            if at_place == place and d in runs:
                p, t, wind = fields(runs[d], place)
                at = lambda z: np.array([np.interp(mid, bo.HOURS, m) for m in z])          # noqa: E731
                rows.append(np.stack([p, t, wind, np.clip(a + b * at(v["t"]) + c * at(v["wind"]), 2, 35)], -1).reshape(-1, 4))
    p, t, wind, r = np.concatenate(rows).T
    k = np.sqrt(p)
    fit = np.linalg.lstsq(np.stack([k, k * t, k * wind], 1), k * r, rcond=None)[0]
    off = fit[0] + fit[1] * t + fit[2] * wind - r
    return fit, {"runs": len(rows), "off": float(np.sqrt((p * off ** 2).sum() / p.sum())), "spread": float(np.sqrt((p * (r - (p * r).sum() / p.sum()) ** 2).sum() / p.sum()))}


def rebuilt(x, fit):
    """The average member's four-morning inches at that ratio, before any level."""
    p, t, wind = fields(x)
    return float((p * np.clip(fit[0] + fit[1] * t + fit[2] * wind, 2, 35)).sum(1).mean())


def lifts(made, now, north):
    """(the level for storms not centered north, the one for those that are): what brings the stand-in to our start, on the recent winters' forecasts. One flat level would leave the older winters' starts high on northern storms,
    where ours already comes down, and the lead would then look new when it isn't."""
    return tuple(float(now[q].sum() / made[q].sum()) for q in (~north, north))


def starts(data, runs, north, air):
    """({run date: our start}, what is worth printing). Older winters: five American members, brought to our level by `lifts`."""
    now, (fit, how) = recent(data), ratio_fit(data, runs)
    days = [d for d in runs if past.ski.winter(d) < RECENT or d in now]
    made, ours, up = np.array([rebuilt(runs[d], fit) for d in days]), np.array([now.get(d, np.nan) for d in days]), np.array([north[d] for d in days])
    seen = ~np.isnan(ours)
    k = lifts(made[seen], ours[seen], up[seen])
    stand = made * np.where(up, k[1], k[0])
    big = seen & (np.nan_to_num(ours) + stand >= 2 * STORM)          # by both, so that neither picks the storms
    t = np.array([air[d] for d in days])
    warm, over = t >= np.percentile(t[big], 200 / 3), lambda q: float(stand[q].sum() / ours[q].sum())
    how |= {"lift": k, "same": float(np.corrcoef(ours[seen], stand[seen])[0, 1]), "apart": float(np.mean(abs(stand - ours)[big] / ours[big])),
            "over": {"north": over(big & up), "the rest": over(big & ~up), "the warmest third": over(big & warm), "the others": over(big & ~warm)}}
    return {d: float(a if q else b) for d, a, b, q in zip(days, ours, stand, seen)}, how


def cases(data):
    """(Cases, {run date: look}, what `starts` says). Every run with a start; the matches are drawn from these."""
    runs = dict(past.saved(data / "past-storms"))
    looks = past.load(data / "past-storms")["CLN"]
    lat = {d: south.center(runs[d]["z"])[0] for d in looks}
    ours, how = starts(data, {d: runs[d] for d in looks}, {d: v >= NORTH for d, v in lat.items()}, {d: warmth(x) for d, x in looks.items()})
    return [Case(d, past.ski.winter(d), s, looks[d]["size"], lat[d] >= NORTH, lat[d]) for d, s in sorted(ours.items())], {d: looks[d] for d in ours}, how


def warmth(look):
    """700 mb temperature while it snows, its two halves by their snow."""
    return float(np.average(look["temperature"], weights=(1 - look["timing"] + 1e-6, look["timing"] + 1e-6)))


def pairs(every, looks, ok):
    """[(storm, all past storms that size, the ten matches)] for each run in ok with our start at STORM or more."""
    return [(c, *past.closest(looks, looks[c.day], c.winter, ok)[:2]) for c in every if c.day in ok and c.start >= STORM and c.size > 0]


# ---------- the two corrections ----------
def say(found, start, fell):
    """What the matches brought for each inch our start gave them, over the same for all storms that size. 1: nothing to add."""
    per = lambda q: (sum(fell[d] for d in q) + 1) / (sum(start[d] for d in q) + 1)          # noqa: E731          an inch on both sides, so ten dry ones can't make it 0
    return np.array([per(near) / per(pool) for _, pool, near in found])


def fitted(y, x, winters, eras, grid):
    """Each storm's number with everything fitted on the other winters: (the base factor alone; base and correction fitted together; our start times that correction and no base, which is what would go live; {winter: grid value};
    (the grid value on all winters, {recent or not: (the base with it, without)})). x: (our start, (grid, storm) multipliers); one row of them is all ones."""
    start, x = x
    out, alone, live, chosen, none = np.empty(len(y)), np.empty(len(y)), np.empty(len(y)), {}, int(np.argmax((x == 1).all(1)))
    miss = np.abs(BASE[:, None, None] * start * x - y)                    # base, grid, storm
    part = {(w, e): miss[:, :, q].sum(2) for w in set(winters) for e in set(eras) if (q := (winters == w) & (eras == e)).any()}
    for w in sorted(set(winters)):
        here = winters == w
        by = {e: sum(v for (k, f), v in part.items() if f == e and k != w) for e in set(eras)}
        g = int(np.argmin(sum(v.min(0) for v in by.values())))
        chosen[int(w)] = float(grid[g])
        base = lambda k: np.select([eras == e for e in by], [BASE[int(np.argmin(v[:, k]))] for v in by.values()])          # noqa: E731,B023
        alone[here], out[here], live[here] = (base(none) * start)[here], (base(g) * start * x[g])[here], (start * x[g])[here]
    whole = {e: sum(v for (_, f), v in part.items() if f == e) for e in set(eras)}
    g = int(np.argmin(sum(v.min(0) for v in whole.values())))
    return alone, out, live, chosen, (float(grid[g]), {bool(e): (float(BASE[int(np.argmin(v[:, g]))]), float(BASE[int(np.argmin(v[:, none]))])) for e, v in whole.items()})


def told(y, start, more, less):
    return y[more].sum() / start[more].sum() / (y[less].sum() / start[less].sum())


def ranged(y, start, winters, eras, more, less, n=DRAWS):
    """(told, its range with whole winters redrawn), each era's start first brought to its own level."""
    ws, level = sorted(set(winters)), np.select([eras == e for e in set(eras)], [y[eras == e].sum() / start[eras == e].sum() for e in set(eras)]) * start
    s = np.array([[v[(winters == w) & q].sum() for w in ws] for v, q in ((y, more), (level, more), (y, less), (level, less))])
    t = s[:, np.random.default_rng(SEED).integers(0, len(ws), (n, len(ws)))].sum(2)
    return float(told(y, level, more, less)), tuple(float(v) for v in np.percentile(t[0] / t[1] / (t[2] / t[3]), ((100 - RANGE) / 2, (100 + RANGE) / 2)))


def reading(y, start, alone, new, live, winters, eras, more, less, moved, n=DRAWS):
    """The parts of a reading and its word. told: what fell over our start on the storms in `more`, over the same in `less` (each era's start first brought to its own level), with its range, whole winters redrawn;
    gain: how much smaller the average miss is on the storms the correction can move, every number fitted without its winter; and on the recent winters, where the start is really ours: told there, and the gain of what would go live."""
    ws, now = sorted(set(winters)), eras.astype(bool)
    a, b, (more_told, r) = np.abs(alone - y), np.abs(new - y), ranged(y, start, winters, eras, more, less, n)
    s = np.array([[v[(winters == w) & moved].sum() for w in ws] for v in (a, b)])
    q = [k for k, w in enumerate(ws) if (moved & (winters == w)).any()]
    ahead, gain = sum(s[1][k] < s[0][k] for k in q), 1 - s[1].sum() / s[0].sum()
    ours, applied = told(y, start, more & now, less & now), 1 - np.abs(live - y)[moved & now].sum() / np.abs(start - y)[moved & now].sum()
    word = "Not shown" if r[0] <= 1 else "Tells more" if gain >= GAIN and ahead > len(q) / 2 and ours > 1 and applied > 0 else "Tells more, too little to use"
    return {"word": word, "told": more_told, "range": r, "gain": float(gain), "miss": (float(a[moved].mean()), float(b[moved].mean())), "ahead": ahead, "winters": len(q), "runs": int(moved.sum()),
            "ours": float(ours), "applied": float(applied)}


def both(found, start, fell, n=DRAWS):
    """{name: (reading, what was chosen each winter, the number on all of them, each storm's two numbers, told against the raw size)} for the look and the center."""
    y, s, w, size = (np.array(v, float) for v in ([fell[c.day] for c, *_ in found], [c.start for c, *_ in found], [c.winter for c, *_ in found], [c.size for c, *_ in found]))
    era, north, x, out = w >= RECENT, np.array([c.north for c, *_ in found]), say(found, start, fell), {}
    lo, hi = np.percentile(x, (100 / 3, 200 / 3))
    for name, grid, by, more, less, moved in (("look", SHARES, x ** SHARES[:, None], x >= hi, x <= lo, x > 0), ("center", TIMES, np.where(north, TIMES[:, None], 1.), ~north, north, north)):
        a, b, live, chosen, whole = fitted(y, (s, by), w, era, grid)
        out[name] = reading(y, s, a, b, live, w, era, more, less, moved, n), chosen, whole, (a, b), ranged(y, size, w, era, more, less, n)
    return out


# ---------- the pages ----------
def storms(days):
    return south.storms(days)


def counts(data):
    every, looks, how = cases(data)
    print(f"{len(every)} runs, {len({c.winter for c in every})} winters. Utah's ratio from 700 mb, on {how['runs']} older runs: off by {how['off']:.2f}, its own spread {how['spread']:.2f}. "
          f"The older winters' stand-in on the recent ones: level {how['lift'][0]:.2f}, {how['lift'][1]:.2f} with a northern center; correlation with our start {how['same']:.2f}, {how['apart']:.0%} apart on storms of {STORM}\"+ by the two together; "
          "over our start " + ", ".join(f"{k} {v:.2f}" for k, v in how["over"].items()))
    for name, q in (("older", [c for c in every if c.winter < RECENT]), ("recent", [c for c in every if c.winter >= RECENT])):
        big = [c for c in q if c.start >= STORM]
        print(f"  {name}: {len(q)} runs, {len(big)} with our start at {STORM}\"+ ({storms([c.day for c in big])} storms, {len({c.winter for c in big})} winters), start {np.mean([c.start for c in big]):.1f}\" on average; "
              f"center at {NORTH}N or north {sum(c.north for c in big)} runs, {storms([c.day for c in big if c.north])} storms, start over model size {np.mean([c.start / c.size for c in big if c.north]):.2f} against {np.mean([c.start / c.size for c in big if not c.north]):.2f}")


def trial(data, tries=200):
    """Made-up reports on the real starts: what came = the start, times a storm's own luck, winters swinging a little, and a part that goes with the look or the center."""
    every, looks, _ = cases(data)
    start, days = {c.day: c.start for c in every}, [c.day for c in every]
    f = np.array([[looks[d]["temperature"].mean(), looks[d]["wind"][:, 1].mean()] for d in days])
    f = ((f - f.mean(0)) / f.std(0)).sum(1)
    f, north = (f - f.mean()) / f.std(), np.array([c.north for c in every])
    found, ws = pairs(every, looks, set(days)), [c.winter for c in every]
    for name, tilt, cut in (("nothing", 0, 1), ("10% a step of the look", .1, 1), ("20%", .2, 1), ("30%", .3, 1), ("north ones bring 0.85", 0, .85), ("0.75", 0, .75), ("0.65", 0, .65), ("only the stand-in is off: older north ones bring 0.85", 0, -.85)):
        got = {k: collections.Counter() for k in ("look", "center")}
        for k in range(tries):
            g = np.random.default_rng(100 + k)
            luck, swing, y = {}, {w: g.normal() * .15 for w in set(ws)}, {}
            for i, (d, w) in enumerate(zip(days, ws)):
                e = np.mean([luck.setdefault(d + j * past.D1, g.normal()) for j in range(FIRST, FIRST + N)]) * 2
                y[d] = max(0., start[d] * float(np.exp(.6 * e - .1 + swing[w] + tilt * f[i])) * (abs(cut) if north[i] and (cut > 0 or w < RECENT) else 1))
            for q, (r, *_) in both(found, start, y, n=1000).items():
                got[q][r["word"]] += 1
        print(f"{name}: the look {dict(got['look'])}; the center {dict(got['center'])}", flush=True)


def score(data):
    every, looks, _ = cases(data)
    came = past.came(data, {"CLN": looks})["CLN"]
    fell = {d: float(sum(v[0])) for d, v in came.items() if v[0] is not None}
    start = {c.day: c.start for c in every}
    found = pairs(every, looks, set(fell))
    y, w = np.array([fell[c.day] for c, *_ in found]), np.array([c.winter for c, *_ in found])
    print(f"{len(found)} runs, {storms([c.day for c, *_ in found])} storms, {len(set(w))} winters; our start {np.mean([c.start for c, *_ in found]):.1f}\", fell {y.mean():.1f}\"\n")
    print("| | Told: fell over start, more over less | 97.5% range | Runs it can move | Average miss there, start alone | With it | Gain | Winters ahead | |\n|---|---|---|---|---|---|---|---|---|")
    res, after = both(found, start, fell), []
    for name, k in (("Past storms that looked alike: top third over bottom third", "look"), (f"Center: south of {NORTH}N over the rest", "center")):
        r = res[k][0]
        shown = res[k]
        print(f"| {name} | {r['told']:.2f} | {r['range'][0]:.2f} to {r['range'][1]:.2f} | {r['runs']} | {r['miss'][0]:.2f}\" | {r['miss'][1]:.2f}\" | {r['gain']:+.1%} | {r['ahead']} of {r['winters']} | {r['word']} |")
        after.append(f"- {name}: on the recent winters alone, where the start is ours, told {r['ours']:.2f} and our start times the chosen number misses by {r['applied']:.1%} less. On all winters the number is {shown[2][0]}; the base with it and without, "
                     + ", ".join(f"{'recent' if e else 'older'} {a:.2f} and {b:.2f}" for e, (a, b) in shown[2][1].items()) + f". Told against the model's raw size, the same storms: {shown[4][0]:.2f}, {shown[4][1][0]:.2f} to {shown[4][1][1]:.2f}")
    print("\n" + "\n".join(after))
    print("\nChosen, winter by winter: the look", dict(collections.Counter(res["look"][1].values())), "; the center", dict(collections.Counter(res["center"][1].values())))
    print("\nBeside it, no reading")
    s, lat, x = np.array([c.start for c, *_ in found]), np.array([c.lat for c, *_ in found]), say(found, start, fell)
    for era, q in (("older winters", w < RECENT), ("recent winters", w >= RECENT)):
        print(f"- {era}: {q.sum()} runs, fell over start {y[q].sum() / s[q].sum():.2f}; " + "; ".join(f"the {k} {1 - np.abs(b - y)[q].sum() / np.abs(a - y)[q].sum():+.1%}" for k, (*_, (a, b), _) in res.items()))
    s = np.select([w < RECENT, w >= RECENT], [y[q].sum() / s[q].sum() for q in (w < RECENT, w >= RECENT)]) * s
    print("- below, each group of winters' start is first brought to its own level")
    for a, b in zip(south.BANDS, south.BANDS[1:]):
        q = (lat >= a) & (lat < b)
        if q.any():
            print(f"- forecast center {a} to {b}N: {q.sum()} runs, {storms([c.day for (c, *_), k in zip(found, q) if k])} storms, start {s[q].mean():.1f}\", fell {y[q].mean():.1f}\", fell over start {y[q].sum() / s[q].sum():.2f}")
    for a, b in ((0, .85), (.85, 1.15), (1.15, 9)):
        q = (x >= a) & (x < b)
        if q.any():
            print(f"- the matches said {a} to {b} times, {x[q].mean():.2f} on average: {q.sum()} runs, {storms([c.day for (c, *_), k in zip(found, q) if k])} storms, start {s[q].mean():.1f}\", fell over start {y[q].sum() / s[q].sum():.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ("counts", "trial"):
        globals()[a[0]](pathlib.Path(a[1]))
    elif len(a) >= 2 and a[0] == "score":
        if a[2:] != ["--reviewed"]:
            sys.exit("The rules (research/PLAN.md section 73) are reviewed before any result is read: add --reviewed once they are.")
        score(pathlib.Path(a[1]))
    else:
        sys.exit(__doc__)
