"""After the fact (PLAN section 26): tries to break N1 and N2. Can weaken, never strengthen. Descriptions, no claims.
python3 stress.py <pipeline dir> <reforecast.csv> <alta_collins_daily.csv> <snowbird_daily.csv>"""
import sys, math, datetime as dt, statistics as S
sys.path.insert(0, sys.argv[1])
import numpy as np
import alta_low_flow as lf
fc = lf.load_forecasts(sys.argv[2]); stake = lf.load_stake(sys.argv[3]); g = lf.load_gauge(sys.argv[4])
rows = lf.add_fallen(lf.build_days(fc), stake); D1 = lf.D1
pos = {}
for r in rows: pos[r["storm"]] = pos.get(r["storm"], 0) + 1; r["pos"] = pos[r["storm"]]
for r in rows: r["len"] = pos[r["storm"]]; r["last"] = r["pos"] == r["len"]
B = lambda i: f"{i:.2f}" if i is not None else "none"
def rng(c, o, key="R", q=(.025, .975)):
    if len(c) < 5 or len(o) < 5: return "thin"
    b = lf.redraw(c, o, key=key, n=4000); return f"{lf.index(c,o,key):.2f} ({lf.quantile(b,q[0]):.2f} to {lf.quantile(b,q[1]):.2f}); {len(c)}/{lf.storms(c)} v {len(o)}/{lf.storms(o)}"
O = lf.pick(rows, *lf.OTHERS)
for cl in ("N1", "N2"):
    C = lf.pick(rows, lf.CLAIMS[cl]); print("\n##", cl)
    s = lf.storm_index(rows, cl, stake); print("whole storms exact", s)
    print("main 95%", rng(C, O))
    gs = lf.groups(O)
    for lo, hi in gs:
        c, o = ([r for r in x if lo <= r["n"] < hi] for x in (C, O))
        if c: print(f"  {lo}-{hi}: {rng(c,o)}; mean n {S.mean(r['n'] for r in c):.3f} v {S.mean(r['n'] for r in o):.3f}; median rate {S.median(r['R']/r['n'] for r in c):.2f} v {S.median(r['R']/r['n'] for r in o):.2f}; excess in/day {S.mean(r['R'] for r in c)-S.mean(r['n'] for r in c)*sum(r['R'] for r in o)/sum(r['n'] for r in o):.3f}; share of zero days {sum(r['R']==0 for r in c)/len(c):.2f} v {sum(r['R']==0 for r in o)/len(o):.2f}")
    for lo in (0.25, 0.5): print(f"  n >= {lo}:", rng([r for r in C if r["n"] >= lo], [r for r in O if r["n"] >= lo]))
    L = lf.big_line(rows); print("  biggest quarter:", rng([r for r in C if r["n"] >= L], [r for r in O if r["n"] >= L]))
    # share of the miss by band
    k = [sum(r["R"] for r in O if lo <= r["n"] < hi)/sum(r["n"] for r in O if lo <= r["n"] < hi) for lo, hi in gs]
    ex = [sum(r["R"]-r["n"]*k[i] for r in C if gs[i][0] <= r["n"] < gs[i][1]) for i in range(len(gs))]
    print("  excess water by band", [round(e, 2) for e in ex], "total", round(sum(ex), 2), "per day", round(sum(ex)/len(C), 3), "fell/day", round(S.mean(r["R"] for r in C), 3))
    # nearest forecasts
    def near(C, O, m=10):
        e = 0
        for r in C:
            nn = sorted(O, key=lambda o: abs(o["n"]-r["n"]))[:m]; e += r["n"]*sum(o["R"] for o in nn)/sum(o["n"] for o in nn)
        return sum(r["R"] for r in C)/e
    for m in (10, 20, 40): print("  nearest", m, round(near(C, O, m), 3))
    by = {}
    for r in C + O: by.setdefault(r["storm"], [[], []])[r["cell"].startswith("other")].append(r)
    R = np.random.default_rng(1); ks = sorted(by); out = []
    for _ in range(600):
        p = [by[ks[i]] for i in R.integers(0, len(ks), len(ks))]; out.append(near([r for a in p for r in a[0]], [r for a in p for r in a[1]], 20))
    print("  nearest 20, 95%", np.quantile(out, [.025, .975]).round(2))
    # fines bands
    fine = tuple((a, b) for a, b in zip((.1,.15,.2,.25,.35,.5,.7,1), (.15,.2,.25,.35,.5,.7,1,math.inf)))
    print("  finer bands", round(lf.index(C, O, bands=fine), 3), lf.quantile(lf.redraw(C, O, bands=fine), .025))
    # leave out
    ls = sorted((lf.index([r for r in C if r["storm"] != s], [r for r in O if r["storm"] != s]), s) for s in {r["storm"] for r in C})
    print("  one storm out", ls[0], ls[-1])
    print("  low end, worst storm out", lf.quantile(lf.redraw([r for r in C if r["storm"] != ls[0][1]], [r for r in O if r["storm"] != ls[0][1]]), .025))
    lw = sorted((lf.index([r for r in C if r["winter"] != y], [r for r in O if r["winter"] != y]), y) for y in lf.WINTERS); print("  one winter out", lw[0], lw[-1])
    for y in (lw[0][1],): print("  low end, that winter out", lf.quantile(lf.redraw([r for r in C if r["winter"] != y], [r for r in O if r["winter"] != y]), .025))
    # place in the storm
    for nm, f in (("first day", lambda r: r["pos"] == 1), ("later day", lambda r: r["pos"] > 1), ("last day", lambda r: r["last"]), ("one-day storm", lambda r: r["len"] == 1), ("day after a wetter forecast", lambda r: fc.get(r["day"]-D1, {"n": 0})["n"] > r["n"])):
        print("  ", nm, rng([r for r in C if f(r)], [r for r in O if f(r)]), f"share {sum(map(f,C))/len(C):.2f} v {sum(map(f,O))/len(O):.2f}")
    # neighbours: day plus both, forecasts and falls of three days
    def three(rs): return [dict(r, n=sum(fc.get(r["day"]+D1*i, {"n": 0})["n"] for i in (-1,0,1)), R=sum(stake.get(r["day"]+D1*i, (0,0))[0] for i in (-1,0,1))) for r in rs]
    print("  three days", rng(three(C), three(O)))
    for i, nm in ((-1, "day before"), (1, "day after")):
        f = lambda rs: (sum(stake.get(r["day"]+D1*i, (0,0))[0] for r in rs), sum(fc.get(r["day"]+D1*i, {"n": 0})["n"] for r in rs))
        a, b = f(C), f(O); print("  ", nm, "fell/fcst", round(a[0]/a[1], 2), "v", round(b[0]/b[1], 2), "n/day", round(a[1]/len(C), 2), round(b[1]/len(O), 2))
    # who are the others
    for nm, a, b in (("south 135-225", 135, 225), ("southwest 225-250", 225, 250), ("west 250-280", 250, 280), ("north and east 340-135", 340, 495)):
        o = [r for r in O if a <= r["wd"] < b or a <= r["wd"]+360 < b]; print("   against", nm, rng(C, o))
    # Snowbird gauge
    G = [dict(r, R=g[r["day"]]) for r in rows if r["day"] in g]; print("  Snowbird gauge", rng(lf.pick(G, lf.CLAIMS[cl]), lf.pick(G, *lf.OTHERS)))
    print("  Snowbird n>=.25", rng([r for r in lf.pick(G, lf.CLAIMS[cl]) if r["n"] >= .25], [r for r in lf.pick(G, *lf.OTHERS) if r["n"] >= .25]))
    for nm, ms in (("Nov-Dec", (11, 12)), ("Jan-Feb", (1, 2)), ("Mar-Apr", (3, 4))): print("  ", nm, rng([r for r in C if r["day"].month in ms], [r for r in O if r["day"].month in ms]))
    print("  2004-11", rng([r for r in C if r["winter"] < 2012], [r for r in O if r["winter"] < 2012]), "| 2012-18", rng([r for r in C if r["winter"] >= 2012], [r for r in O if r["winter"] >= 2012]))
    st = lf.storm_rows(rows, stake); c, o = [s for s in st if lf.CLAIMS[cl] in s["cells"]], [s for s in st if not s["nw"]]
    print("  storm bands:")
    for lo, hi in lf.groups(o, lf.STORM_BANDS):
        a, b = ([s for s in x if lo <= s["n"] < hi] for x in (c, o)); print("    ", lo, hi, len(a), len(b), *(round(sum(s["R"] for s in x)/sum(s["n"] for s in x), 2) if x else None for x in (a, b)))
    if cl == "N1":
        c2 = [s for s in c if s["cells"] <= {"nw warm", "other warm", "other cold"}]; print("  storms with warm but no cold nw day", lf.index(c2, o, bands=lf.STORM_BANDS), len(c2))
    print("  other claim's days as the other flow (snow idx)", rng(C, O, "S"))
    big = sorted(C, key=lambda r: -(r["R"]-r["n"]*k[lf.band(r["n"], gs)]))[:5]; print("  top misses", [(str(r["day"]), round(r["n"], 2), r["R"], r["S"], round(r["wd"]), round(r["t"], 1)) for r in big])
