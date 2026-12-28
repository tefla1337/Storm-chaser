#!/usr/bin/env python3
"""When a storm fizzles at Alta, had its center gone by too far south? Rules: research/PLAN.md section 61. No number of ours comes from here.

Usage (RUNS and DATA as in past_storms.py):
    how_far_south.py maps   RUNS OUT.npz                 NCEP's 500 mb heights at 12z on the days the runs cover (about 5 GB read, a file at a time; needs netCDF4)
    how_far_south.py read   RUNS DATA MAPS.npz           the one read and what stands beside it
    how_far_south.py coming YYYY-MM-DD OUT.json          the same center in each of the thirty members of that day's 00z run
"""
import datetime as dt
import json
import pathlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import past_storms as past  # noqa: E402

D1, W = past.D1, past.ski.winter
SOUTH, BANDS = 34, (0, 31, 34, 39, 90)
IN = (past.LATS >= 27.5) & (past.LATS <= 50), (past.LONS >= -120) & (past.LONS <= -105)
NCEP = "https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/pressure/hgt.{}.nc"


def spin(z):
    """Geostrophic vorticity, 1e-5 per second, from heights in meters on past_storms' grid; the edge is nan."""
    la, step = np.radians(past.LATS)[:, None], np.radians(2.5)
    d, r = np.full(z.shape, np.nan), 6.371e6
    dy2 = (z[..., :-2, 1:-1] - 2 * z[..., 1:-1, 1:-1] + z[..., 2:, 1:-1]) / step ** 2
    dy = (z[..., :-2, 1:-1] - z[..., 2:, 1:-1]) / (2 * step)
    dx2 = (z[..., 1:-1, :-2] - 2 * z[..., 1:-1, 1:-1] + z[..., 1:-1, 2:]) / step ** 2
    c = la[1:-1]
    d[..., 1:-1, 1:-1] = (dx2 / np.cos(c) ** 2 + dy2 - np.tan(c) * dy) / r ** 2
    return d * 9.81 / (2 * 7.292e-5 * np.sin(la)) * 1e5


