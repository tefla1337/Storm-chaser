#!/usr/bin/env python3
"""Looks taken after PLAN §102 was read, so descriptions and not tests: would a simple mend of our own numbers do as well as Vernier?   python3 research/vernier_after.py DIR   (DIR as vernier_wind.py)"""
import pathlib
import statistics as st
import sys

import numpy as np

import vernier_wind as v


def fit(rows, columns, truth):
    """Each row's number from a straight-line fit learned at its station on the other months."""
    out = {}
    for s in {r["s"] for r in rows}:
        mine = [r for r in rows if r["s"] == s]
        x, y, m = np.array([[1, *columns(r)] for r in mine], float), np.array([r[truth] for r in mine], float), np.array([r["month"] for r in mine])
        for k in set(m):
            b = np.linalg.lstsq(x[m != k], y[m != k], rcond=None)[0]
            for r, p in zip([r for r, a in zip(mine, m) if a == k], x[m == k] @ b):
                out[id(r)] = p
    return out


def main(folder):
    rows = v.table(folder)
    air = [r for r in rows if not r["spot"] and r["lift"] and r["f"] is not None]
    noon = lambda r: ((r["t"].hour - 20) / 3, ((r["t"].hour - 20) / 3) ** 2)  # noqa: E731
    ways = {}
    for name, key in (("ours", "of"), ("Vernier", "vf")):
        for r in air:
            r["gap"] = r["f"] - r[key]
        shift = fit(air, lambda r: (), "gap")
        ways[name + ", one shift"] = {id(r): r[key] + shift[id(r)] for r in air}
        ways[name + ", a line"] = fit(air, lambda r, key=key: (r[key],), "f")
        ways[name + ", a line and the hour"] = fit(air, lambda r, key=key: (r[key], *noon(r)), "f")
    ways["both, a line and the hour"] = fit(air, lambda r: (r["of"], r["vf"], *noon(r)), "f")
    print("TEMPERATURE ON TOP, lift hours: average miss in F, each mountain alike")
    for name, p in ways.items():
        each = {s: st.mean(abs(p[id(r)] - r["f"]) for r in air if r["s"] == s) for s in sorted({r["s"] for r in air})}
        print(f"  {name:32} {st.mean(each.values()):.2f}   " + " ".join(f"{s} {x:.1f}" for s, x in each.items()))
    a, b = ways["Vernier, one shift"], ways["ours, one shift"]
    print("  hours off by 5 F or more, with a shift: Vernier", f"{sum(abs(a[id(r)] - r['f']) >= 5 for r in air) / len(air):.0%}, ours", f"{sum(abs(b[id(r)] - r['f']) >= 5 for r in air) / len(air):.0%}, of {len(air)}")
    v.show("a line and the hour, ours, against Vernier with one shift (gain: Vernier's)", v.judge(v.cells(air, lambda r: abs(a[id(r)] - r["f"]), lambda r: abs(ways["ours, a line and the hour"][id(r)] - r["f"]))), "F")

    spot = [r for r in v.enough(rows) if r["spot"] and r["s"] != "CLN"]
    print("\nWIND DOWN THE MOUNTAIN, storm hours, mph")
    size = {s: (st.mean(r["mph"] for r in x), st.mean(r["v"] for r in x), st.mean(r["ours"] for r in x)) for s in sorted({r["s"] for r in spot}) for x in [[r for r in spot if r["s"] == s]]}
    print("  measured, Vernier, ours:", ", ".join(f"{s} {a:.1f} {b:.1f} {c:.1f}" for s, (a, b, c) in size.items()))
    co = [r for r in spot if r["k"] in v.NEW]
    v.show("spots it never learned from (Snowmass, Highlands)", v.judge(v.cells(co, lambda r: abs(r["v"] - r["mph"]), lambda r: abs(r["ours"] - r["mph"])), need=2))
    v.show("spots it may have learned from (Alta, Jackson)", v.judge(v.cells([r for r in spot if r["k"] not in v.NEW], lambda r: abs(r["v"] - r["mph"]), lambda r: abs(r["ours"] - r["mph"])), need=3))
    kv, ko = v.learn(spot, "v"), v.learn(spot, "ours")
    v.show("all, each with its own factor a spot", v.judge(v.cells(spot, lambda r: abs(r["v"] * kv[r["s"], r["month"]] - r["mph"]), lambda r: abs(r["ours"] * ko[r["s"], r["month"]] - r["mph"]))))
    ks = {}
    for r in spot:
        if (r["s"], r["month"]) not in ks:
            others = [q for q in spot if q["k"] == r["k"] and q["s"] != r["s"]]
            ks[r["s"], r["month"]] = sum(q["mph"] for q in others) / sum(q["ours"] for q in others) if others else None
    pair = [r for r in spot if ks[r["s"], r["month"]]]
    one, plain = (lambda r: abs(r["ours"] * ks[r["s"], r["month"]] - r["mph"])), (lambda r: abs(r["ours"] - r["mph"]))
    print("\nOURS WITH ONE FACTOR LEARNED AT THE MOUNTAIN'S OTHER SPOTS, against ours as it is")
    print("  " + ", ".join(f"{s} {st.mean(one(r) for r in x):.1f} v {st.mean(plain(r) for r in x):.1f}" for s in sorted({r["s"] for r in pair}) for x in [[r for r in pair if r["s"] == s]]))
    # our fall-off, deeper: the share at 150 m below the top that would have fit the other spots best
    full = {id(r): r["ours"] / v.share(v.TOPS[r["k"]][1] - v.SPOTS[r["s"]][1]) for r in spot}
    part = {id(r): min(max(v.TOPS[r["k"]][1] - v.SPOTS[r["s"]][1], 0) / v.DEEP, 1) for r in spot}
    left = {}
    for k in {r["k"] for r in spot}:
        others = [r for r in spot if r["k"] != k]
        each = lambda g, x: st.mean(st.mean(abs(full[id(r)] * (1 - (1 - g) * part[id(r)]) - r["mph"]) for r in x if r["s"] == s) for s in {r["s"] for r in x})  # noqa: E731, B023
        left[k] = min((g / 50 for g in range(5, 51)), key=lambda g: each(g, others))
    print("\n  the share that fits the other mountains best:", left)
    v.show("ours with that share, against Vernier", v.judge(v.cells(spot, lambda r: abs(r["v"] - r["mph"]), lambda r: abs(full[id(r)] * (1 - (1 - left[r["k"]]) * part[id(r)]) - r["mph"]))))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