print("\n## is the miss made up around the day? (extra water per claim day or storm, inches: fell less expected)")
def extra(c, o, bands=lf.BANDS):
    i = lf.index(c, o, bands=bands); return sum(r["R"] for r in c) * (1 - 1/i) / len(c)
st = lf.storm_rows(rows, stake)
for cl in ("N1", "N2"):
    C = lf.pick(rows, lf.CLAIMS[cl]); T = lambda rs: [dict(r, n=sum(fc.get(r["day"]+D1*i, {"n": 0})["n"] for i in (-1,0,1)), R=sum(stake.get(r["day"]+D1*i, (0,0))[0] for i in (-1,0,1))) for r in rs]
    sc, so = [s for s in st if lf.CLAIMS[cl] in s["cells"]], [s for s in st if not s["nw"]]
    print(cl, "day", round(extra(C, O), 3), "three days", round(extra(T(C), T(O)), 3), "storm", round(extra(sc, so, lf.STORM_BANDS), 3), "claim days a storm", round(len(C)/len(sc), 2))
    for nm, i in (("day before", -1), ("day after", 1)):
        f = lambda rs: [dict(r, n=max(r2["n"], 0.0), R=stake.get(r["day"]+D1*i, (0,0))[0]) for r in rs for r2 in [fc.get(r["day"]+D1*i, {"n": 0})]]
        a, b = f(C), f(O); both = lambda rs, lo, hi: [r for r in rs if lo <= r["n"] < hi]
        k = [(lo, hi, sum(r["R"] for r in both(b, lo, hi))/max(1, len(both(b, lo, hi)))) for lo, hi in ((0, .02), (.02, .1), (.1, .25), (.25, .5), (.5, 9))]
        print("  ", nm, "extra a day against other-flow neighbours with a like forecast", round(sum(r["R"] - next(m for lo, hi, m in k if lo <= r["n"] < hi) for r in a)/len(a), 3))
