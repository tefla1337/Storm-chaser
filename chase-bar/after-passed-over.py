"""Looked at after the run; descriptions only. Usage: after-passed-over.py REPO DATA"""
import csv, datetime as dt, pathlib, sys
import numpy as np
sys.path.insert(0, sys.argv[1] + "/research")
import chase_bar as c  # noqa: E402
import passed_over as p  # noqa: E402
data = pathlib.Path(sys.argv[2])
snow, fc, trim, outside = p.load_all(data)
said = p.said_by(fc, snow, trim)
six = p.six_said(data, snow)
rows = p.cases({**said, **six}, snow)
D1 = c.D1
ski = [(r["first_ski_day"], r["place"], float(r["snow_3_mornings"]), r["verdict"], int(r["good_days_of_4"])) for r in csv.DictReader(open(data / "storm-ski/storms.csv"))]
ski = [({"CLN": "Alta", "JHRV": "Jackson"}[q], dt.date.fromisoformat(d), v, w, g) for d, q, v, w, g in ski]
print("## Why so few cases count as skied well: Alta behind Alta since 2004-05")
aa = [x for x in rows if x["near"][1] == x["far"][1] == "Alta" and x["winter"] >= 2004]
for w in ("near", "far"):
    n = collections = None
    got = {}
    for slack in (1, 2, 3):
        hit = []
        for x in aa:
            d = x["issue"] + D1 * (x[w][2] + 1)
            m = [s for s in ski if s[0] == "Alta" and abs((s[1] - d).days) <= slack]
            hit.append(max(m, key=lambda s: s[2]) if m else None)
        got[slack] = (sum(h is not None for h in hit), sum(h is not None and h[3] == "skied well" for h in hit))
    print(w, "fell 20\"+ within a day:", sum(x[w + " fell"] >= 20 for x in aa), "| on the list within 1, 2, 3 days (of which skied well):", got)
print("Alta's list:", {v: sum(s[0] == "Alta" and s[3] == v for s in ski) for v in sorted({s[3] for s in ski})})
pair = {}
for x in aa:
    k = []
    for w in ("near", "far"):
        d = x["issue"] + D1 * (x[w][2] + 1)
        m = [s for s in ski if s[0] == "Alta" and abs((s[1] - d).days) <= 2]
        k.append(any(s[3] == "skied well" for s in m))
    pair[tuple(k)] = pair.get(tuple(k), 0) + 1
print("within 2 days: (near skied well, later skied well):", pair)

print("\n## Something else in view looked bigger: the winter's top three against any date in the same runs")
seen = p.stood_out(said, snow, p.TEST)
def hidden(view, q, k):
    own = max(view[q, j] for j in (k - 1, k, k + 1) if (q, j) in view)
    return max((v for (_, j), v in view.items() if abs(j - k) > 2), default=0) > own, own
for name, ks in (("3 to 5", p.NEAR), ("8 to 12", p.FAR)):
    base = [hidden(v, q, k)[0] for (w, i), v in said.items() for k in ks for q in p.PLACES if c.date(w, c.FIRST) <= i + D1 * (k + 1) <= c.date(w, c.LAST)]
    better = [max((v, ) for v in (view[a, k], view[b, k]))[0] for view in said.values() for k in ks for a, b in (p.PLACES,)]
    big = [hidden(said[w, i], q, k)[0] for (w, i) in said for q in p.PLACES for k in ks if (t := c.total(snow[q], i + D1 * (k + 1))) is not None and t < 12 and c.date(w, c.FIRST) <= i + D1 * (k + 1) <= c.date(w, c.LAST)]
    top = [x["other"] > x["own"] for x in seen if x["off"] == name]
    print(name, f"top three {np.mean(top):.0%} (n {len(top)}); any place and date {np.mean(base):.0%}; dates that brought under 12\" {np.mean(big):.0%}")
    lead = [x["other"] - x["own"] for x in seen if x["off"] == name]
    print("   something else bigger by 25% or more:", f"{np.mean([x['other'] >= 1.25 * x['own'] for x in seen if x['off'] == name]):.0%}", "| middle rank of the trip's own call among all dates that far off:", np.round(np.median([np.mean(np.array(better) <= x["own"]) for x in seen if x["off"] == name]), 2))
    w = [x["winter"] for x in seen if x["off"] == name]
    r = p.by_winter([{"winter": a, "v": b} for a, b in zip(w, top)], lambda x: x["v"], p.TEST)
    print("   range for the top three, winters redrawn:", np.round(r[1], 2))
