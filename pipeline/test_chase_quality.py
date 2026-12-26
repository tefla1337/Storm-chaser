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

# a winter's own trips set none of its bars: the others all have a 50" at morning 20, so this one waits past its 30" and ends with nothing
odd = {**{w: {20: (50.0, 1)} for w in range(2004, 2010)}, 2010: {5: (30.0, 3)}}
assert q.play(odd, 1)["Holding out for size"][2010] == [] and q.play(odd, 1)["First good ones"][2010] == [(5, 30.0, 3)]

# leads and words
r = q.lead({1: 3, 2: 2, 3: 4}, {1: 1, 2: 0, 3: 2})
assert r[0] == 2 and r[3:] == (3, 0, 0) and q.say_size(r) == "Holding out for size gets better skiing too"
assert q.say_size((0, -1, 1)) == "Not shown" and q.say_size((-1, -2, -.1)) == "Holding out for size costs good days"

# still to come: 20"+ from the date on, with the good days asked for
i = c.at(2025, c.date(2025, (1, 14)))
some = {1: {i - 1: (40.0, 3), i: (20.0, 2), i + 9: (30.0, 1)}, 2: {i + 3: (19.0, 3)}, 3: {i + 2: (21.0, 2), i + 8: (22.0, 3)}}
assert q.left_after(some, (1, 14), q.WELL) == (1.0, 2, 1) and q.left_after(some, (1, 14), 0)[0] == 4 / 3

# by flag: calm trips bring three good days and rough ones none, so the rough one is passed though it comes first and is as big
flagged = {w: {5: (25.0, 0), 20: (25.0, 3), 40: (25.0, 3)} for w in range(2004, 2010)}
sure = {(w, i): i != 5 for w in flagged for i in flagged[w]}
assert q.by_flag(flagged, 2, sure)[2004] == [(20, 25.0, 3), (40, 25.0, 3)]
assert q.by_flag(flagged, 2, {(w, i): True for w in flagged for i in flagged[w]})[2004] == [(5, 25.0, 0), (20, 25.0, 3)]    # no flag to tell them apart: the first two

print("test_chase_quality.py: all tests passed")
