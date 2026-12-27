#!/usr/bin/env python3
"""Alta and Jackson past day 10: do the inches run off by whole winters, and do "snowier", "about usual" and "quieter than usual" hold up better? Rules, readings and limits: research/PLAN.md section 69. One-off, on section 67's code (far_words.py).

Usage:
    far_utah_wyoming.py counts DATA                    how often each word would be said, the American's snow ratio past hour 240: opens no report
    far_utah_wyoming.py tries  DATA                    how often each reading comes up on invented reports: opens no report
    far_utah_wyoming.py score  DATA OUT.md --reviewed  the readings, at Alta's Collins stake and Rendezvous Bowl's
    far_utah_wyoming.py usual  DATA OUT.json           what each model usually shows there on those mornings, by date, into pipeline/far_usual.json (forecasts only)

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


def as_inches(rows):
    """The word turned back into inches: the usual for the dates, times what fell after that word in the other five winters over the usual. One place's rows; a word no other winter said there stands for the usual itself."""
    fell = collections.defaultdict(lambda: np.zeros(2))
    for r in rows:
        fell[r.word, r.season] += r.y, r.usual
    share = {}
    for s in SIX:
        for w in WORDS:
            y, u = sum((v for (k, z), v in fell.items() if k == w and z != s), np.zeros(2))
            share[w, s] = y / u if u else 1.
    return np.array([r.usual * share[r.word, r.season] for r in rows])


def levels(rows, *amounts):
    """{winter: [each amount over what fell]}, the runs of one place added up."""
    y, s = np.array([r.y for r in rows]), np.array([r.season for r in rows])
    return {z: [float(a[s == z].sum() / y[s == z].sum()) for a in amounts] for z in SIX}


def off(level):
    """Winters that came to less than LOW or more than HIGH of what fell."""
    return sum(not LOW <= v <= HIGH for v in level)


def says_words(v):
    """Section 67's words, with each place standing alone: its whole 95% range must be above 1, where the five in Colorado carried the proof together."""
    share = v["share"]
    good = v["apart"] >= h.APART and v["r"][0] > 1 and h.in_order(v) and share[WORDS[0]] > 1 > share[WORDS[2]]
    return "Not shown to mean anything" if not good else "Hold" if sum(x > 1 for x in v["by"].values()) >= h.STEADY else "Mean something, but not steady"


def says_inches(n):
    """n: winters off."""
    return "Hold" if n == 0 else "One winter off" if n == 1 else "Run off by whole winters"


def says_which(r):
    """r: the 95% range of how much smaller the inches' squared miss is than that of the word read as inches."""
    return "The inches hold up better" if r[0] > 0 else "The word holds up better" if r[1] < 0 else "No difference shown"


def then(words, inches, which, gain):
    """Section 69's "What it leads to", for one place. gain: the 95% range of how much smaller the inches' squared miss is than the usual's."""
    if words != "Hold":
        return "The inches stay, no word" if gain[0] > 0 else "Ask him: neither past NBM"
    if which == "The word holds up better":
        return "Ask him: the word in place of the inches"
    return "Nothing asked" if inches == "Hold" else "Ask him: the inches stay, with the word over them"


def smaller(dr, a, b, y):
    """How much smaller the squared miss of a is than b's, and its 95% range."""
    v, r = dr.ratio((a - y) ** 2, (b - y) ** 2)
    return 1 - v, (1 - r[1], 1 - r[0])