def center(z):
    """(latitude, longitude, which of the maps, spin) of the most spin over Utah's longitudes on a run of maps."""
    x = spin(np.asarray(z, float))
    v = np.full(x.shape, np.nan)
    ny, nx = x.shape[1:]
    v[:, 1:-1, 1:-1] = sum(x[:, 1 + a:ny - 1 + a, 1 + b:nx - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9          # single points are noisy at the south edge
    box = v[(slice(None), *np.ix_(*IN))]
    k, i, j = np.unravel_index(np.nanargmax(box), box.shape)
    i, j = np.flatnonzero(IN[0])[i], np.flatnonzero(IN[1])[j]
    a, b, c = v[k, i - 1, j], v[k, i, j], v[k, i + 1, j]
    bend = a - 2 * b + c
    off = float(np.clip((a - c) / (2 * bend), -.5, .5)) if bend < 0 else 0.0
    return past.LATS[i] - 2.5 * off, past.LONS[j], int(k), float(b)


def maps(runs, out):
    import netCDF4
    days = sorted({d + k * D1 for d in past.load(runs)["CLN"] for k in range(3, 8)})
    got = {}
    for y in sorted({d.year for d in days}):
        with tempfile.NamedTemporaryFile(suffix=".nc") as f:
            subprocess.run(["curl", "-sSf", "--retry", "4", "-o", f.name, NCEP.format(y)], check=True)
            n = netCDF4.Dataset(f.name)
            la, lo, lev = (np.asarray(n[x][:]) for x in ("lat", "lon", "level"))
            i, j = [int(np.flatnonzero(la == x)[0]) for x in past.LATS], [int(np.flatnonzero(lo == x % 360)[0]) for x in past.LONS]
            when = {t: k for k, t in enumerate(np.asarray(n["time"][:]))}
            since = dt.datetime(1800, 1, 1)
            for d in (d for d in days if d.year == y):
                k = when.get((dt.datetime(d.year, d.month, d.day, 12) - since).total_seconds() / 3600)
                if k is not None:
                    got[str(d)] = np.asarray(n["hgt"][k, int(np.flatnonzero(lev == 500)[0])])[np.ix_(i, j)].astype("f4")
        print(y, len(got), flush=True)
    np.savez_compressed(out, days=np.array(list(got)), z=np.array(list(got.values())))


def read(runs, data, file):
    every, F = past.load(runs), {d: x["z"] for d, x in past.saved(runs)}
    L, C = every["CLN"], past.came(data, every)["CLN"]
    T, G = ({d: sum(v[i]) for d, v in C.items() if v[i] is not None} for i in (0, 1))
    m = np.load(file)
    Z = dict(zip(m["days"], m["z"]))
    rows = []
    for d, same, _ in past.matched(L, set(T)):
        real = [Z.get(str(d + k * D1)) for k in range(3, 8)]
        if all(x is not None for x in real):
            rows.append((d, center(real), center(F[d]), T[d], np.median([T[k] for k in same]), np.mean([T[k] < 8 for k in same]), G.get(d, np.nan), np.mean([G[k] for k in same if k in G])))
    w, gap = [W(r[0]) for r in rows], np.array([r[3] - r[4] for r in rows])
    print(f"{len(rows)} runs, {len(set(w))} winters")
    for name, n in (("Where the center really passed", 1), ("Where the forecast's average map had it", 2)):
        la = np.array([r[n][0] for r in rows])
        diff, lo, hi = apart(gap, la < SOUTH, w)
        print(f"\n{name}: south of {SOUTH} less the rest, inches against storms that size: {diff:+.1f}, 95% {lo:+.1f} to {hi:+.1f}" + (f"  **{'South costs Alta' if hi < 0 else 'Not shown'}**" if n == 1 else ""))
        for a, b in zip(BANDS, BANDS[1:]):
            q = [r for r, x in zip(rows, la) if a <= x < b]
            if q:
                g = [r for r in q if not np.isnan(r[6])]
                print(f"  {a} to {b}N: {len(q)} runs, {storms([r[0] for r in q])} storms, {len({W(r[0]) for r in q})} winters; fell {np.mean([r[3] for r in q]):.1f} on average, storms that size {np.mean([r[4] for r in q]):.1f} in the middle; "
                      f"under 8 inches {np.mean([r[3] < 8 for r in q]):.0%} against {np.mean([r[5] for r in q]):.0%}; good days {np.mean([r[6] for r in g]):.2f} against {np.mean([r[7] for r in g]):.2f}")


def storms(days):
    """Runs that share no morning."""
    n, last = 0, None
    for d in sorted(days):
        if last is None or (d - last).days >= past.APART:
            n, last = n + 1, d
    return n


def apart(x, group, w, n=10000):
    """Mean of x in the group less outside it, and the 95% range with whole winters redrawn."""
    ws = sorted(set(w))
    at = {k: i for i, k in enumerate(ws)}
    s = np.zeros((4, len(ws)))
    for a, g, k in zip(x, group, w):
        s[0 if g else 2, at[k]] += a
        s[1 if g else 3, at[k]] += 1
    pick = np.random.default_rng(20261227).integers(0, len(ws), (n, len(ws)))
    t = s[:, pick].sum(2)
    d = t[0] / t[1] - t[2] / t[3]
    a = s.sum(1)
    return a[0] / a[1] - a[2] / a[3], *np.nanpercentile(d, [2.5, 97.5])


def coming(day, out):
    def one(m):
        rows = [r for r in past.wanted(day, m) if r[0] == "z"]
        z = [past.value(past.get(u, rng), "z") for _, _, u, rng in sorted(rows, key=lambda r: r[1])]
        return m, z
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(one, [f"p{k:02d}" for k in range(1, 31)]))
    res = [{"member": m, "lat": round(float(c[0]), 1), "lon": float(c[1]), "map": c[2], "spin": round(c[3], 1)} for m, z in got if len(z) == 5 for c in (center(z),)]
    c = center(np.mean([z for _, z in got if len(z) == 5], 0))
    pathlib.Path(out).write_text(json.dumps({"run": str(day), "average": [round(float(c[0]), 1), float(c[1]), c[2]], "members": res, "maps": {m: np.round(np.array(z) / 10, 1).tolist() for m, z in got}}))
    print(len(res), "members; average map", c, "\nsouth of", SOUTH, sum(r["lat"] < SOUTH for r in res), "\n", sorted(r["lat"] for r in res))


if __name__ == "__main__":
    what, a = sys.argv[1], sys.argv[2:]
    if what == "maps":
        maps(pathlib.Path(a[0]), a[1])
    elif what == "read":
        read(pathlib.Path(a[0]), pathlib.Path(a[1]), a[2])
    elif what == "coming":
        coming(dt.date.fromisoformat(a[0]), a[1])
