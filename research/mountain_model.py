#!/usr/bin/env python3
"""Can a model trained on every SNOTEL gauge in the West bring forecast water closer in the mountains? Rules: research/PLAN.md section 84. One-off.

Usage:
    mountain_model.py stations DIR           every SNOTEL gauge in the eleven western states -> DIR/stations.csv
    mountain_model.py gauges   DIR           daily gauge readings (AWDB) -> DIR/gauges.csv.gz
    mountain_model.py pull     DIR [season]  past forecasts at the gauges and on the grid -> DIR/runs/<date>.npz (skips runs already there)

Needs numpy, pandas; pull also xarray, zarr, icechunk. No key. Nothing here touches a live forecast.

A run's file: ecmwf, gefs  [gauge, member, day 1 to 8]  inches of water, float16, bilinear from the four grid points around the gauge;
              g_ecmwf, g_gefs  [lat, lon, day]  the member mean on the 0.25 degree grid, inches; z500, z850 (ECMWF, m)  [lat, lon, day]  member and time mean.
Day k is the gauge's own day k after the run's date: 08z to 08z (every SNOTEL clock is PST all year). 00z runs only.
"""
import datetime as dt
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import ens_archive as ea  # noqa: E402

STATES = ("UT", "CO", "MT", "WY", "ID", "OR", "WA", "NV", "CA", "NM", "AZ")
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
NORTH, SOUTH, WEST, EAST = 50.0, 30.5, -124.0, -102.0     # -124 is a chunk edge of the ECMWF store: one step further west reads a third more
SEASONS = (2020, 2021, 2022, 2023, 2024, 2025, 2026)       # start years; 2026 runs to the last whole day
DAYS = 8
DAY_START = 8                                              # 08z
FIELDS = {"ecmwf": ("precipitation_surface", "geopotential_height_500hpa", "geopotential_height_850hpa"),
          "gefs": ("precipitation_surface",)}
SHORT = {"geopotential_height_500hpa": "z500", "geopotential_height_850hpa": "z850"}
D1 = dt.timedelta(days=1)


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if i == tries - 1:
                raise
            time.sleep(30 * (i + 1))


def stations(root):
    s = json.loads(get(f"{AWDB}/stations?stationTriplets=*:*:SNTL&activeOnly=false&returnForecastPointMetadata=false"))
    d = pd.DataFrame([{"code": x["stationTriplet"], "name": x["name"], "state": x["stateCode"], "lat": x["latitude"], "lon": x["longitude"],
                       "elev_m": x["elevation"] * .3048, "clock": x["dataTimeZone"], "begin": x["beginDate"][:10], "end": x["endDate"][:10]} for x in s])
    d = d[d.state.isin(STATES) & (d.end > "2020-11-01")].sort_values("code").reset_index(drop=True)
    if set(d.clock) != {-8.0}:
        sys.exit(f"a gauge on another clock: {set(d.clock)}")
    d.to_csv(root / "stations.csv", index=False)
    print(len(d), "gauges")


def gauges(root, step=40):
    codes, rows = list(pd.read_csv(root / "stations.csv").code), []
    for i in range(0, len(codes), step):
        q = urllib.parse.urlencode({"stationTriplets": ",".join(codes[i:i + step]), "elements": "PREC,WTEQ", "duration": "DAILY",
                                    "beginDate": "2020-10-01", "endDate": "2026-12-29", "returnFlags": "true", "periodRef": "END"})
        for s in json.loads(get(f"{AWDB}/data?{q}")):
            for e in s["data"]:
                rows += [(s["stationTriplet"], e["stationElement"]["elementCode"], v["date"][:10], v.get("value"), v.get("qcFlag", "")) for v in e["values"]]
        print(i + step, len(rows), flush=True)
        time.sleep(10)
    pd.DataFrame(rows, columns=["code", "element", "date", "value", "qc"]).to_csv(root / "gauges.csv.gz", index=False)


def issue_days(season):
    """Runs with at least one of days 1 to 8 inside Nov 1 to Apr 30."""
    a, b = dt.date(season, 10, 24), dt.date(season + 1, 4, 29)
    b = min(b, dt.date(2026, 12, 28))
    return [a + D1 * i for i in range((b - a).days + 1)]


