#!/usr/bin/env python3
"""Do our own snow ranges at Alta and Jackson leave the top too low, starting where our call starts?
Rules, readings and limits: research/PLAN.md section 43. One-off, on section 41's code and data (our_start.py).

Usage:
    our_range.py counts DATA RUNS            how many calls, how wide the ranges, and what we logged beside the rule: opens no report
    our_range.py trial  DATA RUNS            how often each reading comes up on invented reports: opens no report
    our_range.py score  DATA RUNS OUT.md --reviewed

DATA is a research-data checkout: our-start/, ensembles/daily/, backtest/obs/, rendezvous-bowl/. RUNS is a runs-<season> checkout with utah/<name>-fam.
"""
import collections
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import band_score as bs  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

AIM, NEAR = .10, (.05, .15)                                                       # what an 80% range leaves past each end, and how far off counts
WINTERS = 4                                                                       # of six, on the same side of the aim
FLAT = .5, 1.7                                                                    # our habit before the rule, section 16
RAISES = np.round(np.arange(1, 2.501, .05), 2)                                    # what the top may be multiplied by
COLD = -11                                                                        # C, 400 m above the stake

Call = collections.namedtuple("Call", "day first n season warm ml lo hi y")       # ml, lo, hi: the most likely and its range in whole inches, as a brief writes them; y: what fell


def by_rule(ml, first):
    return bs.start_shares(ml, first)


def flat(ml, first):
    return FLAT if ml >= bs.START_MIN else None


def calls(ts, have, shares=by_rule):
    """The totals a call would have put a range on: the most likely is our start, 6"+, the first report 4 to 8 mornings out (the rule goes to 9, the data to 8). have None leaves what fell out."""
    out = []
    for t in ts:
        ml = bs.half_up(o.today(t))
        s = shares(ml, t.first)
        y = 0 if have is None else o.fell(have, t)
        if s and y is not None and by_rule(ml, t.first):
            out.append(Call(t.day, t.first, t.n, t.season, t.warm, ml, bs.half_up(ml * s[0]), bs.half_up(ml * s[1]), y))
    return out


def raised(c, k):
    """The same call with its top k times as high, worked from the rule's own share so it is rounded once."""
    return c._replace(hi=bs.half_up(c.ml * by_rule(c.ml, c.first)[1] * k))


def past(cs):
    """(over the top, under the bottom), one flag a call. A report on an end is inside."""
    return np.array([c.y > c.hi for c in cs], float), np.array([c.y < c.lo for c in cs], float)


def verdict(share, r, winters, end="top"):
    """share: reports past an end, r its 95% range, winters: each winter's share."""
    far, short = ("Too low", "Too high") if end == "top" else ("Too high", "Too low")
    if share >= NEAR[1] and r[0] > AIM and sum(w > AIM for w in winters) >= WINTERS:
        return far
    if share <= NEAR[0] and r[1] < AIM and sum(w < AIM for w in winters) >= WINTERS:
        return short
    return "About right" if NEAR[0] <= r[0] and r[1] <= NEAR[1] else "Not settled"


def read(cs, dr):
    """{end: (share, 95% range, reading, {winter: share})}"""
    out, one, s = {}, np.ones(len(cs)), np.array([c.season for c in cs])
    for end, v in zip(("top", "bottom"), past(cs)):
        by = {int(w): v[s == w].mean() for w in sorted(set(s))}
        share, r = dr.ratio(v, one)
        out[end] = share, r, verdict(share, r, by.values(), end), by
    return out


def draws(cs, n=o.DRAWS):
    return p15.Draws([c.day for c in cs], n=n, seed=o.SEED)


def cost(cs):
    """The interval score over the most likely, one a call: the width, plus ten times any miss past an end (section 16). Lower is better."""
    return np.array([(c.hi - c.lo + 10 * max(c.lo - c.y, c.y - c.hi, 0)) / c.ml for c in cs])


def fit(cs):
    """The smallest raise of the top that leaves a tenth or less of these reports over it."""
    return next((float(k) for k in RAISES if past([raised(c, k) for c in cs])[0].mean() <= AIM), float(RAISES[-1]))


def left_out(cs):
    """(each call with the raise made on the other winters, {winter: that raise})"""
    ks = {s: fit([c for c in cs if c.season != s]) for s in sorted({c.season for c in cs})}
    return [raised(c, ks[c.season]) for c in cs], ks


