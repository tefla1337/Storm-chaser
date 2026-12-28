#!/usr/bin/env python3
"""Past the end of NBM, do "snowier than usual", "about usual" and "quieter than usual" hold up at the Colorado mountains? Rules, readings and limits: research/PLAN.md section 67. One-off.

Usage:
    far_words.py counts DATA                            how often each word would be said: opens no report and no gauge
    far_words.py tries  DATA                            how often each reading comes up on invented reports: opens no report and no gauge
    far_words.py gauges DATA OUT.md --reviewed          the readings in water, at the public snow gauges near the mountains
    far_words.py score  DATA REPORTS OUT.md --reviewed  the readings in inches, at the resorts' own reports
    far_words.py usual  DATA OUT.json                   what each model usually shows on those mornings, by date, into pipeline/far_usual.json (forecasts only)

DATA is a research-data checkout with colorado-chart/ and backtest/obs/. REPORTS is the private Colorado report file, read where it is and never copied; only totals and shares leave. Needs numpy.
"""
import collections
import datetime as dt
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import colorado_chart as cc  # noqa: E402

o, p15, HOME, SIX = cc.o, cc.p15, cc.HOME, cc.SIX
FAR = cc.FAR                                                                      # report mornings 10 to 14
AROUND, LEAST = 30, 10                                                            # days either side of a date that make a model's usual, as p15.Gauge has it; fewer near the season's ends, the same on both sides, and no word with less than LEAST
SNOWIER, QUIETER = 1.25, .75                                                      # of the models' own usual; picked on forecasts alone: each outer word comes up about one time in four
WORDS = ("snowier", "about usual", "quieter")
APART, STEADY = 1.5, 5                                                            # snow after "snowier" over snow after "quieter", and in how many of the six winters it must come out above 1
Case = collections.namedtuple("Case", "place day season word y usual")            # y: what was reported on the five mornings; usual: what those dates brought in the other winters


# ---------- the word ----------
def alone(fc):
    """{(ensemble, place, issue date): how its snow on mornings 10 to 14 compares with what the same model usually shows that far ahead at that time of year}.
    A model's usual is the average of its runs within AROUND days of the date in each other winter it may learn from (colorado_chart.factors: the American's five, the European's two of its era), then of those winters, each alike.
    The runs start Nov 14 and end Apr 2: nearer an end than AROUND days the span shrinks on both sides, or an April date would be set against snowier March ones. So words run from Nov 24 to Mar 23."""
    first = FAR[0] - cc.MORNINGS[0]
    total = {k: float(v[first:first + len(FAR)].sum(0).mean()) for k, v in fc.items()}
    by = collections.defaultdict(list)
    for (f, c, d), v in total.items():
        by[f, c, p15.winter(d)].append(((d - dt.date(p15.winter(d), 10, 1)).days, v))
    by, share = {k: np.array(v) for k, v in by.items()}, {}
    for (f, c, d), v in total.items():
        s, k = p15.winter(d), (d - dt.date(p15.winter(d), 10, 1)).days
        span = min(AROUND, (d - dt.date(s, 11, 14)).days, (dt.date(s + 1, 4, 2) - d).days)
        if span < LEAST:
            continue
        near = [a[np.abs(a[:, 0] - k) <= span, 1] for w in (SIX if f == "gefs" else p15.OLD if s in p15.OLD else p15.NEW) if w != s and (f, c, w) in by for a in [by[f, c, w]]]
        near = [a.mean() for a in near if len(a)]
        if near and np.mean(near) > 0:
            share[f, c, d] = v / np.mean(near)
    return share


def against_usual(fc):
    """{(place, issue date): the plain average of the two ensembles' shares}, for the runs that have both."""
    share = alone(fc)
    return {(c, d): np.mean([share[f, c, d] for f in o.FAMS]) for g, c, d in share if g == "ecmwf" if all((f, c, d) in share for f in o.FAMS)}


def word(x):
    return WORDS[0] if x >= SNOWIER else WORDS[2] if x <= QUIETER else WORDS[1]


# ---------- the readings ----------
def cases(said, have):
    """Every run whose five mornings all have a report."""
    out = []
    for c in HOME:
        u = cc.Usual(have[c])
        for (p, d), x in sorted(said.items()):
            if p == c:
                y, usual = u.total(d, FAR[0], FAR[-1]), u.usual(d, FAR[0], FAR[-1])
                if not np.isnan(y) and not np.isnan(usual):
                    out.append(Case(c, d, p15.winter(d), word(x), y, usual))
    return out


