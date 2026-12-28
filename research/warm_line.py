#!/usr/bin/env python3
"""Does reading a storm's temperature right mend the warm storms at Alta?
Rules, readings and limits: research/PLAN.md section 75. On section 51's versions and storms (regrade.py: m14, m21) and section 46's older winters (big_odds.py).

Usage:
    warm_line.py counts DATA                      the temperature read back beside the model's own, how far our number moves from one run to the next, the older winters' calls: opens no report
    warm_line.py trial  DATA                      how often each reading comes up on invented reports: opens no report
    warm_line.py run    DATA OUT.md --reviewed    the readings (for research-data our-start/warm-line.md), printed too

DATA is a research-data checkout: our-start/ with older/, ensembles/daily/, backtest/obs/, rendezvous-bowl/, chase-bar/reforecast/.
"""
import collections
import datetime as dt
import multiprocessing
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_radar as ar  # noqa: E402
import band_score as bs  # noqa: E402
import big_odds as bo  # noqa: E402
import our_start as o  # noqa: E402
import regrade as rg  # noqa: E402

NEAR = -9, -5                                                                     # C 400 m above the stake, the model's own: a storm near the line
STEADIER = .20                                                                    # fade in place of m21: how much less it has to move from one run to the next before its miss is looked at at all
BANDS = (-99, -13), (-13, -11), (-11, -9), (-9, -7), (-7, -5), (-5, 99)
PUT, KEEP = "Put to Aybars", "Not put forward"
HOLDS, NOT = "Older warm storms came in nearer today's start", "Older warm storms came in no nearer today's start"
PARTS = {"January 1 to April 10": True, "November and December": False}           # the tenth's months, and those before them


def fade(r):
    """m21, but the chart's share of the number goes in a straight line from all of it at -8 C to none at -6 C, the rest being m13's, so a storm near the line can't jump. Not a version in regrade.py: it fell at reading 2."""
    x = rg.chart_or_why(r._replace(read=-10.))                                    # the chart's middle whatever the temperature, or why there is none
    if x is None or isinstance(x, str):
        return rg.m13(r)
    share = min(max((-6 - round(r.crest, 1)) / 2, 0), 1)
    return share * x + (1 - share) * rg.m13(r)


NUMBER = {"m14": rg.m14, "m21": rg.m21, "fade": fade}


def near(r):
    return NEAR[0] <= r.warm <= NEAR[1]


# ---------- from one run to the next ----------
def a_day_apart(rows):
    """[(a total, the same mornings from the run a day later)] where the first is a storm by section 51's floor."""
    at = {(r.day, r.first, r.n): r for r in rows}
    return [(r, b) for r in rg.stormy(rows) if (b := at.get((r.day + dt.timedelta(days=1), r.first - 1, r.n)))]


def moves(ps, name):
    """How far a version's number moves between the two runs of each pair, inches, up or down."""
    f = NUMBER[name]
    return np.array([abs(f(b) - f(a)) for a, b in ps])


def crossed(ps, name):
    """Does the pair change sides of the warm line? Only m14 and m21 have one."""
    c = (lambda r: r.read) if name == "m14" else (lambda r: r.crest)
    return np.array([(round(c(a), 1) >= rg.WARM) != (round(c(b), 1) >= rg.WARM) for a, b in ps])


def steadier(ps):
    """(how much smaller fade's 90th percentile move is than m21's, both), over the pairs with either run near the line."""
    a, b = (np.percentile(moves([p for p in ps if near(p[0]) or near(p[1])], n), 90) for n in ("m21", "fade"))
    return 1 - b / a, (a, b)


# ---------- the older winters ----------
def level(data):
    """What the older winters' inches are multiplied by (section 46), with Utah's own level as section 51 wrote it down, so nothing of this winter is opened."""
    return bo.old_levels(data, None, rg.LEVEL)


def old_calls(data):
    """The older winters' calls at Alta, 6\"+ to start from, without reports."""
    return bo.asked(bo.older(data, data / "our-start/older", level(data))["CLN"])


