#!/usr/bin/env python3
"""Checks for the warm line at Alta (research/PLAN.md section 75). Invented data only; no network, no pytest.
Run: python3 pipeline/test_warm_line.py        (exits 1 on the first failure)"""
import datetime as dt
import gzip
import pathlib
import re
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "research")]
import warm_line as w  # noqa: E402

D, g, o, bo = dt.date, w.rg, w.o, w.bo
close = lambda a, b, by=1e-9: abs(a - b) < by  # noqa: E731


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(*a):
    try:
        w.main(list(a))
    except SystemExit as e:
        return str(e)
    return ""


def row(warm=-10., first=D(2025, 1, 10), lead=4, n=2, utah=10., chart=20., read=-10., y=None):
    return g.Row("CLN", first - dt.timedelta(days=lead), lead, n, o.p15.winter(first), utah, chart, read, warm, warm, y)


def call(warm=-6., first=D(2010, 1, 10), now=10., y=10., lead=4):
    return bo.Call("CLN", first - dt.timedelta(days=lead), lead, 2, o.p15.winter(first), warm, now, now, np.nan, y)


# ---------- the line, and what goes out slowly ----------
check([w.fade(row(t)) for t in (-9., -8., -7., -6., -3.)] == [20, 20, 15.5, 11, 11], "fade: all of the chart at -8 C, half at -7, none at -6, the rest today's start")
check(w.fade(row(-7., chart=4.9)) == w.fade(row(chart=None)) == 11 and w.fade(row(-7., D(2024, 12, 20))) == 15 and w.fade(row(-7., D(2025, 4, 20))) == 10, "a chart under 5 inches or none: today's start; before January no tenth; outside the chart's months neither")
check(w.NUMBER["m21"] is g.m21 and [w.near(row(t)) for t in (-9.1, -9., -5., -4.9)] == [False, True, True, False], "m21 is regrade.py's; near the line is -9 to -5 C")
off = w.arithmetic()
check(off[14] > -.1 and off[14] < .1 and -1.3 < off[10] < -1 and all(a < b for a, b in zip(off.values(), list(off.values())[1:])), "the read-back at a true -7 C: right near 14 m/s, 1.1 C too cold at 10, colder the calmer it is")

# ---------- from one run to the next ----------
later = lambda r, **k: r._replace(day=r.day + dt.timedelta(days=1), first=r.first - 1, **k)  # noqa: E731
a, b = row(-7.5, read=-8.), row(-10., D(2025, 2, 1), lead=5)
rows = [a, later(a, warm=-6.5, crest=-6.5, read=-7.4), b, later(b, chart=24.), row(-10., D(2025, 3, 1)), row(-10., D(2025, 3, 9), utah=2., chart=3.), later(row(-10., D(2025, 3, 9), utah=2., chart=3.))]
ps = w.a_day_apart(rows)
check(ps == [(rows[0], rows[1]), (rows[2], rows[3])], "the same mornings from the run a day later, where the first is a storm and the second is there")
check([w.moves(ps, k).tolist() for k in ("m14", "m21")] == [[0, 4], [9, 4]] and close(w.moves(ps, "fade")[0], 4.5), "how far each version's number moves")
check([w.crossed(ps, k).tolist() for k in ("m14", "m21")] == [[False, False], [True, False]], "which pairs change sides, each by its own temperature")
less, (was, now) = w.steadier(ps)
check(close(less, .5) and close(was, 9) and close(now, 4.5), "fade's 90th percentile beside m21's, only on the pairs near the line")

# ---------- the older winters ----------
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "our-start").mkdir()
    for f in o.FAMS:
        with gzip.open(root / f"our-start/2024-{f}.csv.gz", "wt") as h:
            h.write("issue,place,morning,what," + ",".join(f"m{i}" for i in range(7)) + "\n")
            for i in range(30):
                t = -6. if i % 2 else -11.
                for p in ("CLN", "JHRV"):
                    for m in o.MORNINGS:
                        for what, v in (("water", .4), ("chart", 4.), ("utah", 5.), ("warm", .4 * t)):
                            h.write(f"{D(2024, 12, 10) + dt.timedelta(days=i)},{p},{m},{what}," + ",".join([f"{v:.3f}"] * 5 + [f"{2 * v:.3f}"] * 2) + "\n")      # the last two members are twice as wet
    was = bo.RECENT, g.SEASONS, w.level
    bo.RECENT, g.SEASONS = [2024], (2024,)
    up = bo.old_levels(root, None, g.LEVEL)["CLN"]
    check(close(up, (1.799 + 1.738) / 2 * 5 / (4 / .9)) and close(w.level(root)["CLN"], up), "the older winters' level from Utah's as written down: no runs folder is opened")
    w.level = lambda data: {"CLN": 1.8}
    got = w.five(root)
    bo.RECENT, g.SEASONS, w.level = was
