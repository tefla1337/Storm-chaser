"""Written after the replay's result; descriptions only. Which winters make the lead, and does it lean on one. Run: python3 after-winter-replay.py REPO/research DATA"""
import pathlib, sys
sys.path.insert(0, sys.argv[1])
import numpy as np, winter_replay as r
got = r.sets(pathlib.Path(sys.argv[2]))
for name in ("Alta, every date", "Both places, every date"):
    p = r.play(got[name][0], 2)
    d = r.days(p[r.LOOK]) - r.days(p["First good storms"])
    w = sorted(p[r.LOOK])
    print(name, "lead by winter:", {x: int(v) for x, v in zip(w, d) if v}, "| rerun winters, 2004-2018", round(d[:15].mean(), 2), "| six newest", round(d[15:].mean(), 2), "| without its best winter", round(np.delete(d, d.argmax()).mean(), 2), "| without its best two", round(np.sort(d)[:-2].mean(), 2))
    print("  chases the same storm in both plans:", sum(len(set(p[r.LOOK][x]) & set(p["First good storms"][x])) for x in w), "of", sum(len(p[r.LOOK][x]) for x in w))
    first = {n: float(np.mean([(o.first - r.c.date(o.winter, (12, 15))).days for v in p[n].values() for o in v])) for n in (r.LOOK, "First good storms")}
    print("  mean first morning, days after Dec 15:", {k: round(v) for k, v in first.items()})
    f = r.fine(got[name][0])
    for era, q in (("before Jan 14", lambda o: o.first < r.c.date(o.winter, r.WAIT)), ("later", lambda o: o.first >= r.c.date(o.winter, r.WAIT))):
        print("  ", era, {k: (len(g), round(np.mean([o.good for o in g]), 2)) for k in (True, False) for g in [[o for o in f if q(o) and o.look is k]]})
luck = r.dealt(got["Both places, every date"][0], 2, 300)
b = r.play(got["Both places, every date"][0], 2); print("both places, dealt looks as good:", np.mean(luck >= r.leads(b)[0] - 1e-9), "mean", luck.mean())