def after(rows, n, weigh=False):
    """{word: snow after it, as a share of the usual for those dates}; "snowier" over "quieter" with each winter's own level at each mountain taken out first, so that a wet or dry winter can't pass for skill, with its 95% and 80% ranges;
    and the same ratio winter by winter. weigh: each mountain alike."""
    size = {c: np.mean([r.usual for r in rows if r.place == c]) if weigh else 1. for c in {r.place for r in rows}}
    y, u = (np.array([getattr(r, k) / size[r.place] for r in rows]) for k in ("y", "usual"))
    w, s = np.array([r.word for r in rows]), np.array([r.season for r in rows])
    group = [(r.place, r.season) for r in rows]
    level = {g: sum(r.y for r in rows if (r.place, r.season) == g) / sum(r.usual for r in rows if (r.place, r.season) == g) for g in set(group)}
    own = np.array([v / level[g] if level[g] else 0. for v, g in zip(y, group)])  # what fell, had that winter been a usual one there
    part = lambda k, y=y: float(y[k].sum() / u[k].sum()) if u[k].sum() else np.nan  # noqa: E731
    a, b = w == WORDS[0], w == WORDS[2]
    (t, tt), (q, qq), (v, vv), (x, xx) = cc.redraw([r.day for r in rows], len(FAR), n).sums(own * a, u * a, own * b, u * b)
    with np.errstate(invalid="ignore", divide="ignore"):
        drawn = tt / qq / (vv / xx)
        by = {z: float(np.divide(part(a & (s == z), own), part(b & (s == z), own))) for z in SIX}
        apart = float(np.divide(t, q) / np.divide(v, x))
    return dict(share={k: part(w == k) for k in WORDS}, n={k: int((w == k).sum()) for k in WORDS}, apart=apart, r=p15.span(drawn), low=p15.span(drawn, (10, 90))[0], by=by,
                more={k: float((y > u)[w == k].mean()) if (w == k).any() else np.nan for k in WORDS}, any=float((y > u).mean()), blocks=len({(r.season, (r.day - dt.date(r.season, 11, 14)).days // 10) for r in rows}))


def in_order(v):
    """More after "snowier" than after "about usual", and more after that than after "quieter"; as it fell, no level taken out."""
    return v["share"][WORDS[0]] > v["share"][WORDS[1]] > v["share"][WORDS[2]]


def reading(rows, n=p15.DRAWS):
    """({mountain: its numbers and its word}, the five together)"""
    five = after(rows, n, weigh=True)
    five["steady"] = sum(v > 1 for v in five["by"].values())                      # a winter that never said one of the two words counts against it
    right = in_order(five) and five["share"][WORDS[0]] > 1 > five["share"][WORDS[2]]
    five["says"] = "The words mean something" if five["apart"] >= APART and five["r"][0] > 1 and right else "Too weak to say" if five["r"][1] < APART or five["r"][0] <= 1 else "Not settled"
    five["winters"] = "Holds from winter to winter" if five["steady"] >= STEADY else "Not steady"
    out = {}
    for c in HOME:
        out[c] = after([r for r in rows if r.place == c], n)
        good = five["says"] == "The words mean something" and five["winters"] == "Holds from winter to winter" and out[c]["apart"] >= APART and out[c]["low"] > 1 and in_order(out[c])
        out[c]["says"] = "Say it" if good else "Leave it out"
    return out, five


# ---------- forecasts only ----------
def counts(data):
    said = against_usual(cc.load(data))
    print("forecasts only: no report and no gauge is opened")
    for c, name in HOME.items():
        x = {d: v for (p, d), v in said.items() if p == c}
        w = collections.Counter(word(v) for v in x.values())
        print(f"{name}: {len(x)} runs; " + ", ".join(f"{k} {w[k] / len(x):.0%}" for k in WORDS) + "; the average run by winter, of usual: " + ", ".join(f"{np.mean([v for d, v in x.items() if p15.winter(d) == s]):.2f}" for s in SIX))
    ds = sorted({d for _, d in said})
    same = np.mean([len({word(said[c, d]) for c in HOME if (c, d) in said}) == 1 for d in ds])
    flips = [(word(said[c, d]), word(said[c, d + p15.D1])) for c, d in said if (c, d + p15.D1) in said]
    print(f"{len(ds)} runs; all five mountains get the same word on {same:.0%}; from one day's run to the next the word changes {np.mean([a != b for a, b in flips]):.0%} of the time, and goes from one end to the other {np.mean([{a, b} == {WORDS[0], WORDS[2]} for a, b in flips]):.1%}")


def usual(fc):
    """{ensemble: {place: {first morning: [inches, no factor, from that morning to the 14th, for a run on Nov 24, Nov 25 ... Mar 23]}}}: against_usual's own average, on every winter a live run may learn from (the American's six, the European's last three)."""
    out = {}
    for f in o.FAMS:
        for c in dict.fromkeys(p for g, p, _ in fc if g == f):
            runs = [(p15.winter(d), (d - dt.date(p15.winter(d), 10, 1)).days, v.mean(1)) for (g, p, d), v in fc.items() if (g, p) == (f, c) and p15.winter(d) in (SIX if f == "gefs" else p15.NEW)]
            for m in (10, 11, 12, 13):                                                     # 12 and 13: the late part of the first two (section 70)
                by = {s: np.array([(k, v[m - cc.MORNINGS[0]:].sum()) for w, k, v in runs if w == s]) for s in {r[0] for r in runs}}
                line = []
                for k in range(54, 174):                                          # days from Oct 1: Nov 24 to Mar 23; the runs go from 44 to 183
                    span = min(AROUND, k - 44, 183 - k)
                    line.append(round(float(np.mean([a[np.abs(a[:, 0] - k) <= span, 1].mean() for a in by.values()])), 3))
                out.setdefault(o.FAMS[f], {}).setdefault(c, {})[str(m)] = line
    return out


def save_usual(fc, f):
    """Puts these places' usual into the feed's file and leaves the others there as they are."""
    held = json.loads(f.read_text()) if f.exists() else {}
    f.write_text(json.dumps({n: held.get(n, {}) | by for n, by in usual(fc).items()}, separators=(",", ":")) + "\n")


SWING = "; winters off by up to 40%"                                               # each mountain's reports in each winter at 0.6 to 1.4 times, each on its own
KINDS = {k + x: v for k, v in {"as good as they say": lambda k: (), "that know only the time of year": lambda k: tuple(HOME), "that know only the time of year at this one mountain": lambda k: (list(HOME)[k % 5],)}.items() for x in ("", SWING)}


def tried(job):
    data, kind, seeds, draws = job
    fc, got = cc.load(data), collections.defaultdict(collections.Counter)
    said = against_usual(fc)
    for k in seeds:
        g = np.random.default_rng(k)
        blind = KINDS[kind](k)
        have = cc.invented(fc, g, blind)
        if SWING in kind:
            have = {c: {d: v * up[p15.winter(d)] for d, v in days.items()} for c, days in have.items() for up in [dict(zip(SIX, g.uniform(.6, 1.4, len(SIX))))]}
        out, five = reading(cases(said, have), draws)
        got["the five together"].update([five["says"], five["winters"]])
        for c, v in out.items():
            if len(blind) != 1 or c in blind:
                got["that mountain" if len(blind) == 1 else c].update([v["says"]])
    return kind, dict(got)


def tries(data, k=60, draws=400):
    total = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(4) as ex:
        for kind, got in ex.map(tried, [(data, kind, range(i, k, 4), draws) for kind in KINDS for i in range(4)]):
            for c, v in got.items():
                total[kind, c] += v
    for (kind, c), v in total.items():
        print(f"forecasts {kind}, {HOME.get(c, c)}, {k} tries: " + ", ".join(f"{w} {n}" for w, n in sorted(v.items())), flush=True)


# ---------- why a whole winter can run high: beside, no reading ----------
def why(fc, have):
    """Rows of [mountain, winter, what fell a morning, then over what fell: the two ensembles as they come and corrected on mornings 10 to 14, corrected on mornings 2 and 3; the average miss of three-morning totals first due 10 to 12, as they come / corrected].
    Corrected: each ensemble times its factor made without that winter. Report mornings Nov 24 to Apr 4 only, which both ranges reach."""
    k, out = cc.factors(fc, have), []
    both = {"raw": cc.rows(fc, dict.fromkeys(k, 1.)), "corrected": cc.rows(fc, k)}
    for c in HOME:
        ws = {n: cc.windows(rs, have, c, cc.MAIN) for n, rs in both.items()}
        for s in SIX:
            level, fell = {}, np.nan
            for n, ms in (("raw", FAR), ("corrected", FAR), ("corrected", range(2, 4))):
                got = [(have[c][at], np.mean([r.x[f][m - cc.MORNINGS[0]].mean() for f in o.FAMS])) for r in both[n] if r.place == c and r.season == s for m in ms
                       for at in [r.day + p15.D1 * m] if at in have[c] and dt.date(s, 11, 24) <= at <= dt.date(s + 1, 4, 4)]
                y, x = np.mean(got, 0) if got else (np.nan, np.nan)
                level[n, ms[0]] = x / y
                fell = y if ms == FAR else fell
            miss = [np.abs(w.avg - w.y)[np.array([dt.date(s, 11, 24) <= d + p15.D1 * int(m) and d + p15.D1 * int(m + 2) <= dt.date(s + 1, 4, 4) for d, m in zip(w.day, w.first)])].mean() for w in ws.values()]
            out.append([c, s, fell, level["raw", 10], level["corrected", 10], level["corrected", 2], *miss])
    return out


def why_page(fc, have, unit):
    q, rows_ = "\"" if unit == "inches of snow" else "\" of water", why(fc, have)
    closer = [abs(np.log(r[4])) < abs(np.log(r[3])) for r in rows_]
    L = ["", "**Why a whole winter can run high** (no reading). Over what fell, report mornings Nov 24 to Apr 4; corrected with factors made without that winter.", "",
         "| Mountain, winter | Fell a morning | As they come, 10 to 14 out | Corrected, 10 to 14 out | Corrected, 2 and 3 out | Average miss of three mornings, as they come / corrected |", "|---|---|---|---|---|---|"]
    L += [f"| {HOME[c]}, {s}-{(s + 1) % 100} | {y:.2f}{q} | {a:.2f} | {b:.2f} | {n:.2f} | {m:.2f}{q} / {mm:.2f}{q} |" for c, s, y, a, b, n, m, mm in rows_]
    return "\n".join(L + ["", f"As they come they were low in {sum(r[3] < 1 for r in rows_)} of {len(rows_)}; corrected was closer in {sum(closer)}."]) + "\n"


# ---------- the results page ----------
pct = lambda v: "none" if np.isnan(v) else f"{100 * v:.0f}%"  # noqa: E731


def page(said, have, unit, words=True):
    """words: the readings' words. The gauges get none (section 67)."""
    out, five = reading(cases(said, have))
    line = lambda name, v, w: (f"| {name} | {w} | " + " | ".join(f"{pct(v['share'][k])} ({v['n'][k]})" for k in WORDS) + f" | {v['apart']:.2f} ({v['r'][0]:.2f} to {v['r'][1]:.2f}; {v['low']:.2f}) | "  # noqa: E731
                               + " / ".join(pct(v["more"][k]) for k in WORDS) + f" / {pct(v['any'])} | {v['blocks']} |")
    L = [f"# Snowier or quieter than usual, ten to fourteen mornings out, in {unit}", "", "Rules: `research/PLAN.md` section 67. Script: `research/far_words.py`. Totals and shares only; no report is listed." + ("" if words else " **The gauges give no word: numbers to look at only.**"), "",
         "| Mountain | Word | Snow after \"snowier\", of the usual for those dates (runs) | After \"about usual\" | After \"quieter\" | Snowier over quieter, each winter's level taken out (95%; low end of the 80% range) | How often more than the usual fell: after each / always | Blocks |", "|---|---|---|---|---|---|---|---|"]
    L += [line(HOME[c], v, f"**{v['says']}**" if words else "none") for c, v in out.items()]
    L += [line("The five together", five, f"{five['says']}. {five['winters']}" if words else "none"), "",
          f"**Winter by winter,** snow after \"snowier\" over snow after \"quieter\" (above 1 in {five['steady']} of {len(SIX)}, the five together):", "", "| | " + " | ".join(f"{s}-{(s + 1) % 100}" for s in SIX) + " |", "|---|" + "---|" * len(SIX)]
    L += [f"| {n} | " + " | ".join("none" if np.isnan(v["by"][s]) else f"{v['by'][s]:.2f}" for s in SIX) + " |" for n, v in [*((HOME[c], v) for c, v in out.items()), ("The five together", five)]]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 3 and argv[0] == "usual":
        save_usual(cc.load(pathlib.Path(argv[1])), pathlib.Path(argv[2]))
    elif len(argv) == 4 and argv[0] == "gauges" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        have, unit = cc.gauges(data), "inches of water"
        pathlib.Path(argv[2]).write_text(page(against_usual(cc.load(data)), have, unit, words=False) + why_page(cc.load(data, "water"), have, unit))
    elif len(argv) == 5 and argv[0] == "score" and argv[4] == "--reviewed":
        fc, have, unit = cc.load(pathlib.Path(argv[1])), cc.reports(argv[2]), "inches of snow"
        pathlib.Path(argv[3]).write_text(page(against_usual(fc), have, unit) + why_page(fc, have, unit))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