def five(data):
    """The recent winters' calls made as the older ones are: from the American's first five members, their temperature too."""
    up, fc, out = level(data)["CLN"] / ar.TRIM["CLN"], o.load(data, rg.SEASONS), []
    for f, c, d in sorted(fc):
        if (f, c) != ("gefs", "CLN") or ("ecmwf", c, d) not in fc:
            continue
        part = {w: v[:, bo.FIVE].mean(1) for w, v in fc[f, c, d].items()}
        for n, firsts in o.WINDOWS.items():
            for m in (m for m in firsts if m >= bo.MORNINGS[0]):
                snow, wet, heat = (float(part[w][m - o.MORNINGS[0]:m - o.MORNINGS[0] + n].sum()) for w in ("chart", "water", "warm"))
                t = o.Total(c, d, m, n, o.p15.winter(d), dict.fromkeys(o.FAMS, up * snow), {}, 0., heat / wet if wet > 0 else np.nan)
                out.append(bo.Call(c, d, m, n, t.season, t.warm, up * snow, o.today(t), np.nan, None))
    return bo.asked(out)


def tenth(c):
    """Is the first morning in the tenth's months?"""
    return (1, 1) <= rg.due(c) <= (4, 10)


def shares(rows, calls):
    """{the tenth's months or not: (today's start, the chart's middle) over the five members' start}, inches over inches, in the recent winters' warm calls. From forecasts alone. Five members of the American put more in a warm storm than
    the two whole ensembles do, so on the older winters today's start needs a stand-in as much as the chart does. One pair for each part of the winter, since the tenth is in one of the numbers there."""
    at, out = {(r.day, r.first, r.n): r for r in rows}, {}
    for t in PARTS.values():
        q = [(c, at[c.day, c.first, c.n]) for c in calls if c.warm >= rg.WARM and tenth(c) == t]
        out[t] = tuple(sum(f(r) for _, r in q) / sum(c.now for c, _ in q) for f in (rg.m13, lambda r: r.chart))
    return out


def sides(calls, share):
    """[(call, the stand-in for today's start, the one for the chart's)] of the warm ones."""
    return [(c, *(c.now * x for x in share[tenth(c)])) for c in calls if c.warm >= rg.WARM]


def older_words(now, chart, y, season):
    """(the words, today's average miss, the stand-in's, in how many winters today's missed by less, winters)"""
    a, b = np.abs(now - y), np.abs(chart - y)
    by = [a[season == s].mean() < b[season == s].mean() for s in sorted(set(season))]
    return HOLDS if a.mean() < b.mean() and sum(by) > len(by) / 2 else NOT, a.mean(), b.mean(), sum(by), len(by)


# ---------- the readings ----------
def first_words(m14, own, y, words):
    """m21 is a mistake mended, so it is put forward unless it is further off. words: section 51's, which can only say Worse when the second part does too."""
    k = own != m14
    return KEEP if words.startswith("Worse") or np.abs(own - y)[k].mean() > np.abs(m14 - y)[k].mean() else PUT


# ---------- the runs ----------
def arithmetic(winds=(6, 8, 10, 12, 14, 16, 18)):
    """{wind 400 m above the stake, m/s: C the read-back is off}, for a true -7 C there and 2,000 m higher -20 C and 20 m/s, all of a storm alike: Utah's ratio, then app_radar.FIT."""
    a, *by = ar.am.UTAH
    return {w: ar.FIT[0] + ar.FIT[1] * (a + sum(x * v for x, v in zip(by, (266.15, 253.15, w, 20)))) + 7 for w in winds}