def open_family(family):
    import icechunk
    import xarray as xr
    href = json.loads(get(f"https://stac.dynamical.org/{ea.IDS[family]}/collection.json"))["assets"]["icechunk-https"]["href"]
    ds = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)
    ds = ds[list(FIELDS[family])].sel(latitude=slice(NORTH, SOUTH), longitude=slice(WEST, EAST), lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(24 * DAYS + 36, "h")))
    return ds.transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")


def day_weights(ends):
    """[day, step]: hours of each step inside each gauge day. ends: the steps' last hours, first step starting at 0."""
    starts = np.r_[0, ends[:-1]]
    lo = 24 * np.arange(1, DAYS + 1)[:, None] + DAY_START
    return np.clip(np.minimum(lo + 24, ends) - np.maximum(lo, starts), 0, None).astype("float32")


def bilinear(st, lats, lons):
    """[gauge, 4] row, column and weight of the four grid points around each gauge."""
    c = [ea.corners(la, lo, lats, lons) for la, lo in zip(st.lat, st.lon)]
    return tuple(np.array([[p[k] for p in q] for q in c]) for k in range(3))


def read_run(sets, day, st):
    out = {}
    for family, ds in sets.items():
        r = ds.sel(init_time=np.datetime64(day.isoformat()))
        ends = (r.lead_time.values / np.timedelta64(1, "h")).astype(int)
        i, j, w = bilinear(st, r.latitude.values, r.longitude.values)
        for name in FIELDS[family]:
            v = r[name].values                                             # step, member, lat, lon
            if name == "precipitation_surface":                            # mean rate since the last step; blank at hour 0
                h = day_weights(ends[1:]) * 3600 / ea.IN_MM
                d = np.tensordot(h, v[1:], 1)                              # day, member, lat, lon: a blank step blanks every day, so check
                out[family] = np.einsum("dmsk,sk->smd", d[:, :, i, j], w).astype("float16")
                out["g_" + family] = d.mean(1).transpose(1, 2, 0).astype("float16")
            else:                                                          # a state, not a sum: the mean of the readings inside the day
                inside = np.array([(ends > 24 * k + DAY_START) & (ends <= 24 * (k + 1) + DAY_START) for k in range(1, DAYS + 1)], "float32")
                m = np.tensordot(inside / inside.sum(1, keepdims=True), v.mean(1), 1)
                out[SHORT[name]] = m.transpose(1, 2, 0).astype("float32")
    return out


def pull(root, seasons):
    (root / "runs").mkdir(exist_ok=True)
    st, sets = pd.read_csv(root / "stations.csv"), {f: open_family(f) for f in FIELDS}
    have = set.intersection(*(set(ds.init_time.values.astype("datetime64[D]").astype(object)) for ds in sets.values()))
    due = [d for s in seasons for d in issue_days(s)]
    todo = [d for d in due if d in have and not (root / f"runs/{d}.npz").exists()]
    print(len(due), "due,", len([d for d in due if d not in have]), "not in an archive,", len(todo), "to read", flush=True)

    def one(d):
        for tries in range(4):
            try:
                x = read_run(sets, d, st)
                break
            except (OSError, RuntimeError):
                if tries == 3:
                    raise
                time.sleep(10)
        buf = io.BytesIO()
        np.savez_compressed(buf, **x)
        tmp = root / f"runs/{d}.part"
        tmp.write_bytes(buf.getvalue())
        tmp.rename(root / f"runs/{d}.npz")
        return d, {k: float(np.isnan(v).mean()) for k, v in x.items()}
    t = time.time()
    with ThreadPoolExecutor(3) as ex:
        for n, (d, blank) in enumerate(ex.map(one, todo), 1):
            if any(blank.values()) or n % 50 == 0:
                print(d, n, f"{time.time() - t:.0f} s", {k: round(v, 4) for k, v in blank.items() if v}, flush=True)


if __name__ == "__main__":
    job, where, *rest = sys.argv[1:]
    where = pathlib.Path(where)
    if job == "stations":
        stations(where)
    elif job == "gauges":
        gauges(where)
    elif job == "pull":
        pull(where, [int(s) for s in rest] or SEASONS)
    else:
        sys.exit(__doc__)
