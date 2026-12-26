"""Past HRRR forecasts for the storm maps: the 80 m wind and the hour's new snow that each evening's 00z run gave for the next ski day. Forecasts only; no weather station is read here.

SOURCE, points and gaps as research/hrrr_wind_pull.py (read its notes first), but for the 00z run, 5 pm Mountain standard time, one of the four a day the live maps use, and hours 1 to 23.
SNOW. HRRR's own snowfall since the run began, in inches, the hour's share being the difference of two totals, as pipeline/app_wind.py has it. Utah's copy starts that total at hour 2 and ends it at
  hour 46 (its first row fits NOAA's hour 2), so the total at hour 2 is split evenly over hours 1 and 2.
OUT. DIR/hrrr_00z.csv.gz: run_utc, lead_h, valid_utc, point, mph (80 m, raw), dir (degrees it comes from), snow_in (that hour). DIR/gaps_00z.csv: each run and hour left out, and what was missing.
CHECK (--check): hours 2, 6 and 12 of 6 runs against NOAA's GRIB, over the whole tiles our points are in.
Run: python3 research/hrrr_storm_pull.py DIR [--check | --fresh]      (--fresh: November and April, to hrrr_00z_fresh.csv.gz)
"""
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys

import numcodecs
import numpy as np

import hrrr_wind_pull as p
from hrrr_wind_pull import TILE, al, am, aw

BASE = "https://hrrrzarr.s3.amazonaws.com/sfc/{d:%Y%m%d}/{d:%Y%m%d_%H}z_fcst.zarr/{v}/{v}/"
# name: (Utah's folder, hours held, the first of them), then NOAA's name, level and kind of time
FIELDS = {"u": ("80m_above_ground/UGRD", 48, 1, "UGRD", "80 m above ground", "{} hour fcst"), "v": ("80m_above_ground/VGRD", 48, 1, "VGRD", "80 m above ground", "{} hour fcst"),
          "snow": ("surface/ASNOW_acc_fcst", 45, 2, "ASNOW", "surface", "0-{} hour acc fcst")}
# where the live maps read wind and snow (pipeline/app_wind.py, TOPS), and each station's own cell
POINTS = {k + "-top": (t["lat"], t["lon"]) for k, t in aw.TOPS.items()} | {k + "-wind": t["at"] for k, t in aw.TOPS.items() if "at" in t} | {
    s: p.POINTS[s] for s in ("CCU", "0CO", "CAABT", "CALVP", "STORM", "CAALP", "CAHPK", "AMB", "HDP", "JHS")}
LEADS = 23
CHECKS = ("2020121200", "2022021700", "2023011000", "2024030700", "2025021500", "2026021800")


def fresh():
    """November and April, for the southwest wind: PLAN section 53, the part added after the first reading."""
    return [dt.datetime(y, m, d, tzinfo=dt.timezone.utc) for y in range(2021, 2027) for m in (4, 11) if (y, m) != (2026, 11) for d in range(1, 31)]


def runs():
    days = (dt.datetime(y, 12, 1) + dt.timedelta(days=k) for y in range(2020, 2026) for k in range(122))
    return [d.replace(tzinfo=dt.timezone.utc) for d in days if d.month in (12, 1, 2, 3) and d >= dt.datetime(2020, 12, 4)]


def tiles(run, name, want):
    """{(tile row, tile column): hours x 150 x 150}, by the hours the run says it holds when it isn't whole; row 0 is the south edge. NaN where Utah has nothing."""
    var, n, first, *_ = FIELDS[name]
    base, out = BASE.format(d=run, v=var), {}
    z = json.loads(p.get(base + ".zarray") or "{}")
    m = z["shape"][0] if z else 0
    if z and (m > n or z["shape"][1:] != [1059, 1799] or z["chunks"] != [m, TILE, TILE] or z["order"] != "C" or z["filters"]):
        raise ValueError(f"{base}: laid out otherwise: {z}")
    held = np.arange(first, first + n)
    if 0 < m < n:                                  # some hours are missing: the run lists those it has
        label = base[:-len(var) - 1] + "forecast_period/"
        c = json.loads(p.get(label + ".zarray"))
        held = np.frombuffer(numcodecs.get_codec(c["compressor"]).decode(p.get(label + "0")), c["dtype"])
        if len(held) != m:
            return {k: np.full((LEADS, TILE, TILE), np.nan) for k in want}
    for y, x in want:
        b = p.get(f"{base}0.{y}.{x}") if z else None
        out[y, x] = np.full((LEADS, TILE, TILE), np.nan)
        if b:
            a = np.frombuffer(numcodecs.get_codec(z["compressor"]).decode(b), z["dtype"]).reshape(z["chunks"])
            for h, one_hour in zip(held, a):
                if h - first < LEADS:
                    out[y, x][h - first] = np.where(one_hour == z.get("fill_value"), np.nan, one_hour)
    return out


