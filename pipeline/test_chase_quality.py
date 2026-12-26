#!/usr/bin/env python3
"""Tests of research/chase_quality.py on made-up winters. Run: python3 pipeline/test_chase_quality.py"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import chase_bar as c  # noqa: E402
import chase_quality as q  # noqa: E402

# every winter: a small good one first, then a big one that skis badly, then a middling one with two good days
have = {w: {5: (22.0, 3), 20: (50.0, 0), 40: (25.0, 2), 60: (15.0, 3)} for w in range(2004, 2010)}
got = {k: q.play(have, k) for k in (1, 2, 3)}
days = {k: {way: q.days_of(got[k][way])[2004] for way in q.WAYS} for k in got}
assert days[1] == {"First good ones": 3, "Holding out for size": 0, "Holding out for skiing": 3, "First that will ski well": 3, "Best in hindsight": 3}, days[1]
assert days[2] == {"First good ones": 3, "Holding out for size": 2, "Holding out for skiing": 5, "First that will ski well": 5, "Best in hindsight": 5}, days[2]
assert [i for i, *_ in got[2]["Holding out for size"][2004]] == [20, 40], got[2]["Holding out for size"][2004]     # 13 inches of worth beat 10
assert all(v >= q.SMALLEST for k in got for way in q.WAYS if way != "Holding out for size" for x in got[k][way].values() for _, v, _ in x)

# a winter's own trips set none of its bars. By size: the other winters say pass a 30" for the 50" to come; this one, whose 30" is all it has, would take it on its own say-so
odd = {**{w: {5: (30.0, 1), 20: (50.0, 1)} for w in range(2004, 2010)}, 2010: {5: (30.0, 3)}}
assert q.play(odd, 1)["Holding out for size"][2010] == [] and q.play(odd, 1)["First good ones"][2010] == [(5, 30.0, 3)]
alone = {2004: {5: (30.0, 1), 20: (50.0, 3)}, 2005: {5: (30.0, 1)}}       # 2005 learns from 2004 to wait; 2004 learns from 2005 that nothing follows
assert q.play(alone, 1)["Holding out for size"] == {2004: [(5, 30.0, 1)], 2005: []}
assert q.play(alone, 1)["Holding out for skiing"] == {2004: [(5, 30.0, 1)], 2005: []}

# the first good ones start at 20", whatever smaller trips did
small = {w: {5: (15.0, 3), 20: (21.0, 1)} for w in range(2004, 2008)}
assert q.play(small, 1)["First good ones"][2004] == [(20, 21.0, 1)]

# by the flag: rough trips brought nothing and calm ones three good days, so the rough one is passed though it comes first and is as big
flagged = {w: {5: (25.0, 0), 20: (25.0, 3), 40: (18.0, 3), 60: (25.0, 3)} for w in range(2004, 2010)}
look = {(w, i): i != 5 for w in flagged for i in flagged[w]}
for plan in q.by_look(flagged, 2, look).values():
    assert plan[2004] == [(20, 25.0, 3), (60, 25.0, 3)]                                        # and the 18" one is too small for either
same = q.by_look(flagged, 2, {k: True for k in look})
assert same["Holding out by the flag"][2004] == same["First cold and calm ones"][2004] == [(5, 25.0, 0), (20, 25.0, 3)]     # nothing to tell them apart: the first two
rough = q.by_look(flagged, 2, {k: False for k in look})
assert rough["First cold and calm ones"][2004] == [] and rough["Holding out by the flag"][2004] == [(5, 25.0, 0), (20, 25.0, 3)]
# a winter's own scores set neither what its flags are worth nor its bars. 2005's rough trip skied well, but it can only know 2004's, which didn't
own = {2004: {5: (25.0, 0), 20: (25.0, 3)}, 2005: {5: (25.0, 3), 20: (25.0, 0)}}
assert q.by_look(own, 1, {(w, i): i != 5 for w in own for i in own[w]})["Holding out by the flag"][2005] == [(20, 25.0, 0)]
# 2005 alone has a calm trip after its rough one; no other winter does, so it takes the rough one
bars = {**{w: {5: (25.0, 1)} for w in (2004, 2006)}, 2005: {5: (25.0, 1), 20: (25.0, 3)}, 2007: {1: (25.0, 3)}, 2008: {1: (25.0, 3)}}
assert q.by_look(bars, 1, {(w, i): i in (1, 20) for w in bars for i in bars[w]})["Holding out by the flag"][2005] == [(5, 25.0, 1)]
early = {w: {5: (25.0, 0), 20: (25.0, 3)} for w in range(2004, 2010)}
assert q.passes_until(early, {(w, i): i == 20 for w in early for i in early[w]}, 2) == [19, 19]      # until the last calm one, on morning 20; a second chase started within five days of it is no use either
assert q.passes_until(early, {(w, i): False for w in early for i in early[w]} | {(2004, 20): True}, 1) == [19]
assert q.offered(.25, 0) and not q.offered(.24, 1) and not q.offered(1, -.001)


class Runs:
    runs = {c.dt.date(2010, 1, 6): 0, c.dt.date(2010, 1, 5): 0, c.dt.date(2010, 1, 15): 0}


seen, days3 = [], {}
q.s.cold_calm = lambda A, d, pair: seen.append((d.day, pair)) or days3[d.day]
days3.update({10: (-8, 19, 0), 11: (-8, 20, 0), 12: (-7.5, 10, 0)})
assert q.looks(Runs, None, c.dt.date(2010, 1, 10)) is True and seen == [(10, (4,)), (11, (5,)), (12, (6,))]     # the run 4 days before, for all three days; 20 kt is not calm
days3.update({n: tuple(q.np.float64(x) for x in days3[n]) for n in (10, 11, 12)})
assert q.looks(Runs, None, c.dt.date(2010, 1, 10)) is True                                       # a plain True, also from numpy's numbers: by_look asks "is"
days3[12] = (-7.4, 10, 0)
assert q.looks(Runs, None, c.dt.date(2010, 1, 10)) is False
days3.update({20: (-9, 5, 0), 21: (-9, 5, 0), 22: None})
assert q.looks(Runs, None, c.dt.date(2010, 1, 20)) is None and seen[-1] == (22, (7,)) and q.looks(Runs, None, c.dt.date(2010, 2, 20)) is None      # else 5 days before; no run, no flag

# leads and words
r = q.lead({1: 3, 2: 2, 3: 4}, {1: 1, 2: 0, 3: 2})
assert r[0] == 2 and r[3:] == (3, 0, 0) and q.say_size(r) == "Holding out for size gets better skiing too"
assert q.say_size((0, -1, 1)) == "Not shown" and q.say_size((-1, -2, -.1)) == "Holding out for size costs good days"

assert q.lead({w: 1 for w in range(9)} | {9: -1}, {w: 0 for w in range(10)})[1:3] == c.span([1] * 9 + [-1], q=(.5, 99.5))

# still to come: 20"+ from the date on, with the good days asked for; the date is each winter's own, leap or not
i, j = c.at(2026, c.date(2026, (3, 8))), c.at(2027, c.date(2027, (3, 8)))
assert j == i + 1
some = {2025: {i - 1: (40.0, 3), i: (20.0, 2), i + 9: (30.0, 1)}, 2026: {i + 3: (19.0, 3)}, 2027: {j - 1: (21.0, 2), j: (21.0, 2), j + 8: (22.0, 3)}}
assert q.left_after(some, (3, 8), q.WELL) == (1.0, 2, 1) and q.left_after(some, (3, 8), 0)[0] == 4 / 3


# the record: a trip with a day that can't be scored is left out, the rest keep their good days, and Jackson's 2019-20 is gone
class Place:
    def __init__(self, work, name):
        self.name = name

    def day(self, D):
        return None if D == c.dt.date(2010, 1, 11) else {"good": None if D == c.dt.date(2011, 1, 11) else D.day != 12}


snow = {d: 10.0 if d.month == 1 and 10 <= d.day <= 12 else 0.0 for w in c.WINTERS for d in (c.dt.date(w, 12, 1) + c.D1 * n for n in range(150))}
q.s.Place, q.c.load = Place, lambda data: ({"Alta": snow, "Jackson": snow}, {})
_, have, out = q.record(pathlib.Path("none"), "Alta")
at = c.at(2004, c.dt.date(2005, 1, 10))
assert have[2004][at] == (30.0, 2) and at not in have[2009] and at not in have[2010] and [d.year for d, v in out if v == 30] == [2010, 2011], out
assert 2019 in have and 2019 not in q.record(pathlib.Path("none"), "Jackson")[1]

print("test_chase_quality.py: all tests passed")
