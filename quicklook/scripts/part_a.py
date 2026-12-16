#!/usr/bin/env python3
"""Quick look Part A: gauge (PREC) vs pillow (WTEQ), definitions in QUICKLOOK.md. Usage:
part_a.py <research-data checkout> <wteq_daily.csv> <stations.csv> <out_csv>"""
import csv, datetime as dt, statistics, sys
root, wf, sf, outf = sys.argv[1:5]
D = dt.timedelta(days=1)
def load(path, col):
    o = {}
    for r in csv.DictReader(open(path)):
        if r[col] != "":
            o.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r[col])
    return o
P = load(f"{root}/backtest/obs/snotel_daily.csv", "prec"); W = load(wf, "wteq")
st = {r["triplet"]: r for r in csv.DictReader(open(sf))}
def dP(t, d):  # scorer's snotel_water
    a = P.get(t, {})
    if d in a and d - D in a: return max(round(a[d] - a[d - D], 2), 0.0)
def dS(t, d):
    a = W.get(t, {})
    if d in a and d - D in a: return a[d] - a[d - D]
rows = []
for t in st:
    for y in range(2020, 2026):
        for win, a, b in (("Dec1-Mar31", dt.date(y, 12, 1), dt.date(y + 1, 3, 31)),
                          ("Nov15-Apr15", dt.date(y, 11, 15), dt.date(y + 1, 4, 15))):
            G = S = 0.0; n = 0; d = a
            while d <= b:
                p, s = dP(t, d), dS(t, d)
                if p is not None and s is not None and max(p, s) >= 0.10 and W[t].get(d - D, 0) >= 2.0 and s >= -0.10:
                    G += p; S += s; n += 1
                d += D
            # A2 (primary window only)
            r2 = g2 = s2 = ""; miss = ""
            if win == "Dec1-Mar31":
                days = [a + D * i for i in range((b - a).days + 1)]
                vals = [dP(t, x) for x in days]; miss = sum(v is None for v in vals)
                w0, w1 = W.get(t, {}).get(a - D), W.get(t, {}).get(b)
                if w0 is not None and w1 is not None and miss <= 10 and w1 - w0 > 0:
                    g2 = round(sum(v for v in vals if v is not None), 2); s2 = round(w1 - w0, 2); r2 = round(g2 / s2, 3)
            rows.append({"triplet": t, "site": st[t]["site"], "name": st[t]["name"], "season": f"{y}-{str(y+1)[2:]}",
                         "window": win, "a1_n_days": n, "a1_gauge_in": round(G, 2), "a1_pillow_in": round(S, 2),
                         "a1_ratio": round(G / S, 3) if n and S > 0 else "", "a2_gauge_in": g2, "a2_pillow_net_in": s2,
                         "a2_ratio": r2, "a2_gauge_days_missing": miss})
with open(outf, "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
print("triplet name | A1 Dec-Mar R1 by season (n) | median R1 | seasons<=0.85 | seasons>=0.95 | R2 by season | seasons R2<1 | NovApr median R1")
for t in st:
    r = [x for x in rows if x["triplet"] == t and x["window"] == "Dec1-Mar31" and x["a1_ratio"] != ""]
    r2 = [x["a2_ratio"] for x in rows if x["triplet"] == t and x["window"] == "Dec1-Mar31" and x["a2_ratio"] != ""]
    rs = [x for x in rows if x["triplet"] == t and x["window"] == "Nov15-Apr15" and x["a1_ratio"] != ""]
    if not r: print(t, st[t]["name"], "no data"); continue
    R = [x["a1_ratio"] for x in r]
    print(t, st[t]["site"], st[t]["name"], "|", " ".join(f"{x['season']}:{x['a1_ratio']:.2f}({x['a1_n_days']})" for x in r), "|",
          f"{statistics.median(R):.2f}", "|", sum(v <= 0.85 for v in R), "/", len(R), "|", sum(v >= 0.95 for v in R), "|",
          " ".join(f"{v:.2f}" for v in r2), "|", sum(v < 1 for v in r2), "/", len(r2), "|",
          f"{statistics.median([x['a1_ratio'] for x in rs]):.2f}" if rs else "")