def one(run, at, want):
    """([rows], [gaps]) of a run. at: {point: (row from the south, column)}"""
    got, rows, gaps = {n: tiles(run, n, want) for n in FIELDS}, [], []
    x = {n: {k: got[n][y // TILE, c // TILE][:, y % TILE, c % TILE] for k, (y, c) in at.items()} for n in FIELDS}
    for f in range(1, LEADS + 1):
        lost = set()
        for k in at:
            u, v, total = x["u"][k][f - 1], x["v"][k][f - 1], x["snow"][k]
            snow = total[0] / 2 if f <= 2 else total[f - 2] - total[f - 3]
            lost |= {n for n, a in (("wind", u + v), ("snow", snow)) if not np.isfinite(a)}
            if np.isfinite(u + v + snow):
                mph, way = aw.wind(u, v, POINTS[k][1])
                rows.append((am.iso(run), f, am.iso(run + dt.timedelta(hours=f)), k, f"{mph:.2f}", f"{round(way, 1) % 360:.1f}", f"{max(0, snow) * 39.3701:.3f}"))
        if lost:
            gaps.append((am.iso(run), f, " ".join(sorted(lost))))
    return rows, gaps


def check(want):
    """Utah's tiles against NOAA's: the worst cell, then the same with the hour one off, which must not fit where anything changes."""
    def job(j):
        run, f = j
        url, out = al.HRRR.format(d=run, f=f), []
        lines = [x.split(":") for x in p.get(url + ".idx").decode().splitlines()]
        for n, (_, _, first, var, level, kind) in FIELDS.items():
            i, = [i for i, q in enumerate(lines) if q[3:6] == [var, level, kind.format(f)]]
            g, t = am.grib(p.get(url, (int(lines[i][1]), int(lines[i + 1][1]) - 1)))[0][::-1], tiles(run, n, want)
            off = lambda k: max(np.max(np.abs(t[y, x][k] - g[y * TILE:(y + 1) * TILE, x * TILE:(x + 1) * TILE])) for y, x in want)  # noqa: B023, E731
            top = max(np.max(np.abs(g[y * TILE:(y + 1) * TILE, x * TILE:(x + 1) * TILE])) for y, x in want)
            out.append(f"{run:%Y-%m-%d} f{f:02d} {n:4} largest {top:.3f}; worst cell off by {off(f - first):.5f}, an hour later by {off(f - first + 1):.3f}")
        return "\n".join(out)
    with cf.ThreadPoolExecutor(6) as pool:
        print("\n".join(pool.map(job, [(dt.datetime.strptime(c, "%Y%m%d%H"), f) for c in CHECKS for f in (2, 6, 12)])))


def main(out, *how):
    out, (_, lat, lon) = pathlib.Path(out), p.grib(dt.datetime(2020, 12, 12), 1)
    at = {k: divmod(am.nearest(lat, lon, {"lat": a, "lon": o}), 1799) for k, (a, o) in POINTS.items()}
    want = sorted({(y // TILE, x // TILE) for y, x in at.values()})
    if "--check" in how:
        return check(want)
    new = "--fresh" in how
    with cf.ThreadPoolExecutor(28) as pool:
        got = list(pool.map(lambda r: one(r, at, want), fresh() if new else runs()))
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / f"hrrr_00z{'_fresh' * new}.csv.gz", "wt", newline="") as a, open(out / f"gaps_00z{'_fresh' * new}.csv", "w", newline="") as b:
        csv.writer(a).writerows([("run_utc", "lead_h", "valid_utc", "point", "mph", "dir", "snow_in")] + [r for rows, _ in got for r in rows])
        csv.writer(b).writerows([("run_utc", "lead_h", "missing")] + [g for _, gaps in got for g in gaps])
    print(f"{len(got)} runs, {sum(len(r) for r, _ in got)} rows, {sum(len(g) for _, g in got)} hours with a gap")


if __name__ == "__main__":
    main(*sys.argv[1:])
