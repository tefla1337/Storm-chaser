"""Past HRRR forecasts at the mountain-top points: the 80 m wind and 2 m temperature that each night's 2 am run gave. Forecasts only; no weather station is read here.

SOURCE. The University of Utah's public copy of NOAA's HRRR (hrrrzarr.s3.amazonaws.com), which keeps a run's 18 hours together in small tiles, so a few MB a run are enough. A run or
  hour it lacks is read from NOAA's own GRIB files for hours 1 to 13. Hours left out are listed in gaps.csv; nothing is filled in or guessed.
RUNS. One a day, Dec 1 to Mar 31, winters 2020-21 to 2025-26, from Dec 3 2020 (the first full day of HRRR's version 4). The run is the one that began at 2 am Mountain: 09z in standard
  time, 08z in daylight time. On the March night the clocks change there is no 2 am, and it is the 09z. All 18 hours.
POINTS. The HRRR cell nearest each place in POINTS, picked by pipeline/app_maps.nearest(), and the wind turned to true north by pipeline/app_wind.wind(), as the live page does it.
  Unlike the page: no hill factor, no height correction, and u and v are not first rounded to a tenth.
OUT. DIR/hrrr_2am.csv.gz: run_utc, lead_h, valid_utc, point, mph (80 m, raw), dir (degrees it comes from), temp_f_2m (raw). DIR/gaps.csv: each run and hour not taken from Utah's copy, and why.
  Through March 2024 Utah's numbers are half precision: temperature in steps of a quarter of a kelvin (0.45 F), wind of at most 0.03 m/s (0.07 mph). Later ones are full.
  Some places share a cell, so their rows are the same forecast (direction apart by 0.02 degrees at most): CCU and CUTOP, 0CO and CABTP, AMB and HDP. ABTOP is where the page reads A-Basin's temperature, one cell from CAABT, where it reads the wind.
PULLED Dec 26 2026: 725 runs, 4.5 GB read in 3 minutes, nothing kept but the two files. Utah lacks two runs, Jan 6 2022 and Feb 21 2026: hours 1 to 13 are from the GRIB, 14 to 18 were not looked for there and are missing.
CHECK against NOAA's GRIB (--check): Dec 26 2026, hours 1 and 12 of 12 runs, two a winter. All 72 comparisons fit, over the whole tiles our points are in: within half a step of Utah's
  half-precision numbers through March 2024, exactly from December 2024. So the first hour stored is forecast hour 1 and the first row is the south edge; the hour after and the
  rows upside down did not fit.
Run: python3 research/hrrr_wind_pull.py DIR [--check]      (needs numpy, numcodecs, pygrib; from outside the repo set PYTHONPATH to its pipeline folder)
"""
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import http.client
import json
import pathlib
import sys

import numcodecs
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import app_wind as aw  # noqa: E402
import summit_wind as sw  # noqa: E402

ZARR = "https://hrrrzarr.s3.amazonaws.com/sfc/{d:%Y%m%d}/{d:%Y%m%d_%H}z_fcst.zarr/{v}/{v}/"
FIELDS = {"u": ("80m_above_ground/UGRD", "UGRD", "80 m above ground"), "v": ("80m_above_ground/VGRD", "VGRD", "80 m above ground"),
          "temp": ("2m_above_ground/TMP", "TMP", "2 m above ground")}
POINTS = {"CCU": (39.47523, -106.15228), "0CO": (39.79453, -105.76393), "WPTOP": (39.8617, -105.7747), "CUTOP": (39.4869, -106.1640), "ABTOP": (39.6297, -105.8549)} | {
    s: sw.STATIONS[s][3:5] for s in ("CAABT", "CALVP", "CABTP", "JHS", "AMB", "HDP", "CAALP", "CAHPK", "STORM")}
SHAPE, TILE, HOURS, GRIB_HOURS = [18, 1059, 1799], 150, 18, 13
CHECKS = ("2020120509", "2021032008", "2021121409", "2022022209", "2023011509", "2023032508", "2023120309", "2024020709", "2025011009", "2025031508", "2025122009", "2026030509")


def get(url, span=None):
    for _ in range(4):
        try:
            return am.get(url, span)
        except http.client.HTTPException as e:       # cut off part way, which am.get() doesn't try again
            err = e
    raise RuntimeError(f"{url}: {err}")


def runs():
    days = (dt.datetime(y, 12, 1, 2) + dt.timedelta(days=k) for y in range(2020, 2026) for k in range(122))
    return [d.replace(tzinfo=al.MT).astimezone(al.UTC) for d in days if d.month in (12, 1, 2, 3) and d >= dt.datetime(2020, 12, 3)]


