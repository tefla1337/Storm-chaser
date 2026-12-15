#!/usr/bin/env python3
"""What does Open-Meteo's stitched GFS precipitation hold past 120 h? A one-off check against NOAA's own output.

Usage:  python3 gfs_longlead_check.py <dir with research-data backtest/prev/gfs_global/*.csv> <run> [<run> ...]
        runs as 2024-10-29T12. Needs pygrib and numpy (pip install pygrib numpy); reads NOAA's public GFS
        bucket on AWS (byte ranges of the sflux files' PRATE message; ~1 MB a forecast hour), no Open-Meteo.

For each run R and each stitched hour previous_dayK whose source run (backtest_score.source_run) is R, it
compares the archive's value with the water in the native GFS output step holding that hour, at the sflux
grid point nearest the site: PRATE averages over GFS's 6-h buckets, de-bucketed with the previous output
hour. Up to 120 h GFS writes hourly; past it, 3-hourly. Three candidates, each rounded to 0.1 mm:
  - hourly section: the hour's own water;
  - 3-hourly section: the step's water / 3 (each hour's share, what the scorer assumes) or / 9.
An hour counts as wet if the archive or the step's share is >= 0.1 mm. Dec 15 2026 result: in runs from
2024-02-26 12z to at least 2026-04-24, the 3-hourly section holds water / 9 (a third of the share); runs to
2024-02-26 06z, and December 2026 runs, hold / 3. The hourly section matched in every run checked.
"""
import collections
import csv
import datetime as dt
import glob
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.request

import numpy as np
import pygrib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import backtest_score as bs  # noqa: E402

BUCKET = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"
CACHE = pathlib.Path(os.environ.get("GFS_CHECK_CACHE", "/tmp/gfs_longlead_cache"))
FLOW = json.loads((pathlib.Path(__file__).resolve().parent.parent / "pipeline" / "flow.json").read_text())
PTS = {s["code"]: (s["lat"], s["lon"]) for s in FLOW["sites"]}
_nearest = {}


def fetch(url, rng=None):
    req = urllib.request.Request(url, headers={"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {})
    for i in range(3):
        try:
            return urllib.request.urlopen(req, timeout=90).read()
        except Exception:
            if i == 2:
                raise


def prate(run, fh):
    """(bucket start hour, {site: mean rate over the bucket, mm/h, at the nearest sflux point}) or None."""
    key = CACHE / f"{run:%Y%m%d%H}_f{fh:03d}.json"
    if key.exists():
        return json.loads(key.read_text())
    base = f"{BUCKET}/gfs.{run:%Y%m%d}/{run:%H}/atmos/gfs.t{run:%H}z.sfluxgrbf{fh:03d}.grib2"
    try:
        idx = fetch(base + ".idx").decode().splitlines()
    except Exception:
        return None
    for i, line in enumerate(idx):
        if ":PRATE:surface:" in line and " hour ave" in line:
            a, b = int(line.split(":")[1]), int(idx[i + 1].split(":")[1]) - 1
            start = int(re.search(r"(\d+)-\d+ hour ave", line).group(1))
            break
    else:
        return None
    with tempfile.NamedTemporaryFile(suffix=".grb2") as f:
        f.write(fetch(base, (a, b)))
        f.flush()
        msg = pygrib.open(f.name).message(1)
        vals = msg.values
        if not _nearest:
            lats, lons = msg.latlons()
            for c, (la, lo) in PTS.items():
                d = (lats - la) ** 2 + ((lons - (lo + 360) % 360) * np.cos(np.radians(la))) ** 2
                _nearest[c] = np.unravel_index(int(np.argmin(d)), d.shape)
    out = [start, {c: float(vals[ij]) * 3600 for c, ij in _nearest.items()}]
    CACHE.mkdir(parents=True, exist_ok=True)
    key.write_text(json.dumps(out))
    return out


def step_water(run, fh, site):
    """(step hours, mm) of the native output step ending at fh, de-bucketed; None if a file is missing."""
    p = prate(run, fh)
    if p is None:
        return None
    start, v = p
    total = v[site] * (fh - start)
    prev = fh - 1 if fh <= 120 else fh - 3
    if prev > start:
        q = prate(run, prev)
        if q is None:
            return None
        total -= q[1][site] * (prev - start)
    return min(fh - prev, fh - start), max(total, 0.0)


def main():
    stitched = collections.defaultdict(dict)
    for f in glob.glob(os.path.join(sys.argv[1], "*.csv")):
        site = os.path.basename(f).split("_")[0]
        with open(f) as fh:
            for r in csv.DictReader(fh):
                t = bs.parse_t(r["time"])
                for k in range(2, bs.MAX_K + 1):
                    if r[f"p{k}"] != "":
                        stitched[site][(k, t)] = float(r[f"p{k}"])
    total = collections.Counter()
    for arg in sys.argv[2:]:
        run = dt.datetime.fromisoformat(arg).replace(tzinfo=bs.UTC)
        per_run = collections.Counter()
        for k in range(2, bs.MAX_K + 1):
            for i in range(bs.MODELS["gfs_global"]["cycle"]):
                fh = 24 * k + i
                t = run + dt.timedelta(hours=fh)
                if bs.source_run("gfs_global", t, k) != run:
                    continue
                native_end = fh if fh <= 120 else -(-fh // 3) * 3
                for site in PTS:
                    v = stitched[site].get((k, t))
                    w = None if v is None else step_water(run.replace(tzinfo=None), native_end, site)
                    if w is None:
                        continue
                    hours, water = w
                    cands = {"hour's water": water} if hours == 1 else {"water / 3": water / 3, "water / 9": water / 9}
                    wet = max(v, water / hours) >= 0.1
                    for name, c in cands.items():
                        ok = abs(v - round(c, 1)) <= 0.051
                        sec = "hourly" if hours == 1 else "3-hourly"
                        total[(sec, k, name, "all", ok)] += 1
                        if wet:
                            total[(sec, k, name, "wet", ok)] += 1
                            per_run[(sec, name, ok)] += 1
        print(arg, "wet hours matching:", {f"{s} {n}": per_run[(s, n, True)] for s, n, _ in sorted(per_run)})
    print()
    for sec, k, name in sorted({x[:3] for x in total}):
        a = [total[(sec, k, name, "all", ok)] for ok in (True, False)]
        w = [total[(sec, k, name, "wet", ok)] for ok in (True, False)]
        print(f"{sec:8} previous_day{k}  {name:13}  all {a[0]}/{sum(a)}  wet {w[0]}/{sum(w)}")


if __name__ == "__main__":
    main()
