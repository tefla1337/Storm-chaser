"""Looked at after both results; descriptions only. Usage: after_the_look.py REPO DATA"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[1] + "/research")
import chase_bar as c  # noqa: E402

data = pathlib.Path(sys.argv[2])
snow, light = c.load(data)
old, winters, _ = c.old_snow(data, snow)
trips = {w: {c.at(w, d): v for d, (v, _) in c.trips(c.on_offer(s, w)).items()} for s, ws in ((snow, c.WINTERS), (old, winters)) for w in ws}
new = {w: trips[w] for w in c.WINTERS}
fc = c.forecasts(data)
ps = c.pairs(fc, c.factors(fc, snow), snow)

print("## Sizes only forecast, newer winters, bars from the other 21 and no forecast of the winter's own; worth a winter")
for k in (1, 2, 3):
    pay = {x: [] for x in ("fall", "one", "20")}
    for w, t in new.items():
        copies = c.as_called(new, [p for p in ps if p[0] != w])
        train = [x for y in new if y != w for x in copies[y]]
        b, one = c.bars(train, k, last=max(max(t) for t in new.values())), c.fixed_bar(train, k)
        for name, f in (("fall", lambda i, left: b[left - 1, i]), ("one", lambda i, left: one), ("20", lambda i, left: 20)):
            pay[name].append(np.mean([sum(c.worth(t[i]) for i, _ in c.walk(x, k, f)) for x in copies[w]]))
    d = np.array(pay["fall"]) - np.array(pay["20"])
    print(k, "chases:", {n: round(float(np.mean(v)), 1) for n, v in pay.items()}, "falling over 20\"+:", round(float(d.mean()), 1), "99%", np.round(c.wide(d), 1))

print("\n## One bar on the forecast, all 43 winters: worth a winter (inches a trip brought, chases used)")
called = {**c.as_called(new, ps), **c.as_called({w: trips[w] for w in winters}, ps, c.SEED + 1)}
for k in (1, 2, 3):
    line = []
    for bar in (12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 34):
        got = [[trips[w][i] for i, _ in c.walk(x, k, lambda i, left: bar)] for w in trips for x in called[w]]
        flat = [v for g in got for v in g]
        line.append(f'{bar}": {sum(map(c.worth, flat)) / len(got):.0f} ({np.mean(flat):.0f}", {len(flat) / len(got):.1f})')
    fall = {}
    for ws, shared in ((c.WINTERS, True), (winters, False)):             # a newer winter never sets its own bar; the older ones set none
        for w in ws:
            train = [x for y in new if not (shared and y == w) for x in called[y]]
            b = c.bars(train, k, last=max(max(t) for t in trips.values()))
            fall[w] = np.mean([sum(c.worth(trips[w][i]) for i, _ in c.walk(x, k, lambda i, left: b[left - 1, i])) for x in called[w]])
    print(k, "chases |", " | ".join(line), f"| falling bar: {np.mean(list(fall.values())):.0f}")

print("\n## Trips still to come, every date open, older 21 winters / newer 22: average, share of winters with one, with two")
for md in ((12, 27), (1, 14), (2, 3), (2, 22), (3, 8), (3, 22), (4, 5)):
    row = []
    for ws in (winters, c.WINTERS):
        for size in (20, 25, 30, 40):
            n = [sum(v >= size for i, v in trips[w].items() if i >= c.at(2025, c.date(2025, md))) for w in ws]
            row.append(f'{size}"+ {np.mean(n):.1f} {np.mean([x >= 1 for x in n]):.0%} {np.mean([x >= 2 for x in n]):.0%}')
    print(c.md_name(md), "|", " | ".join(row))

print("\n## The winters of the three chases: every trip (first morning, place, inches)")
for w in (2023, 2024, 2025):
    print(w, "; ".join(f"{d:%b %-d} {p} {v:.0f}" for d, (v, p) in sorted(c.trips(c.on_offer(snow, w)).items(), key=lambda x: -x[1][0])))

print("\n## 24 inches in four mornings at Alta, last seven winters (nothing bigger within six days either side), and after Jan 3 at 12:1 or lighter")
import csv, datetime as dt  # noqa: E401,E402
rows = {dt.date.fromisoformat(r["date"]) + c.D1: (float(r["new_snow"]), float(r["new_water"])) for r in csv.DictReader(open(data / "alta_collins_daily.csv"))}
for w in range(2019, 2026):
    t = c.trips({d: x for d, x in ((d, (c.total(snow["Alta"], d, 4), "Alta")) for d in (dt.date(w, 11, 15) + c.D1 * i for i in range(150)))}, 4)
    big = [d for d, (v, _) in t.items() if v >= 24]
    airy = [d for d in big if d > dt.date(w + 1, 1, 3) and sum(rows.get(d + c.D1 * i, (0, 0))[0] for i in range(4)) >= 12 * sum(rows.get(d + c.D1 * i, (0, 0))[1] for i in range(4))]
    print(w, len(big), len(airy), end=" | ")
print("\n\n## Trips called 20 inches or more, all 43 winters (drawn calls): how many a winter from a date on, winters' share with two or more, and what they brought")
for md in ((12, 15), (1, 14), (2, 22), (3, 22)):
    lots = [[trips[w][i] for i, v in x.items() if v >= 20 and i >= c.at(2025, c.date(2025, md))] for w in trips for x in called[w]]
    v = np.array([a for g in lots for a in g])
    print(c.md_name(md), f"{len(v) / len(lots):.1f} a winter, two or more in {np.mean([len(g) >= 2 for g in lots]):.0%}; brought {v.mean():.0f}\" on average, 20\"+ in {np.mean(v >= 20):.0%}, under 12\" in {np.mean(v < 12):.0%}")
real = np.array([p[3] for p in ps if c.line(ps)[0] + c.line(ps)[1] * p[2] >= 20])
print(f"The six winters' real calls, every day: {len(real)} days expected 20\"+, brought {real.mean():.0f}\", 20\"+ in {np.mean(real >= 20):.0%}, under 12\" in {np.mean(real < 12):.0%}")


print("\n## The six winters day by day on real calls (the rehearsal's way: nothing known ahead), the falling bar against going at one number: worth a winter (inches a trip brought, chases used)")


def played(k, need):
    pay, got = [], []
    for w in c.SIX:
        a, b = c.line([p for p in ps if p[0] != w])
        took, skip = [], None
        for issue in c.issues(fc, w):
            d = issue + c.D1 * c.COMMIT
            if len(took) == k or (skip and d < skip) or not c.date(w, c.FIRST) <= d <= c.date(w, c.LAST):
                continue
            now, soon = c.best_call(fc, fac, w, issue, (2,)), c.best_call(fc, fac, w, issue, (3, 4, 5, 6))
            if not now or (soon and soon[0] > now[0]):
                continue
            if a + b * now[0] >= need(w, c.at(w, d), k - len(took)):
                took.append(c.total(snow[now[1]], d) or 0)
                skip = d + c.D1 * 5
        pay.append(sum(map(c.worth, took)))
        got += took
    return np.array(pay), f"{np.mean(pay):.0f} ({np.mean(got):.0f}\", {len(got) / len(c.SIX):.1f})"


fac = c.factors(fc, snow)
for k in (1, 2, 3):
    b = {w: c.called_bars(new, ps, k, w)[0] for w in c.SIX}
    pay, text = played(k, lambda w, i, left: b[w][left - 1, min(i, b[w].shape[1] - 1)])
    flat = {x: played(k, lambda w, i, left: x) for x in (12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 34)}
    print(k, "chases | falling bar:", text, "|", " | ".join(f'{x}": {t}' for x, (_, t) in flat.items()))
    print("   falling bar's lead over 20 by winter:", np.round(pay - flat[20][0]).astype(int), " over 22:", np.round(pay - flat[22][0]).astype(int), " over 24:", np.round(pay - flat[24][0]).astype(int))

print("\n## Which report the observer's day belongs to: correlation of daily snow, Dec 1 to Apr 12, observer (as keyed by chase_bar.observer) moved by -1, 0, +1 days")
seen = c.observer(data)
for name, other, ws in (("Collins stake, 2004-05 on", snow["Alta"], c.WINTERS), ("Rendezvous Bowl, 1979-80 to 1985-86 (read at 6 am)", snow["Jackson"], range(1979, 1986)), ("Rendezvous Bowl, 1986-87 to 2003-04 (read at 4 or 6 pm)", snow["Jackson"], range(1986, 2004)), ("Rendezvous Bowl, 2004-05 on (read at 6 pm)", snow["Jackson"], c.WINTERS)):
    row = []
    for lag in (-1, 0, 1):
        x = np.array([(v, other[d + c.D1 * lag]) for d, v in seen.items() if c.winter(d) in ws and c.date(c.winter(d), (12, 1)) <= d <= c.date(c.winter(d), (4, 12)) and d + c.D1 * lag in other])
        row.append(f"{np.corrcoef(x[:, 0], x[:, 1])[0, 1]:.2f}")
    print(name, row)
