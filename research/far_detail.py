#!/usr/bin/env python3
"""Past the end of NBM in Colorado, can the box say more than "snowier" or "quieter than usual"? How much, the odds of a 6" morning, a range of inches from what past stretches brought, early or late. Rules, readings and limits: research/PLAN.md section 70. One-off, on section 67's code (far_words.py).

Usage:
    far_detail.py counts DATA                            how often each would be said: opens no report and no gauge
    far_detail.py tries  DATA                            how often each reading comes up on invented reports: opens no report and no gauge
    far_detail.py gauges DATA OUT.md --reviewed          the readings in water, at the public snow gauges near the mountains
    far_detail.py score  DATA REPORTS OUT.md --reviewed  the readings in inches, at the resorts' own reports, and the numbers the app would need
    far_detail.py app    PAGE.md OUT.json                those numbers, read off that page, for pipeline/app_far.py (far_detail.json); opens no report

DATA is a research-data checkout with colorado-chart/ and backtest/obs/. REPORTS is the private Colorado report file, read where it is and never copied; only totals, averages and shares leave. Needs numpy.
"""
import collections
import datetime as dt
import json
import pathlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import far_words as h  # noqa: E402

cc, o, p15, HOME, SIX, WORDS = h.cc, h.o, h.p15, h.HOME, h.SIX, h.WORDS
SPANS = {"mornings 10 to 14": (range(10, 12), range(12, 15)), "mornings 11 to 14": (range(11, 13), range(13, 15))}   # early part, late part; the first is read, the second is what is left when NBM ends on the 10th
MAIN = list(SPANS)[0]
MUCH = {"snowier": 1.5, "quieter": .5}                                            # "much snowier", "much quieter": of the models' own usual; picked on forecasts alone, about one run in ten each. Only "much quieter" is read: six winters can't show the other (`tries`: 4 of 60 when it is true)
LEAN = .4                                                                         # the early part's share of its usual less the late part's: "leans early" from here, "leans late" from the same below; picked on forecasts alone, about one run in five each
STEP, STEADY = 1.25, h.STEADY                                                     # what "much" must add to be worth saying; winters it must hold in
APART = h.APART
HALF, MOST = (25, 75), .5                                                         # the range said is the middle half; a winter with more than MOST of its stretches over it, or under it, ran off
BIG = {"inches of snow": 6., "inches of water": .5}
Case = collections.namedtuple("Case", "place day season word of lean y usual early early_usual late late_usual big")   # of: the run's snow over the models' usual; lean: early's share less late's; y: what was reported; big: a morning of 6" or more among them


# ---------- the cases ----------
def shares(fc, mornings):
    """far_words.against_usual on other mornings: {(place, issue date): share of the models' own usual}."""
    old, h.FAR = h.FAR, mornings
    try:
        return h.against_usual(fc)
    finally:
        h.FAR = old


def say(fc, span=MAIN):
    """{(place, issue date): (the share of usual over the whole span, early's less late's)}"""
    a, b = SPANS[span]
    whole, early, late = (shares(fc, m) for m in (range(a[0], b[-1] + 1), a, b))
    return {k: (v, early[k] - late[k]) for k, v in whole.items() if k in early and k in late}


def cases(said, have, big, span=MAIN):
    """Every run whose mornings all have a report."""
    (a, b), out = SPANS[span], []
    for c in HOME:
        u = cc.Usual(have[c])
        for (p, d), (of, lean) in sorted(said.items()):
            if p != c:
                continue
            e, l, ue, ul = u.total(d, a[0], a[-1]), u.total(d, b[0], b[-1]), u.usual(d, a[0], a[-1]), u.usual(d, b[0], b[-1])
            if not np.isnan(e + l + ue + ul):
                out.append(Case(c, d, p15.winter(d), h.word(of), of, lean, e + l, ue + ul, e, ue, l, ul, any(have[c][d + p15.D1 * m] >= big for m in range(a[0], b[-1] + 1))))
    return out


def col(rows, k):
    return np.array([getattr(r, k) for r in rows])


