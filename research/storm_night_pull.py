"""What the storm maps' feed would have held at 7 am on past storm mornings, beyond hrrr_00z.csv.gz (research/hrrr_storm_pull.py; read its notes first), and the second stations it is graded at.
Forecasts and readings are written to separate files and never set side by side here. Rules: research/PLAN.md §58.

OUT, in DIR:
  hrrr_06z.csv.gz    HRRR's 06z run (11 pm Mountain standard time), hours 1 to 9, same columns and points as hrrr_00z.csv.gz: from its first hour on the feed takes it over the 00z run's.
  hrrr_look.csv.gz   HRRR's own look at each hour once it came: the 80 m wind of the analysis (hour 0) of the runs that began at 00z to 14z. valid_utc, point, mph (raw), dir.
  gaps_night.csv     what Utah's copy lacks. Nothing is filled in.
  second.csv.gz      second stations from the avalanche center, columns as stations.csv.gz.
Run: python3 research/storm_night_pull.py DIR forecasts | stations | fresh-forecasts | fresh-stations      (16 minutes, about 20 GB read, and 1; needs numpy, numcodecs, pygrib)
"""
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import time

import numcodecs
import numpy as np

import hrrr_storm_pull as h
import hrrr_wind_pull as p
import top_wind_winters as w
from hrrr_wind_pull import TILE, am, aw

LOOK = "https://hrrrzarr.s3.amazonaws.com/sfc/{t:%Y%m%d}/{t:%Y%m%d_%H}z_anl.zarr/80m_above_ground/{v}/80m_above_ground/{v}/"
SECOND = ("CAABP", "CAHSB", "CABP6", "CABRN", "CAELK", "CALOG")      # CABTP and CALVP are in stations.csv.gz


