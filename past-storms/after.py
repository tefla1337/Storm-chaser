#!/usr/bin/env python3
"""Asked after PLAN section 60's result was read; descriptions only. Usage: after.py REPO/research RUNS DATA"""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import past_storms as s  # noqa: E402

RUNS, DATA = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
W, L = s.ski.winter, s.load(RUNS)
C = s.came(DATA, L)
day = lambda d: (d + 4 * s.D1 - dt.date(W(d), 11, 1)).days          # noqa: E731
calm = lambda a: sum(a["temperature"][h] <= -7.5 and np.hypot(*a["wind"][h]) < 20 for h in (0, 1))          # noqa: E731


def crps(m, y):
    m = np.asarray(m, float)
    return abs(m - y).mean() - abs(m[:, None] - m[None]).mean() / 2


def mixed(size, ten, y, w=.25):
    """CRPS of a forecast that puts w on the ten and the rest on all storms that size."""
    x, k = np.r_[size, ten].astype(float), np.r_[np.full(len(size), (1 - w) / len(size)), np.full(len(ten), w / len(ten))]
    return k @ abs(x - y) - k @ abs(x[:, None] - x[None]) @ k / 2


for p, flop in (("CLN", 8), ("JHRV", 5)):
    T, G = ({d: sum(v[i]) for d, v in C[p].items() if v[i] is not None} for i in (0, 1))
    q = s.matched(L[p], set(T))
    g = [(d, o, n) for d, o, n in q if d in G]
    print(f"\n## {p}: {len(q)} runs that showed a storm; {np.mean([T[d] for d, *_ in q]):.1f} inches fell on average, {np.mean([G[d] for d, *_ in g]):.2f} good days")

    def rep(name, rows):
        m, lo, hi = s.by_winter([a - b for _, a, b in rows], [w for w, *_ in rows])
        b = np.mean([r[2] for r in rows])
        print(f"{name}: {len(rows)} runs, {np.mean([r[1] for r in rows]):.2f} against {b:.2f}, {m:+.2f} ({m / b:+.0%}), 97.5% {lo:+.2f} to {hi:+.2f}")
    snow = lambda q, f=s.fair_crps: [(W(d), f([T[k] for k in n], T[d]), f([T[k] for k in o], T[d])) for d, o, n in q]          # noqa: E731
    skied = lambda q, f=s.fair_square: [(W(d), f([G[k] for k in n if k in G], G[d]), f([G[k] for k in o if k in G], G[d])) for d, o, n in q if d in G]          # noqa: E731
    rep("Snow, the ten as they are, no allowance for being ten", snow(q, crps))
    rep("Good days, the same", skied(q, lambda m, y: (np.mean(m) - y) ** 2))
    rep("Miss of the middle, inches", snow(q, lambda m, y: abs(np.median(m) - y)))
    for name, f in (("within 30 days of the calendar date", lambda d, k: abs(day(d) - day(k)) <= 30), ("as many cold and calm halves", lambda d, k: calm(L[p][d]) == calm(L[p][k])),
                    ("within 1.5 C and 6 kt", lambda d, k: abs(L[p][d]["temperature"].mean() - L[p][k]["temperature"].mean()) < 1.5 and abs(np.hypot(*L[p][d]["wind"].mean(0)) - np.hypot(*L[p][k]["wind"].mean(0))) < 6)):
        z = [(d, [k for k in o if f(d, k)], n) for d, o, n in q]
        z = [r for r in z if sum(k in G for k in r[1]) >= 8]
        rep(f"Snow, against storms that size {name}", snow(z))
        rep(f"Good days, against storms that size {name}", skied(z))
    for name, f in (("to 2018-19", lambda d: W(d) < 2019), ("since 2020-21", lambda d: W(d) > 2019)):
        rep(f"Snow, {name}", snow([r for r in q if f(r[0])]))
        rep(f"Good days, {name}", skied([r for r in q if f(r[0])]))
    k = [(G[d], np.mean([G[x] for x in n if x in G]), np.mean([G[x] >= 2 for x in o if x in G]), d) for d, o, n in g]
    for a, b in ((0, 1), (1, 2), (2, 5), (1, 1.5), (1.5, 2)):
        z = [r for r in k if a <= r[1] < b]
        print(f"Matches averaged {a} to under {b} good days: {len(z)} runs, {len({W(r[3]) for r in z})} winters; two or more came {np.mean([r[0] >= 2 for r in z]):.0%}, none {np.mean([r[0] == 0 for r in z]):.0%}; storms that size, two or more {np.mean([r[2] for r in z]):.0%}")
    gap, b, y = np.array([(np.median([T[x] for x in n]) - np.median([T[x] for x in o]), np.median([T[x] for x in o]), T[d]) for d, o, n in q]).T
    print(f"For each inch the matches' middle lay from size's, {np.polyfit(gap, y - b, 1)[0]:.2f} came")
    rep("Snow, three quarters all storms that size and a quarter the ten (the reviewer's try)", [(W(d), mixed([T[k] for k in o], [T[k] for k in n], T[d]), crps([T[k] for k in o], T[d])) for d, o, n in q])
    for lo, hi in ((-99, -2), (-2, 2), (2, 6), (6, 99)):
        z = (gap >= lo) & (gap < hi)
        print(f"Matches' middle {lo} to {hi} inches from that of storms that size: {z.sum()} runs; that size {b[z].mean():.0f}, matches {(b + gap)[z].mean():.0f}, fell {y[z].mean():.0f}")
    for lo, hi in ((0, 2), (3, 10)):
        z = [(T[d] < flop, d, np.mean([T[x] < flop for x in o])) for d, o, n in q if lo <= sum(T[x] < flop for x in n) <= hi]
        print(f"{lo} to {hi} of the ten under {flop} inches: {len(z)} runs, {len({W(r[1]) for r in z})} winters; under {flop} came {sum(r[0] for r in z)} times ({np.mean([r[0] for r in z]):.0%}), storms that size {np.mean([r[2] for r in z]):.0%}")
