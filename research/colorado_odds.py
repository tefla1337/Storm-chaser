#!/usr/bin/env python3
"""Are the odds of 6" and 12" we show for Colorado honest, and do odds learned from past storms beat them? Rules, words and limits: research/PLAN.md section 99. One-off.

Usage:
    colorado_odds.py counts DATA REPORTS                      calls and ten-day blocks by group, and the odds today's way gives: whether a report exists, never what it says
    colorado_odds.py tries  DATA REPORTS                      how often each mark passes on invented reports; opens no amount
    colorado_odds.py read   DATA REPORTS OUT.md --reviewed    the one read
    colorado_odds.py after  DATA REPORTS OUT.md --reviewed    written after the result, no reading: is it the old NBM, a mountain, or the width of our ranges; and what the curve says beside today's
    colorado_odds.py lighter DATA REPORTS OUT.md --reviewed   after the result: only the range changes, and the formula in use makes the odds from it

DATA is a research-data checkout: alta-or-home/, storm-ski/, colorado-misses/, blend/asnow1h/, hrrr/. REPORTS is the private Colorado report file, read where it is and never copied; only totals and shares leave.
Nothing from July 1 2026 on is opened (colorado_misses.LOCK). Needs numpy. Tests: pipeline/test_colorado_odds.py.
"""
import collections
import datetime as dt
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import band_score as bs  # noqa: E402
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402
import left_out as lo  # noqa: E402
import our_range as ora  # noqa: E402
import our_start as o  # noqa: E402

D1 = cm.D1
CODES = list(cm.PLACES)
CUTS = np.array([1., 3, 6, 9, 12, 18, 24])                                        # the lines the learned odds are taught on
LINES = {"A": (6., 12.), "B": (6., 10.)}                                          # the lines graded: storm totals, next morning
LEAST = {"A": 3, "B": 2}                                                          # a call counts from this most likely
HABIT = {3: (.43, 1.83), 1: (.6, 1.5)}                                            # low and high as shares of the most likely where the card has no rule: our own rows of Dec 15 to 30 2026, first due 3 mornings out (9 rows), next morning (5)
AIM = .10
GAIN, GAIN_MORE = .01, .01                                                        # the smallest gain worth showing in the odds score (section 94's): learned over today's, and the disagreement over plain learned
OFF, WORSE = .05, .02                                                             # points: how far off counts, and how much further off the learned odds may be than today's
GAIN_RANGE, ENDS_OK = .03, .15                                                    # the range: the smallest gain in its score, and how many reports may fall past an end (10% is right)
RIDGE = 1e-3
DRAWS = 2000

# place: index in cm.PLACES; day: ordinal of the first report morning; lead: mornings out; n: mornings; f: the number we'd start from; ml: the same in whole inches; s: how far the members disagree; share: the members past each of LINES["A"]; y: reported
Calls = collections.namedtuple("Calls", "place winter lead day n f ml s share y")


def some(c, q):
    return Calls(*(x[q] for x in c))


def whole(x):
    return np.floor(np.asarray(x, float) + .5)


# ---------- the calls ----------
def storm_calls(data, have):
    """Totals of 2 and 3 mornings first due 3 to 8 out, from today's start: 70% European and 30% American at Utah's level, Winter Park's east-wind mornings halved."""
    number = far.numbers(data)
    named = lo.cut(data, number, have)
    t = lo.totals(lo.halved(number, named), have)
    f = lo.weigh(t)
    q = whole(f) >= LEAST["A"]
    t, f = lo.some(t, q), f[q]
    fc = o.load(data, cm.SIX, ("utah",), folder=far.FOLDER)
    weights = {"ecmwf": lo.MORE, "gefs": 1 - lo.MORE}
    s, share, held = np.zeros(len(f)), np.zeros((len(f), 2)), {}
    for i, (p, lead, day, n) in enumerate(zip(t.place, t.lead, t.day, t.n)):
        c, run = CODES[p], dt.date.fromordinal(day - lead)
        k = (c, run)
        if k not in held:
            held[k] = [fc[g, c, run]["utah"] * cm.LEVEL[c, g] * np.array([[.5 if c == "CABTP" and (run, run + D1 * m) in named else 1.] for m in o.MORNINGS]) for g in weights]
        each = [x[lead - o.MORNINGS[0]:lead - o.MORNINGS[0] + n].sum(0) for x in held[k]]
        w = np.concatenate([np.full(len(x), v / len(x)) for x, v in zip(each, weights.values())])
        x = np.concatenate(each)
        r = np.sqrt(x)
        s[i] = np.sqrt(w @ (r - w @ r) ** 2)
        share[i] = [w[x >= b].sum() for b in LINES["A"]]
    return Calls(t.place, t.winter, t.lead, t.day, t.n, f, whole(f), s, share, t.y)