def tiles(run, name, want):
    """{(tile row, tile column): 18 x 150 x 150} of one variable; row 0 is the south edge. NaN where Utah has nothing."""
    base, out = ZARR.format(d=run, v=FIELDS[name][0]), {}
    z = json.loads(get(base + ".zarray") or "{}")
    if z and (z["shape"] != SHAPE or z["chunks"] != [HOURS, TILE, TILE] or z["order"] != "C" or z["filters"]):
        raise ValueError(f"{base}: laid out otherwise: {z}")
    for y, x in want:
        b = get(f"{base}0.{y}.{x}") if z else None
        a = np.frombuffer(numcodecs.get_codec(z["compressor"]).decode(b), z["dtype"]).reshape(z["chunks"]).astype("f8") if b else np.full((HOURS, TILE, TILE), np.nan)
        out[y, x] = np.where(a == z.get("fill_value"), np.nan, a)
    return out


def grib(run, f):
    """({name: grid, south row first}, latitudes, longitudes) from NOAA, or None if the file isn't there."""
    url = al.HRRR.format(d=run, f=f)
    if (index := get(url + ".idx")) is None:
        return None
    lines, out = [x.split(":") for x in index.decode().splitlines()], {}
    for name, (_, var, level) in FIELDS.items():
        i, = [i for i, p in enumerate(lines) if p[3:6] == [var, level, f"{f} hour fcst"]]
        v, lat, lon, _ = am.grib(get(url, (int(lines[i][1]), int(lines[i + 1][1]) - 1)))
        out[name] = v[::-1]
    return out, lat[::-1], lon[::-1]


def one(run, at, want):
    """([rows], [gaps]) of a run. at: {point: (row from the south, column)}"""
    got, rows, gaps = {n: tiles(run, n, want) for n in FIELDS}, [], []
    for f in range(1, HOURS + 1):
        x = {n: {p: got[n][y // TILE, c // TILE][f - 1, y % TILE, c % TILE] for p, (y, c) in at.items()} for n in FIELDS}
        if lost := [n for n in FIELDS if not np.isfinite(list(x[n].values())).all()]:
            g = grib(run, f) if f <= GRIB_HOURS else None
            then = "read from NOAA's GRIB" if g else "MISSING, not in NOAA's GRIB either" if f <= GRIB_HOURS else f"MISSING, GRIB is read to hour {GRIB_HOURS} only"
            gaps.append((am.iso(run), f, "not in Utah's copy: " + " ".join(lost), then))
            x = {n: {p: g[0][n][at[p]] for p in at} for n in FIELDS} if g else x
        for p in at:
            if np.isfinite([x[n][p] for n in FIELDS]).all():
                mph, way = aw.wind(x["u"][p], x["v"][p], POINTS[p][1])
                rows.append((am.iso(run), f, am.iso(run + dt.timedelta(hours=f)), p, f"{mph:.2f}", f"{round(way, 2) % 360:.2f}", f"{(x['temp'][p] - 273.15) * 1.8 + 32:.2f}"))
    return rows, gaps


def check(want):
    """Utah's tiles against NOAA's, the worst cell in half-precision steps; then with the hour one off and with the rows upside down, which must not fit."""
    for run, f in ((dt.datetime.strptime(c, "%Y%m%d%H"), f) for c in CHECKS for f in (1, 12)):
        for n, g in grib(run, f)[0].items():
            t, step = tiles(run, n, want), np.spacing(np.abs(g).astype("f2")).astype("f8")
            fit = lambda a, k: max(np.max(np.abs(t[y, x][k] - a[s]) / step[s]) for y, x in want for s in [np.s_[y * TILE:(y + 1) * TILE, x * TILE:(x + 1) * TILE]])  # noqa: B023, E731
            print(f"{run:%Y-%m-%d %Hz} f{f:02d} {n:4}  {fit(g, f - 1):.2f} steps; an hour later {fit(g, f):.0f}; upside down {fit(g[::-1], f - 1):.0f}", flush=True)


def main(out, *how):
    todo, out = runs(), pathlib.Path(out)
    _, lat, lon = grib(todo[0], 1)
    at = {p: divmod(am.nearest(lat, lon, {"lat": a, "lon": o}), SHAPE[2]) for p, (a, o) in POINTS.items()}
    want = sorted({(y // TILE, x // TILE) for y, x in at.values()})
    if "--check" in how:
        return check(want)
    with cf.ThreadPoolExecutor(28) as pool:
        got = list(pool.map(lambda r: one(r, at, want), todo))
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / "hrrr_2am.csv.gz", "wt", newline="") as a, open(out / "gaps.csv", "w", newline="") as b:
        csv.writer(a).writerows([("run_utc", "lead_h", "valid_utc", "point", "mph", "dir", "temp_f_2m")] + [r for rows, _ in got for r in rows])
        csv.writer(b).writerows([("run_utc", "lead_h", "why", "then")] + [g for _, gaps in got for g in gaps])


if __name__ == "__main__":
    main(*sys.argv[1:])
