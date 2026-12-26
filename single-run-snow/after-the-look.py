import pathlib, sys, numpy as np  # run from the repo root: after-the-look.py DATA REPORTS. Written after the result was seen; describes, decides nothing
sys.path.insert(0, "research")
import single_run_snow as s
D, F = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
got = s.load(D, F, (*s.WINTERS, s.FALL))
fac = {c: s.read({y: s.side(got[c, y][0], got[c, y][1][:, :, 0], got[c, y][2]) for y in s.WINTERS}, s.LATE[c], 200)["factor"] for c in s.SITES}
print("Storm runs' five-morning totals: average by the map / corrected with the table's factor / reported; average miss as it is / corrected; share of runs the corrected one was nearer (this fall is not in the factor)")
for c in s.SITES:
    for y in (*s.WINTERS, s.FALL):
        r, x, z, k = s.side(got[c, y][0], got[c, y][1][:, :, 0], got[c, y][2])
        x, z = x[:, :5].sum(1)[k], z[:, :5].sum(1)[k]
        print(f"{s.SITES[c]} {y} x{fac[c]:.2f} runs {k.sum()}: {x.mean():.1f} / {fac[c] * x.mean():.1f} / {z.mean():.1f}; {np.abs(x - z).mean():.1f} / {np.abs(fac[c] * x - z).mean():.1f}; {np.mean(np.abs(fac[c] * x - z) < np.abs(x - z)):.0%}")
print("By what the corrected table says for five mornings, both winters: corrected average / reported average (runs, 10-day blocks)")
for c in s.SITES:
    X, Z, B = [], [], []
    for y in s.WINTERS:
        r, x, z, k = s.side(got[c, y][0], got[c, y][1][:, :, 0], got[c, y][2])
        X += list(fac[c] * x[:, :5].sum(1)); Z += list(z[:, :5].sum(1)); B += [(y, (d - r[0]).days // 10) for d in r]
    X, Z = np.array(X), np.array(Z)
    out = []
    for a, b in ((3, 6), (6, 12), (12, 20), (20, 99)):
        k = (X >= a) & (X < b)
        out.append(f'{a}-{b}": {X[k].mean():.1f}/{Z[k].mean():.1f} ({k.sum()}, {len({q for q, i in zip(B, k) if i})})' if k.sum() else f'{a}-{b}": none')
    print(s.SITES[c], "; ".join(out))
print("Where it comes from, next morning over the season: water at the gauge beside the resort over the map's snow water; reported inches per inch of gauge water; the map's inches per inch of its own water")
sys.path.insert(0, "pipeline")
import datetime as dt
from ens_score import gauge_days
g = gauge_days(pathlib.Path(sys.argv[3]) / "backtest/obs")
for c, p in (("CO070", "415:CO:SNTL"), ("SCEC2", "505:CO:SNTL")):
    for y in s.WINTERS:
        r, m, rep = got[c, y]
        w = [g[p].get(d) for d in r]                    # the gauge's own day (midnight to midnight) before the report
        k = np.array([v is not None for v in w]) & ~np.isnan(rep[:, 0])
        w = np.array([v or 0 for v in w], float)[k].sum()
        print(s.SITES[c], y, f"gauge {w:.1f}\" map {m[k, 0, 2].sum():.1f}\" ({w / m[k, 0, 2].sum():.2f}); reported {rep[k, 0].sum() / w:.1f} to 1; map {m[k, 0, 0].sum() / m[k, 0, 2].sum():.1f} to 1; days without a gauge reading {(~k).sum()}")