def own(rows, k="y"):
    """What fell, had that winter been a usual one at that mountain."""
    group = [(r.place, r.season) for r in rows]
    top, under = collections.Counter(), collections.Counter()
    for g, r in zip(group, rows):
        top[g] += r.y
        under[g] += r.usual
    return np.array([getattr(r, k) * under[g] / top[g] if top[g] else 0. for g, r in zip(group, rows)])


def alike(rows, weigh=True):
    """The size of a usual stretch at each row's mountain, so that the mountains weigh alike."""
    size = {c: np.mean([r.usual for r in rows if r.place == c]) if weigh else 1. for c in {r.place for r in rows}}
    return np.array([size[r.place] for r in rows])


def over(rows, top, n):
    """(ratio, its 95% range, winter by winter) of a/b over c/d. top: the four columns, a row each."""
    drawn, s = cc.redraw([r.day for r in rows], 5, n).sums(*top), col(rows, "season")
    with np.errstate(invalid="ignore", divide="ignore"):
        r = lambda v: float(np.divide(v[0], v[1]) / np.divide(v[2], v[3]))  # noqa: E731
        (_, a), (_, b), (_, c), (_, d) = drawn
        return r([x.sum() for x in top]), p15.span(a / b / (c / d)), {z: r([x[s == z].sum() for x in top]) for z in SIX}


def steady(by):
    return sum(v > 1 for v in by.values())


# ---------- 1. how much ----------
def much(rows, side, n, weigh=True):
    """Snow after "much snowier" over snow after a plain "snowier" (or after a plain "quieter" over "much quieter"), each winter's own level taken out."""
    here = [r for r in rows if r.word == side]
    if not here:
        return dict(r=np.nan, span=(np.nan, np.nan), by=dict.fromkeys(SIX, np.nan), n=0, share=np.nan, plain=np.nan)
    size = alike(rows, weigh)[[r.word == side for r in rows]]
    y, u, of = own(rows)[[r.word == side for r in rows]] / size, col(here, "usual") / size, col(here, "of")
    far = of >= MUCH[side] if side == "snowier" else of <= MUCH[side]
    hi, lo = (far, ~far) if side == "snowier" else (~far, far)
    r, span, by = over(here, (y * hi, u * hi, y * lo, u * lo), n)
    raw = col(here, "y") / size
    with np.errstate(invalid="ignore", divide="ignore"):
        return dict(r=r, span=span, by=by, n=int(far.sum()), share=float(raw[far].sum() / u[far].sum()), plain=float(raw[~far].sum() / u[~far].sum()))


def says_much(v):
    return "Worth a stronger word" if v["r"] >= STEP and v["span"][0] > 1 and v["share"] < v["plain"] else "Not shown"


# ---------- 2. the odds of a 6" morning ----------
def odds_table(rows):
    """({mountain: how often a stretch had one, any time}, {word: how many times that after it, the five together})"""
    base = {c: float(np.mean([r.big for r in rows if r.place == c])) for c in {r.place for r in rows}}
    up = {}
    for w in WORDS:
        k = [r for r in rows if r.word == w]
        up[w] = sum(r.big for r in k) / sum(base[r.place] for r in k) if k and sum(base[r.place] for r in k) else np.nan
    return base, up


def times(rows, draws):
    """How many times as often a stretch had one after "snowier" as after "quieter", set side by side inside each mountain's winter and then added up (the Mantel-Haenszel ratio), so a winter with many big days and many "snowier" runs can't pass for skill."""
    w, big, group = col(rows, "word"), col(rows, "big"), [(r.place, r.season) for r in rows]
    top = under = 0
    for g in sorted(set(group)):
        k = np.array([x == g for x in group])
        a, b = k & (w == WORDS[0]), k & (w == WORDS[2])
        (x, xx), (n, nn), (y, yy), (m, mm) = draws.sums(a & big, a, b & big, b)
        x, n, y, m = (np.append(q, p) for q, p in ((xx, x), (nn, n), (yy, y), (mm, m)))
        both_ = np.maximum(n + m, 1)
        top, under = top + x * m / both_, under + y * n / both_
    with np.errstate(invalid="ignore", divide="ignore"):
        r = top / under
    return float(r[-1]), p15.span(r[:-1])