def next_calls(data, have):
    """The next morning's report, from the start of a live call the afternoon before (day_trips.py's, section 86): NBM and HRRR's 12z runs."""
    nbm, hrrr = near.hourly(data)
    rows = [(CODES.index(c), cm.winter(m), 1, m.toordinal(), 1, f, abs(np.sqrt(nbm[c, d, m]) - np.sqrt(hrrr[c, d, m])), have[c][m])
            for (c, d, m), f in sorted(near.start(nbm, hrrr).items()) if c != "HIGH" and cm.winter(m) in near.TEST and m in have[c] and whole(f) >= LEAST["B"] and (c, d, m) in hrrr]
    a = np.array(rows, float).T
    return Calls(*(x.astype(int) for x in a[:5]), a[5], whole(a[5]), a[6], np.full((a.shape[1], 2), np.nan), a[7])


def redraws(c, n=DRAWS):
    return cm.redraws(cm.Rows(c.place, c.winter, c.lead, c.day, *(c.f,) * 5), n)


# ---------- today's odds ----------
def shares(ml, lead):
    """(low, high) over the most likely, as a call has them: the card's from 6\" and 4 mornings out, held at its 6\" figures below that; our own habit nearer."""
    return HABIT.get(int(lead)) or bs.start_shares(max(ml, bs.START_MIN), int(lead))


def todays(c, lines):
    """[call, line]: method.md section 4's odds, from the most likely and its range in whole inches; and the range."""
    kinds, k = np.unique(np.column_stack([c.ml, c.lead]), axis=0, return_inverse=True)
    out, ends = [], []
    for ml, lead in kinds:
        a, b = shares(ml, lead)
        low, high = max(bs.half_up(ml * a), .5), max(bs.half_up(ml * b), ml + 1)      # a low end of 0 gives no odds: half an inch keeps the shape
        out.append([bs.chance(t, low, ml, high) for t in lines])
        ends.append((bs.half_up(ml * a), high))
    return np.array(out)[k.ravel()], np.array(ends, float)[k.ravel()]


# ---------- odds learned from past storms: extended logistic regression (Wilks 2009; Messner and others 2014, the Innsbruck snow work's line) ----------
def terms(c, t, kind, spread):
    """One row a call for the line t. Everything is on square roots, so a big storm's miss isn't a different thing from a small one's."""
    r, q, late = np.sqrt(c.ml), np.full(len(c.ml), np.sqrt(t)), (c.lead - 5.5) / 2.5
    X = [np.ones(len(r)), r, q]
    if kind == "A":
        X += [*(c.place == p for p in range(1, 5)), late, late * q]                   # B leaves the mountains out: their levels there are the old NBM's
    if spread:
        X += [c.s, c.s * q]
    return np.column_stack(X).astype(float)


def fit(c, kind, spread=False, w=None):
    """The weights that make the reports likeliest, every line in CUTS at once (Newton's steps, a touch of ridge)."""
    X = np.concatenate([terms(c, t, kind, spread) for t in CUTS])
    y = np.concatenate([c.y >= t for t in CUTS]).astype(float)
    b, pull = np.zeros(X.shape[1]), RIDGE * len(X) * np.eye(X.shape[1])
    pull[0, 0] = 0
    pull[:3, :3] = 0
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        step = np.linalg.solve((X * (p * (1 - p) + 1e-9)[:, None]).T @ X + pull, X.T @ (y - p) - pull @ b)
        b = b + step
        if np.abs(step).max() < 1e-6:
            return b
    raise SystemExit("the learned odds did not settle")


def chances(c, b, lines, kind, spread=False, shown=True):
    """[call, line]; shown: rounded to 5% and held to 5 to 95%, as the app shows them."""
    p = np.column_stack([1 / (1 + np.exp(-terms(c, t, kind, spread) @ b)) for t in lines])
    return np.clip(np.floor(p * 20 + .5) / 20, .05, .95) if shown else p


