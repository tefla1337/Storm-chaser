#!/usr/bin/env python3
"""Do our own snow ranges at Alta and Jackson leave the top too low, starting where our call starts?
Rules, readings and limits: research/PLAN.md section 44. One-off, on section 41's code and data (our_start.py).

Usage:
    our_range.py counts DATA RUNS            how many calls, how wide the ranges, and what we logged beside the rule: opens no report
    our_range.py trial  DATA RUNS            how often each reading comes up on invented reports: opens no report
    our_range.py score  DATA RUNS OUT.md --reviewed
    our_range.py after  DATA RUNS OUT.md --reviewed   written after the result, no reading: how far the odds run short, and by the storm's temperature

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


def moved(c, k):
    """The same call with its most likely k times as high, and the range the rule gives that."""
    ml = bs.half_up(c.ml * k)
    lo, hi = by_rule(ml, c.first)
    return c._replace(ml=ml, lo=bs.half_up(ml * lo), hi=bs.half_up(ml * hi))


def past(cs):
    """(over the top, under the bottom), one flag a call. A report on an end is inside."""
    return np.array([c.y > c.hi for c in cs], float), np.array([c.y < c.lo for c in cs], float)


def verdict(share, r, winters):
    """The top. share: reports over it, r its 95% range, winters: each winter's share."""
    if share >= NEAR[1] and r[0] > AIM and sum(w > AIM for w in winters) >= WINTERS:
        return "Too low"
    if share <= NEAR[0] and r[1] < AIM and sum(w < AIM for w in winters) >= WINTERS:
        return "Too high"
    return "About right" if NEAR[0] <= r[0] and r[1] <= NEAR[1] else "Not settled"


def above(cs):
    """Reports over the most likely, one flag a call; half is right, a little less with ties."""
    return np.array([c.y > c.ml for c in cs], float)


def read(cs, dr):
    """{"top", "bottom", "middle": (share past it, 95% range, {winter: share})}"""
    s = np.array([c.season for c in cs])
    return {k: (*dr.ratio(v, np.ones(len(cs))), {int(w): v[s == w].mean() for w in sorted(set(s))}) for k, v in zip(("top", "bottom", "middle"), (*past(cs), above(cs)))}


def draws(cs, n=o.DRAWS):
    return p15.Draws([c.day for c in cs], n=n, seed=o.SEED)


def cost(cs, base):
    """The interval score, one a call: the width, plus ten times any miss past an end (section 16), over the most likely of the same call in `base`, so every set of ranges compared shares one divisor. Lower is better."""
    return np.array([(c.hi - c.lo + 10 * max(c.lo - c.y, c.y - c.hi, 0)) / b.ml for c, b in zip(cs, base, strict=True)])


HOW = {"top": (raised, lambda cs: past(cs)[0].mean() <= AIM), "middle": (moved, lambda cs: above(cs).mean() <= .5)}      # what is raised, and when it is enough


def fit(cs, what="top"):
    """The smallest raise that leaves a tenth or less of these reports over the top, or half or less over the most likely; 2.5 if none does."""
    by, enough = HOW[what]
    return next((float(k) for k in RAISES if enough([by(c, k) for c in cs])), float(RAISES[-1]))


def left_out(cs, what="top"):
    """(each call with the raise made on the other winters, {winter: that raise})"""
    ks = {s: fit([c for c in cs if c.season != s], what) for s in sorted({c.season for c in cs})}
    return [HOW[what][0](c, ks[c.season]) for c in cs], ks


def works(new, cs):
    """Does the raise hold on winters it was not made on? Its share over the top within 5 points of the aim, and a score no worse than the rule's."""
    over = past(new)[0].mean()
    return NEAR[0] <= over <= NEAR[1] and cost(new, cs).mean() <= cost(cs, cs).mean()