def counts(data):
    rows = rg.gather(data)["CLN"]
    ts = rg.stormy(rows)
    read, own = (np.array([getattr(r, k) for r in ts]) for k in ("read", "warm"))
    print("the arithmetic, at a true -7 C: " + ", ".join(f"{w} m/s {g:+.1f}" for w, g in arithmetic().items()))
    print(f"{len(ts)} totals of {rg.FLOOR}\"+: read back less the model's own {(read - own).mean():+.2f} C, sd {(read - own).std():.2f}, r {np.corrcoef(read, own)[0, 1]:.2f}")
    for lo, hi in BANDS:
        k = (own >= lo) & (own < hi)
        print(f"  {lo} to {hi} C by the model's own: {k.sum()} totals, {(read - own)[k].mean():+.2f} C, sd {(read - own)[k].std():.2f}, {np.mean(read[k].round(1) >= rg.WARM):.0%} read as warm")
    x = rg.numbers(ts)
    for what, k in (("all", own == own), ("January 1 to April 10", np.array([(1, 1) <= rg.due(r) <= (4, 10) for r in ts])), ("November and December", np.array([rg.due(r) > (4, 10) for r in ts]))):
        k = k & (x["m21"] != x["m14"])
        print(f"  m21 gives another number, {what}: {k.sum()} totals, {(x['m21'][k] < x['m14'][k]).sum()} of them lower; {x['m21'][k].mean():.1f}\" on average for {x['m14'][k].mean():.1f}\"")
    ps = a_day_apart(rows)
    close = [near(a) or near(b) for a, b in ps]
    print(f"runs a day apart, the same mornings: {len(ps)} pairs, {sum(close)} with either run from {NEAR[0]} to {NEAR[1]} C")
    for what, q in (("all", ps), ("near the line", [p for p, k in zip(ps, close) if k])):
        for n in NUMBER:
            v = moves(q, n)
            c = crossed(q, n) if n != "fade" else np.zeros(len(q), bool)
            print(f"  {what}, {n}: moves {np.median(v):.1f}\" at the median, 90th percentile {np.percentile(v, 90):.1f}\", 6\"+ in {(v >= 6).mean():.1%}" + (f"; changes sides in {c.mean():.1%}, then {np.median(v[c]):.1f}\" and {np.percentile(v[c], 90):.1f}\"" if c.any() else ""))
    less, (a, b) = steadier(ps)
    print(f"  near the line fade's 90th percentile is {less:.0%} smaller than m21's ({b:.1f}\" for {a:.1f}\"); reading 2 asks {STEADIER:.0%}")
    recent, old = five(data), old_calls(data)
    share = shares(rows, recent)
    q = sides(old, share)
    print(f"older winters: {len(old)} calls of 6\"+, {len(q)} warm, {rg.separate([c for c, *_ in q])} storms, {len({c.season for c, *_ in q})} winters")
    for k, t in PARTS.items():
        print(f"  {k}: {sum(tenth(c) == t for c, *_ in q)} warm calls, {sum(tenth(c) == t and c.warm >= rg.WARM for c in recent)} on the recent winters, where today's start is {share[t][0]:.2f} times the five members' and the chart's middle {share[t][1]:.2f}")


HELD = {}                                                                         # what every cell of a trial shares, filled before the workers start


def tried(job):
    what, truth, swing, tries = job
    a, b, make, read = HELD[what]
    center = rg.tied(a, b, make, swing) if truth is None else (a, b)[truth]
    names = {"1": ("m14", "m21"), "3": ("today's start", "the chart")}[what]
    yes = np.mean([read(make(center, k, swing)) for k in range(tries)])
    return f"reading {what}, {'neither closer' if truth is None else names[truth] + ' right'}, winters swing {swing}: {yes:.0%}"


def trial(data, tries=1000):
    """How often m21 is put forward (1), and how often the line holds on the older winters (3). Reading 2 has no report in it."""
    rows = rg.gather(data)["CLN"]
    ts = rg.stormy(rows)
    x, make, old = rg.numbers(ts), rg.inventor(ts), sides(old_calls(data), shares(rows, five(data)))
    now, chart, season = np.array([a for _, a, _ in old]), np.array([b for *_, b in old]), np.array([c.season for c, *_ in old])
    HELD.update({"1": (x["m14"], x["m21"], make, lambda y: first_words(x["m14"], x["m21"], y, "") == PUT),
                 "3": (now, chart, rg.inventor([c for c, *_ in old]), lambda y: older_words(now, chart, y, season)[0] == HOLDS)})
    print(f"{tries} sets of invented reports a line")
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(tried, [(w, t, s, tries) for w in HELD for s in (0, .2) for t in (0, 1, None)]):
            print(line, flush=True)