def ends(c, b, kind, spread=False):
    """The learned range, 1 in 10 past each end, in whole inches."""
    at0, at1 = terms(c, 0., kind, spread) @ b, terms(c, 1., kind, spread) @ b
    slope = at1 - at0
    if (slope >= 0).any():
        raise SystemExit("odds that rise with the line")
    at = lambda p: np.maximum((np.log(p / (1 - p)) - at0) / slope, 0) ** 2  # noqa: E731
    return np.column_stack([whole(at(1 - AIM)), whole(at(AIM))])


def learned(c, lines, kind, spread=False):
    """(odds, ranges), each winter's from the others."""
    p, r = np.zeros((len(c.y), len(lines))), np.zeros((len(c.y), 2))
    for w in np.unique(c.winter):
        q = c.winter == w
        b = fit(some(c, ~q), kind, spread)
        p[q], r[q] = chances(some(c, q), b, lines, kind, spread), ends(some(c, q), b, kind, spread)
    return p, r


# ---------- the marks ----------
def came(c, lines):
    return (c.y[:, None] >= np.array(lines)).astype(float)


def wrong(p, y):
    """The odds score, one a call: the squared gap between the chance said and what came, averaged over the lines. Lower is better."""
    return ((p - y) ** 2).mean(1)


def ratio(top, under, dr, m=None):
    m = np.ones(len(top), bool) if m is None else m
    with np.errstate(invalid="ignore", divide="ignore"):
        v = cm.total(top, dr, m) / cm.total(under, dr, m)
    return top[m].sum() / under[m].sum(), tuple(np.nanquantile(v, [.025, .975]))


def gain(new, old, y, dr, m=None):
    g, r = ratio(wrong(new, y), wrong(old, y), dr, m)
    return 1 - g, (1 - r[1], 1 - r[0])


def need(c):
    """How many winters have to agree: 4 of 6, 3 of 4."""
    return 4 if len(np.unique(c.winter)) > 4 else 3


def honest(p, y, c, dr, m=None):
    """(word, came less said, range) for one line."""
    m = np.ones(len(p), bool) if m is None else m
    g, r = ratio(y - p, np.ones(len(p)), dr, m)
    ws = [np.mean((y - p)[m & (c.winter == w)]) for w in np.unique(c.winter[m])]
    if abs(g) >= OFF and (r[0] > 0 or r[1] < 0) and sum(np.sign(w) == np.sign(g) for w in ws) >= need(c):
        return "Too low" if g > 0 else "Too high", g, r
    return "Honest" if -OFF <= r[0] and r[1] <= OFF else "Not settled", g, r


def said_right(p, y, c, dr):
    """Question 1's word for a line: read on every call and on those said above 5%, since the many at the floor would hide a fault. A fault in either counts; "Honest" takes both."""
    a, b = honest(p, y, c, dr)[0], honest(p, y, c, dr, p > .051)[0]
    off = [w for w in (b, a) if w.startswith("Too")]
    return off[0] if off else "Honest" if a == b == "Honest" else "Not settled"


def judge(new, old, c, lines, dr, least=GAIN):
    """Which marks fail, and the figures."""
    y = came(c, lines)
    g, r = gain(new, old, y, dr)
    ws = {int(w): 1 - wrong(new, y)[c.winter == w].mean() / wrong(old, y)[c.winter == w].mean() for w in np.unique(c.winter)}
    big = c.ml >= 6
    fails = [] if r[0] > 0 else ["the odds score"]
    fails += [] if g >= least else ["too small to show"]
    fails += [] if sum(v > 0 for v in ws.values()) >= need(c) else ["the winters"]
    fails += [f'said and came at {t:g}"' for i, t in enumerate(lines) if abs((y - new)[:, i].mean()) > abs((y - old)[:, i].mean()) + WORSE]
    fails += [] if gain(new, old, y, dr, big)[0] >= 0 else ['most likely 6"+']
    return fails, dict(gain=g, range=r, winters=ws)


def word(fails):
    return "Use the learned odds" if not fails else "A lean to the learned odds" if fails == ["the odds score"] else "Today's odds stay"