def odds(rows, n):
    """The odds said after a word (the mountain's any-time odds times the word's step, both from the other five winters) against always saying the any-time odds: how much smaller the squared miss is, what was said and what came, and each winter."""
    said, base = np.zeros(len(rows)), np.zeros(len(rows))
    s, w, big, place = (col(rows, k) for k in ("season", "word", "big", "place"))
    for z in SIX:
        b, up = odds_table([r for r in rows if r.season != z])
        for i in np.flatnonzero(s == z):
            base[i] = b[place[i]]
            said[i] = min(1., b[place[i]] * up[w[i]])
    draws = cc.redraw([r.day for r in rows], 5, n)
    v, r = draws.ratio((said - big) ** 2, (base - big) ** 2)
    ratio, span = times(rows, draws)
    here = {c: [r for r in rows if r.place == c] for c in HOME}
    rate = lambda k: float(big[k].mean()) if k.any() else np.nan  # noqa: E731
    return dict(r=ratio, span=span, gain=1 - v, gain_span=(1 - r[1], 1 - r[0]), said={x: float(said[w == x].mean()) if (w == x).any() else np.nan for x in WORDS}, came={x: rate(w == x) for x in WORDS}, any=rate(w == w),
                by={z: (rate((s == z) & (w == WORDS[0])), rate((s == z) & (w == WORDS[2]))) for z in SIX},
                at={c: (rate(place == c), *((float(said[(place == c) & (w == x)].mean()) if ((place == c) & (w == x)).any() else np.nan, rate((place == c) & (w == x))) for x in WORDS)) for c in HOME},
                r_at={c: times(k, cc.redraw([r.day for r in k], 5, 1))[0] if k else np.nan for c, k in here.items()})


def says_odds(v):
    return "Say the odds" if v["r"] >= APART and v["span"][0] > 1 and v["gain"] > 0 and sum(a > b for a, b in v["by"].values()) >= STEADY else "Not shown"


# ---------- 3. the range ----------
def range_table(rows):
    """{word, "any time": the middle half of what came, as a share of the usual for the dates; the five together, each mountain weighing alike}"""
    x, w, place = col(rows, "y") / col(rows, "usual"), col(rows, "word"), col(rows, "place")
    out = {}
    for k in (*WORDS, "any time"):
        here = np.ones(len(rows), bool) if k == "any time" else w == k
        if not here.any():
            out[k] = (np.nan, np.nan)
            continue
        weight = np.array([1 / (place[here] == p).sum() for p in place[here]])
        at = np.argsort(x[here], kind="stable")
        c = np.cumsum(weight[at]) / weight.sum()
        out[k] = tuple(float(x[here][at][min(np.searchsorted(c, q / 100 - 1e-9), len(at) - 1)]) for q in HALF)
    return out


def ranges(rows, n, whole=True):
    """The range said after a word (its middle half in the other five winters, times the usual for the dates, in whole inches as the page would show it) against always saying the any-time one: a range's cost is its width and four times what fell outside it."""
    s, w, y, u, size = (*(col(rows, k) for k in ("season", "word", "y", "usual")), alike(rows))
    ends = {k: np.zeros((len(rows), 2)) for k in ("word", "any")}
    for z in SIX:
        t = range_table([r for r in rows if r.season != z])
        for i in np.flatnonzero(s == z):
            ends["word"][i], ends["any"][i] = np.array(t[w[i]]) * u[i], np.array(t["any time"]) * u[i]
    if whole:
        ends = {k: np.floor(v + .5) for k, v in ends.items()}
    cost = {k: ((v[:, 1] - v[:, 0]) + 4 * np.maximum(v[:, 0] - y, 0) + 4 * np.maximum(y - v[:, 1], 0)) / size for k, v in ends.items()}
    v, r = cc.redraw([r.day for r in rows], 5, n).ratio(cost["word"], cost["any"])
    lo, hi = ends["word"].T
    inside, above, under = (y >= lo) & (y <= hi), y > hi, y < lo
    share = lambda x, k: float(x[k].mean()) if k.any() else np.nan  # noqa: E731
    return dict(gain=1 - v, span=(1 - r[1], 1 - r[0]), inside={k: share(inside, w == k) for k in WORDS}, all=float(inside.mean()), above=float(above.mean()), under=float(under.mean()),
                by={z: (share(above, s == z), share(inside, s == z), share(under, s == z)) for z in SIX},
                at={c: tuple(share(x, col(rows, "place") == c) for x in (above, inside, under)) for c in HOME},
                ends={c: {k: tuple(float(np.mean(e[(w == k) & (col(rows, "place") == c)])) if ((w == k) & (col(rows, "place") == c)).any() else np.nan for e in (lo, hi)) for k in WORDS} for c in HOME})


