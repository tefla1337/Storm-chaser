#!/usr/bin/env python3
"""Alta and Jackson past day 10: can a stretch be said to lean early or late, and does "snowier" or "quieter than usual" hold when only one of the two ensembles says it? Rules, readings and limits: research/PLAN.md section 71. One-off, on the code of sections 67, 69 and 70.

Usage:
    far_lean.py counts DATA                    how often each would be said: opens no report
    far_lean.py tries  DATA                    how often each reading comes up on invented reports: opens no report
    far_lean.py score  DATA OUT.md --reviewed  the readings, at Alta's Collins stake and Rendezvous Bowl's

DATA is a research-data checkout with our-start/, our-start/far/, ensembles/daily/, backtest/obs/, rendezvous-bowl/. Needs numpy.
"""
import collections
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import far_detail as fd  # noqa: E402
import far_utah_wyoming as uw  # noqa: E402

h, cc, o, p15, SIX, WORDS, HOME = uw.h, uw.cc, uw.o, uw.p15, uw.SIX, uw.WORDS, uw.HOME
MAIN, BESIDE = fd.SPANS
Case = collections.namedtuple("Case", "place day season word lean votes y usual early early_usual late late_usual")   # lean: early's share of the models' usual less late's; votes: ensembles whose own share is past the word's line; y: what fell on all the mornings


# ---------- the cases ----------
def say(fc, span=MAIN):
    """{(place, run date): (share of usual, early's less late's, how many ensembles say the word on their own)}"""
    a, b = fd.SPANS[span]
    old, h.FAR = h.FAR, range(a[0], b[-1] + 1)
    try:
        each = h.alone(fc)
    finally:
        h.FAR = old
    return {k: (of, lean, sum(h.word(each[f, *k]) == h.word(of) for f in o.FAMS)) for k, (of, lean) in fd.say(fc, span).items()}


def cases(said, have, span=MAIN):
    """Every run whose mornings all have a report."""
    (a, b), out = fd.SPANS[span], []
    for c in HOME:
        u = cc.Usual(have[c])
        for (p, d), (of, lean, votes) in sorted(said.items()):
            if p == c:
                e, l, ue, ul = u.total(d, a[0], a[-1]), u.total(d, b[0], b[-1]), u.usual(d, a[0], a[-1]), u.usual(d, b[0], b[-1])
                if not np.isnan(e + l + ue + ul):
                    out.append(Case(c, d, p15.winter(d), h.word(of), lean, votes, e + l, ue + ul, e, ue, l, ul))
    return out


# ---------- the readings, one place's rows ----------
def split(rows, n):
    """{"both", "one": snow after "snowier" over snow after "quieter", when both ensembles say the word on their own and when only one does; each winter's own level, all its runs, taken out first}"""
    word, votes, y, u, s, own = (*(fd.col(rows, k) for k in ("word", "votes", "y", "usual", "season")), fd.own(rows))
    draws, out = cc.redraw([r.day for r in rows], 5, n), {}
    for name, v in (("both", 2), ("one", 1)):
        a, b = (votes == v) & (word == WORDS[0]), (votes == v) & (word == WORDS[2])
        share = lambda k: float(y[k].sum() / u[k].sum()) if k.any() else np.nan  # noqa: E731,B023
        with np.errstate(invalid="ignore", divide="ignore"):
            (_, q), (_, w), (_, e), (_, r) = draws.sums(own * a, u * a, own * b, u * b)
            by = {z: float(np.divide(*(np.divide(own[k & (s == z)].sum(), u[k & (s == z)].sum()) for k in (a, b)))) for z in SIX}
            out[name] = dict(r=float(np.divide(own[a].sum(), u[a].sum()) / np.divide(own[b].sum(), u[b].sum())), span=p15.span(q / w / (e / r)), n=(int(a.sum()), int(b.sum())), share=(share(a), share(b)), by=by,
                             more=tuple(float((y > u)[k].mean()) if k.any() else np.nan for k in (a, b)))
    return out


def says_one(v):
    return "Holds with one" if v["r"] >= h.APART and v["span"][0] > 1 and v["share"][0] > 1 > v["share"][1] else "Not shown with one"


def readings(rows, n=p15.DRAWS):
    """{place: (early or late, one or both, their two words)}"""
    out = {}
    for c in HOME:
        r = [x for x in rows if x.place == c]
        lean, votes = fd.when(r, n), split(r, n)
        out[c] = lean, votes, fd.says_when(lean), says_one(votes["one"])
    return out


# ---------- forecasts only ----------
def counts(data):
    fc = uw.raw(data)[0]
    print("forecasts only: no report is opened")
    for span in fd.SPANS:
        said = say(fc, span)
        for c, name in HOME.items():
            x = {d: v for (p, d), v in said.items() if p == c}
            lean, side = np.array([v[1] for v in x.values()]), {d: int(np.sign(v[1])) * (abs(v[1]) >= fd.LEAN) for d, v in x.items()}
            flips = [side[d] * side[d + p15.D1] < 0 for d in x if d + p15.D1 in x]
            outer = collections.Counter((h.word(v[0]), v[2]) for v in x.values())
            print(f"{name}, {span}: {len(x)} runs; leans early {(lean >= fd.LEAN).mean():.0%}, late {(lean <= -fd.LEAN).mean():.0%}, turns about from one day's run to the next {np.mean(flips):.1%}; "
                  + "; ".join(f"\"{w}\" from both {outer[w, 2]}, from one {outer[w, 1]}, from neither {outer[w, 0]}" for w in WORDS))


