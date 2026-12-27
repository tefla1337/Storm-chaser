#!/usr/bin/env python3
"""Alta and Jackson past day 10: do the inches run off by whole winters, and do "snowier", "about usual" and "quieter than usual" hold up better? Rules, readings and limits: research/PLAN.md section 69. One-off, on section 67's code (far_words.py).

Usage:
    far_utah_wyoming.py counts DATA                    how often each word would be said, the American's snow ratio past hour 240: opens no report
    far_utah_wyoming.py tries  DATA                    how often each reading comes up on invented reports: opens no report
    far_utah_wyoming.py score  DATA OUT.md --reviewed  the readings, at Alta's Collins stake and Rendezvous Bowl's

DATA is a research-data checkout with our-start/, our-start/far/, ensembles/daily/, backtest/obs/, rendezvous-bowl/. Needs numpy.
"""
import collections
import datetime as dt
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import far_words as h  # noqa: E402
import jackson_bowl as jb  # noqa: E402

cc, o, p15, SIX, WORDS = h.cc, h.o, h.p15, h.SIX, h.WORDS
HOME, FAR = o.PLACES, h.FAR
CLOSE = range(2, 4)                                                               # mornings 2 and 3, to set the far ones beside
SPAN = range(5, 10)                                                               # mornings past Alta's temperature correction (84 h) and before hour 240: what the American's snow ratio should still be past it
LOW, HIGH = h.QUIETER, h.SNOWIER                                                  # a winter's inches are off when they come to less or more than this share of what fell: far enough to turn an ordinary stretch into another word
MORE = 2                                                                          # winters right that one form must have over the other to be called better
Case = collections.namedtuple("Case", "place day season word y usual inches")     # y: reported on the five mornings; usual: what those dates brought in the other winters; inches: what the redesign would have shown for them


# ---------- the forecasts ----------
def raw(data):
    """({(family, place, run date): [morning 2 to 14, member]}, {(family, place): what mornings 10 to 14 were lifted by}): the chart's snow before its water factor.
    our-start/far/ gave the American the wrong ground past hour 240, so its snow ratio steps down there. Each far morning is lifted so that its ratio, all runs together, is that of mornings 5 to 9; the European, on the right ground throughout, is left alone."""
    near, far = o.load(data, SIX, ("chart", "water")), o.load(data, SIX, ("chart", "water"), folder="our-start/far", mornings=FAR)
    both = {k: {w: np.concatenate([near[k][w], far[k][w]]) for w in ("chart", "water")} for k in near if k in far and k[1] in HOME}
    lift = {}
    for f in o.FAMS:
        for c in HOME:
            snow, water = (np.sum([v[w].mean(1) for k, v in both.items() if k[:2] == (f, c)], 0) for w in ("chart", "water"))
            at = lambda ms: snow[[m - 2 for m in ms]].sum() / water[[m - 2 for m in ms]].sum()  # noqa: E731,B023
            lift[f, c] = np.array([at(SPAN) / at([m]) for m in FAR])
    out = {k: v["chart"] * np.concatenate([np.ones(8), lift[k[:2]] if k[0] == "gefs" else np.ones(5)])[:, None] for k, v in both.items()}
    return out, lift


def factors(data):
    """{(family, place, winter): [morning 2 to 14]}: what the app multiplies the chart's snow by, made without that winter: the water factor (section 41), Alta's 10% off (section 24), Jackson's step up to the Bowl (section 45)."""
    water, step = o.water_factors(data), jb.made(data)
    return {(f, c, s): water[c, f, s] * np.concatenate([o.trim_left_out(c, s), np.full(5, o.TRIM_LEFT_OUT.get(s, .9) / .9 if c == "CLN" else 1.)]) * (step[s] if c == "JHRV" else 1.) for f in o.FAMS for c in HOME for s in SIX}


def shown(fc, k):
    """{(place, run date): [morning 2 to 14]}: the redesign's inches, the plain average of the two ensembles' averages."""
    return {(c, d): np.mean([fc[f, c, d].mean(1) * k[f, c, p15.winter(d)] for f in o.FAMS], 0) for g, c, d in fc if g == "ecmwf" if all((f, c, d) in fc for f in o.FAMS)}