def page(rows, blind, old, share):
    """rows: the recent winters' totals with what fell; blind: all of them, for the moves; old: the older winters' warm calls with what fell, as sides gives them."""
    ts, pc, inch = rg.stormy(rows), rg.p15.pc, lambda v: f"{v:.2f}\""  # noqa: E731
    x, y = rg.numbers(ts), np.array([r.y for r in ts], float)
    v, k = rg.against(ts, x["m14"], x["m21"]), x["m21"] != x["m14"]
    less, (a, b) = steadier(a_day_apart(blind))
    L = ["# Does reading a storm's temperature right mend the warm storms at Alta?", "", "Rules: `research/PLAN.md` section 75. Script: `research/warm_line.py`. The table by kind of storm is `our-start/regrade.md`. Totals of 2 or 3 mornings, inches at the Collins stake.", "",
         f"**1. The model's own temperature (`m21`) in place of the one read back (`m14`): {first_words(x['m14'], x['m21'], y, v['words'])}.** By section 51's words: {v['words']}. On the {k.sum()} totals it changes, {v['storms']} storms, average miss {inch(np.abs(x['m21'] - y)[k].mean())} against {inch(np.abs(x['m14'] - y)[k].mean())}, "
         f"over what fell {x['m21'][k].sum() / y[k].sum():.2f} against {x['m14'][k].sum() / y[k].sum():.2f}, reports above it {pc((y > x['m21'])[k].mean())} against {pc((y > x['m14'])[k].mean())}; closer in {v['closer']} of the {v['winters']} winters it changed.", "",
         f"**2. The chart's part going out in a straight line (`fade`) in place of `m21`: {'its miss has to be looked at' if less >= STEADIER else 'no, on the forecasts alone'}.** Near the line nine in ten moves from one run to the next stay under {b:.1f}\" in place of {a:.1f}\", {less:.0%} smaller where {STEADIER:.0%} was asked.", ""]
    now, chart, fell, season = np.array([q[1] for q in old]), np.array([q[2] for q in old]), np.array([q[0].y for q in old], float), np.array([q[0].season for q in old])
    words, m, n, by, winters = older_words(now, chart, fell, season)
    L += [f"**3. {words}.** Warm storms, {len(old)} calls of {rg.separate([q[0] for q in old])} storms: the stand-in for today's start misses by {inch(m)}, the one for the chart by {inch(n)}; today's is closer in {by} of {winters} winters.", "",
          "The older winters have five members of the American and nothing else. Each stand-in is their start times what today's start, or the chart's middle, is of the same five members' in the recent winters' warm storms. So this says at which level warm storms came in. It doesn't say that the chart reads high in warm storms only, nor whether it sorts them better. No word on the parts below.", "",
          "| Warm storms, older winters | Calls / storms | Average miss, today's (times) | The chart's (times) | Over what fell, today's | The chart's | Reports above today's (half is right) | Above the chart's | Winters today's is closer |", "|" + "---|" * 9]
    for name, t in PARTS.items():
        q = np.array([tenth(c) == t for c, *_ in old])
        if q.any():
            _, m, n, by, winters = older_words(now[q], chart[q], fell[q], season[q])
            L.append(f"| {name} | {q.sum()} / {rg.separate([c for (c, *_), z in zip(old, q) if z])} | {inch(m)} ({share[t][0]:.2f}) | {inch(n)} ({share[t][1]:.2f}) | {now[q].sum() / fell[q].sum():.2f} | {chart[q].sum() / fell[q].sum():.2f} | {pc((fell > now)[q].mean())} | {pc((fell > chart)[q].mean())} | {by} of {winters} |")
    return "\n".join(L) + "\n"


def main(a):
    if len(a) == 2 and a[0] in ("counts", "trial"):
        globals()[a[0]](pathlib.Path(a[1]))
    elif len(a) in (3, 4) and a[0] == "run":
        if a[3:] != ["--reviewed"]:
            sys.exit("The rules (research/PLAN.md section 75) are reviewed before any result is read: add --reviewed once they are.")
        data = pathlib.Path(a[1])
        have, blind = o.reports(data), rg.gather(data)["CLN"]
        share = shares(blind, five(data))
        text = page(rg.gather(data, have)["CLN"], blind, sides(bo.reported(old_calls(data), have["CLN"]), share), share)
        pathlib.Path(a[2]).write_text(text)
        print(text)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