def works(new, cs):
    """Does the raise hold on winters it was not made on? Its share over the top within 5 points of the aim, and a score no worse than the rule's."""
    over = past(new)[0].mean()
    return NEAR[0] <= over <= NEAR[1] and cost(new).mean() <= cost(cs).mean()


def odds(cs):
    """{line: (calls that show it, the average chance they state, how often it came)}: playbook/method.md section 4's odds, made from the range."""
    got = collections.defaultdict(list)
    for c in cs:
        if bs.na_reason(c.lo, c.ml, c.hi) is None:
            for line, p in bs.lines(c.lo, c.ml, c.hi):
                got[line].append((p, c.y >= line))
    return {k: (len(v), *np.mean(v, axis=0)) for k, v in sorted(got.items())}


def views(cs):
    """{name: which calls}, set from the forecasts alone."""
    v = {k: np.array([getattr(c, k) for c in cs]) for k in ("first", "ml", "n", "warm")}
    late = np.array([c.day + dt.timedelta(days=c.first) >= dt.date(c.season + 1, 1, 1) for c in cs])
    return {"first due 4 to 6 mornings out": v["first"] <= 6, "7 or 8 out": v["first"] >= 7, "most likely 6 to 11\"": v["ml"] < 12, "12\" and up": v["ml"] >= 12, "two mornings": v["n"] == 2, "three mornings": v["n"] == 3,
            "before January 1": ~late, "from January 1": late, f"colder than {COLD} C": v["warm"] < COLD, f"{COLD} to {o.WARM} C": (v["warm"] >= COLD) & (v["warm"] < o.WARM), f"{o.WARM} C and warmer": v["warm"] >= o.WARM}


def rows(data, runs):
    level, _ = o.utah_level(data, runs)
    fc, factors = o.load(data, p15.OLD + p15.NEW), o.water_factors(data)
    return {c: o.totals(fc, level, factors, c) for c in o.PLACES}


def logged(path):
    """[(site, date, days to the first report, most likely, low, high, the rule's low, the rule's high)] of our own calls the rule covers, from the forecast log. No report."""
    with open(path) as h:
        rd, out = csv.DictReader(line for line in h if not line.startswith("#")), []
        for r in rd:
            if r["site"] not in o.PLACES or r["source"].split("/")[0] != "system" or not all(r[k] for k in ("snow_from", "snow_lo", "snow_ml", "snow_hi")):
                continue
            first, (lo, ml, hi) = (dt.date.fromisoformat(r["snow_from"]) - dt.date.fromisoformat(r["issued"])).days, (float(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))
            s = by_rule(ml, first)
            if s:
                out.append((r["site"], r["issued"], first, ml, lo, hi, bs.half_up(ml * s[0]), bs.half_up(ml * s[1])))
    return out


def counts(data, runs):
    for c, ts in rows(data, runs).items():
        cs = calls(ts, None)
        ml = np.array([x.ml for x in cs])
        print(f"{o.PLACES[c]}: {len(cs)} calls, {len(draws(cs, 1).blocks)} ten-day blocks, most likely {np.median(ml):.0f}\" in the middle; the rule's range averages {np.mean([x.lo for x in cs]):.1f} to {np.mean([x.hi for x in cs]):.1f}\" "
              f"around {ml.mean():.1f}\"; " + "; ".join(f"{k} {q.sum()}" for k, q in views(cs).items()))
    for r in logged(HERE.parent / "live/forecasts.csv"):
        print("logged {} {}, {} mornings out: most likely {:g}, {:g} to {:g}; the rule {} to {}".format(*r))