# ---------- the readings ----------
def cases(said, inches, have):
    """Every run that gets a word and whose five mornings all have a report: the words and the inches are read on the same runs."""
    out = []
    for c in HOME:
        u = cc.Usual(have[c])
        for (p, d), x in sorted(said.items()):
            if p == c:
                y, usual = u.total(d, FAR[0], FAR[-1]), u.usual(d, FAR[0], FAR[-1])
                if not np.isnan(y) and not np.isnan(usual):
                    out.append(Case(c, d, p15.winter(d), h.word(x), y, usual, float(inches[c, d][8:].sum())))
    return out


def by_winter(rows):
    """{winter: (the inches over what fell, {word: what fell after it over the usual, as it fell}, what fell over the usual)}"""
    out = {}
    for s in SIX:
        r = [x for x in rows if x.season == s]
        part = lambda q, a, b: sum(getattr(x, a) for x in q) / sum(getattr(x, b) for x in q) if sum(getattr(x, b) for x in q) else np.nan  # noqa: E731
        out[s] = part(r, "inches", "y"), {w: part([x for x in r if x.word == w], "y", "usual") for w in WORDS}, part(r, "y", "usual")
    return out


def right(winters):
    """In how many winters the inches were within a quarter of what fell, and in how many each outer word said that winter was true as it fell: more than the usual after "snowier", less after "quieter". A winter that said neither counts against the words."""
    inches = sum(LOW <= v <= HIGH for v, _, _ in winters.values())
    words = sum(any(not np.isnan(w[k]) for k in (WORDS[0], WORDS[2])) and not w[WORDS[0]] <= 1 and not w[WORDS[2]] >= 1 for _, w, _ in winters.values())
    return inches, words


def says_words(v):
    """Section 67's words, with each place standing alone: its whole 95% range must be above 1, where the five in Colorado carried the proof together."""
    share = v["share"]
    good = v["apart"] >= h.APART and v["r"][0] > 1 and h.in_order(v) and share[WORDS[0]] > 1 > share[WORDS[2]]
    return "Not shown to mean anything" if not good else "Hold" if sum(x > 1 for x in v["by"].values()) >= h.STEADY else "Mean something, but not steady"


def says_inches(n):
    """n: winters within a quarter of what fell."""
    return "Hold" if n == len(SIX) else "One winter off" if n == len(SIX) - 1 else "Run off by whole winters"


def says_which(inches, words, hold):
    """The words can only win if they hold."""
    return "The words hold up better" if hold and words >= inches + MORE else "The inches hold up better" if inches >= words + MORE else "No difference shown"


def reading(rows, n=p15.DRAWS):
    out = {}
    for c in HOME:
        r = [x for x in rows if x.place == c]
        v, winters = h.after(r, n), by_winter(r)
        i, w = right(winters)
        says = says_words(v)
        out[c] = dict(v, winters=winters, right=(i, w), words=says, inches=says_inches(i), which=says_which(i, w, says == "Hold"))
    return out


# ---------- forecasts only ----------
def counts(data):
    fc, lift = raw(data)
    said, inches = h.against_usual(fc), shown(fc, factors(data))
    print("forecasts only: no report is set beside one")
    for c, name in HOME.items():
        x = {d: v for (p, d), v in said.items() if p == c}
        w = collections.Counter(h.word(v) for v in x.values())
        print(f"{name}: {len(x)} runs; " + ", ".join(f"{k} {w[k] / len(x):.0%}" for k in WORDS) + "; the average run by winter, of usual: " + ", ".join(f"{np.mean([v for d, v in x.items() if p15.winter(d) == s]):.2f}" for s in SIX)
              + f"; inches a morning, 10 to 14: {np.mean([inches[c, d][8:].mean() for d in x]):.2f}")
        for f in o.FAMS:
            print(f"  {o.FAMS[f]}: snow ratio on mornings 5 to 9 over mornings 10 to 14: " + ", ".join(f"{v:.3f}" for v in lift[f, c]))
        flips = [(h.word(x[d]), h.word(x[d + p15.D1])) for d in x if d + p15.D1 in x]
        print(f"  from one day's run to the next the word changes {np.mean([a != b for a, b in flips]):.0%} of the time, end to end {np.mean([{a, b} == {WORDS[0], WORDS[2]} for a, b in flips]):.1%}")
    # has the European's level moved since May 2026? its water over the American's at the chart's cell, days 9 to 13, this fall's runs against the same dates of the last three
    w = p15.load(data, p15.NEW + (p15.NOW,))
    dates = {k[3] for k in w if p15.winter(k[3]) == p15.NOW}
    dates = {(d.month, d.day) for d in dates}
    for g, name in p15.PLACES.items():
        r = {s: np.divide(*(np.mean([v[8:].mean(1).sum() for k, v in w.items() if k[0] == f and k[2] == g and p15.winter(k[3]) == s and (k[3].month, k[3].day) in dates]) for f in p15.PAIR)) for s in (*p15.NEW, p15.NOW)}
        print(f"{name}: the European's water over the American's, days 9 to 13, {len(dates)} dates: " + ", ".join(f"{s} {v:.2f}" for s, v in r.items()) + f"; this fall over the last three {r[p15.NOW] / np.mean([r[s] for s in p15.NEW]):.2f}")