def look(t, at, want):
    """[(time, point, mph, degrees)] of the analysis at t, [] where Utah has none."""
    got = {}
    for v in ("UGRD", "VGRD"):
        base = LOOK.format(t=t, v=v)
        z = json.loads(p.get(base + ".zarray") or "{}")
        if z and (z["shape"] != [1059, 1799] or z["chunks"] != [TILE, TILE] or z["order"] != "C" or z["filters"]):
            raise ValueError(f"{base}: laid out otherwise: {z}")
        for y, x in want:
            b = p.get(f"{base}{y}.{x}") if z else None
            if not b:
                return []
            a = np.frombuffer(numcodecs.get_codec(z["compressor"]).decode(b), z["dtype"]).reshape(TILE, TILE).astype("f8")
            got[v, y, x] = np.where(a == z["fill_value"], np.nan, a)
    rows = []
    for k, (y, c) in at.items():
        u, v = (got[n, y // TILE, c // TILE][y % TILE, c % TILE] for n in ("UGRD", "VGRD"))
        if np.isfinite(u + v):
            mph, way = aw.wind(u, v, h.POINTS[k][1])
            rows.append((am.iso(t), k, f"{mph:.2f}", f"{round(way, 1) % 360:.1f}"))
    return rows


def forecasts(out):
    _, lat, lon = p.grib(dt.datetime(2020, 12, 12), 1)
    at = {k: divmod(am.nearest(lat, lon, {"lat": a, "lon": o}), 1799) for k, (a, o) in h.POINTS.items() if k.split("-")[0] not in ("jackson", "JHS")}
    want = sorted({(y // TILE, x // TILE) for y, x in at.values()})
    late = [r + 6 * w.H for r in h.runs()]
    hours = [r + n * w.H for r in h.runs() for n in range(15)]
    with cf.ThreadPoolExecutor(28) as pool:
        got, seen = list(pool.map(lambda r: h.one(r, at, want), late)), list(pool.map(lambda t: look(t, at, want), hours))
    with gzip.open(out / "hrrr_06z.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("run_utc", "lead_h", "valid_utc", "point", "mph", "dir", "snow_in")] + [r for rows, _ in got for r in rows if r[1] <= 9])
    with gzip.open(out / "hrrr_look.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("valid_utc", "point", "mph", "dir")] + [r for rows in seen for r in rows])
    gaps = [g for _, x in got for g in x if g[1] <= 9] + [(am.iso(t), 0, "analysis") for t, rows in zip(hours, seen) if not rows]
    with open(out / "gaps_night.csv", "w", newline="") as f:
        csv.writer(f).writerows([("run_utc", "lead_h", "missing")] + gaps)
    print(f"{len(late)} runs, {len(hours)} analyses, tiles {want}, {len(gaps)} gaps")


def stations(out):
    def job(j):
        s, a, b = j
        v = lambda r, k: (r.get(k) or {}).get("value")  # noqa: E731
        return [(s, r["measured_at"][:16] + "Z", v(r, "wind_speed_avg"), v(r, "wind_speed_gust"), v(r, "wind_dir_avg"), v(r, "air_temp"))
                for r in json.loads(w.get(w.CAIC.format(s=s, a=a, b=b).replace("T12:00:00Z", "T00:00:00Z")))]
    jobs = []
    for s in SECOND:
        for y in w.WINTERS:
            a, end = dt.date(y - 1, 12, 1), dt.date(y, 4, 2)
            while a < end:
                b = min(a + dt.timedelta(days=5 if s == "CAELK" else 15), end)
                jobs.append((s, a, b))
                a = b
    with cf.ThreadPoolExecutor(4) as pool:
        rows = [r for x in pool.map(job, jobs) for r in x]
    with gzip.open(out / "second.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("station", "time_utc", "mph", "gust", "dir", "temp_f")] + sorted({r[:2]: r for r in rows}.values(), key=lambda r: r[:2]))


def fresh_forecasts(out):
    """The 06z runs of November and April, 2021 to 2026, beside hrrr_00z_fresh.csv.gz: PLAN section 59."""
    _, lat, lon = p.grib(dt.datetime(2020, 12, 12), 1)
    at = {k: divmod(am.nearest(lat, lon, {"lat": a, "lon": o}), 1799) for k, (a, o) in h.POINTS.items() if k.endswith(("-top", "-wind")) and not k.startswith("jackson")}
    want = sorted({(y // TILE, x // TILE) for y, x in at.values()})
    with cf.ThreadPoolExecutor(20) as pool:
        got = list(pool.map(lambda r: h.one(r + 6 * w.H, at, want), h.fresh()))
    with gzip.open(out / "hrrr_06z_fresh.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("run_utc", "lead_h", "valid_utc", "point", "mph", "dir", "snow_in")] + [r for rows, _ in got for r in rows if r[1] <= 9])
    print(f"{len(got)} runs, {sum(g[1] <= 9 for _, x in got for g in x)} gaps")


def fresh_stations(out):
    """Every station of measured_wind.py in those months. The hours before and after a month's nights come along."""
    num, jobs = lambda x, k=1: None if x in ("M", "", None) else round(float(x) * k, 2), []
    for y in w.WINTERS:
        for m in (4, 11):
            if (y, m) != (2026, 11):
                a, end = dt.date(y, m, 1) - dt.timedelta(days=2), dt.date(y, m, 30) + dt.timedelta(days=2)
                while a < end:
                    b = min(a + dt.timedelta(days=16), end)
                    jobs += [(s, a, b) for s in ("CAABT", "CALVP", "CAALP", "CABRN", "CAHPK", "CALOG", "CABTP", "CABP6")]
                    a = b

    def caic(j):
        s, a, b = j
        v = lambda r, k: (r.get(k) or {}).get("value")  # noqa: E731
        return [(s, r["measured_at"][:16] + "Z", v(r, "wind_speed_avg"), v(r, "wind_speed_gust"), v(r, "wind_dir_avg"), v(r, "air_temp"))
                for r in json.loads(w.get(w.CAIC.format(s=s, a=a, b=b).replace("T12:00:00Z", "T00:00:00Z")))]
    with cf.ThreadPoolExecutor(4) as pool:
        rows = [r for x in pool.map(caic, jobs) for r in x]
    for s in ("0CO", "CCU"):
        for y in w.WINTERS:
            for m in (4, 11):
                if (y, m) != (2026, 11):
                    a, b = dt.date(y, m, 1) - dt.timedelta(days=2), dt.date(y, m, 30) + dt.timedelta(days=2)
                    url = w.IOWA.format(s=s, a=y, y=y).replace("month1=12&day1=1", f"month1={a.month}&day1={a.day}").replace("month2=4&day2=2", f"month2={b.month}&day2={b.day}")
                    rows += [(s, r["valid"].replace(" ", "T") + "Z", num(r["sknt"], w.KT), num(r["gust"], w.KT), num(r["drct"]), num(r["tmpf"])) for r in csv.DictReader(w.get(url).splitlines())]
                    time.sleep(4)                                       # Iowa refuses quick repeats
    with gzip.open(out / "stations_fresh_all.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("station", "time_utc", "mph", "gust", "dir", "temp_f")] + sorted({r[:2]: r for r in rows}.values(), key=lambda r: r[:2]))
    print(f"{len(rows)} readings")


if __name__ == "__main__":
    {"forecasts": forecasts, "stations": stations, "fresh-forecasts": fresh_forecasts, "fresh-stations": fresh_stations}[sys.argv[2]](pathlib.Path(sys.argv[1]))