def says_range(v):
    good = v["span"][0] > 0 and v["all"] >= .4 and all(x >= 1 / 3 for x in v["inside"].values())
    return ("Say the range" if sum(max(a, c) <= MOST for a, _, c in v["by"].values()) >= STEADY else "Runs off by whole winters") if good else "Not shown"


# ---------- 4. early or late ----------
def when(rows, n, weigh=True):
    """The early mornings' snow over the late ones', each of its usual: after "leans early" over after "leans late". A winter's level is in both parts, so it can't pass for skill."""
    size, lean = alike(rows, weigh), col(rows, "lean")
    e, l, ue, ul = (col(rows, k) / size for k in ("early", "late", "early_usual", "late_usual"))
    a, b = lean >= LEAN, lean <= -LEAN
    s = col(rows, "season")
    parts = [e * a, ue * a, l * a, ul * a, e * b, ue * b, l * b, ul * b]
    draws = cc.redraw([r.day for r in rows], 5, n).sums(*parts)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = lambda v: np.divide(v[0], v[1]) / np.divide(v[2], v[3])  # noqa: E731
        got = [x.sum() for x in parts]
        by = {z: [x[s == z].sum() for x in parts] for z in SIX}
        more = e / ue > l / ul
        return dict(r=float(q(got[:4]) / q(got[4:])), span=p15.span(q([x[1] for x in draws[:4]]) / q([x[1] for x in draws[4:]])), early=float(q(got[:4])), late=float(q(got[4:])), by={z: float(q(v[:4]) / q(v[4:])) for z, v in by.items()},
                    n=(int(a.sum()), int(b.sum())), right=(float(more[a].mean()), float((~more)[b].mean())) if a.any() and b.any() else (np.nan, np.nan), any=float(more.mean()))


def says_when(v):
    return "Say early or late" if v["r"] >= APART and v["span"][0] > 1 and v["early"] > 1 > v["late"] and steady(v["by"]) >= STEADY else "Not shown"


# ---------- all four ----------
def there(rows, n=1):
    """{detail: {mountain: whether it points the right way there}}, for the details that passed for the five."""
    out, od, ra = collections.defaultdict(dict), odds(rows, n), ranges(rows, n)
    for c in HOME:
        here = [r for r in rows if r.place == c]
        out["much quieter"][c] = much(here, "quieter", n)["r"] > 1
        out["odds"][c] = od["r_at"][c] > 1                                        # "none" is no
        out["range"][c] = ra["at"][c][1] >= .4 and max(ra["at"][c][0], ra["at"][c][2]) <= .4
        out["when"][c] = when(here, n)["r"] > 1
    return out


def short(v):
    """{detail: whether it points the right way for the five}, on the shorter span the box covers when NBM ends on the 10th; v: that span's readings()[0]."""
    return {"much quieter": v["much quieter"]["r"] > 1, "odds": v["odds"]["r"] > 1, "range": v["range"]["all"] >= .4, "when": v["when"]["r"] > 1}


def readings(rows, n=p15.DRAWS, whole=True):
    out = {f"much {k}": much(rows, k, n) for k in MUCH} | {"odds": odds(rows, n), "range": ranges(rows, n, whole), "when": when(rows, n)}
    return out, {"much quieter": says_much(out["much quieter"]), "odds": says_odds(out["odds"]), "range": says_range(out["range"]), "when": says_when(out["when"])}