check(got and all(close(c.middle, 1.8 / .9 * 4 * c.n) for c in got) and {round(c.warm, 6) for c in got} == {-6., -11.}, "calls from the first five members alone, their inches and temperature")
check(all(close(c.now, c.middle * (1.1 if w.tenth(c) else 1)) for c in got) and {c.first for c in got} == set(range(4, 9)) and {w.tenth(c) for c in got} == {True, False}, "4 to 8 mornings out, with the tenth from January 1")
warm = [c for c in got if c.warm > -7]
both = [g.Row("CLN", c.day, c.first, c.n, c.season, c.middle * .8, c.middle * (1.2 if w.tenth(c) else 1.4), -10., -10., -10., None) for c in got]
s = w.shares(both, got)
check(close(s[True][0], .8) and close(s[True][1], 1.2 / 1.1) and close(s[False][0], .8) and close(s[False][1], 1.4), "today's start and the chart's middle over the five members' start, each part of the winter by itself")
q = w.sides([call(), call(-7.1), call(first=D(2009, 12, 20))], {True: (.9, 1.1), False: (.7, 1.)})
check([(round(a, 6), round(b, 6)) for _, a, b in q] == [(9, 11), (7, 10)], "the stand-ins, warm calls only")

n = lambda *v: np.array(v, float)  # noqa: E731
check(w.older_words(n(9, 9, 9), n(12, 12, 12), n(9, 9, 12), n(1, 2, 3))[0] == w.HOLDS, "nearer: closer on average and in two winters of three")
check(w.older_words(n(9, 9, 9), n(12, 12, 12), n(9, 12, 12), n(1, 2, 3))[0] == w.NOT and w.older_words(n(9, 9, 9), n(12, 12, 12), n(9, 9, 30), n(1, 2, 3))[0] == w.HOLDS, "not when it is further off")
check(w.older_words(n(9, 9), n(12, 12), n(0, 12), n(1, 2))[0] == w.NOT, "nor in just half of the winters")

# ---------- the readings and the page ----------
m14, own, y = n(20, 20, 9), n(11, 11, 9), n(11, 19, 0)
check(w.first_words(m14, own, y, "No clear difference") == w.PUT and w.first_words(m14, own, n(20, 14, 0), "No clear difference") == w.KEEP and w.first_words(m14, own, y, "Worse on past storms") == w.KEEP, "own is put forward unless it is further off on the totals it changes, or reads Worse")
rng = np.random.default_rng(1)
rows = [row(t, D(s, m, 1) + dt.timedelta(days=i), lead, 2, 8., 16. + lead, t - 1, float(rng.integers(2, 25))) for s in range(2021, 2025) for m in (1, 12) for i in range(12) for lead in (4, 5) for t in ((-10., -7.8, -6.5, -5.)[i % 4],)]
old = [(c, .9 * c.now, 1.1 * c.now) for s in range(2005, 2012) for m in (1, 12) for i in range(3) for c in (call(first=D(s, m, 14 + i), y=float(rng.integers(2, 25))),)]
page = w.page(rows, rows, old, {True: (.9, 1.1), False: (.9, 1.1)})
check(all(re.search(p, page) for p in (r"\*\*1\. .*: (Put to Aybars|Not put forward)\.\*\*", r"\*\*2\. .*: (no, on the forecasts alone|its miss has to be looked at)\.\*\*", r"\*\*3\. Older warm storms came in (no nearer|nearer) today's start\.\*\*")), "the three readings, each with its words")
check("nor whether it sorts them better" in page and "| January 1 to April 10 | 21 / 7 |" in page and "| November and December | 21 / 7 |" in page and "\u2014" not in page and "\u2013" not in page, "the parts of the winter apart, the limit, no long dash")
table = [x for x in page.splitlines() if x.startswith("|")]
check(len({x.count("|") for x in table}) == 1, "a whole table")
check("--reviewed" in refused("run", "nowhere", "out.md") and refused("run") == w.__doc__, "no result before the review")