def past(c, e, dr, m):
    """((over the top, range, winters), (under the bottom, range))"""
    one, over, under = np.ones(len(c.y)), (c.y > e[:, 1]).astype(float), (c.y < e[:, 0]).astype(float)
    return (*ratio(over, one, dr, m), [over[m & (c.winter == w)].mean() for w in np.unique(c.winter[m])]), ratio(under, one, dr, m)


def cost(c, e):
    """Section 44's interval score over the most likely. Lower is better."""
    return (e[:, 1] - e[:, 0] + 2 / (2 * AIM) * np.maximum(np.maximum(e[:, 0] - c.y, c.y - e[:, 1]), 0)) / c.ml


def carded(c, kind):
    """Calls whose range is graded: most likely 6"+, and for storm totals first due 4 to 8 out, where the card \"Ranges widen with distance\" gives it."""
    return (c.ml >= 6) & ((c.lead >= 4) | (kind == "B"))


def judge_range(new, old, c, dr, m):
    """The learned range against today's on the calls m: (which marks fail, gain, its range)."""
    a, b = cost(c, new), cost(c, old)
    g, r = ratio(a, b, dr, m)
    over, under = past(c, new, dr, m)
    fails = [] if r[1] < 1 else ["the range score"]
    fails += [] if 1 - g >= GAIN_RANGE else ["too small to show"]
    fails += [] if sum(a[m & (c.winter == w)].mean() < b[m & (c.winter == w)].mean() for w in np.unique(c.winter)) >= need(c) else ["the winters"]
    fails += [] if max(over[0], under[0]) <= ENDS_OK else ["the ends"]
    return fails, 1 - g, (1 - r[1], 1 - r[0])


# ---------- the pages ----------
def load(data, private, amounts):
    have = cm.reports(private)
    have = have if amounts else cm.exists(have)
    return {"A": storm_calls(data, have), "B": next_calls(data, have)}


NAMES = {"A": "Storm totals of 2 or 3 mornings, first due 3 to 8 mornings out", "B": "The next morning, said the afternoon before"}


def groups(c, kind):
    out = {'most likely under 6"': c.ml < 6, 'most likely 6 to 11"': (c.ml >= 6) & (c.ml < 12), 'most likely 12"+': c.ml >= 12}
    if kind == "A":
        out |= {f"first due {a} or {a + 1} out": (c.lead == a) | (c.lead == a + 1) for a in (3, 5, 7)}
    return out | {cm.SHORT[CODES[p]]: c.place == p for p in range(5)}


def counts(data, private):
    for kind, c in load(data, private, False).items():
        dr = redraws(c, 1)
        p, e = todays(c, LINES[kind])
        print(f"{NAMES[kind]}: {len(c.ml)} calls, {dr.times.shape[1]} ten-day blocks, winters {sorted(set(c.winter.tolist()))}; report amounts opened: {int((~np.isnan(c.y)).sum())}")
        for k, m in {"all": c.ml > 0, **groups(c, kind)}.items():
            if m.any():
                print(f"  {k}: {m.sum()} / {len(np.unique(dr.block[m]))}, most likely {c.ml[m].mean():.1f}\", range {e[m, 0].mean():.1f} to {e[m, 1].mean():.1f}\"; today's odds " + ", ".join(f'{t:g}"+ {100 * p[m, i].mean():.0f}%' for i, t in enumerate(LINES[kind])))


def invent(c, kind, rng, block, level=1., width=1., apart=.6):
    """Reports drawn from today's own range: its most likely times level, its width times width. The luck is shared by a ten-day block (apart of its variance) and the rest is each call's own. Cut down to whole inches, so that the chance of 6" is the formula's own."""
    _, e = todays(c, LINES[kind])
    z = np.sqrt(apart) * rng.normal(size=block.max() + 1)[block] + np.sqrt(1 - apart) * rng.normal(size=len(block))
    side = np.where(z > 0, np.log(e[:, 1] / c.ml), np.log(c.ml / np.maximum(e[:, 0], .5))) / bs.Z90
    return np.floor(c.ml * level * np.exp(z * width * side))


WORLDS = {"today's odds are right": (1., 1.), "snow a tenth over our number": (1.1, 1.), "snow a fifth over": (1.2, 1.), "a fifth under": (.8, 1.), "real ranges three quarters as wide": (1., .75), "real ranges a quarter wider": (1., 1.25)}