def trial(data, runs, tries=100, n=400):
    """Invented reports on the real calls, a set share of them really over the top: how often each reading comes up. Spells of five days hang together; `swing` is how much whole winters move besides."""
    for c, ts in rows(data, runs).items():
        cs = calls(ts, None)
        dr = draws(cs, n)
        _, spell = np.unique([x.day.toordinal() // 5 for x in cs], return_inverse=True)
        _, winter = np.unique([x.season for x in cs], return_inverse=True)
        one = np.ones(len(cs))
        for swing in (0, .4):
            for true in (.03, .10, .15, .20, .25):
                got = collections.Counter()
                for k in range(tries):
                    g = np.random.default_rng(k)
                    z = swing * g.standard_normal(6)[winter] + (1 - swing ** 2) ** .5 * (.8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(cs)))
                    v = (z > bs.NormalDist().inv_cdf(1 - true)) * 1.
                    share, r = dr.ratio(v, one)
                    got[verdict(share, r, [v[winter == w].mean() for w in range(6)])] += 1
                print(f"{o.PLACES[c]}, winters swing {swing}, {100 * true:.0f}% really over the top: " + ", ".join(f"{w} {m}" for w, m in got.most_common()), flush=True)


def score(data, runs):
    have, pc = o.reports(data), p15.pc
    rg = lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731
    L = ["# Our own ranges at Alta and Jackson", "", "Rules: `research/PLAN.md` section 43. Script: `research/our_range.py`. Bold is the reading for a place, the rest is beside it. Brackets are 95% intervals. The aim is 10% past each end.", ""]
    for c, ts in rows(data, runs).items():
        cs = calls(ts, have[c])
        L += [f"## {o.PLACES[c]}", "", "| | Reports over the top | Reading | Under the bottom | Reading | Inside | Above the most likely | Average range | Calls / blocks |", "|---|---|---|---|---|---|---|---|---|"]

        def line(name, q, bold=""):
            dr = draws(q)
            v, y = read(q, dr), np.array([x.y for x in q])
            t, b = v["top"], v["bottom"]
            L.append(f"| {bold}{name}{bold} | {pc(t[0])} ({rg(t[1])}) | {bold}{t[2]}{bold} | {pc(b[0])} ({rg(b[1])}) | {b[2]} | {pc(1 - t[0] - b[0])} | {pc((y > np.array([x.ml for x in q])).mean())} | "
                     f"{np.mean([x.lo for x in q]):.1f} to {np.mean([x.hi for x in q]):.1f}\", {np.mean([x.ml for x in q]):.1f}\" most likely | {len(q)} / {len(dr.blocks)} |")
            return v
        main = line("The rule's range, first due 4 to 8 mornings out", cs, "**")
        for name, q in views(cs).items():
            if q.any():
                line(name[0].upper() + name[1:], [x for x, k in zip(cs, q) if k])
        old = calls(ts, have[c], flat)
        line(f"The same calls at our habit before the rule, {FLAT[0]:g} to {FLAT[1]:g} times", old)
        new, ks = left_out(cs)
        line("The top raised, each winter's raise made on the other five", new)
        L += ["", "By winter, over the top / under the bottom: " + "; ".join(f"{s}-{(s + 1) % 100} {pc(main['top'][3][s])} / {pc(main['bottom'][3][s])}" for s in main["top"][3]) + ".", "",
              f"The raise: {fit(cs):.2f} on all six winters; made without a winter, " + ", ".join(f"{s}-{(s + 1) % 100} {k:.2f}" for s, k in ks.items()) + f". Score (lower is better): the rule {cost(cs).mean():.2f}, raised {cost(new).mean():.2f}, our old habit {cost(old).mean():.2f}. "
              + ("**It works.**" if works(new, cs) else "**It does not work.**") + ("" if main["top"][2] == "Too low" else " Not asked for: the top doesn't read too low."), "",
              "Odds as a brief states them, said / came:", "", "| Line | The rule's range | Raised |", "|---|---|---|"]
        a, b = odds(cs), odds(new)
        L += [f"| {k:g}\"+ | " + " | ".join(f"{pc(x[k][1])} / {pc(x[k][2])} ({x[k][0]} calls)" if k in x else "–" for x in (a, b)) + " |" for k in sorted({*a, *b})]
        L += ["", "Likely band (the aim is 25% over it): " + pc(np.mean([x.y > bs.band(x.lo, x.ml, x.hi)[1] for x in cs if x.lo])) + " over; raised " + pc(np.mean([x.y > bs.band(x.lo, x.ml, x.hi)[1] for x in new if x.lo])) + ".", ""]
    return "\n".join(L)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] in ("counts", "trial"):
        globals()[a[0]](*map(pathlib.Path, a[1:]))
    elif len(a) == 5 and a[0] == "score" and a[4] == "--reviewed":
        pathlib.Path(a[3]).write_text(score(*map(pathlib.Path, a[1:3])))
    else:
        sys.exit(__doc__)
