#!/usr/bin/env python3
"""Looks taken after the one read of research/PLAN.md section 86: descriptions, no reading rests on them. No date, no single report.
Run: python3 after.py REPO DATA REPORTS"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[1] + "/research")
import colorado_misses as cm  # noqa: E402
import day_trips as t  # noqa: E402

*E, _ = t.evenings(pathlib.Path(sys.argv[2]), cm.reports(sys.argv[3]))
W, B, o, n, r = E
k = ~np.isnan(r[:, :4]).any(1)
W, B, o, n, r = (x[k] for x in (W, B, o, n, r))
w, i = t.redraws(B), np.arange(len(W))
lev = t.levelled(*(x for x in (W, o, r)))


def diff(a, b, m):
    x = (a - b)[m]
    lo, hi = t.span(w[:, m] @ x / w[:, m].sum(1))
    by = [x[W[m] == y].mean() for y in t.WINTERS]
    return f'{x.mean():+.2f}" ({lo:+.2f} to {hi:+.2f}); winters ' + " ".join(f"{v:+.2f}" for v in by)


print("A. Only Winter Park, Copper and A-Basin")
q, z = o[:, :3], r[:, :3]
pick = q.argmax(1)
for name, m in (('3"+ said at one of the three', (t.whole(q) >= 3).any(1)), ('6"+ said at one of the three', (t.whole(q) >= 6).any(1))):
    print(f"  {name}: {m.sum()} evenings; our pick {np.bincount(pick[m], minlength=3).tolist()}")
    for lab, p in (("our pick", pick), ("lean taken out", lev[:, :3].argmax(1)), ("Winter Park", 0 * pick), ("Copper", 0 * pick + 1), ("A-Basin", 0 * pick + 2), ("best, known afterward", z.argmax(1))):
        v = z[i, p]
        print(f"    {lab}: average {v[m].mean():.2f}\", 6\"+ on {(v[m] >= 6).sum()}" + ("" if lab == "our pick" else "; our pick less this " + diff(z[i, pick], v, m)))
print('B. The better of Copper and A-Basin in our number, less Winter Park (evenings with 3"+ said at one of the three)')
m, j = (t.whole(q) >= 3).any(1), 1 + q[:, 1:].argmax(1)
gap, d = q[i, j] - q[:, 0], z[i, j] - z[:, 0]
for lo, hi in ((-99, 0), (0, 1), (1, 2), (2, 3), (3, 99)):
    s = m & (gap >= lo) & (gap < hi)
    print(f"  {lo} to {hi}: {s.sum()} evenings; that one more {(d[s] > 0).sum()}, same {(d[s] == 0).sum()}, Winter Park more {(d[s] < 0).sum()}; average {d[s].mean():+.1f}\"")
print("C. How the number sits, mornings said 2\"+: inches fallen over said, winter by winter")
for c in range(4):
    s = t.whole(o[:, c]) >= 2
    print(f"  {t.NAMES[c]}: {s.sum()} mornings, {r[s, c].sum() / o[s, c].sum():.2f}; " + " ".join(f"{r[s & (W == y), c].sum() / o[s & (W == y), c].sum():.2f}" for y in t.WINTERS))
print('D. Our GO days (Steamboat 3")')
p = t.choose(o, 3., 6)
g = p >= 0
st = g & (p == 3)
print(f"  sent to Steamboat {st.sum()}: average {r[st, 3].mean():.1f}\"; Winter Park those mornings {r[st, 0].mean():.1f}\", 6\"+ on {(r[st, 0] >= 6).sum()}; best of the three near {r[st, :3].max(1).mean():.1f}\", 6\"+ on {(r[st, :3].max(1) >= 6).sum()}")
print(f"    Steamboat 3\"+ more than Winter Park on {(r[st, 3] - r[st, 0] >= 3).sum()}, than the best near one on {(r[st, 3] - r[st, :3].max(1) >= 3).sum()}")
for lab, s in (("a near mountain said 6\"+ too", st & (t.whole(q) >= 6).any(1)), ("only Steamboat said 6\"+", st & ~(t.whole(q) >= 6).any(1))):
    print(f"    {lab}: {s.sum()}, good {(r[s, 3] >= 6).sum()}, a near mountain 6\"+ on {(r[s, :3].max(1) >= 6).sum()}")
near = g & (p < 3)
print(f"  sent to a near mountain {near.sum()}: good {(r[i, p][near] >= 6).sum()}; Winter Park every time instead: {(r[near, 0] >= 6).sum()}")
print("E. Going at 5\" instead of 6\": the extra days")
p5 = t.choose(o, 3., 5)
x = (p5 >= 0) & ~g
print(f"  {x.sum()} days: good {t.good(r, p5)[x].sum()}, another mountain good {(x & ~t.good(r, p5) & t.any_good(r)).sum()}, 4 to 5\" {((t.at(r, p5) >= 4) & ~t.good(r, p5) & x).sum()}")
near5 = (t.whole(q) >= 5).any(1)
print("F. Days with no Steamboat: GO when one of the three near mountains says the line")
for k5 in (4, 5, 6):
    s = (t.whole(q) >= k5).any(1)
    some = (z >= 6).any(1)
    print(f"  {k5}\": {s.sum()} days; our pick good {(z[i, pick][s] >= 6).sum()}, Winter Park good {(z[s, 0] >= 6).sum()}, any near good {(s & some).sum()}, missed at home {(~s & some).sum()}")
print('G. How often "either" (under 1" apart, Steamboat 3") would be said')
v = np.sort(o[:, :4] - np.array([0, 0, 0, 3.]), 1)
gap = v[:, 3] - v[:, 2]
storm = (t.whole(o[:, :4]) >= 3).any(1) | (t.whole(n[:, :4]) >= 3).any(1)
bar = t.whole(o[:, :4]) >= 6
print(f"  storm evenings {(storm & (gap < 1)).sum()} of {storm.sum()}; GO evenings {(g & (gap < 1)).sum()} of {g.sum()}; GO evenings with two or more mountains at 6\" {(g & (bar.sum(1) > 1)).sum()}, of those under 1\" {(g & (bar.sum(1) > 1) & (gap < 1)).sum()}")
print("H. Storm evenings, ours beside always Winter Park (checks from the review)")
p = t.choose(o)
a, b = r[i, p] - t.cost()[p], r[:, 0]
m = storm & ~np.isnan(a)
print(f"  good {t.good(r, p)[m].sum()} and {(b[m] >= 6).sum()}; Steamboat good only from 9\": {(t.good(r, p) & ~((p == 3) & (r[:, 3] < 9)))[m].sum()}")
print("  ours less Winter Park", diff(a, b, m), "| its reports a tenth lower", diff(a, .9 * b, m))
for y in t.WINTERS:
    q = m & (W != y)
    x = (a - b)[q]
    print(f"  without {t.cm_name(y)}: {x.mean():+.2f} ({'%+.2f to %+.2f' % t.span(w[:, q] @ x / w[:, q].sum(1))})")