def world(args):
    c, kind, dr, setting, k = args
    c = c._replace(y=invent(c, kind, np.random.default_rng([cm.SEED, k]), dr.block, *setting))
    old, was = todays(c, LINES[kind])
    y = came(c, LINES[kind])
    p, e = learned(c, LINES[kind], kind)
    f = judge_range(e, was, c, dr, carded(c, kind))[0]
    return word(judge(p, old, c, LINES[kind], dr)[0]), said_right(old[:, 0], y[:, 0], c, dr), said_right(old[:, 1], y[:, 1], c, dr), "range changes" if not f else "range stays"


def tries(data, private, n=60):
    calls = load(data, private, False)
    with ProcessPoolExecutor(4) as ex:
        for kind, c in calls.items():
            dr = redraws(c, 300)
            for name, setting in WORLDS.items():
                got = list(ex.map(world, [(c, kind, dr, setting, k) for k in range(n)]))
                print(f"{kind}, {name}: " + "; ".join(", ".join(f"{w} {v / n:.0%}" for w, v in collections.Counter(x[i] for x in got).most_common()) for i in range(4)), flush=True)


pc = lambda x: f"{100 * x:.0f}%"  # noqa: E731
span = lambda g, r: f"{100 * g:+.1f}% ({100 * r[0]:+.1f} to {100 * r[1]:+.1f})"  # noqa: E731
pts = lambda g, r: f"{100 * g:+.0f} ({100 * r[0]:+.0f} to {100 * r[1]:+.0f})"  # noqa: E731