allc = [t for x in rows for t in [(x["near fell"], x["far fell"])]]
print("\n## Question 1, the later one's own size: later won by how much it was called over the near one")
q = np.array([x["far"][0] / x["near"][0] for x in rows]); won = np.array([p.later_won(x) for x in rows])
for lo, hi in ((1, 1.1), (1.1, 1.25), (1.25, 1.5), (1.5, 9)):
    m = (q >= lo) & (q < hi); print(f"{lo} to {hi}: {m.sum()} cases, later won {won[m].mean():.0%}")
fall = [x["far, once near"] / x["far"][0] for x in rows if x["far, once near"] is not None]
print("called once near over called at first: middle", round(float(np.median(fall)), 2), "| under half:", f"{np.mean(np.array(fall) < .5):.0%}")

print("\n## Question 2 with the six winters of real calls beside it (2 chases, falling bar over the first 20\")")
import io, contextlib
for k in (1, 2, 3):
    pay, _, _ = p.holding_out(said, snow, outside, p.TEST, k)
    d18 = pay["Falling bar"] - pay['20"']
    fs = c.forecasts(data); newsnow, _ = c.load(data); fac = c.factors(fs, newsnow); ps = c.pairs(fs, fac, newsnow)
    have = {w: {c.at(w, d): v for d, (v, _) in c.trips(c.on_offer(newsnow, w)).items()} for w in c.WINTERS}
    def played(need):
        out = []
        for w in c.SIX:
            a, b = c.line([q for q in ps if q[0] != w]); took, skip = [], None
            for issue in c.issues(fs, w):
                d = issue + D1 * c.COMMIT
                if len(took) == k or (skip and d < skip) or not c.date(w, c.FIRST) <= d <= c.date(w, c.LAST): continue
                now, soon = c.best_call(fs, fac, w, issue, (2,)), c.best_call(fs, fac, w, issue, (3, 4, 5, 6))
                if not now or (soon and soon[0] > now[0]): continue
                if a + b * now[0] >= need(w, c.at(w, d), k - len(took)):
                    took.append(c.total(newsnow[now[1]], d) or 0); skip = d + D1 * 5
            out.append(sum(map(c.worth, took)))
        return np.array(out)
    b = {w: c.called_bars(have, ps, k, w)[0] for w in c.SIX}
    d6 = played(lambda w, i, left: b[w][left - 1, min(i, b[w].shape[1] - 1)]) - played(lambda w, i, left: 20)
    both = np.concatenate([d18, d6])
    print(k, "chases: 18 winters", round(d18.mean(), 1), "| six", round(d6.mean(), 1), "| all 24", round(both.mean(), 1), "95%", np.round(c.span(both), 1), "99%", np.round(c.wide(both), 1))
    print("   18 winters, falling bar over each flat number:", {f: tuple(np.round([(pay['Falling bar'] - pay[f]).mean(), *c.span(pay['Falling bar'] - pay[f])], 1)) for f in ('12"', '16"', '18"', '22"', '24"', '28"')})
looks = [v for w in p.TEST for d, v, q in p.looks(said, w)]
hon = c.line(p.call_pairs(said, snow, p.TEST)); print("honest line:", np.round(hon, 2), "| looks expected 20+:", sum(hon[0] + hon[1] * v >= 20 for v in looks), "24+:", sum(hon[0] + hon[1] * v >= 24 for v in looks), "28+:", sum(hon[0] + hon[1] * v >= 28 for v in looks), "of", len(looks), "in 18 winters")
