#!/usr/bin/env python3
"""Tests of research/winter_replay.py on made-up winters. Run: python3 pipeline/test_winter_replay.py"""
import collections
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import winter_replay as r  # noqa: E402

c, D = r.c, r.dt.date
YEARS = range(2004, 2010)


def o(w, md, called, look, good, fell=None, place="Alta", issue=None):
    first = c.date(w, md)
    return r.Option(w, issue or first - r.D1 * 4, first, place, float(called), look, good, float(called if fell is None else fell))


# the run behind the look is never later than the day the trip is picked
assert r.newest({D(2010, 1, 6), D(2010, 1, 4)}, D(2010, 1, 5)) == D(2010, 1, 4) and r.newest({D(2010, 1, 6)}, D(2010, 1, 5)) is None and r.newest({D(2010, 1, 5), D(2010, 1, 4)}, D(2010, 1, 5)) == D(2010, 1, 5)


class Ahead:                                                     # a tenth of an inch of water on day 1, three on day 2, none on day 3
    def fall(self, run, d):
        return {10: (1., -9, 14), 11: (3., -5, 10), 12: (0., 0., 14)}[d.day]


asked, days3 = [], {10: (-8., 19., 0), 11: (-8., 20., 0), 12: (-7.5, 10., 0)}
r.s.cold_calm = lambda A, d, pair: asked.append((d.day, pair)) or days3[d.day]
assert r.seen(Ahead(), D(2010, 1, 5), D(2010, 1, 10)) == (True, 11.) and asked == [(10, (5,)), (11, (6,)), (12, (7,))]     # 20 kt isn't calm: two days of three; snow by water, (14 + 30) / 4
days3[12] = (-7.4, 10., 0)
assert r.seen(Ahead(), D(2010, 1, 5), D(2010, 1, 10))[0] is False
days3[12] = None
assert r.seen(Ahead(), D(2010, 1, 5), D(2010, 1, 10)) is None

# one look a place on each issue day: the biggest 3 to 5 days off, unless a bigger one stands behind it; gaps go for every plan and are counted
snow = {p: {D(2010, 1, 1) + r.D1 * i: 10. for i in range(60)} for p in r.PLACES}
issue = D(2010, 1, 10)
said = {(2009, issue): {("Alta", 2): 20., ("Alta", 3): 22., ("Alta", 6): 21., ("Jackson", 2): 20., ("Jackson", 5): 25.}}
sky = lambda p, i, first: (True, 11.)  # noqa: E731
got, gaps = r.options(said, sky, lambda p, d: True, snow)
assert got == [r.Option(2009, issue, D(2010, 1, 14), "Alta", 242., True, 3, 30.)] and not gaps
assert r.options(said, sky, lambda p, d: None if d == D(2010, 1, 15) else True, snow) == ([], {("Alta", "a day that can't be scored"): 1})
assert r.options(said, lambda *x: None, lambda p, d: True, snow) == ([], {("Alta", "no run for its temperature and wind"): 1})
assert r.options(said, sky, lambda p, d: True, snow, (((1, 15), (4, 10)),))[0] == []          # the first morning is outside the open dates
assert r.options({(2019, D(2020, 1, 10)): said[2009, issue]}, sky, lambda p, d: True, snow)[0] == []                   # no past forecasts that winter
assert r.thin({D(2020, 12, 11), D(2020, 12, 12), D(2020, 12, 14)}, 2020) == {D(2020, 12, 11), D(2020, 12, 14)}

# every winter: a rough one before Christmas, a cold and calm one in January, a small one, and a bigger calm one in March. What was called is what fell
have = [x for w in YEARS for x in (o(w, (12, 20), 25, False, 0), o(w, (1, 20), 25, True, 3), o(w, (2, 10), 15, True, 3), o(w, (3, 10), 40, True, 1))]
two, one = r.play(have, 2), r.play(have, 1)
first = lambda p, w=2004: [(x.first.month, x.first.day) for x in p[w]]  # noqa: E731
assert first(two["First good storms"]) == [(12, 20), (1, 20)] and first(one["First good storms"]) == [(12, 20)]
assert first(two[r.LOOK]) == [(1, 20), (3, 10)] and first(one[r.LOOK]) == [(1, 20)]                          # 15" is too small for either
assert first(one["Holding out for size"]) == [(3, 10)] and first(two["Nothing before Jan 14"]) == [(1, 20), (3, 10)] and first(two["Cold and calm ones only"]) == [(1, 20), (3, 10)]
assert first(two["Best of what was forecast"]) == [(1, 20), (3, 10)] and r.days(two["Best of what was forecast"]).tolist() == [4.] * 6
assert r.lead(two[r.LOOK], two["First good storms"])[0] == 1 and r.lead(two[r.LOOK], two["First good storms"])[3:] == (6, 0, 0)

# nothing seen after a pick can change it: cut a winter short on any day and the chases already made stay
for plan, by in two.items():
    if plan != "Best of what was forecast":
        cut = r.play([x for x in have if x.winter != 2004 or x.issue < D(2005, 2, 1)], 2)
        assert cut[plan][2004] == [x for x in by[2004] if x.issue < D(2005, 2, 1)], plan
# and a winter's own snow and ski scores set none of its picks
mine = [x._replace(good=3 - x.good, fell=5.) if x.winter == 2004 else x for x in have]
for plan, by in r.play(mine, 2).items():
    if plan != "Best of what was forecast":
        assert first(by) == first(two[plan]), plan