def section(c, kind):
    lines, dr = LINES[kind], redraws(c)
    y, (old, e0), (new, e1), (more, e2) = came(c, lines), todays(c, lines), learned(c, lines, kind), learned(c, lines, kind, True)
    every = np.ones(len(c.y), bool)
    fails, v = judge(new, old, c, lines, dr)
    L = [f"## {NAMES[kind]}", "", f"{len(c.y)} calls in {dr.times.shape[1]} ten-day blocks.", "", "**Today's odds:** " + "; ".join(f'{t:g}"+ {said_right(old[:, i], y[:, i], c, dr)}' for i, t in enumerate(lines)) + f". **Learned odds: {word(fails)}**" + (f" (failed: {', '.join(fails)})" if fails else "") + f", odds score better by {span(v['gain'], v['range'])}; by winter " + ", ".join(f"{w}-{(w + 1) % 100:02d} {100 * x:+.1f}%" for w, x in v["winters"].items()) + "."]
    f2, v2 = judge(more, new, c, lines, dr, GAIN_MORE)
    L += ["", f"The {'members' if kind == 'A' else 'two models'}' disagreement on top: **{'adds' if not f2 else 'does not add'}**" + (f" (failed: {', '.join(f2)})" if f2 else "") + f", {span(v2['gain'], v2['range'])} over the learned odds, {span(*gain(more, old, y, dr))} over today's. By all five marks against today's: {word(judge(more, old, c, lines, dr)[0])}."]
    if kind == "A":
        raw = np.clip(whole(c.share * 20) / 20, .05, .95)
        L += [f"The plain share of members, for scale: {span(*gain(raw, old, y, dr))} against today's odds, " + ", ".join(f'{t:g}"+ said {pc(raw[:, i].mean())}, came {pc(y[:, i].mean())}' for i, t in enumerate(lines)) + "."]
        far_ = (18., 24.)
        a, b, d = todays(c, far_)[0], learned(c, far_, kind)[0], came(c, far_)
        L += ["", "The lines not graded: " + "; ".join(f'{t:g}"+ today\'s {pc(a[:, i].mean())}, learned {pc(b[:, i].mean())}, came {pc(d[:, i].mean())}, on most likely 12"+ {pc(a[c.ml >= 12, i].mean())}, {pc(b[c.ml >= 12, i].mean())}, {pc(d[c.ml >= 12, i].mean())}' for i, t in enumerate(far_)) + "."]
    L += ["", "Said above 5%, came less said: " + "; ".join(f'{t:g}"+ today\'s {pts(*honest(old[:, i], y[:, i], c, dr, old[:, i] > .051)[1:])}, learned {pts(*honest(new[:, i], y[:, i], c, dr, new[:, i] > .051)[1:])}' for i, t in enumerate(lines)) + "."]
    L += ["", "| Calls | " + " | ".join(f'{t:g}"+: today\'s / learned / came | Came less today\'s, points | Came less learned' for t in lines) + " | Odds score, learned better by | Calls / blocks |", "|---|" + "---|" * (3 * len(lines) + 2)]
    for name, m in {"All": every, **groups(c, kind)}.items():
        if m.sum() >= 30:
            L.append(f"| {name} | " + " | ".join(f"{pc(old[m, i].mean())} / {pc(new[m, i].mean())} / {pc(y[m, i].mean())} | {pts(*honest(old[:, i], y[:, i], c, dr, m)[1:])} | {pts(*honest(new[:, i], y[:, i], c, dr, m)[1:])}" for i in range(len(lines))) + f" | {span(*gain(new, old, y, dr, m))} | {m.sum()} / {len(np.unique(dr.block[m]))} |")
    for name, p in (("today's", old), ("learned", new)):
        L += ["", f"When we say it, {name} odds: how often it came (calls)", "", "| Line | 5 to 15% | 20 to 35% | 40 to 60% | 65 to 80% | 85 to 95% |", "|---|---|---|---|---|---|"]
        L += [f'| {t:g}"+ | ' + " | ".join(f"{pc(y[q, i].mean())} ({q.sum()})" if (q := (p[:, i] > a - .01) & (p[:, i] < b + .01)).sum() >= 20 else "–" for a, b in ((.05, .15), (.2, .35), (.4, .6), (.65, .8), (.85, .95))) + " |" for i, t in enumerate(lines)]
    sets = {'most likely 6"+' + (", first due 4 to 8 out (the card)" if kind == "A" else ""): carded(c, kind), 'under 6"' + (" or first due 3 out (habit)" if kind == "A" else " (habit)"): ~carded(c, kind)}
    f3, g3, r3 = judge_range(e1 if f2 else e2, e0, c, dr, carded(c, kind))
    L += ["", f"**The range, most likely 6\"+: {'use the learned range' if not f3 else 'the range stays'}**" + (f" (failed: {', '.join(f3)})" if f3 else "") + f", score better by {span(g3, r3)}."]
    L += ["", "| Range | Over the top (10% is right) | Under the bottom | Average range | Score, lower is better | Calls / blocks |", "|---|---|---|---|---|---|"]
    for name, m in sets.items():
        for who, e in (("today's", e0), ("learned", e1), ("learned, with disagreement", e2)):
            top, low = past(c, e, dr, m)
            L.append(f"| {name}, {who} | {pc(top[0])} ({100 * top[1][0]:.0f} to {100 * top[1][1]:.0f}) **{ora.verdict(top[0], top[1], top[2])}** | {pc(low[0])} ({100 * low[1][0]:.0f} to {100 * low[1][1]:.0f}) | {e[m, 0].mean():.1f} to {e[m, 1].mean():.1f}\" | {cost(c, e)[m].mean():.2f} | {m.sum()} / {len(np.unique(dr.block[m]))} |")
    b = fit(c, kind)
    L += ["", "The learned odds on every winter, first figure to last: " + ", ".join(f"{x:.3f}" for x in b) + ".", ""]
    return L


def read(data, private):
    L = ["# Our odds in Colorado, said and came", "", "Rules: `research/PLAN.md` section 99. Script: `research/colorado_odds.py`. Totals and shares only. Brackets: 95%.", ""]
    for kind, c in load(data, private, True).items():
        L += section(c, kind)
    return "\n".join(L) + "\n"


# ---------- after the result ----------
def held(name, c, kind, old=None, m=None):
    """One line: today's odds against the learned, on the calls m (taught on all of c)."""
    lines, dr = LINES[kind], redraws(c)
    m = np.ones(len(c.y), bool) if m is None else m
    y, old, new = came(c, lines), todays(c, lines)[0] if old is None else old, learned(c, lines, kind)[0]
    ws = [1 - wrong(new, y)[m & (c.winter == w)].mean() / wrong(old, y)[m & (c.winter == w)].mean() for w in np.unique(c.winter[m])]
    return f"| {name} | " + " | ".join(f"{pc(old[m, i].mean())} / {pc(new[m, i].mean())} / {pc(y[m, i].mean())}" for i in range(len(lines))) + f" | {span(*gain(new, old, y, dr, m))} | {sum(w > 0 for w in ws)} of {len(ws)} | {m.sum()} / {len(np.unique(dr.block[m]))} |"