def invented(fc, k, g, blind=False, swing=0.):
    """{place: {report morning: inches}}: what falls in each five mornings is one member of the run ten days before, at the app's own level, the same member at both places; so the forecasts are as good as they say.
    blind: each winter then gets another winter's snow. swing: each place's winters at 1 - swing to 1 + swing times."""
    out = {c: {} for c in HOME}
    move = dict(zip(SIX, np.roll(SIX, int(g.integers(1, len(SIX)))).tolist())) if blind else {s: s for s in SIX}
    for s in SIX:
        up = {c: g.uniform(1 - swing, 1 + swing) for c in HOME}
        for i in range(0, 170, 5):
            d, f = dt.date(s, 11, 14) + p15.D1 * i, list(o.FAMS)[g.integers(2)]
            m = int(g.integers(p15.MEMBERS[f]))
            for c in HOME:
                if (f, c, d) in fc:
                    for j in FAR:
                        at = d + p15.D1 * j
                        if (at.month, at.day) != (2, 29):
                            at = dt.date(at.year - s + move[s], at.month, at.day)
                        elif blind:
                            continue
                        out[c][at] = float(round(up[c] * k[f, c, s][j - 2] * fc[f, c, d][j - 2, m]))
    return out


KINDS = {"as good as they say": {}, "as good as they say; winters off by up to 40%": dict(swing=.4), "that know only the time of year": dict(blind=True), "that know only the time of year; winters off by up to 40%": dict(blind=True, swing=.4)}


def tried(job):
    data, kind, seeds, draws = job
    (fc, _), k, got = raw(data), factors(data), collections.Counter()
    said, inches = h.against_usual(fc), shown(fc, k)
    for s in seeds:
        for c, v in reading(cases(said, inches, invented(fc, k, np.random.default_rng(s), **KINDS[kind])), draws).items():
            got.update([(c, "words: " + v["words"]), (c, "inches: " + v["inches"]), (c, v["which"])])
    return kind, got


def tries(data, k=60, draws=400):
    total = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(4) as ex:
        for kind, got in ex.map(tried, [(data, kind, range(i, k, 4), draws) for kind in KINDS for i in range(4)]):
            total[kind] += got
    for kind, got in total.items():
        for c, name in HOME.items():
            print(f"forecasts {kind}, {name}, {k} tries: " + ", ".join(f"{w} {n}" for (p, w), n in sorted(got.items()) if p == c), flush=True)


# ---------- the results page ----------
def as_inches(rows):
    """Beside: the word turned back into inches, the usual for the dates times what fell after that word in the other five winters, over the usual."""
    out = []
    for r in rows:
        q = [x for x in rows if x.season != r.season and x.word == r.word]
        out.append(r.usual * sum(x.y for x in q) / sum(x.usual for x in q))
    return np.array(out)


def lean(rows):
    """Beside: where one winter brought 10% more than another, how much more the inches showed (slope on logs)."""
    y, x = (np.log([sum(getattr(r, k) for r in rows if r.season == s) / sum(r.usual for r in rows if r.season == s) for s in SIX]) for k in ("y", "inches"))
    return float(np.polyfit(y, x, 1)[0])