def odds(cs, others):
    """[(line, calls, how often it came, the average chance stated by cs, by others)] on the same calls, the lines a brief shows for cs; then the lines only `others` show, with no chance for cs.
    playbook/method.md section 4's odds, made from the range."""
    got = collections.defaultdict(list)
    for a, b in zip(cs, others):
        if bs.na_reason(a.lo, a.ml, a.hi) or bs.na_reason(b.lo, b.ml, b.hi):
            continue
        now = dict(bs.lines(a.lo, a.ml, a.hi))
        for line in sorted({*now, *dict(bs.lines(b.lo, b.ml, b.hi))}):
            got[line not in now, line].append((a.y >= line, now.get(line, np.nan), bs.chance(line, b.lo, b.ml, b.hi)))
    return [(line, len(v), *np.mean(v, axis=0)) for (_, line), v in sorted(got.items())]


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
    rg = lambda v: f"{pc(v[0])} ({100 * v[1][0]:.0f} to {100 * v[1][1]:.0f})"  # noqa: E731
    yr = lambda s: f"{s}-{(s + 1) % 100}"  # noqa: E731
    L = ["# Our own ranges at Alta and Jackson", "", "Rules: `research/PLAN.md` section 44. Script: `research/our_range.py`. Brackets are 95% intervals. Right is 10% over the top, about 10% under the bottom (less, with low ends near 0), half over the most likely.", ""]
    for c, ts in rows(data, runs).items():
        cs = calls(ts, have[c])
        L += [f"## {o.PLACES[c]}", "", "| | Over the top | Under the bottom | Over the most likely | Average range | Calls / blocks |", "|---|---|---|---|---|---|"]

        def line(name, q):
            dr = draws(q)
            v = read(q, dr)
            L.append(f"| {name} | {rg(v['top'])} | {rg(v['bottom'])} | {rg(v['middle'])} | {np.mean([x.lo for x in q]):.1f} to {np.mean([x.hi for x in q]):.1f}\", {np.mean([x.ml for x in q]):.1f}\" most likely | {len(q)} / {len(dr.blocks)} |")
            return v
        main = line("**The rule's range, first due 4 to 8 mornings out**", cs)
        for name, q in views(cs).items():
            if q.any():
                line(name[0].upper() + name[1:], [x for x, k in zip(cs, q) if k])
        old, (top, ks), (mid, ms) = calls(ts, have[c], flat), left_out(cs), left_out(cs, "middle")
        line(f"The same calls at our habit before the rule, {FLAT[0]:g} to {FLAT[1]:g} times", old)
        line("The top raised, each winter's raise made on the other five", top)
        line("The most likely raised instead, the same way, with the rule's range around it", mid)
        t, m = main["top"], main["middle"]
        word = verdict(t[0], t[1], t[2].values())
        L += ["", f"**The top: {word}. The most likely: {'reads low' if m[1][0] > .5 else 'not shown low'}.**", "", "By winter, over the top / over the most likely: " + "; ".join(f"{yr(s)} {pc(t[2][s])} / {pc(m[2][s])}" for s in t[2]) + ".", "",
              f"The raise of the top: {fit(cs):.2f} on all six winters; made without a winter, " + ", ".join(f"{yr(s)} {k:.2f}" for s, k in ks.items()) + ". " + ("**It works.**" if works(top, cs) else "**It does not work.**") + ("" if word == "Too low" else " Not asked for: the top doesn't read too low."), "",
              f"The raise of the most likely that puts half over it: {fit(cs, 'middle'):.2f}; made without a winter, " + ", ".join(f"{yr(s)} {k:.2f}" for s, k in ms.items()) + ".", "",
              "| | Score, lower is better | Average miss of the most likely | Over the likely band (25% is right) |", "|---|---|---|---|"]
        L += [f"| {n} | {cost(q, cs).mean():.2f} | {np.mean([abs(x.y - x.ml) for x in q]):.2f}\" | {pc(np.mean([x.y > bs.band(x.lo, x.ml, x.hi)[1] for x in q if x.lo]))} |" for n, q in (("The rule", cs), ("Our old habit", old), ("Top raised", top), ("Most likely raised", mid))]
        L += ["", "Odds as a brief states them:", "", "| Line | Calls | Came | Said, the rule | Said, top raised |", "|---|---|---|---|---|"]
        L += [f"| {k:g}\"+{'' if np.isfinite(a) else ', only shown once the top is raised'} | {n} | {pc(came)} | {pc(a)} | {pc(b)} |" for k, n, came, a, b in odds(cs, top)]
        L += [""]
    return "\n".join(L)


def after(data, runs):
    have, pc = o.reports(data), p15.pc
    L = ["# Our odds, said and came", "", "Script: `research/our_range.py after`, written after section 44's result; it carries no reading. The rule's range, first due 4 to 8 mornings out. Brackets are 95% intervals.", "",
         "| | Calls / blocks | Most likely over what fell | 12\"+, said / came | Came less said | 18\"+ | Came less said |", "|---|---|---|---|---|---|---|"]
    for c, ts in rows(data, runs).items():
        cs = calls(ts, have[c])
        part = views(cs)
        for name in ("all", *list(part)[-3:]):
            q = cs if name == "all" else [x for x, k in zip(cs, part[name]) if k]
            dr, cells = draws(q), []
            for line in bs.LINES[1:]:
                p = np.array([dict(bs.lines(x.lo, x.ml, x.hi)).get(line, np.nan) for x in q])
                on, came = np.isfinite(p) * 1., np.array([x.y >= line for x in q], float)
                (n, _), (said, _), (did, _) = dr.sums(on, np.nan_to_num(p), came * on)
                gap, r = dr.ratio(came * on - np.nan_to_num(p), on)
                cells += [f"{pc(said / n)} / {pc(did / n)}", f"{100 * gap:+.0f} points ({100 * r[0]:.0f} to {100 * r[1]:.0f})"]
            L.append(f"| {o.PLACES[c]}, {name} | {len(q)} / {len(dr.blocks)} | {sum(x.ml for x in q) / sum(x.y for x in q):.2f} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] in ("counts", "trial"):
        globals()[a[0]](*map(pathlib.Path, a[1:]))
    elif len(a) == 5 and a[0] in ("score", "after") and a[4] == "--reviewed":
        pathlib.Path(a[3]).write_text(globals()[a[0]](*map(pathlib.Path, a[1:3])))
    else:
        sys.exit(__doc__)
