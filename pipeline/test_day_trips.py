#!/usr/bin/env python3
"""Checks for research/day_trips.py (research/PLAN.md section 84). Invented numbers only; no network, no pytest.
Run: python3 pipeline/test_day_trips.py        (exits 1 on the first failure)"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import day_trips as t  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def one(*x, **k):
    return int(t.choose(np.array([x], float), **k)[0])


check(one(6, 2, 2, 8.9, 0) == 0 and one(6, 2, 2, 9.1, 0) == 3, 'Steamboat needs 3" more than a near mountain')
check(one(2, 2, 2, 6, 0, line=6) == 3, 'at the line alone, Steamboat goes at 6"')
check(one(5.4, 2, 2, 3, 0, line=6) == -1 and one(5.5, 2, 2, 3, 0, line=6) == 0, "the line is read in whole inches")
check(one(6, 6, 6, 2, 0) == 0, "a tie goes to the first named")
check(one(1, 1, 1, 1, 9.4) != 4 and one(1, 1, 1, 1, 9.5, line=6) == 4 and one(7, 1, 1, 1, 10) == 0, 'Snowmass only from 10", and 4" more')
r = np.array([[6, 0, 0, 0, 0], [5, 6, 0, 0, 0], [5, 0, 0, 0, 9], [0, 0, 0, 0, 10], [0, 0, 0, 0, np.nan]], float)
check(t.any_good(r).tolist() == [True, True, False, True, False], 'a good morning: 6", Snowmass 10", a missing report never')
check(t.good(r, np.array([0, 0, 0, 4, 0])).tolist() == [True, False, False, True, False], "good is judged where he went")
check(t.errors(r, np.array([0, 0, -1, -1, -1])).tolist() == [False, True, False, True, False], "a wasted trip and a missed morning are one mistake each")
check(t.top(np.array([[3.], [9.], [5.]]), np.zeros(3, int), 2).tolist() == [-1, 0, 0], "a habit goes on its highest days")
W = np.repeat(t.WINTERS, 50).astype(float)
B = W * 100 + np.tile(np.arange(50) // 10, 4)
w = t.redraws(B, 50)
check(w.shape == (50, 200) and (w[:, W == 2022].sum(1) == 50).all() and (w[:, :10] == w[:, [0]]).all(), "blocks are drawn whole and each winter keeps its number")
g = np.random.default_rng(1)
check(t.compare(g.normal(1, 1, 200), np.zeros(200), t.redraws(B), W)[-1] == "Better" and t.compare(np.zeros(200), g.normal(1, 1, 200), t.redraws(B), W)[-1] == "Worse"
      and t.compare(np.tile([1., -1], 100), np.zeros(200), t.redraws(B), W)[-1] == "No difference shown", "better, worse, no difference")
o = np.full((200, 5), 4.)
q = np.full((200, 5), 4.)
q[:, 3] = 2
f = t.levelled(W, o, q)
check(np.allclose(f[:, 0], 4) and np.allclose(f[:, 3], 4 * (300 + 20) / (600 + 20)), "a mountain's lean comes from the other winters, held toward 1")
q[W == 2022, 0] = 40
check(np.allclose(t.levelled(W, o, q)[W == 2022, 0], 4), "never from the winter it is used on")
o = g.lognormal(1, .8, (200, 5))
q = t.whole(o * g.lognormal(0, .4, (200, 5)))
q[5, 2] = q[7, 4] = np.nan
E = (W, B, o, o * g.lognormal(0, .3, (200, 5)), q)
kept, picks, hit, share, res = t.when(E)
check(len(set((p >= 0).sum() for p in picks.values())) == 1 and not kept[3][5], "every habit goes as many days as ours; an evening without the four reports is out")
check("nan" not in t.page(E), "the page prints whole")
e, held = t.lines(kept)
check(set(e) == set(t.LINES) and set(held) == set(t.WINTERS), "a line for each winter from the other three")
print("all checks passed")