def close_in(inches, have, place, season):
    """The redesign's inches over what fell on mornings 2 and 3 out, report mornings Dec 4 to Apr 6, which both ranges reach."""
    got = [(have[place][at], v[m - 2]) for (c, d), v in inches.items() if c == place and p15.winter(d) == season for m in CLOSE for at in [d + p15.D1 * m] if at in have[place] and dt.date(season, 12, 4) <= at <= dt.date(season + 1, 4, 6)]
    y, x = np.sum(got, 0)
    return x / y


def page(rows, inches, have, n=p15.DRAWS):
    out, pct = reading(rows, n), h.pct
    name = {s: f"{s}-{(s + 1) % 100}" for s in SIX}
    L = ["# Alta and Jackson, ten to fourteen mornings out: the inches and the words", "", "Rules: `research/PLAN.md` section 69. Script: `research/far_utah_wyoming.py`. European and American ensembles, six winters, each with factors and a usual made without it. The five mornings together; brackets: 95%.", "",
         "| Place | The inches | The words | Which held up better: winters right, inches / words | Runs / blocks |", "|---|---|---|---|---|"]
    L += [f"| {HOME[c]} | **{v['inches']}** | **{v['words']}** | **{v['which']}**: {v['right'][0]} / {v['right'][1]} of {len(SIX)} | {sum(v['n'].values())} / {v['blocks']} |" for c, v in out.items()]
    L += ["", "**The words**", "", "| Place | Snow after \"snowier\", of the usual for those dates (runs) | After \"about usual\" | After \"quieter\" | Snowier over quieter, each winter's level taken out | How often more than the usual fell: after each / always |", "|---|---|---|---|---|---|"]
    L += [f"| {HOME[c]} | " + " | ".join(f"{pct(v['share'][k])} ({v['n'][k]})" for k in WORDS) + f" | {v['apart']:.2f} ({v['r'][0]:.2f} to {v['r'][1]:.2f}) | " + " / ".join(pct(v["more"][k]) for k in WORDS) + f" / {pct(v['any'])} |" for c, v in out.items()]
    L += ["", "**Winter by winter**", "", "| Place, winter | What fell, of usual | The inches over what fell, 10 to 14 out | 2 and 3 out | After \"snowier\" / \"about usual\" / \"quieter\", of usual, as it fell | Snowier over quieter |", "|---|---|---|---|---|---|"]
    for c, v in out.items():
        for s, (x, w, y) in v["winters"].items():
            L.append(f"| {HOME[c]}, {name[s]} | {pct(y)} | {x:.2f} | {close_in(inches, have, c, s):.2f} | " + " / ".join(pct(w[k]) for k in WORDS) + f" | {'none' if np.isnan(v['by'][s]) else format(v['by'][s], '.2f')} |")
    L += ["", "**Beside, no reading:** the five mornings' total, against expecting the usual for the dates.", "", "| Place | Six winters, the inches over what fell | Squared miss smaller than the usual's: the inches | The word as inches | The inches over the word: squared miss smaller | Average miss: usual / inches / word as inches | A winter 10% snowier showed in the inches as |", "|---|---|---|---|---|---|---|"]
    for c in HOME:
        r = [x for x in rows if x.place == c]
        y, u, x, w = np.array([q.y for q in r]), np.array([q.usual for q in r]), np.array([q.inches for q in r]), as_inches(r)
        dr = cc.redraw([q.day for q in r], len(FAR), n)
        gain = lambda a, b: (lambda t: f"{pct(1 - t[0])} ({100 * (1 - t[1][1]):.0f} to {100 * (1 - t[1][0]):.0f})")(dr.ratio((a - y) ** 2, (b - y) ** 2))  # noqa: E731,B023
        L.append(f"| {HOME[c]} | {x.sum() / y.sum():.2f} | {gain(x, u)} | {gain(w, u)} | {gain(x, w)} | " + " / ".join(f"{np.abs(q - y).mean():.1f}\"" for q in (u, x, w)) + f" | {10 * lean(r):.0f}% more |")
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 4 and argv[0] == "score" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        (fc, _), have = raw(data), o.reports(data)
        inches = shown(fc, factors(data))
        pathlib.Path(argv[2]).write_text(page(cases(h.against_usual(fc), inches, have), inches, have))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