# no plan is told a score: strip every score from the winter being played, and its picks are the same storms
assert r.expected(mine, 2004) == r.expected(have, 2004) and r.expected(mine, 2005) != r.expected(have, 2005)

# five days between two chases, and one storm a day when two places are on offer
near = [x for w in YEARS for x in (o(w, (1, 10), 30, False, 2), o(w, (1, 13), 35, False, 3), o(w, (1, 15), 21 + w - 2004, False, 2, place="Jackson"), o(w, (1, 15), 28, False, 2))]
assert [(x.first.day, x.place) for x in r.play(near, 2)["First good storms"][2004]] == [(10, "Alta"), (15, "Alta")]
assert r.play(near, 3)["Best of what was forecast"][2004][0].first.day == 10 and r.days(r.play(near, 1)["Best of what was forecast"])[0] == 3

# the words, and what is offered
assert r.say((1, .1, 2)).startswith("Holding out for cold and calm got better") and r.say((-1, -2, -.1)).startswith("Holding out for cold and calm got worse") and r.say((.5, -.1, 1)) == "Not shown"
assert r.offered(.25, 0, 0, 0) and not any(r.offered(*x) for x in ((.24, 1, 1, 1), (1, -.01, 1, 1), (1, 1, -.01, 1), (1, 1, 1, -.01)))
assert r.dealt(have, 2, 5).shape == (5,) and (r.dealt([x._replace(look=True) for x in have], 2, 3) == 0).all()              # nothing to deal: level every time
assert len(list(r.table(two))) == 2 + len(r.PLANS) and len(list(r.story(two, have))) == 2 + 6
assert "Mar 10 Alta (cold and calm): 40" in list(r.story(one, have))[2] and "Dec 20 Alta: 25\", 0 good" in list(r.story(one, have))[2]

# the plain average's factor never saw its own winter; our start is the chart's middle but in warm or small storms, and Utah's at Jackson
T = collections.namedtuple("T", "place warm")
ts = [{"season": w, "water": {"ecmwf": 2., "gefs": 1.}} for w in c.SIX]
k = r.plain_factors(ts, [10., 20., 30., 40., 50., 60.])
assert k[2020, "ecmwf"] == 12.5 and k[2020, "gefs"] == 25 and k[2025, "gefs"] == 45


class Start:
    WARM = -7
    corrected, today = staticmethod(lambda t: 20 if t.warm > -20 else 4), staticmethod(lambda t: 11)


assert [r.our_number(T(*x), Start, 5) for x in (("CLN", -9), ("CLN", -7), ("CLN", -25), ("JHRV", -9))] == [20, 11, 11, 11]

# the page is written from the sets, with the reading on Alta's two chases
r.sets, r.DEALS = lambda data: {f"{p}, {when}": (have, {("Alta", "a day that can't be scored"): 2}) for p in ("Alta", "Jackson", "Both places") for when in ("every date", "this winter's open dates")}, 3
page = "\n".join(r.score(None))
assert "better skiing than going at the first good storms.**" in page and ": +1.00 good days a winter (99% +1.00 to +1.00), ahead in 6, level in 0, behind in 0." in page and "Left out: Alta a day that can't be scored 2." in page
assert page.count("### 2 chases") == 6 and "**Offered**" in page and page.count("| 2004-05 |") == 1 and r.leads(two) == [1., 0., 3.], r.leads(two)
# the ten storms are ten storms, and a packet gives away neither the year nor the date
ten = r.drawn(near * 3, 6)
assert len(ten) == 6 and all(abs((a.first - b.first).days) >= 5 for i, a in enumerate(ten) for b in ten[:i]) and r.drawn(near * 3, 6) == ten

# part 2's page: ours lands on what fell and the plain average, whose water says nothing of the storm, doesn't. A total due on another morning, or two mornings long, stays out
import our_start as start  # noqa: E402

days = [D(w, 12, 1) + r.D1 * (12 * i) for w in c.SIX for i in range(10)]
T3 = collections.namedtuple("T3", "place day first n season warm utah chart middle")
fall = {d: 8. + 3 * (i % 5) for i, d in enumerate(days)}
start.utah_level, start.water_factors, start.reports = lambda *a: ({}, []), lambda *a: {}, lambda *a: {"CLN": 0, "JHRV": 0}
start.load = lambda *a: {(f, p, d): {"water": r.np.full((8, 2), 1 / 3)} for f in start.FAMS for p in start.PLACES for d in days}
start.totals = lambda fc, level, factors, p: [T3(p, d, m, n, start.p15.winter(d), -9., {"e": fall[d], "g": fall[d]}, {"e": fall[d], "g": fall[d]}, 0.) for d in days for m, n in ((3, 3), (3, 2), (4, 3))]
start.fell, start.today = lambda have, t: fall[t.day], lambda t: fall[t.day]
rows = r.start(None, None)[-2:]
assert all("**Ours is closer**" in x and "0.00\" | 100.0% (100.0% to 100.0%) | 6 of 6" in x and x.endswith("| 60 / 60 |") for x in rows), rows

# a score isn't printed before the rules are reviewed
for a in (["score", "x", "y"], ["start", "x", "y", "z"]):
    p = subprocess.run([sys.executable, str(ROOT / "research/winter_replay.py"), *a], capture_output=True, text=True)
    assert p.returncode and "--reviewed" in p.stderr, p.stderr
print("ok")