# ---------- forecasts only ----------
def counts(data):
    fc = cc.load(data)
    print("forecasts only: no report and no gauge is opened")
    for span in SPANS:
        said = say(fc, span)
        of, lean = (np.array(v) for v in zip(*said.values()))
        ds = sorted({d for _, d in said})
        flips = [(np.sign(said[c, d][1]) * (abs(said[c, d][1]) >= LEAN), np.sign(said[c, d + p15.D1][1]) * (abs(said[c, d + p15.D1][1]) >= LEAN)) for c, d in said if (c, d + p15.D1) in said]
        print(f"{span}: {len(ds)} runs; " + ", ".join(f"{k} {v:.0%}" for k, v in (("much snowier", (of >= 1.5).mean()), ("snowier", ((of >= 1.25) & (of < 1.5)).mean()), ("about usual", ((of > .75) & (of < 1.25)).mean()),
              ("quieter", ((of > .5) & (of <= .75)).mean()), ("much quieter", (of <= .5).mean()), ("leans early", (lean >= LEAN).mean()), ("leans late", (lean <= -LEAN).mean())))
              + f"; early and late go together at {np.corrcoef(*zip(*both(fc, span)))[0, 1]:.2f}; from one day's run to the next early turns to late, or back, {np.mean([a * b < 0 for a, b in flips]):.1%}")


def both(fc, span):
    a, b = (shares(fc, m) for m in SPANS[span])
    return [(a[k], b[k]) for k in a if k in b]


TURNED = "that know how much and not when"