KINDS = [*uw.KINDS, fd.TURNED]


def tried(job):
    data, kind, seeds, draws = job
    fc, k = uw.raw(data)[0], uw.factors(data)
    said, got, size = say(fc), collections.Counter(), collections.defaultdict(list)
    for s in seeds:
        g = np.random.default_rng(s)
        have = uw.invented(fc, k, g, **uw.KINDS.get(kind, {}))
        x = said
        if kind == fd.TURNED:
            turn = fd.turned({q: v[:2] for q, v in said.items()}, g)
            x = {q: (*turn[q], v[2]) for q, v in said.items()}
        for c, (lean, votes, *words) in readings(cases(x, have), draws).items():
            got.update((c, w) for w in words)
            for name, v in (("early or late", lean["r"]), ("both", votes["both"]["r"]), ("one", votes["one"]["r"])):
                size[c, name].append(v)
    return kind, got, dict(size)


def tries(data, k=60, draws=400):
    got, size = collections.defaultdict(collections.Counter), collections.defaultdict(list)
    with ProcessPoolExecutor(4) as ex:
        for kind, g, z in ex.map(tried, [(data, kind, range(i, k, 4), draws) for kind in KINDS for i in range(4)]):
            got[kind] += g
            for q, v in z.items():
                size[kind, *q] += v
    for kind in KINDS:
        for c, name in HOME.items():
            print(f"forecasts {kind}, {name}, {k} tries: " + ", ".join(f"{w} {n}" for (p, w), n in sorted(got[kind].items()) if p == c)
                  + "; the middle try's ratio: " + ", ".join(f"{q} {np.median(size[kind, c, q]):.2f}" for q in ("early or late", "both", "one")), flush=True)


# ---------- the results page ----------
def page(fc, have, n=p15.DRAWS):
    pct, two, rng = h.pct, fd.two, fd.rng
    L = ["# Alta and Jackson, ten to fourteen mornings out: early or late, and a word only one ensemble says", "", "Rules: `research/PLAN.md` section 71. Script: `research/far_lean.py`. Six winters, each against a usual made without it. Brackets: 95%. Totals and shares only."]
    for span in fd.SPANS:
        rows = cases(say(fc, span), have, span)
        got = readings(rows, n)
        tell = lambda w: f"**{w}**. " if span == MAIN else ""  # noqa: E731,B023
        L += ["", f"## {span[0].upper() + span[1:]}{'' if span == MAIN else ' (beside, no reading)'}", "",
              "| Place (runs) | 1. Early or late: early snow over late, each of its usual, after \"leans early\" over after \"leans late\" | After \"leans early\" (runs) | After \"leans late\" (runs) | The early mornings did better: after \"leans early\" / after \"leans late\" / always |", "|---|---|---|---|---|"]
        L += [f"| {HOME[c]} ({sum(r.place == c for r in rows)}) | {tell(w)}{two(v['r'])} ({rng(v['span'])}) | {two(v['early'])} ({v['n'][0]}) | {two(v['late'])} ({v['n'][1]}) | {pct(v['right'][0])} / {pct(1 - v['right'][1])} / {pct(v['any'])} |" for c, (v, _, w, _) in got.items()]
        L += ["", "| Place, who says the word | 2. Snowier over quieter, each winter's level taken out | After \"snowier\", of the usual (runs) | After \"quieter\" (runs) | More than the usual fell after each |", "|---|---|---|---|---|"]
        L += [f"| {HOME[c]}, {'both ensembles' if k == 'both' else 'only one'} | {tell(w) if k == 'one' else ''}{two(v[k]['r'])} ({rng(v[k]['span'])}) | {pct(v[k]['share'][0])} ({v[k]['n'][0]}) | {pct(v[k]['share'][1])} ({v[k]['n'][1]}) | {pct(v[k]['more'][0])} / {pct(v[k]['more'][1])} |"
              for c, (_, v, _, w) in got.items() for k in ("both", "one")]
        L += ["", "| Winter by winter | " + " | ".join(f"{s}-{(s + 1) % 100}" for s in SIX) + " |", "|---|" + "---|" * len(SIX)]
        L += [f"| {HOME[c]}, {name} | " + " | ".join(two(by[s]) for s in SIX) + " |" for c, (v, x, *_) in got.items() for name, by in (("early or late", v["by"]), ("snowier over quieter, both", x["both"]["by"]), ("only one", x["one"]["by"]))]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 4 and argv[0] == "score" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        pathlib.Path(argv[2]).write_text(page(uw.raw(data)[0], o.reports(data)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