def wider(c, low, high, lines):
    """Today's odds with another habit for the next morning."""
    was = HABIT[1]
    HABIT[1] = (low, high)
    try:
        return todays(c, lines)[0]
    finally:
        HABIT[1] = was


def half_inch(c, lines):
    """Today's odds asking for half an inch less, since a report of 6" may be 5.5"."""
    return todays(c, tuple(t - .5 for t in lines))[0]


def one_model(data, have, which):
    """Next-morning calls started from NBM or HRRR alone, on the same mornings."""
    nbm, hrrr = near.hourly(data)
    src = (nbm, hrrr)[which]
    keep = [(c, d, m) for (c, d, m) in sorted(src) if c != "HIGH" and cm.winter(m) in near.TEST and m in have[c] and (c, d, m) in nbm and (c, d, m) in hrrr and whole(src[c, d, m]) >= LEAST["B"]]
    a = np.array([(CODES.index(c), cm.winter(m), 1, m.toordinal(), 1, src[c, d, m], have[c][m]) for c, d, m in keep], float).T
    return Calls(*(x.astype(int) for x in a[:5]), a[5], whole(a[5]), np.zeros(a.shape[1]), np.full((a.shape[1], 2), np.nan), a[6])


def after(data, private):
    have = cm.reports(private)
    got = load(data, private, True)
    a, b = got["A"], got["B"]
    L = ["# After the result: what makes the learned odds better", "", "Script: `research/colorado_odds.py after`. No reading. Brackets: 95%.", ""]
    head = lambda kind: ["| Calls | " + " | ".join(f'{t:g}"+: today\'s / learned / came' for t in LINES[kind]) + " | Odds score, learned better by | Winters | Calls / blocks |", "|---|" + "---|" * (len(LINES[kind]) + 3)]  # noqa: E731
    mixed = np.isin(b.place, [CODES.index(c) for c in near.AVERAGED])
    n, h = one_model(data, have, 0), one_model(data, have, 1)
    L += ["## The next morning", "", *head("B"), held("As read", b, "B"), held("Steamboat, Copper and A-Basin (half HRRR)", b, "B", m=mixed), held("Winter Park and Snowmass (NBM alone)", b, "B", m=~mixed),
          held("Started from HRRR alone, all five", h, "B"), held("HRRR alone, Winter Park and Snowmass", h, "B", m=~np.isin(h.place, [CODES.index(c) for c in near.AVERAGED])), held("Started from NBM alone, all five", n, "B"),
          held("Against a range of 0.55 to 1.7 times", b, "B", wider(b, .55, 1.7, LINES["B"])), held("Against 0.4 to 2 times", b, "B", wider(b, .4, 2., LINES["B"])), held("Against 0.3 to 2.5 times", b, "B", wider(b, .3, 2.5, LINES["B"])), held("Against today's asking for half an inch less", b, "B", half_inch(b, LINES["B"]))]
    for k in (2, 3, 4, 5):
        L.append(held(f'Said {k}"', b, "B", m=b.ml == k))
    L += ["", "## Storm totals", "", *head("A"), held("As read", a, "A"), held("Without A-Basin", some(a, a.place != 3), "A"), held("Against today's asking for half an inch less", a, "A", half_inch(a, LINES["A"])), held("The last two winters", a, "A", m=a.winter >= 2024)]
    L += [held("Two mornings" if k == 2 else "Three mornings", a, "A", m=a.n == k) for k in (2, 3)]
    L += ["", "## What the curve says, taught on every winter: 6\"+ / 12\"+ (storm totals) or 10\"+ (next morning), today's then learned; and the range", "", "| Most likely | Next morning | " + " | ".join(f"{cm.SHORT[CODES[p]]}, first due {d} out" for p in (1, 0) for d in (4, 7)) + " |", "|---|" + "---|" * 5]
    wa, wb = fit(a, "A"), fit(b, "B")
    for ml in (2, 3, 4, 5, 6, 8, 10, 12, 16):
        cells = []
        for kind, w, p, d in (("B", wb, 1, 1), *(("A", wa, p, d) for p in (1, 0) for d in (4, 7))):
            z = np.zeros(1)
            c = Calls(np.array([p]), z, np.array([d]), z, z, z, np.array([float(ml)]), z, z, z)
            (o1, e1), o2, e2 = todays(c, LINES[kind]), chances(c, w, LINES[kind], kind), ends(c, w, kind)
            cells.append(f'{pc(o1[0, 0])} / {pc(o1[0, 1])}, {e1[0, 0]:.0f} to {e1[0, 1]:.0f}" → {pc(o2[0, 0])} / {pc(o2[0, 1])}, {e2[0, 0]:.0f} to {e2[0, 1]:.0f}"' if ml >= LEAST[kind] else "")
        L.append(f'| {ml}" | ' + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def through(c, e, lines):
    """Method.md section 4's own odds from the ranges e, whose low is held to 1\" (a low of 0 gives no odds)."""
    row, k = np.unique(np.column_stack([np.maximum(e[:, 0], 1), c.ml, np.maximum(e[:, 1], c.ml + 1)]), axis=0, return_inverse=True)
    return np.array([[bs.chance(t, min(lo, ml - .5), ml, hi) for t in lines] for lo, ml, hi in row])[k.ravel()]


def lighter(data, private):
    """Only the range changes: the learned range, and the odds the formula in use makes of it."""
    L = ["# The lighter way: only the range changes", "", "Script: `research/colorado_odds.py lighter`. The learned range goes in, its low held to 1\"; the odds are method.md section 4's from it. Run after the reading. Brackets: 95%.", ""]
    for kind, c in load(data, private, True).items():
        lines = LINES[kind]
        dr, y, (old, was) = redraws(c), came(c, lines), todays(c, lines)
        p, e = learned(c, lines, kind)
        new = through(c, e, lines)
        fails, d = judge(new, old, c, lines, dr)
        L += [f"## {NAMES[kind]}", "", f"All five marks against today's: **{word(fails)}**{' (failed: ' + ', '.join(fails) + ')' if fails else ''}, {span(d['gain'], d['range'])}; winters {sum(v > 0 for v in d['winters'].values())} of {len(d['winters'])}. The learned odds over these: {span(*gain(p, new, y, dr))}.", "",
              "| Calls | " + " | ".join(f"{t:g}\"+: today's / lighter / learned / came" for t in lines) + " | Odds score, lighter better by | Range score, better by | Over the top, today's / new | Under the bottom | Calls / blocks |", "|---|" + "---|" * (len(lines) + 5)]
        ew = np.column_stack([np.maximum(e[:, 0], 1), np.maximum(e[:, 1], c.ml + 1)])
        groups_ = {"All": c.ml > 0, **groups(c, kind), "All but A-Basin": c.place != 3, **{f'said {k}"': c.ml == k for k in (2, 3, 4, 5) if kind == "B"}}
        for name, m in groups_.items():
            if m.sum() < 30:
                continue
            g, r = ratio(cost(c, ew), cost(c, was), dr, m)
            o = lambda x, over: pc(((c.y > x[:, 1]) if over else (c.y < x[:, 0]))[m].mean())  # noqa: E731
            L.append(f"| {name} | " + " | ".join(" / ".join(pc(x[m, i].mean()) for x in (old, new, p, y)) for i in range(2)) + f" | {span(*gain(new, old, y, dr, m))} | {span(1 - g, (1 - r[1], 1 - r[0]))} | {o(was, 1)} / {o(ew, 1)} | {o(was, 0)} / {o(ew, 0)} | {m.sum()} / {len(np.unique(dr.block[m]))} |")
        L.append("")
    return "\n".join(L)


def main(a):
    if len(a) < 3 or a[0] not in ("counts", "tries", "read", "after", "lighter"):
        sys.exit(__doc__)
    data, private = map(pathlib.Path, a[1:3])
    if a[0] in ("read", "after", "lighter"):
        if len(a) != 5 or a[4] != "--reviewed":
            sys.exit("read only once the rules and code are reviewed: --reviewed")
        pathlib.Path(a[3]).write_text({"read": read, "after": after, "lighter": lighter}[a[0]](data, private))
    else:
        {"counts": counts, "tries": tries}[a[0]](data, private)


if __name__ == "__main__":
    main(sys.argv[1:])
