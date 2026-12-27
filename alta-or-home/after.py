"""Alta or Colorado, looked at after the reading (descriptions, not readings): python3 after.py REPO DATA REPORTS
How often Alta came out 6"+ ahead, by how much Colorado was forecast to get; the same with Colorado's three mornings a day later; how high our numbers lean on the mountain picked."""
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(sys.argv[1], d)) for d in ("research", "pipeline")]
import alta_or_home as h  # noqa: E402
import numpy as np  # noqa: E402

data, private = map(pathlib.Path, sys.argv[2:4])
have, fc = h.reports(data, private), h.forecasts(data)
lev = h.levels(fc, have)
by = {m: h.choices(fc, lev, have, m) for m in range(3, 8)}
old = h.old_choices(data, have)


def pack(ch):
    q = [c for c in ch if None not in (c.got_alta, c.got_home)]
    f = lambda x: float(h.middle(x)) if np.ndim(x) else x  # noqa: E731
    v = dict(s=np.array([c.season for c in q]), a=np.array([f(c.alta) for c in q]), n=np.array([f(c.home) for c in q]), ga=np.array([c.got_alta for c in q]), gh=np.array([c.got_home for c in q]))
    k = v["a"] >= h.STORM
    return {x: y[k] for x, y in v.items()}


def line(name, v, k):
    if k.sum() < 8:
        return print(f"  {name}: {k.sum()} cases")
    d = (v["ga"] - v["gh"])[k]
    w = h.Winters(v["s"][k], 2000)
    share, r = w.mean((d >= 6).astype(float))
    print(f"  {name}: {k.sum()} cases, {len(set(v['s'][k]))} winters; Alta by 6+ {share:.0%} ({r[0]:.0%} to {r[1]:.0%}); Colorado more {(d < 0).mean():.0%}; Alta {d.mean():+.1f}\" on average; numbers said {(v['a'] - v['n'])[k].mean():+.1f}\"")


def tables(title, v):
    print(title)
    line("all", v, v["a"] > 0)
    for lo, hi in ((0, 6), (6, 9), (9, 99)):
        line(f"Colorado's number {lo} to {hi}", v, (v["n"] >= lo) & (v["n"] < hi))
    for lo, hi in ((-99, 0), (0, 3), (3, 6), (6, 9), (9, 12), (12, 99)):
        line(f"Alta's number above it by {lo} to {hi}", v, (v["a"] - v["n"] >= lo) & (v["a"] - v["n"] < hi))
    b = np.polyfit(v["a"] - v["n"], v["ga"] - v["gh"], 1)
    print(f"  an inch more between the numbers brought {b[0]:.2f}\" (+{b[1]:.1f}\"); Alta's number {v['a'].mean():.1f}\", got {v['ga'].mean():.1f}\"; Colorado's {v['n'].mean():.1f}\", got {v['gh'].mean():.1f}\"")


for m in (4, 5, 6):
    tables(f"six winters, first morning {m} days ahead", pack(by[m]))
tables("fifteen older winters, 4 days", pack(old))

# Colorado's three mornings a day later than Alta's
for m in (4, 6):
    later = {c.day: c for c in by[m + 1]}
    mix = []
    for c in by[m]:
        if c.day in later:
            x = later[c.day]
            mix.append(c._replace(home=x.home, where=x.where, got_home=x.got_home))
    tables(f"six winters, {m} days ahead, Colorado a morning later", pack(mix))
later = {c.day: c for c in h.old_choices(data, have, h.MAIN + 1)}
tables("fifteen older winters, Colorado a morning later", pack([c._replace(home=later[c.day].home, where=later[c.day].where, got_home=later[c.day].got_home) for c in old if c.day in later]))

# both groups of winters in one pile, a case a case
v = {k: np.concatenate([x[k], y[k]]) for x, y in [(pack(by[h.MAIN]), pack(old))] for k in x}
tables("all 21 winters, 4 days", v)
line("Alta's number less than 6 above, or behind", v, v["a"] - v["n"] < 6)
line("Alta's number 0 to 6 above", v, (v["a"] >= v["n"]) & (v["a"] - v["n"] < 6))
line("Alta's number 6 or more above", v, v["a"] - v["n"] >= 6)
w, won = h.Winters(v["s"], 4000), v["ga"] - v["gh"] >= 6
for name, k in (("6 or more above, less the rest", v["a"] - v["n"] >= 6), ("Colorado's number 9 or more, less the rest", v["n"] >= 9)):
    top = [np.bincount(w.of, won * q, len(w.names)) for q in (k, ~k)]
    under = [np.bincount(w.of, q.astype(float), len(w.names)) for q in (k, ~k)]
    r = np.percentile(np.subtract(*[(w.w @ t) / (w.w @ u) for t, u in zip(top, under)]), [2.5, 97.5])
    print(f"  Alta by 6+, {name}: {np.subtract(*[t.sum() / u.sum() for t, u in zip(top, under)]):+.0%} ({r[0]:+.0%} to {r[1]:+.0%})")

# Alta's number held still (the reviewer's point: the two numbers rise together, so Colorado's alone hides what it does)
won, d = v["ga"] - v["gh"] >= 6, v["ga"] - v["gh"]
print(f"Alta's number held still, all 21 winters; the two numbers go together, r {np.corrcoef(v['a'], v['n'])[0, 1]:.2f}")
for a0, a1 in ((12, 18), (18, 99)):
    for lo, hi in ((0, 9), (9, 12), (12, 99)):
        line(f"Alta {a0} to {a1}, Colorado {lo} to {hi}", v, (v["a"] >= a0) & (v["a"] < a1) & (v["n"] >= lo) & (v["n"] < hi))


def share_diff(name, v, k, j):
    w, won = h.Winters(v["s"], 4000), v["ga"] - v["gh"] >= 6
    n = len(w.names)
    r = np.nanpercentile(np.subtract(*[(w.w @ np.bincount(w.of, won * q, n)) / (w.w @ np.bincount(w.of, q.astype(float), n)) for q in (k, j)]), [2.5, 97.5])
    print(f"  Alta by 6+, {name}: {won[k].mean() - won[j].mean():+.0%} ({r[0]:+.0%} to {r[1]:+.0%})")


for name, x in (("all", v), ("six winters", pack(by[h.MAIN])), ("fifteen older", pack(old))):
    mid = x["a"] < 18
    share_diff(f"{name}: Alta 12 to 18, Colorado 12 or more, less under 9", x, mid & (x["n"] >= 12), mid & (x["n"] < 9))
    far = x["a"] - x["n"] >= 6
    share_diff(f"{name}: 6 or more above, less the rest", x, far, ~far)

# For a Colorado correction: the inches a resort reported for each inch the ensemble's average gave (water times Utah's ratio), by how many mornings ahead
print("reported over forecast, December to mid April, by mornings ahead")
for c in h.HOME:
    for f in h.o.FAMS:
        out = []
        for lead in ((2, 3), (4, 5), (6, 7), (8, 9)):
            got = said = 0.0
            for (g, k, d), x in fc.items():
                if (g, k) == (f, c):
                    for m in lead:
                        y = have[c].get(d + h.p15.D1 * m)
                        if y is not None:
                            got, said = got + y, said + float(np.mean(x[m - h.o.MORNINGS[0]]))
            out.append(f"{lead[0]}-{lead[1]}: {got / said:.2f}")
        print(f"  {h.HOME[c]}, {f}: " + ", ".join(out))
