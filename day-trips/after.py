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
print("I. Aybars's own bar for Steamboat, given after the read (Dec 29 2026): 10\"+ on the day, 6 to 8\" more than a near mountain")
for more in (6., 7., 8.):
    for sbar in (10,):
        q = o - np.array([0, 0, 0, more, 4.])
        ok = t.whole(o) >= np.array([6, 6, 6, sbar, 10])
        p = np.where(ok.any(1), np.where(ok, q, -np.inf).argmax(1), -1)
        need = np.array([6, 6, 6, sbar, 10.])
        g = p >= 0
        hit = g & (t.at(r, p) >= need[p])
        some = (r >= need).any(1)
        x = hit.sum() / g.sum()
        lo, hi = t.span((w @ hit) / np.maximum(w @ g, 1))
        print(f"  {more:.0f}\" more: {g.sum()} GOs ({g.sum() / 4:.1f} a winter), good {hit.sum()} ({x:.0%}, {lo:.0%} to {hi:.0%}), wrong mountain {(g & ~hit & some).sum()}, nothing anywhere {(g & ~some).sum()}, missed at home {(~g & some).sum()}; by mountain sent/good " + ", ".join(f"{t.NAMES[c]} {(p == c).sum()}/{(hit & (p == c)).sum()}" for c in range(5)))
        s = p == 3
        print(f"    sent to Steamboat: average {r[s, 3].mean():.1f}\", 6\"+ on {(r[s, 3] >= 6).sum()}; 6\"+ more than Winter Park on {(r[s, 3] - r[s, 0] >= 6).sum()}, than the best near one on {(r[s, 3] - r[s, :3].max(1) >= 6).sum()}")
        n0 = np.where(t.whole(o[:, 0]) >= 0, 0, 0)
        tp = t.top(n, np.zeros(len(W), int), g.sum())
        h2 = (tp >= 0) & (r[:, 0] >= 6)
        c = t.compare(hit, h2, w, W, 4)
        print(f"    Winter Park on as many days: good {h2.sum()}; ours less it a winter {c[0]:+.1f} ({c[1]:+.1f} to {c[2]:+.1f}), {c[3]} ahead, {c[4]} behind")
print("  how often Steamboat reported 10\"+:", int((r[:, 3] >= 10).sum()), "mornings; said at 10\"+:", int((t.whole(o[:, 3]) >= 10).sum()), "; both", int(((r[:, 3] >= 10) & (t.whole(o[:, 3]) >= 10)).sum()))
print("  Steamboat 10\"+ and 7\"+ more than every near mountain:", int(((r[:, 3] >= 10) & (r[:, 3] - r[:, :3].max(1) >= 7)).sum()), "mornings; and 7\"+ more than Winter Park", int(((r[:, 3] >= 10) & (r[:, 3] - r[:, 0] >= 7)).sum()))
k5 = np.where(t.whole(o[:, :3]).max(1) >= 5, o[:, :3].argmax(1), -1)
for line in (4, 5, 6):
    ng = t.whole(o[:, :3]).max(1) >= line
    pk = o[:, :3].argmax(1)
    print(f"  no Steamboat, GO at {line}\": {ng.sum()} days, our pick good {(ng & (r[i, pk] >= 6)).sum()}, Winter Park good {(ng & (r[:, 0] >= 6)).sum()}, nothing near {(ng & ~(r[:, :3] >= 6).any(1)).sum()}, missed near {(~ng & (r[:, :3] >= 6).any(1)).sum()}")
print("J. Two mountains nearly tied, under 1\" apart, with that margin (3\"+ said by us or by NBM at one of the four)")
for more in (3., 6., 7., 8.):
    q = o[:, :4] - np.array([0, 0, 0, more])
    z4 = r[:, :4] - np.array([0, 0, 0, more])
    s = np.argsort(-q, 1, kind="stable")
    one, two = s[:, 0], s[:, 1]
    c = storm & (q[i, one] - q[i, two] < 1)
    d = z4[i, one] - z4[i, two]
    lab = lambda m: f"{m.sum()} evenings, first more {(d[m] > 0).sum()}, same {(d[m] == 0).sum()}, second more {(d[m] < 0).sum()}"  # noqa: E731
    a = c & ((one == 0) | (two == 0)) & (one != 3) & (two != 3)
    dw = np.where(one == 0, d, -d)
    print(f"  {more:.0f}\": all {lab(c)}, first more {t.share_of(d, c, w)} | Winter Park against Copper or A-Basin {a.sum()}: Winter Park more {(dw[a] > 0).sum()}, same {(dw[a] == 0).sum()}, the other {(dw[a] < 0).sum()}, Winter Park more {t.share_of(dw, a, w)}; winters " + " ".join(f"{(dw[a & (W == y)] > 0).sum()}-{(dw[a & (W == y)] < 0).sum()}" for y in t.WINTERS))
    b = storm & ~np.isnan(t.at(r, p := t.choose(o, more)))
    print(f"      which mountain, ours less always Winter Park {diff(r[i, p] - t.cost(more)[p], r[:, 0], b)}; sent to Steamboat {(b & (p == 3)).sum()}")
print("K. Steamboat's reports are mid-mountain, its number the summit's. The same with its reports raised, a guess at the summit (16 mornings of Dec 2026 with both: 35.5\" and 28\", 1.27)")
for f in (1, 1.15, 1.3, 1.5):
    q = r.copy()
    q[:, 3] *= f
    txt = []
    for more in (3., 7.):
        p = t.choose(o, more)
        v = q[i, p] - t.cost(more)[p]
        txt.append(f'{more:.0f}" more: ours less always Winter Park ' + diff(v, q[:, 0], storm & ~np.isnan(v)))
    ok = t.whole(o) >= np.array([6, 6, 6, 10, 10])
    p = np.where(ok.any(1), np.where(ok, o - t.cost(7.), -np.inf).argmax(1), -1)
    h = (p >= 0) & (t.at(q, p) >= np.array([6, 6, 6, 10, 10.])[p])
    print(f"  x{f}: " + " | ".join(txt) + f" | his bar: {(p >= 0).sum()} GOs, good {h.sum()} | Steamboat 10\"+ on {(q[:, 3] >= 10).sum()}, and 7\"+ more than every near one on {((q[:, 3] >= 10) & (q[:, 3] - q[:, :3].max(1) >= 7)).sum()}")