def turned(said, g):
    """The runs' early and late, turned about or not by the toss of a coin for each ten days of runs: how much is still known, when isn't."""
    toss = collections.defaultdict(lambda: 1 - 2 * int(g.integers(2)))
    return {(c, d): (of, lean * toss[p15.winter(d), (d - dt.date(p15.winter(d), 11, 14)).days // 10]) for (c, d), (of, lean) in said.items()}


def tried(job):
    data, kind, seeds, draws = job
    fc, got = cc.load(data), collections.defaultdict(collections.Counter)
    said = say(fc)
    for k in seeds:
        g = np.random.default_rng(k)
        have = cc.invented(fc, g, () if kind == TURNED else h.KINDS[kind](k))
        if h.SWING in kind:
            have = {c: {d: v * up[p15.winter(d)] for d, v in days.items()} for c, days in have.items() for up in [dict(zip(SIX, g.uniform(.6, 1.4, len(SIX))))]}
        for name, w in readings(cases(turned(said, g) if kind == TURNED else said, have, 6.), draws)[1].items():
            got[name].update([w])
    return kind, dict(got)


def tries(data, k=60, draws=400):
    total, kinds = collections.defaultdict(collections.Counter), [x for x in h.KINDS if "one mountain" not in x] + [TURNED]
    with ProcessPoolExecutor(4) as ex:
        for kind, got in ex.map(tried, [(data, kind, range(i, k, 4), draws) for kind in kinds for i in range(4)]):
            for name, v in got.items():
                total[kind, name] += v
    for (kind, name), v in total.items():
        print(f"forecasts {kind}: {name}, {k} tries: " + ", ".join(f"{w} {n}" for w, n in sorted(v.items())), flush=True)


# ---------- the results page ----------
pct = h.pct
two = lambda v: "none" if np.isnan(v) else f"{v:.2f}"  # noqa: E731
rng = lambda r: f"{two(r[0])} to {two(r[1])}"  # noqa: E731


def page(fc, have, unit, words=True):
    """words: the readings' words. The gauges get none (section 70)."""
    whole, head = unit == "inches of snow", " | ".join(f"{s}-{(s + 1) % 100}" for s in SIX)
    big = f"{BIG[unit]:g}\"" + ("" if whole else " of water")
    L = [f"# More detail past the end of NBM in Colorado, in {unit}", "", "Rules: `research/PLAN.md` section 70. Script: `research/far_detail.py`. Totals, averages and shares only; no report is listed. Brackets: 95%." + ("" if words else " **The gauges give no word: numbers to look at only.**")]
    for span in SPANS:
        rows = cases(say(fc, span), have, BIG[unit], span)
        v, w = readings(rows, whole=whole)
        tell = lambda k: f"**{w[k]}.** " if words and span == MAIN else ""  # noqa: E731,B023
        a, b, od, ra, wh = (v[k] for k in ("much snowier", "much quieter", "odds", "range", "when"))
        L += ["", f"## {span[0].upper() + span[1:]}{'' if span == MAIN else ' (beside, no reading)'}", "", f"{len(rows)} stretches, {len({(r.season, (r.day - dt.date(r.season, 11, 14)).days // 10) for r in rows})} ten-day blocks.", "",
              f"**1. How much.** {tell('much quieter')}After \"much quieter\" {pct(b['share'])} ({b['n']}), after a plain \"quieter\" {pct(b['plain'])}: {two(b['r'])} times as much after the plain one ({rng(b['span'])}), each winter's level taken out. "
              f"Beside, no reading: after \"much snowier\" {pct(a['share'])} ({a['n']}), after a plain \"snowier\" {pct(a['plain'])}: {two(a['r'])} times ({rng(a['span'])}).", "",
              f"**2. The odds of a morning of {big} or more.** {tell('odds')}{two(od['r'])} times as often after \"snowier\" as after \"quieter\" ({rng(od['span'])}), side by side inside each winter. Squared miss {pct(od['gain'])} smaller than always saying the any-time odds ({pct(od['gain_span'][0])} to {pct(od['gain_span'][1])}). Said / came: " + ", ".join(f"after \"{k}\" {pct(od['said'][k])} / {pct(od['came'][k])}" for k in WORDS) + f"; any time {pct(od['any'])}.", "",
              "| Mountain, said / came | Any time | " + " | ".join(f"After \"{k}\"" for k in WORDS) + " | Times as often, inside each winter |", "|---|---|---|---|---|---|"]
        L += [f"| {HOME[c]} | " + pct(od["at"][c][0]) + " | " + " | ".join(f"{pct(a)} / {pct(b)}" for a, b in od["at"][c][1:]) + f" | {two(od['r_at'][c])} |" for c in HOME]
        L += ["", f"**3. The middle half, in {unit}.** {tell('range')}Cost {pct(ra['gain'])} smaller than the any-time range's ({pct(ra['span'][0])} to {pct(ra['span'][1])}). It holds {pct(ra['all'])} (" + ", ".join(f"after \"{k}\" {pct(x)}" for k, x in ra["inside"].items()) + f"), over it {pct(ra['above'])}, under it {pct(ra['under'])}.", "",
              "| Mountain, the range said on average | " + " | ".join(f"After \"{k}\"" for k in WORDS) + " | Over it / inside / under |", "|---|---|---|---|---|"]
        L += [f"| {HOME[c]} | " + " | ".join(f"{x[0]:.{1 if whole else 2}f} to {x[1]:.{1 if whole else 2}f}" for x in ra["ends"][c].values()) + " | " + " / ".join(map(pct, ra["at"][c])) + " |" for c in HOME]
        L += ["", f"**4. Early or late.** {tell('when')}Early snow over late, each of its usual: {two(wh['early'])} after \"leans early\" ({wh['n'][0]}), {two(wh['late'])} after \"leans late\" ({wh['n'][1]}): {two(wh['r'])} times ({rng(wh['span'])}). The early mornings did better {pct(wh['right'][0])} of the time after \"leans early\", {pct(1 - wh['right'][1])} after \"leans late\", {pct(wh['any'])} always.", "",
              f"| Winter by winter, the five together | {head} |", "|---|" + "---|" * len(SIX)]
        L += [f"| {name} | " + " | ".join(f(x["by"][s]) for s in SIX) + " |" for name, x, f in (("Much snowier over snowier", a, two), ("Quieter over much quieter", b, two), (f"{big} morning after \"snowier\" / after \"quieter\"", od, lambda q: " / ".join(map(pct, q))),
              ("Over the range / inside / under", ra, lambda q: " / ".join(map(pct, q))), ("Early or late", wh, two))]
        L += ["", "| Each mountain | Much snowier over snowier | Quieter over much quieter | Early or late |", "|---|---|---|---|"]
        for c in HOME:
            here = [r for r in rows if r.place == c]
            L.append(f"| {HOME[c]} | " + " | ".join(f"{two(x['r'])} ({rng(x['span'])})" for x in (much(here, "snowier", 1000), much(here, "quieter", 1000), when(here, 1000))) + " |")
        if words:
            name = {"much quieter": "\"Much quieter\"", "odds": "The odds", "range": "The range", "when": "Early or late"}
            if span == MAIN:
                right = there(rows)
                L += ["", "**Where a detail that passed is left out:** " + ("; ".join(f"{name[k]}: " + (", ".join(HOME[c] for c in HOME if not right[k][c]) or "nowhere") for k in name if w[k] not in ("Not shown", "Runs off by whole winters")) or "none passed") + "."]
            else:
                L += ["", "**Points the same way on these mornings:** " + "; ".join(f"{name[k]}: {'yes' if x else 'no'}" for k, x in short(v).items()) + "."]
            base, up = odds_table(rows)
            t = range_table(rows)
            L += ["", "**For the app, all six winters:** any-time odds " + ", ".join(f"{c} {base[c]:.3f}" for c in HOME) + "; times " + ", ".join(f"{two(up[k])} after \"{k}\"" for k in WORDS) + "; middle half of the usual " + ", ".join(f"{rng(x)} ({k})" for k, x in t.items()) + "."]
    if words:
        at = [dt.date(2026, 12, 1) + dt.timedelta(10) * i for i in range(13)]
        L += ["", "**The usual snow of one morning by date,** 30 days either side, all six winters: for the app's range.", "", "| | " + " | ".join(f"{d:%b} {d.day}" for d in at) + " |", "|---|" + "---|" * len(at)]
        for c in HOME:
            u = cc.Usual(have[c])
            k = [(d - dt.date(2026, 10, 1)).days for d in at]
            L.append(f"| {HOME[c]} | " + " | ".join(f"{np.nanmean(u.at[:, i - 30:i + 31]):.2f}" for i in k) + " |")
    return "\n".join(L) + "\n"


def app(text):
    """What the app needs, read off a `score` page. "from": by the stretch's first morning, {"any": {place: any-time odds of a 6" morning}, "step": {word: times that}, "half": {word: the range's ends, of the usual}, "held": {word: the share it held}}; "usual": {place: a usual morning's inches on Dec 1, Dec 11 ... Mar 31}."""
    code, out = {n: c for c, n in HOME.items()}, {"from": {}, "usual": {}}
    for a, part in zip(SPANS.values(), re.split(r"^## Mornings .*$", text, flags=re.M)[1:], strict=True):
        odds_, step, half = re.search(r"\*\*For the app, all six winters:\*\* (.*)", part).group(1).split("; ")
        held = re.search(r"It holds \d+% \(([^)]*)\)", part).group(1)
        out["from"][str(a[0][0])] = {"any": {c: float(re.search(rf"\b{c} ([\d.]+)", odds_).group(1)) for c in HOME}, "step": {w: float(re.search(rf'([\d.]+) after "{w}"', step).group(1)) for w in WORDS},
                                     "half": {w: [float(x) for x in re.search(rf"([\d.]+) to ([\d.]+) \({w}\)", half).groups()] for w in WORDS}, "held": {w: int(re.search(rf'after "{w}" (\d+)%', held).group(1)) / 100 for w in WORDS}}
    for line in text.split("**The usual snow of one morning by date,**")[1].strip().splitlines()[4:]:
        name, *v = (x.strip() for x in line.strip("| ").split("|"))
        out["usual"][code[name]] = [float(x) for x in v]
    return out


def main(argv):
    if len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 3 and argv[0] == "app":
        pathlib.Path(argv[2]).write_text(json.dumps(app(pathlib.Path(argv[1]).read_text()), separators=(",", ":")) + "\n")
    elif len(argv) == 4 and argv[0] == "gauges" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        pathlib.Path(argv[2]).write_text(page(cc.load(data), cc.gauges(data), "inches of water", words=False))
    elif len(argv) == 5 and argv[0] == "score" and argv[4] == "--reviewed":
        pathlib.Path(argv[3]).write_text(page(cc.load(pathlib.Path(argv[1])), cc.reports(argv[2]), "inches of snow"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