def reading(rows, n=p15.DRAWS):
    out = {}
    for c in HOME:
        r = [x for x in rows if x.place == c]
        y, u, x, w = np.array([q.y for q in r]), np.array([q.usual for q in r]), np.array([q.inches for q in r]), as_inches(r)
        v, dr, level = h.after(r, n), cc.redraw([q.day for q in r], len(FAR), n), levels(r, x, w, u)
        over = smaller(dr, x, w, y)
        gain = [smaller(dr, a, u, y) for a in (x, w)]
        says = says_words(v), says_inches(off(a[0] for a in level.values())), says_which(over[1])
        out[c] = dict(v, level=level, over=over, gain=gain, miss=[float(np.abs(a - y).mean()) for a in (u, x, w)], total=float(x.sum() / y.sum()), words=says[0], inches=says[1], which=says[2], then=then(*says, gain[0][1]))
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
            got.update([(c, "words: " + v["words"]), (c, "inches: " + v["inches"]), (c, v["which"]), (c, "then: " + v["then"])])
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
    span = lambda v: f"{pct(v[0])} ({100 * v[1][0]:.0f} to {100 * v[1][1]:.0f})"  # noqa: E731
    L = ["# Alta and Jackson, ten to fourteen mornings out: the inches and the words", "", "Rules: `research/PLAN.md` section 69. Script: `research/far_utah_wyoming.py`. European and American ensembles, six winters, each with factors and a usual made without it. The five mornings together; brackets: 95%.", "",
         "| Place | 1. The inches, winters off | 2. The words | 3. Which held up better: the inches' squared miss smaller than the word's, read as inches | What it leads to | Runs / blocks |", "|---|---|---|---|---|---|"]
    L += [f"| {HOME[c]} | **{v['inches']}**, {off(a[0] for a in v['level'].values())} of {len(SIX)} (the word as inches {off(a[1] for a in v['level'].values())}, the usual {off(a[2] for a in v['level'].values())}) | **{v['words']}** | **{v['which']}**, {span(v['over'])} | {v['then']} | {sum(v['n'].values())} / {v['blocks']} |" for c, v in out.items()]
    L += ["", "**The words**", "", "| Place | Snow after \"snowier\", of the usual for those dates (runs) | After \"about usual\" | After \"quieter\" | Snowier over quieter, each winter's level taken out | How often more than the usual fell: after each / always |", "|---|---|---|---|---|---|"]
    L += [f"| {HOME[c]} | " + " | ".join(f"{pct(v['share'][k])} ({v['n'][k]})" for k in WORDS) + f" | {v['apart']:.2f} ({v['r'][0]:.2f} to {v['r'][1]:.2f}) | " + " / ".join(pct(v["more"][k]) for k in WORDS) + f" / {pct(v['any'])} |" for c, v in out.items()]
    L += ["", "**Winter by winter**", "", "| Place, winter | What fell, of usual | Over what fell: the inches / the word as inches / the usual | The inches 2 and 3 mornings out | After \"snowier\" / \"about usual\" / \"quieter\", of usual, as it fell | Snowier over quieter |", "|---|---|---|---|---|---|"]
    for c, v in out.items():
        for s, (x, w, u) in v["level"].items():
            r = [q for q in rows if q.place == c and q.season == s]
            part = [sum(q.y for q in r if q.word == k) / (sum(q.usual for q in r if q.word == k) or np.nan) for k in WORDS]
            L.append(f"| {HOME[c]}, {s}-{(s + 1) % 100} | {pct(1 / u)} | {x:.2f} / {w:.2f} / {u:.2f} | {close_in(inches, have, c, s):.2f} | " + " / ".join(map(pct, part)) + f" | {'none' if np.isnan(v['by'][s]) else format(v['by'][s], '.2f')} |")
    L += ["", "**Beside, no reading:** the five mornings' total, against expecting the usual for the dates.", "", "| Place | Six winters, the inches over what fell | Squared miss smaller than the usual's: the inches | The word as inches | Average miss: the usual / the inches / the word as inches | A winter 10% snowier showed in the inches as |", "|---|---|---|---|---|---|"]
    L += [f"| {HOME[c]} | {v['total']:.2f} | {span(v['gain'][0])} | {span(v['gain'][1])} | " + " / ".join(f"{q:.1f}\"" for q in v["miss"]) + f" | {10 * lean([r for r in rows if r.place == c]):.0f}% more |" for c, v in out.items()]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 3 and argv[0] == "usual":
        h.save_usual(raw(pathlib.Path(argv[1]))[0], pathlib.Path(argv[2]))
    elif len(argv) == 4 and argv[0] == "score" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        (fc, _), have = raw(data), o.reports(data)
        inches = shown(fc, factors(data))
        pathlib.Path(argv[2]).write_text(page(cases(h.against_usual(fc), inches, have), inches, have))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
