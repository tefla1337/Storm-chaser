#!/usr/bin/env python3
"""Map data for the web app: the European ensemble's large-scale flow, and NBM snowfall around our resorts.

Usage: python3 pipeline/app_maps.py --out DIR [--only flow|ai|track|total|snow] [--force]      (needs numpy and pygrib)
Run by .github/workflows/app.yml. Writes small number grids, never pictures; app/app.js draws them. A file whose run is
already the newest is left alone, so an hourly check costs a few index requests. Each part writes its files only once
everything it needs has been read: a failed part leaves the last good files, and the page prints each run's age.

DIR/flow.json, flow-<layer>.json: ECMWF IFS ensemble (51 members), ECMWF open data, CC BY 4.0, read by byte range from
the Google mirror. The newest 00z or 12z run whose 15-day file is posted (06z and 18z stop at day 6), every 12 h:
  height  ensemble-mean 500 hPa height, m. The mean, not one member: past a few days it keeps only what the members agree on.
  spread  standard deviation of the members' 500 hPa height, m
  jet     ensemble-mean 250 hPa wind speed, kt
  wet     share of members with 5 mm (0.2") or more of water in the 24 h ending then, % (first frame: hour 24)
DIR/flow-ai-<layer>.json: the same four layers from ECMWF's AI ensemble (AIFS ENS, 51 members, open data, CC BY 4.0), every 24 h,
always the same run as flow.json so the two can be compared. ECMWF posts no 500 hPa mean for it: mean and spread are ours, from
the 51 members (about 0.75 GB read a run, nothing kept).
DIR/compare.json: AI minus physics for each of those days ("days"), for the page and for the scan's commentary:
  day     `t` in Mountain time, for the words: a 00Z hour is 5 pm the day before, and was written as the UTC day (Dec 26 2026)
  match   how alike the two patterns are, 0-100: correlation of their departures from normal, 170 W-100 W, 25-60 N, area weighted
  west    average 500 hPa height over the West (125-104 W, 36-49 N) against normal, m: [physics, AI]
  clear   true where the West's gap is more than twice its sampling error (each spread / sqrt 51, both ensembles)
  low     where the deepest departure below normal sits, degrees W, 165-95 W, averaged over 36-50 N: [physics, AI]; null where nothing
          is 30 m or more below normal
DIR/track.json: the storm track, from ECMWF's single high-resolution run (IFS, not the ensemble; CC BY 4.0), newest 00z or 12z run posted
to hour 360: every 3 h to hour 144, then every 6 h, the first at hour 6. It comes from two places, because ECMWF's own free 9 km files are
the last to post (all times are hours after the run's start, seen Dec 21 to 24 2026):
  6.4 to 6.9   Open-Meteo's public copy of the model's own 9 km grid (FAST): water, snow water and sea-level pressure, but no upper air
  7.6          ECMWF's 0.25 degree files (EC1): thickness and the kind of precipitation. "full" is false until these are in, and the run
               is then drawn a second time, its pictures under new names (a phone keeps a picture by its name)
  9.7          ECMWF's 0.1 degree files (EC01): only for the water of a run Open-Meteo doesn't have whole
Each frame has
  img the picture DIR/track/<run>-<hour>[-full].webp (lossless, 0.1 degree, from the model's own 9 km grid): red = the water that fell in the 6 h
      ending then, as round(100 * sqrt(inches)); green = the part of it that was snow (`sf` against `tp`), blue = how much of the
      time it fell as sleet or freezing rain (`ptype` at the start, middle and end of the 6 h, or start and end after hour 144),
      both 0 to 255; `ptype` is on the 0.25 degree grid. Snow is in 15 steps and lightly smoothed, weighted by water, so one stray cell doesn't break a rain and snow
      line. Ice is all or nothing, where it is more than half the time, and never smoothed away: the bands are a cell or two wide
  p   sea-level pressure in tenths of a hPa and t  1000-500 hPa thickness in m, "delta" int16 rows at 0.5 degree, lightly smoothed
      (sea-level pressure is a guess under high ground, and raw contours there are noise), on the 0.25 degree grid; no t until "full"
  c   pressure centers [L or H, lon, lat, hPa]: the lowest or highest point within 5 degrees, away from the map's edge
DIR/total.json: total snow from the same single run, every 6 h to hour 360, added up from the run's start two ways. Each 6 h of
snow water (`sf`) is multiplied by a snow ratio, the average of the ratios at its two ends, worked out from the 0.25 degree
temperature, wind and height on 7 pressure levels over the model's own 9 km ground, so it waits for the 0.25 degree files:
  utah     the University of Utah's 2025 formula for western mountains (UTAH below), kept between 2 and 35: our limits, not the paper's
  kuchera  12 to 1 when the warmest air from the ground to 500 hPa is 271.16 K, 1 more a degree colder, 2 less a degree warmer
Each frame's img is the picture DIR/total/<run>-<hour>.webp (lossless, 0.1 degree): red = the Utah total, green = the Kuchera total,
both as round(255 * sqrt(inches / 150)), blue = the snow water, round(255 * sqrt(inches / 15)). "sites" has the same three totals,
[utah, kuchera, water] a frame, at each resort's own point with the ratio taken at its snow stake's height, because the model's
ground can be 2,000 ft lower than the stake. It is one run, not our forecast, and takes nothing off for settling, wind or melting.
DIR/snow-<region>.json: NBM snowfall (ASNOW, the blend's own snow ratio), inches per report morning: the four 6 h periods
from 12Z to 12Z (5 am to 5 am MST), read from the newest run that is posted through the last hour with whole 6 h periods (00/06/12/18z, and 05/11/17/23z) (hours of the
current day that are already past come from the run that started them), resampled from its 2.5 km grid. "sites" holds each resort's own number per morning: the NBM cell nearest its point (flow.json,
`fcst_point` where it has one; NBM_CELL for two), not the resampled map, and "steps" the same by 6 h period, the first starting at "from". It is the NBM, not our forecast: the page says so on the map.
DIR/runs/<YYYYMMDDHH>/: the same files for the two runs before the newest (12 and 24 h older for ECMWF, 6 and 12 h for the NBM), kept
when a new run replaces them, read again when one is missing. Their pictures stay in DIR/track/ and DIR/total/.
The single run started at 06z or 18z ends at hour 144. The newest EARLIER of those are kept there too, for the storm track and the total snow,
once ECMWF's 0.25 degree files are in, about 6.5 hours after the start. DIR/track.json and total.json stay the newest 00z or 12z run, which the page opens.
DIR/runs.json: {"flow", "ai", "track", "total", "snow": [run, ...] newest first, "short": {"track", "total": [06z or 18z run, ...]}, "sites": [{site: {morning: inches}}, ...] for the "snow" runs}.
The AI ensemble is listed only for runs whose regular ensemble is here too.

Grid format: {"w","n","dx","dy","nx","ny", "frames":[{...,"b":base64}]}; row by row from the north-west. Bytes are
value / scale; "delta" layers store each row's first value, then differences (int16, little-endian). 255 = no value.
Snow grids are even in Web Mercator y ("merc": true), so they lay straight over the terrain picture.
"""
import argparse
import base64
import concurrent.futures as cf
import datetime as dt
import functools
import json
import math
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import zoneinfo

FLOW = {"w": -200, "e": -70, "s": 15, "n": 75, "step": 1.0}
FLOW_HOURS = list(range(0, 361, 12))
TRACK = {"w": -152, "e": -92, "s": 25, "n": 57, "step": 0.25}
FINE = {**TRACK, "step": 0.1}
TRACK_HOURS = [*range(6, 145, 3), *range(150, 361, 6)]
RUN_HOURS = [3, *TRACK_HOURS]       # hour 9 needs hour 3
ICE = (3, 4, 8, 12)         # ptype (WMO table 4.201): freezing rain, mixed or ice, ice pellets, freezing drizzle
WET = "tpg5"
TOTAL_HOURS = list(range(0, 361, 6))
LEVELS = (1000, 925, 850, 700, 600, 500, 400)
# Snow ratio from temperature (K) and wind speed (m/s) at 400 and 2400 m above the ground: Veals et al. 2025, Weather and Forecasting,
# doi 10.1175/WAF-D-24-0233.1, the version fitted to GFS forecasts of hours 12 to 24 (theirs has none for ECMWF): start, T 400, T 2400, wind 400, wind 2400
UTAH = (179.94046516, -0.63243080, 0.00990011, -0.22083777, -0.03482679)
REGIONS = {
    "colorado": {"w": -109.2, "e": -104.4, "s": 36.9, "n": 41.1, "nx": 240, "tile_zoom": 9},
    "utah": {"w": -112.75, "e": -110.55, "s": 39.95, "n": 41.65, "nx": 120, "tile_zoom": 10},
    "wyoming": {"w": -111.75, "e": -109.65, "s": 42.95, "n": 44.55, "nx": 120, "tile_zoom": 10},
}
MORNINGS = 10
EARLIER = 2                 # runs kept before the newest, and 06z and 18z runs of the single run
EC = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p25/enfo/{d:%Y%m%d%H}0000-{f}h-enfo-ep"
ECAI = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/aifs-ens/0p25/enfo/{d:%Y%m%d%H}0000-{f}h-enfo-{t}"
AI_HOURS = list(range(0, 361, 24))
EC1 = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p25/oper/{d:%Y%m%d%H}0000-{f}h-oper-fc"
EC01 = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p1/oper/{d:%Y%m%d%H}0000-{f}h-oper-fc-sfc"
FAST = "https://openmeteo.s3.amazonaws.com/data_spatial/ecmwf_ifs/{d:%Y/%m/%d/%H}00Z/"
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.{d:%Y%m%d}/{d:%H}/core/blend.t{d:%H}z.core.f{f:03d}.co.grib2"
UTC = dt.timezone.utc
MT = zoneinfo.ZoneInfo("America/Denver")
SNOW_SCALE = 0.2
NORMAL = pathlib.Path(__file__).resolve().parents[1] / "app" / "assets" / "normal500.json"
SITES = {s["code"]: s.get("fcst_point") or s for s in json.loads(pathlib.Path(__file__).with_name("flow.json").read_text(encoding="utf-8"))["sites"]}
# Jackson and Targhee sit near the edge of a cell on a steep slope. fetch_nbm.py's source (Open-Meteo) reads the neighbour for both, and the
# brief and the scorer use that number, so the app reads the same cell. Found Dec 22 2026: with these cells every site agrees with it to
# 0.05" a morning on one run; with the nearest cell Jackson was 12% low over eight mornings.
# Height of the stake each resort reports from, feet
STAKE = {c: next(x["stake_ft"] for x in v if x["primary"]) for c, v in json.loads(
    pathlib.Path(__file__).with_name("obs.json").read_text(encoding="utf-8"))["reports"].items() if c in SITES}
NBM_CELL = {"JHRV": {"lat": 43.585, "lon": -110.885}, "GTFM": {"lat": 43.773, "lon": -110.920}}


def get(url, span=None, tries=4, wait=60):
    """Bytes of url (or of an inclusive byte span); None on 404. A short answer to a span is an error, never used. wait: seconds without a byte."""
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={span[0]}-{span[1]}"} if span else {})
            with urllib.request.urlopen(req, timeout=wait) as r:
                b = r.read()
            if span and len(b) != span[1] - span[0] + 1:
                raise OSError(f"got {len(b)} bytes, wanted {span[1] - span[0] + 1}")
            return b
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except OSError as e:
            err = e
        time.sleep(2 * 2 ** k)
    raise RuntimeError(f"{url}: {err}")


def index_of(base, wait=60):
    """The index of one of ECMWF's files, or None until the file itself is up too: the index comes as much as three minutes before it (Dec 26 to 29
    2026), and a build that read in between ended red twice."""
    b = get(base + ".index", wait=wait)
    return b if b is not None and get(base + ".grib2", (0, 0), wait=wait) is not None else None


PLACES = {}         # working out a big grid's coordinates takes longer than reading its values


def grib(b):
    """(values north to south, lats, lons as -180..180) of one GRIB message."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(b)
    v = np.ma.filled(g.values.astype("f8"), np.nan)
    k = (g.gridType, v.shape, g.latitudeOfFirstGridPointInDegrees, g.longitudeOfFirstGridPointInDegrees)
    if k not in PLACES:
        lat, lon = g.latlons()
        PLACES[k] = lat, np.where(lon >= 180, lon - 360, lon)
    lat, lon = PLACES[k]
    if lat[0, 0] < lat[-1, 0]:
        v, lat, lon = v[::-1], lat[::-1], lon[::-1]
    return v, lat, lon, g


def pack8(a, scale):
    import numpy as np
    q = np.where(np.isfinite(a), np.clip(np.round(np.nan_to_num(a) / scale), 0, 254), 255)
    return base64.b64encode(q.astype("u1").tobytes()).decode()


def pack_delta(a):
    import numpy as np
    if not np.isfinite(a).all():
        raise ValueError("a height grid with a hole in it")
    q = np.round(a).astype("i4")
    d = np.concatenate([q[:, :1], np.diff(q, axis=1)], axis=1)
    return base64.b64encode(d.astype("<i2").tobytes()).decode()


def old_run(path):
    try:
        return json.loads(path.read_text())["run"]
    except (OSError, ValueError, KeyError):
        return None


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def when(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)


def is_short(run):
    """Is this one of the single run's 06z and 18z runs?"""
    return run.hour % 12 == 6


def reach(run, hours):
    """Those of `hours` that ECMWF's single run gets to: 144 from 06z and 18z, 360 from 00z and 12z."""
    return [h for h in hours if h <= (144 if is_short(run) else 360)]


# ------------------------------------------------------------------ flow
def flow_index(run):
    """{(param, level, type, step): (url, first byte, last byte)} of a run's two ensemble-product files, or None."""
    out = {}
    for f in (240, 360):
        base = EC.format(d=run, f=f)
        b = index_of(base)
        if b is None:
            return None
        for line in b.decode().splitlines():
            r = json.loads(line)
            out[r["param"], r.get("levelist"), r["type"], r["step"]] = (base + ".grib2", r["_offset"], r["_offset"] + r["_length"] - 1)
    return out


def crop(v, lat, lon, box=FLOW):
    """The box at its own step from one of ECMWF's global grids (picked points: no smoothing)."""
    import numpy as np
    la, lo = lat[:, 0], np.round(lon[0], 4)
    want = [((x + 180) % 360) - 180 for x in np.arange(box["w"], box["e"] + 1e-6, box["step"])]
    i = [int(np.argmin(abs(lo - x))) for x in want]
    j = [int(np.argmin(abs(la - y))) for y in np.arange(box["n"], box["s"] - 1e-6, -box["step"])]
    if max(abs(lo[i] - want)) > 1e-3 or abs(la[j[0]] - box["n"]) > 1e-3:
        raise ValueError("ECMWF grid is not the one this expects")
    return v[np.ix_(j, i)]


def newest_flow(now, run=None):
    """(the newest whole 00z or 12z ensemble run, or the one asked for if it is; its flow_index())."""
    want = run or now.replace(minute=0, second=0, microsecond=0, hour=now.hour // 12 * 12)
    for k in range(1 if run else 5):
        r = want - dt.timedelta(hours=12 * k)
        if idx := flow_index(r):
            return r, idx
    raise RuntimeError("no complete ECMWF ensemble run " + (iso(run) if run else "in the last 60 h"))


def flow(out, now, force, run=None):
    run, idx = newest_flow(now, run)
    if old_run(out / "flow.json") == iso(run) and not force:
        print("flow: already has", iso(run))
        return
    layers = {"height": ("gh", "500", "em", 1), "spread": ("gh", "500", "es", 1), "jet": ("ws", "250", "em", 1.943844),
              "wet": (WET, None, "ep", 1)}
    jobs = []
    for name, (param, lev, typ, mul) in layers.items():
        for h in FLOW_HOURS:
            step = f"{h - 24}-{h}" if name == "wet" else str(h)
            if name == "wet" and h < 24:
                continue
            jobs.append((name, h, mul, idx[param, lev, typ, step], param))

    def one(j):
        return get(j[3][0], j[3][1:])
    with cf.ThreadPoolExecutor(6) as ex:
        raw = list(ex.map(one, jobs))
    ny = round((FLOW["n"] - FLOW["s"]) / FLOW["step"]) + 1
    nx = round((FLOW["e"] - FLOW["w"]) / FLOW["step"]) + 1
    frames = {k: [] for k in layers}
    for (name, h, mul, _, _), b in zip(jobs, raw):
        v, lat, lon, g = grib(b)
        if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=UTC) != run:
            raise ValueError(f"{name} {h} h is from another run")
        a = crop(v, lat, lon) * mul
        assert a.shape == (ny, nx)
        frames[name].append({"h": h, "b": pack_delta(a) if name == "height" else pack8(a, {"jet": 1, "spread": 1, "wet": 1}[name])})
        if name == "height" and not 4300 < a.min() < a.max() < 6100:
            raise ValueError(f"500 hPa height out of range at {h} h: {a.min()} {a.max()}")
    head = {"run": iso(run), "made": iso(now), "w": FLOW["w"], "n": FLOW["n"], "dx": 1, "dy": 1, "nx": nx, "ny": ny}
    for name in layers:
        (out / f"flow-{name}.json").write_text(json.dumps({**head, "delta": name == "height", "frames": frames[name]}, separators=(",", ":")))
    (out / "flow.json").write_text(json.dumps({**head, "hours": FLOW_HOURS, "source": "ECMWF IFS ensemble, open data, CC BY 4.0"}))
    print("flow: wrote", iso(run))


# ------------------------------------------------------------------ AI ensemble beside the physics one
def ai_step(run, h):
    """One hour of AIFS ENS -> (hour, 500 hPa mean, spread, 250 hPa wind in kt, wet share or None) on the FLOW grid."""
    import numpy as np
    spans = []
    for t in ("cf", "pf"):
        base = ECAI.format(d=run, f=h, t=t)
        for line in (get(base + ".index") or b"").decode().splitlines():
            r = json.loads(line)
            if r["param"] == "z" and r.get("levelist") == "500":
                spans.append((base + ".grib2", (r["_offset"], r["_offset"] + r["_length"] - 1)))
    if len(spans) != 51:
        raise RuntimeError(f"AIFS hour {h}: {len(spans)} of 51 members")

    def field(b):
        v, lat, lon, g = grib(b)
        if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=UTC) != run or g.endStep != h:
            raise ValueError(f"AIFS hour {h}: a field from another run or hour")
        return crop(v, lat, lon)
    with cf.ThreadPoolExecutor(8) as ex:
        z = np.stack([field(b) for b in ex.map(lambda s: get(*s), spans)]) / 9.80665
    f, more = 240 if h <= 240 else 360, {}
    base = ECAI.format(d=run, f=f, t="ep")
    index = [json.loads(x) for x in (get(base + ".index") or b"").decode().splitlines()]
    # The file is three joined together and its index starts again from 0 at each (seen Dec 22 2026), so count the lengths instead
    end = 0
    for r in index:
        at, end = end, end + r["_length"]
        k = {("ws", "250", "em", str(h)): "jet", (WET, None, "ep", f"{h - 24}-{h}"): "wet"}.get((r["param"], r.get("levelist"), r["type"], r["step"]))
        if k:
            b = get(base + ".grib2", (at, end - 1))
            if b[:4] != b"GRIB" or b[-4:] != b"7777":
                raise ValueError(f"AIFS hour {h}: {r['param']} is not where the index says")
            if (name := grib(b)[3].shortName) != r["param"]:
                raise ValueError(f"AIFS hour {h}: found {name}, wanted {r['param']}")
            more[k] = field(b)
    if "jet" not in more or ("wet" not in more and h):
        raise RuntimeError(f"AIFS hour {h}: no wind or water shares")
    return h, z.mean(0), z.std(0), more["jet"] * 1.943844, more.get("wet")


def unpack(g, k):
    """Frame k of a packed grid (dict as written) -> array, as app/maps.js reads it."""
    import numpy as np
    b = base64.b64decode(g["frames"][k]["b"])
    if g.get("delta"):
        return np.cumsum(np.frombuffer(b, "<i2").reshape(g["ny"], g["nx"]), axis=1).astype("f8")
    return np.frombuffer(b, "u1").reshape(g["ny"], g["nx"]).astype("f8")


def usual(t):
    """1991-2020 average 500 hPa height on the FLOW grid for time t, between mid-months, as app/maps.js does it."""
    import numpy as np
    n = json.loads(NORMAL.read_text())
    m = t.month - 1 + (t.day - 15) / 30.4
    i, f = math.floor(m), m - math.floor(m)
    a, b = (np.array(n["months"][(i + k) % 12], "f8").reshape(n["ny"], n["nx"]) for k in (0, 1))
    c = a + (b - a) * f
    y = (n["n"] - np.arange(FLOW["n"], FLOW["s"] - 1e-6, -1.)) / 2.5
    x = (np.arange(FLOW["w"], FLOW["e"] + 1e-6, 1.) - n["w"]) / 2.5
    j, k = np.clip(y.astype(int), 0, n["ny"] - 2), np.clip(x.astype(int), 0, n["nx"] - 2)
    p, q = (y - j)[:, None], (x - k)[None]
    return (c[j][:, k] * (1 - q) + c[j][:, k + 1] * q) * (1 - p) + (c[j + 1][:, k] * (1 - q) + c[j + 1][:, k + 1] * q) * p


def cell(p):
    """[row, column] of the FLOW grid nearest a point."""
    return round(FLOW["n"] - p["lat"]), round(p["lon"] - FLOW["w"])


def compare(phys, ai, sp, sa, norm):
    """One day of compare.json from two mean heights, their spreads and the normal, all on the FLOW grid (header)."""
    import numpy as np
    lat = np.arange(FLOW["n"], FLOW["s"] - 1e-6, -1.)[:, None] * np.ones(phys.shape[1])
    lon = np.arange(FLOW["w"], FLOW["e"] + 1e-6, 1.)[None] * np.ones(phys.shape)
    w = np.cos(np.radians(lat))
    a, b = phys - norm, ai - norm
    m = (lon >= -170) & (lon <= -100) & (lat >= 25) & (lat <= 60)
    u, v = (x[m] - np.average(x[m], weights=w[m]) for x in (a, b))
    r = (w[m] * u * v).sum() / math.sqrt((w[m] * u * u).sum() * (w[m] * v * v).sum())
    q = (lon >= -125) & (lon <= -104) & (lat >= 36) & (lat <= 49)
    west = [float(np.average(x[q], weights=w[q])) for x in (a, b)]
    # members move together across the box, so its sampling error is taken as large as one point's
    err = math.sqrt(sum(float(np.average(s[q] ** 2, weights=w[q])) for s in (sp, sa)) / 51)
    low = []
    rowsel, col = (lat[:, 0] >= 36) & (lat[:, 0] <= 50), (lon[0] >= -165) & (lon[0] <= -95)
    for x in (a, b):
        band = x[rowsel][:, col].mean(0)
        low.append(int(-lon[0][col][int(band.argmin())]) if band.min() <= -30 else None)
    return {"match": max(0, round(100 * r)), "west": [round(x) for x in west], "clear": abs(west[1] - west[0]) > max(15, 2 * err), "low": low}


def mountain(t):
    """A UTC time as the scan writes it: 'Thu Dec 31, 5 PM'."""
    t = t.astimezone(MT)
    return f"{t:%a %b} {t.day}, {t.hour % 12 or 12} {t:%p}"


def flow_ai(out, now, force, run=None):
    phys = {k: json.loads((out / f"flow-{k}.json").read_text()) for k in ("height", "spread", "wet")}
    run = dt.datetime.strptime(phys["height"]["run"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
    if old_run(out / "compare.json") == iso(run) and not force:
        print("ai: already has", iso(run))
        return
    with cf.ProcessPoolExecutor(4) as ex:
        got = [f.result() for f in [ex.submit(ai_step, run, h) for h in AI_HOURS]]
    frames, days = {k: [] for k in ("height", "spread", "jet", "wet")}, []
    at = {f["h"]: i for i, f in enumerate(phys["height"]["frames"])}
    for h, z, s, jet, wet in got:
        if not 4300 < z.min() < z.max() < 6100:
            raise ValueError(f"AIFS 500 hPa height out of range at {h} h")
        frames["height"].append({"h": h, "b": pack_delta(z)})
        frames["spread"].append({"h": h, "b": pack8(s, 1)})
        frames["jet"].append({"h": h, "b": pack8(jet, 1)})
        if wet is not None:
            frames["wet"].append({"h": h, "b": pack8(wet, 1)})
        t = run + dt.timedelta(hours=h)
        if h:
            k = next(i for i, f in enumerate(phys["wet"]["frames"]) if f["h"] == h)
            days.append({"h": h, "t": iso(t), "day": mountain(t), **compare(unpack(phys["height"], at[h]), z, unpack(phys["spread"], at[h]), s, usual(t)),
                         "wet": {c: [round(float(g[cell(SITES[c])])) for g in (unpack(phys["wet"], k), wet)] for c in ("CLN", "JHRV", "CABTP")}})
    head = {k: phys["height"][k] for k in ("run", "w", "n", "dx", "dy", "nx", "ny")} | {"made": iso(now)}
    for k, f in frames.items():
        (out / f"flow-ai-{k}.json").write_text(json.dumps({**head, "delta": k == "height", "frames": f}, separators=(",", ":")))
    (out / "compare.json").write_text(json.dumps({"run": iso(run), "made": iso(now), "days": days}, separators=(",", ":")))
    print("ai: wrote", iso(run))


# ------------------------------------------------------------------ storm track
def icy(kinds):
    """Where the ptype fields met on the way say ice more than half the time there was anything."""
    import numpy as np
    k = np.stack([np.round(np.nan_to_num(x)).astype(int) for x in kinds])
    return np.isin(k, ICE).sum(0) * 2 > (k > 0).sum(0)


def water_picture(tp, sf, ice):
    """6 h water (inches), the part of it that fell as snow, and where it was ice -> RGB bytes; see the header."""
    import numpy as np
    tp, sf = np.maximum(tp, 0), np.maximum(sf, 0)
    w = np.where(tp >= .004, tp, 0) + 1e-7                       # dry cells take their wet neighbours' kind, a few cells out
    snow = smooth(w * np.minimum(sf / np.maximum(tp, 1e-9), 1) * (w > 1e-6), 3) / smooth(w, 3)
    near = smooth((w > 1e-6).astype(float), 3) > 0
    amount = np.minimum(np.round(100 * np.sqrt(tp)), 255)
    return np.stack([amount, np.where(near, np.round(np.clip(snow, 0, 1) * 15) * 17, 0), 255 * (ice & (w > 1e-6))], -1).astype("u1")


def smooth(a, times):
    """1-2-1 in both directions, edges held."""
    import numpy as np
    for _ in range(times):
        for ax in (0, 1):
            b = np.pad(a, [(1, 1) if ax == k else (0, 0) for k in (0, 1)], mode="edge")
            a = (np.take(b, range(0, a.shape[ax]), ax) + 2 * a + np.take(b, range(2, a.shape[ax] + 2), ax)) / 4
    return a


def centers(p, box, reach=5.0, edge=2.0, depth=2.0):
    """[[L|H, lon, lat, hPa]]: extremes of smoothed pressure (hPa) within `reach` degrees, `edge` degrees inside the box, and at
    least `depth` hPa lower or higher than the average around them."""
    st, out = box["step"], []
    r, m = round(reach / st), round(edge / st)
    for kind, s in (("L", 1), ("H", -1)):
        q = p * s
        for j in range(m, p.shape[0] - m):
            for i in range(m, p.shape[1] - m):
                if q[j, i] > q[j - 1:j + 2, i - 1:i + 2].min():
                    continue
                near = q[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]
                if q[j, i] <= near.min() and near.mean() - q[j, i] >= depth:
                    out.append([kind, box["w"] + i * st, box["n"] - j * st, round(float(p[j, i]))])
    return out


def ec_fields(base, want, run, h, box):
    """{name: the box} for one hour: want {(param, level): name} out of one ECMWF file, by byte range."""
    out, rows = {}, [json.loads(x) for x in (get(base + ".index") or b"").decode().splitlines()]
    spans = {k: (r["_offset"], r["_offset"] + r["_length"] - 1) for r in rows if (k := want.get((r["param"], r.get("levelist"))))}
    with cf.ThreadPoolExecutor(8) as ex:
        raw = dict(zip(spans, ex.map(lambda s: get(base + ".grib2", s), spans.values())))
    for k, b in raw.items():
        a, lat, lon, g = grib(b)
        if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=UTC) != run or g.endStep != h:
            raise ValueError(f"{k} {h} h is from another run or hour")
        out[k] = crop(a, lat, lon, box)
    if len(out) != len(want):
        raise RuntimeError(f"hour {h} has only {sorted(out)}")
    return out


class Remote:
    """A file on the web as omfiles reads one. It asks for a grid in pieces of about 1.5 kB, so each request brings the next 1 MB along."""

    def __init__(self, url):
        self.url, self.at, self.b, self.n = url, 0, b"", None

    def size(self, path):
        if self.n is None:
            for k in range(4):
                try:
                    with urllib.request.urlopen(urllib.request.Request(self.url, method="HEAD"), timeout=30) as r:
                        self.n = int(r.headers["Content-Length"])
                    break
                except OSError:
                    if k == 3:
                        raise
                    time.sleep(2 * 2 ** k)
        return self.n

    def cat_file(self, path, start=None, end=None, **_):
        if not self.at <= start <= end <= self.at + len(self.b):
            b = get(self.url, (start, min(max(end, start + 2 ** 20), self.size(None)) - 1), wait=30)
            if b is None:
                raise OSError(f"{self.url} is gone")
            self.at, self.b = start, b
        return self.b[start - self.at:end - self.at]


@functools.lru_cache(1)
def native_rows():
    """The model's own grid (O1280: 2,560 rows from the north, 4 more points in each to the equator): (latitude, points, first index) of the
    northern half's rows."""
    import numpy as np
    n = 4 * np.arange(1, 1281) + 16
    return np.degrees(np.arcsin(-np.polynomial.legendre.leggauss(2560)[0][:1280])), n, np.cumsum(n) - n


@functools.lru_cache(4)
def native_cells(w, e, s, n, step):
    """The four of the model's own points around each cell of a box, and their weights: (first index, last index + 1, [4, y, x] from the
    first, weights)."""
    import numpy as np
    lat, count, first = native_rows()
    y, x = np.arange(n, s - 1e-6, -step), np.arange(w, e + 1e-6, step) % 360
    up = np.searchsorted(-lat, -y, side="right") - 1            # the row just north of each of the box's
    f = (lat[up] - y) / (lat[up] - lat[up + 1])
    ids, ws = [], []
    for row, part in ((up, 1 - f), (up + 1, f)):
        at = x[None] / 360 * count[row][:, None]
        i = np.floor(at).astype(int)
        for k, q in ((i, 1 - (at - i)), (i + 1, at - i)):
            ids.append(first[row][:, None] + k % count[row][:, None])
            ws.append(part[:, None] * q)
    lo, hi = int(first[up.min()]), int(first[up.max() + 1] + count[up.max() + 1])
    return lo, hi, np.stack(ids) - lo, np.stack(ws)


def native(url, want):
    """{name: the box} for want {name: box} out of one of Open-Meteo's files."""
    import numpy as np
    from omfiles import OmFileReader
    f, out = OmFileReader.from_fsspec(Remote(url), url), {}
    for name, box in want.items():
        lo, hi, ids, ws = native_cells(*(box[k] for k in ("w", "e", "s", "n", "step")))
        g = f.get_child_by_name(name)
        if g.shape[-1] != 6599680:
            raise ValueError(f"{url}: not the grid this expects, {g.shape}")
        out[name] = (np.asarray(g[0, lo:hi], "f8")[ids] * ws).sum(0)
        if not np.isfinite(out[name]).all():
            raise ValueError(f"{url}: {name} has a hole in it")
    return out


def fast_hours(run):
    """The forecast hours Open-Meteo holds of a run, if all of it is there, or None; None too when it doesn't answer: ECMWF's own files are next."""
    try:
        m = json.loads(get(FAST.format(d=run) + "meta.json", tries=2, wait=20) or b"{}")
    except (RuntimeError, ValueError) as e:
        print(f"::warning::Open-Meteo's copy of the European run: {e}", file=sys.stderr)
        return None
    if not m.get("completed") or m.get("reference_time") != f"{run:%Y-%m-%dT%H:%M:%SZ}" or not {"precipitation", "snowfall_water_equivalent",
                                                                                               "pressure_msl"} <= set(m.get("variables", ())):
        return None
    hours = sorted(round((when(v) - run).total_seconds() / 3600) for v in m["valid_times"])
    return hours if {0, *reach(run, RUN_HOURS)} <= set(hours) else None


def water_hour(job):
    """The water and snow water (inches) at hour h, in its own process: since the run's start from ECMWF, since the hour before in RUN_HOURS
    from Open-Meteo (whose files hold what fell since the file before: `hours`), which has the pressure (hPa) too."""
    run, h, hours = job
    if hours is None:
        v = ec_fields(EC01.format(d=run, f=h), {("tp", None): "tp", ("sf", None): "sf"}, run, h, FINE)
        return {k: x * 39.3701 for k, x in v.items()}
    out = {"tp": 0, "sf": 0}
    for x in hours:
        v = native(f"{FAST.format(d=run)}{run + dt.timedelta(hours=x):%Y-%m-%dT%H%M}.om",
                   {"precipitation": FINE, "snowfall_water_equivalent": FINE} | ({"pressure_msl": TRACK} if x == h else {}))
        out["tp"], out["sf"] = out["tp"] + v["precipitation"] / 25.4, out["sf"] + v["snowfall_water_equivalent"] / 25.4
    return out | {"msl": v["pressure_msl"] / 100}


@functools.lru_cache(1)
def water(run):
    """{hour: {"tp", "sf": inches since the run's start on the FINE box, "msl": hPa on the TRACK box, from Open-Meteo only}}, for the storm track
    and the total snow alike, so that a run is read once."""
    hours = fast_hours(run)
    try:
        return read_water(run, hours)
    except Exception as e:  # noqa: BLE001  whatever went wrong there, ECMWF's own files may be in
        if not hours or index_of(EC01.format(d=run, f=reach(run, TRACK_HOURS)[-1])) is None:
            raise
        print(f"::warning::Open-Meteo's copy of {iso(run)} can't be read, so ECMWF's is: {type(e).__name__}: {e}", file=sys.stderr)
        return read_water(run, None)


def read_water(run, hours):
    out, last = {}, 0
    jobs = [(run, h, hours and [x for x in hours if (RUN_HOURS[k - 1] if k else 0) < x <= h]) for k, h in enumerate(reach(run, RUN_HOURS))]
    if hours:                       # worked out once, before the processes start: it takes seconds
        for box in (FINE, TRACK):
            native_cells(*(box[k] for k in ("w", "e", "s", "n", "step")))
    with cf.ProcessPoolExecutor(8 if hours else os.cpu_count()) as ex:
        for (_, h, _), v in zip(jobs, ex.map(water_hour, jobs)):
            if hours and last:
                v |= {k: v[k] + out[last][k] for k in ("tp", "sf")}
            out[h] = {k: x.astype("f4") for k, x in v.items()}
            last = h
    print("water:", iso(run), "from", "Open-Meteo" if hours else "ECMWF's 0.1 degree files")
    return out


def upper_hour(job):
    """One hour of the 0.25 degree fields the storm track needs, in its own process."""
    run, h = job
    return ec_fields(EC1.format(d=run, f=h), {("ptype", None): "kind", ("msl", None): "msl", ("gh", "1000"): "z1000", ("gh", "500"): "z500"}, run, h, TRACK)


def has_upper(run):
    """Are ECMWF's 0.25 degree files posted to the run's last hour?"""
    return index_of(EC1.format(d=run, f=reach(run, TRACK_HOURS)[-1])) is not None


def newest_single(now, run=None, upper=False, short=False):
    """The newest 00z or 12z high-resolution run posted to its last hour (or the one asked for, if it is); upper: with its upper air; short: 06z or 18z."""
    at = now - dt.timedelta(hours=6 * short)
    want = run or at.replace(minute=0, second=0, microsecond=0, hour=at.hour // 12 * 12) + dt.timedelta(hours=6 * short)
    for k in range(1 if run else 5):
        r = want - dt.timedelta(hours=12 * k)
        if (not upper or has_upper(r)) and (fast_hours(r) or (has_upper(r) and index_of(EC01.format(d=r, f=reach(r, TRACK_HOURS)[-1])))):
            return r
    raise RuntimeError("no complete ECMWF high-resolution run " + (iso(run) if run else "in the last 60 h"))


def pictures(out, name):
    """DIR/<name>/, also for a run in DIR/runs/."""
    d = (out.parent.parent if out.parent.name == "runs" else out) / name
    d.mkdir(exist_ok=True)
    return d


def track(out, now, force, run=None):
    import numpy as np
    from PIL import Image
    run, held = newest_single(now, run), old_run(out / "track.json")
    full = has_upper(run)
    # held can be the newer one: with Open-Meteo down, ECMWF's own files are hours behind the run already drawn from it
    if held and not force and (held > iso(run) or held == iso(run) and (not full or json.loads((out / "track.json").read_text()).get("full", True))):
        print("track: already has", held)
        return
    fell, pics, frames, air = water(run), pictures(out, "track"), [], {}
    ny, nx = fell[6]["tp"].shape
    y, x = np.mgrid[:ny, :nx] * FINE["step"] / TRACK["step"]
    if full:
        with cf.ProcessPoolExecutor(os.cpu_count()) as ex:
            air = dict(zip(reach(run, RUN_HOURS), ex.map(upper_hour, [(run, h) for h in reach(run, RUN_HOURS)])))
    for h in reach(run, TRACK_HOURS):
        six = {k: fell[h][k] - (fell[h - 6][k] if h > 6 else 0) for k in ("tp", "sf")}
        ice = between(icy([air[q]["kind"] for q in (h - 6, h - 3, h) if q in air]).astype("f4"), x, y) > .5 if full else np.zeros((ny, nx), bool)
        p = smooth(air[h]["msl"] / 100 if full else fell[h]["msl"].astype("f8"), 4)
        thick = smooth(air[h]["z500"] - air[h]["z1000"], 2) if full else None
        if not 900 < p.min() < p.max() < 1080 or full and not 4600 < thick.min() < thick.max() < 6100 or six["tp"].max() > 15:
            raise ValueError(f"values out of range at {h} h")
        name = f"track/{run:%Y%m%d%H}-{h:03d}{'-full' if full else ''}.webp"
        Image.fromarray(water_picture(six["tp"], six["sf"], ice)).save(pics.parent / name, lossless=True, quality=80, method=4)
        frames.append({"h": h, "img": name, "p": pack_delta(p[::2, ::2] * 10), "c": centers(p, TRACK)}
                      | ({"t": pack_delta(thick[::2, ::2])} if full else {}))
    (out / "track.json").write_text(json.dumps(
        {"run": iso(run), "made": iso(now), "full": full, "w": TRACK["w"], "n": TRACK["n"], "step": FINE["step"], "nx": nx, "ny": ny,
         "lines": {"step": 2 * TRACK["step"], "nx": p[::2, ::2].shape[1], "ny": p[::2, ::2].shape[0]},
         "source": "ECMWF IFS high-resolution run, open data, CC BY 4.0; 9 km fields by Open-Meteo", "frames": frames}, separators=(",", ":")))
    print("track: wrote", iso(run), "" if full else "(no ice or thickness yet)")


# ------------------------------------------------------------------ total snow
def at_height(y, z, h):
    """y at height h (m), between the levels whose heights are z, both [level, ...] from the ground up; the end level's beyond them."""
    import numpy as np
    k = np.clip((z <= h).sum(0) - 1, 0, len(z) - 2)[None]
    (z0, y0), (z1, y1) = ((np.take_along_axis(z, q, 0)[0], np.take_along_axis(y, q, 0)[0]) for q in (k, k + 1))
    return y0 + (y1 - y0) * np.clip((h - z0) / (z1 - z0), 0, 1)


def ratios(t, wind, z, ground):
    """Inches of snow an inch of water makes, (Utah, Kuchera); see the header. t in K, wind in m/s and z in m are [LEVELS, ...]."""
    import numpy as np
    x = [at_height(v, z, ground + up) for v in (t, wind) for up in (400, 2400)]
    utah = UTAH[0] + sum(a * b for a, b in zip(UTAH[1:], x))
    low = np.array(LEVELS).reshape(-1, *[1] * (t.ndim - 1)) >= 500
    warm = np.maximum(at_height(t, z, ground), np.where((z > ground) & low, t, 0).max(0))
    return np.clip(utah, 2, 35), np.maximum(12 + (271.16 - warm) * np.where(warm > 271.16, 2, 1), 0)


def between(a, x, y):
    """a[..., row, column] at fractional columns x and rows y, by the four cells around."""
    import numpy as np
    i, j = np.minimum(np.floor(x).astype(int), a.shape[-1] - 2), np.minimum(np.floor(y).astype(int), a.shape[-2] - 2)
    p, q = x - i, y - j
    return (a[..., j, i] * (1 - p) + a[..., j, i + 1] * p) * (1 - q) + (a[..., j + 1, i] * (1 - p) + a[..., j + 1, i + 1] * p) * q


def spot(p, box):
    """(column, row) of a point in a box's grid."""
    return (p["lon"] - box["w"]) / box["step"], (box["n"] - p["lat"]) / box["step"]


def total_hour(job):
    """One hour of the run -> (Utah ratio, Kuchera ratio) on the map and [site] at the stakes."""
    import numpy as np
    run, h, ground = job
    v = ec_fields(EC1.format(d=run, f=h), {(p, str(l)): (p, l) for p in ("t", "u", "v", "gh") for l in LEVELS}, run, h, TRACK)
    t, u, w, z = (np.stack([v[p, l] for l in LEVELS]) for p in ("t", "u", "v", "gh"))
    if not 170 < t.min() < t.max() < 340 or not (np.diff(z, axis=0) > 0).all():
        raise ValueError(f"temperatures or heights out of range at {h} h")
    col = (t, np.hypot(u, w), z)
    ny, nx = ground.shape
    y, x = np.mgrid[:ny, :nx] * FINE["step"] / TRACK["step"]
    out = np.stack(ratios(*(between(a, x, y) for a in col), ground)).astype("f4")
    return out, np.array([ratios(*(between(a, *spot(SITES[c], TRACK)) for a in col), ft * .3048) for c, ft in STAKE.items()])


def model_ground(run):
    """The height of the model's own ground, m. It doesn't change, and its file is among the last a run posts: the newest one there is."""
    for k in range(6):
        r = run.replace(hour=run.hour // 12 * 12) - dt.timedelta(hours=12 * k)
        if get(EC01.format(d=r, f=0) + ".index"):
            return ec_fields(EC01.format(d=r, f=0), {("z", None): "z"}, r, 0, FINE)["z"] / 9.80665
    raise RuntimeError("no file with the model's ground in the last 60 h")


def add_up(before, now, total):
    """One 6 h step: the water that fell times the average of the ratios at its two ends, onto [utah, kuchera, water] totals."""
    import numpy as np
    fell = np.maximum(now[0] - before[0], 0)
    return total + np.stack([fell * (before[1] + now[1]) / 2, fell * (before[2] + now[2]) / 2, fell])


def total(out, now, force, run=None):
    import numpy as np
    from PIL import Image
    run, held = newest_single(now, run, upper=True), old_run(out / "total.json")
    hours = reach(run, TOTAL_HOURS)
    if held and not force and (held > iso(run) or held == iso(run) and json.loads((out / "total.json").read_text())["frames"][-1]["h"] == hours[-1]):
        print("total: already has", held)
        return
    ground, fell = model_ground(run), water(run)
    if not -300 < ground.min() < 100 or not 3000 < ground.max() < 4400:
        raise ValueError("the model's ground is out of range")
    pics, frames, sites, last = pictures(out, "total"), [], {c: [] for c in STAKE}, None
    with cf.ProcessPoolExecutor(os.cpu_count()) as ex:
        for h, (a, s) in zip(hours, ex.map(total_hour, [(run, h, ground) for h in hours])):
            w = np.maximum(fell[h]["sf"], 0) if h else ground * 0
            a, s = np.stack([w, *a]), np.stack([[between(w, *spot(SITES[c], FINE)) for c in STAKE], *s.T])
            if last is None:
                last, sums = (a, s), [np.zeros(a.shape), np.zeros(s.shape)]
                continue
            sums = [add_up(p, q, t) for p, q, t in zip(last, (a, s), sums)]
            last = a, s
            if not 0 < sums[0][2].max() < 60:
                raise ValueError(f"snow water out of range at {h} h")
            name = f"total/{run:%Y%m%d%H}-{h:03d}.webp"
            rgb = np.stack([np.minimum(np.round(255 * np.sqrt(x / most)), 255) for x, most in zip(sums[0], (150, 150, 15))], -1)
            Image.fromarray(rgb.astype("u1")).save(pics.parent / name, lossless=True, quality=80, method=4)
            frames.append({"h": h, "img": name})
            for c, x in zip(STAKE, sums[1].T):
                sites[c].append([round(float(x[0]), 1), round(float(x[1]), 1), round(float(x[2]), 2)])
    (out / "total.json").write_text(json.dumps(
        {"run": iso(run), "made": iso(now), "w": FINE["w"], "n": FINE["n"], "step": FINE["step"], "nx": ground.shape[1], "ny": ground.shape[0],
         "source": "ECMWF IFS high-resolution run, open data, CC BY 4.0; 9 km fields by Open-Meteo; ratio of Veals et al. 2025", "sites": sites, "frames": frames},
        separators=(",", ":")))
    print("total: wrote", iso(run))


# ------------------------------------------------------------------ snow
def merc(lat):
    return math.asinh(math.tan(math.radians(lat)))


def shape(r):
    """(nx, ny, step in radians): square Web Mercator cells across the region."""
    step = math.radians(r["e"] - r["w"]) / r["nx"]
    return r["nx"], max(1, round((merc(r["n"]) - merc(r["s"])) / step)), step


def weights(lat, lon, r):
    """Nearest four NBM cells of each app cell with inverse-distance weights: (flat indices, weights)."""
    import numpy as np
    nx, ny, step = shape(r)
    m = (lat > r["s"] - .1) & (lat < r["n"] + .1) & (lon > r["w"] - .1) & (lon < r["e"] + .1)
    at = np.flatnonzero(m)
    k = math.cos(math.radians((r["s"] + r["n"]) / 2))
    px, py = lon.ravel()[at] * k, lat.ravel()[at]
    xs = r["w"] + (np.arange(nx) + .5) * math.degrees(step)
    ys = np.degrees(np.arctan(np.sinh(merc(r["n"]) - (np.arange(ny) + .5) * step)))
    ids, ws = np.empty((ny * nx, 4), "i8"), np.empty((ny * nx, 4))
    for j, y in enumerate(ys):
        near = np.flatnonzero(abs(py - y) < .06)
        d = (px[near][None] - xs[:, None] * k) ** 2 + (py[near][None] - y) ** 2
        q = np.argpartition(d, 4, axis=1)[:, :4]
        w = 1 / np.maximum(np.take_along_axis(d, q, 1), 1e-9)
        ids[j * nx:(j + 1) * nx], ws[j * nx:(j + 1) * nx] = at[near[q]], w / w.sum(1, keepdims=True)
    return ids, ws


def nearest(lat, lon, p):
    """Flat index of the grid cell nearest a point."""
    import numpy as np
    return int(np.argmin((lat - p["lat"]) ** 2 + ((lon - p["lon"]) * math.cos(math.radians(p["lat"]))) ** 2))


def asnow_span(run, f):
    """Byte span of the 6 h ASNOW ending at forecast hour f, or None if the file isn't there."""
    b = get(NBM.format(d=run, f=f) + ".idx")
    if b is None:
        return None
    lines = b.decode().splitlines()
    hit = [i for i, l in enumerate(lines) if (p := l.split(":"))[3] == "ASNOW" and p[4] == "surface"
           and p[5] == f"{f - 6}-{f} hour acc fcst" and not "".join(p[6:]).strip()]
    if len(hit) != 1 or hit[0] + 1 >= len(lines):
        raise ValueError(f"NBM f{f}: {len(hit)} matching ASNOW records")
    return int(lines[hit[0]].split(":")[1]), int(lines[hit[0] + 1].split(":")[1]) - 1


def snow_hours(run):
    """[(report morning, [four (run, forecast hour)])]: whole 12Z-12Z days, from the one under way at the run. A period that
    began before the run comes from the run that started with it (its first 6 hours), so tonight's snow keeps its whole day."""
    start = run - dt.timedelta(hours=(run.hour - 12) % 24)
    out = []
    for k in range(MORNINGS):
        ends = [start + dt.timedelta(hours=24 * k + 6 * (i + 1)) for i in range(4)]
        if ends[-1] - run > dt.timedelta(hours=264):
            break
        from_run = [min(run, e - dt.timedelta(hours=6)) for e in ends]
        out.append((ends[-1].date(), [(r, int((e - r).total_seconds() // 3600)) for r, e in zip(from_run, ends)]))
    return out


def posted(run, f):
    """Is the 6 h ASNOW ending at forecast hour f there? Most hourly runs have none that far out."""
    try:
        return asnow_span(run, f) is not None
    except ValueError:
        return False


def newest_snow(now, have=None, run=None):
    """The newest NBM run posted through its last whole morning, or the one asked for if it is. have: a run known to be whole."""
    want = run or now.replace(minute=0, second=0, microsecond=0)
    for k in range(1 if run else 36):
        r = want - dt.timedelta(hours=k)
        days = snow_hours(r)
        if not posted(r, days[-1][1][-1][1]):
            continue
        # NOAA doesn't always post the hours in order: until they are all there, the run before is the newest
        if have == iso(r) or all(posted(q, f) for _, ps in days for q, f in ps if q == r):
            return r
    raise RuntimeError("no complete NBM run " + (iso(run) if run else "in the last 36 h"))


def snow(out, now, force, run=None):
    import numpy as np
    held = {old_run(out / f"snow-{k}.json") for k in REGIONS}
    run = newest_snow(now, held.pop() if len(held) == 1 else None, run)
    days = snow_hours(run)
    names = [out / f"snow-{k}.json" for k in REGIONS]
    if all(old_run(p) == iso(run) for p in names) and not force:
        print("snow: already has", iso(run))
        return
    periods = [p for _, ps in days for p in ps]

    def one(p):
        span = asnow_span(*p)
        if span is None:
            raise RuntimeError(f"NBM {iso(p[0])} f{p[1]} is missing")
        return get(NBM.format(d=p[0], f=p[1]), span)
    with cf.ThreadPoolExecutor(6) as ex:
        raw = dict(zip(periods, ex.map(one, periods)))
    grid, val, at = None, {}, {}
    for p, b in raw.items():
        v, lat, lon, g = grib(b)
        if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=UTC) != p[0]:
            raise ValueError(f"NBM {iso(p[0])} f{p[1]} is from another run")
        if grid is None:
            grid = {k: weights(lat, lon, r) for k, r in REGIONS.items()}
            cells = {c: nearest(lat, lon, NBM_CELL.get(c, q)) for c, q in SITES.items()}
        at[p] = {c: float(v.ravel()[i]) * 39.3701 for c, i in cells.items()}
        val[p] = {k: (v.ravel()[ids] * w).sum(1) * 39.3701 for k, (ids, w) in grid.items()}
    for k, r in REGIONS.items():
        nx, ny, step = shape(r)
        frames = [{"morning": day.isoformat(), "b": pack8(sum(val[p][k] for p in ps).reshape(ny, nx), SNOW_SCALE)}
                  for day, ps in days]
        (out / f"snow-{k}.json").write_text(json.dumps(
            {"run": iso(run), "made": iso(now), "merc": True, "w": r["w"], "e": r["e"], "s": r["s"], "n": r["n"], "nx": nx, "ny": ny,
             "scale": SNOW_SCALE, "sites": {c: [round(sum(at[p][c] for p in ps), 1) for _, ps in days] for c, q in SITES.items()
                                            if r["w"] < q["lon"] < r["e"] and r["s"] < q["lat"] < r["n"]}, "steps": {c: [round(at[p][c], 2) for _, ps in days for p in ps] for c, q in SITES.items() if r["w"] < q["lon"] < r["e"] and r["s"] < q["lat"] < r["n"]},
             "from": iso(days[0][1][0][0] + dt.timedelta(hours=days[0][1][0][1] - 6)), "source": "NOAA National Blend of Models", "frames": frames}, separators=(",", ":")))
    print("snow: wrote", iso(run), "mornings", days[0][0], "to", days[-1][0])


# ------------------------------------------------------------------ the runs before the newest
# kind: (hours between the runs kept, its files, the file written last). The AI ensemble needs the regular one, so it comes after.
KINDS = {"flow": (12, ("flow.json", "flow-[!a]*.json"), "flow.json"),
         "ai": (12, ("flow-ai-*.json", "compare.json"), "compare.json"),
         "track": (12, ("track.json",), "track.json"),
         "total": (12, ("total.json",), "total.json"),
         "snow": (6, ("snow-*.json",), f"snow-{list(REGIONS)[-1]}.json")}


def files(d, kind):
    return [p for g in KINDS[kind][1] for p in d.glob(g)]


SINGLE = ("track", "total")         # the kinds that ECMWF's single run makes


def folder(out, run):
    return out / "runs" / f"{run:%Y%m%d%H}"


def folder_run(d):
    return dt.datetime.strptime(d.name, "%Y%m%d%H").replace(tzinfo=UTC)


def earlier(out, now, kind, part, was):
    """Bring runs/ to the EARLIER runs before the newest one. was: {name: bytes} of the files the newest one has just replaced, so
    a run is normally kept, not read again. Returns what went wrong; a run that can't be had is left out of the list."""
    gap, _, last = KINDS[kind]
    newest = old_run(out / last)
    if newest is None:
        return []
    newest, bad = when(newest), []
    want = [newest - dt.timedelta(hours=gap * k) for k in range(1, EARLIER + 1)]
    for d in (out / "runs").glob("*"):
        if d.name not in {f"{r:%Y%m%d%H}" for r in want} and not (kind in SINGLE and is_short(folder_run(d))):
            for p in files(d, kind):
                p.unlink()
            if not any(d.iterdir()):
                d.rmdir()
    before = json.loads(was[last])["run"] if last in was else None
    for r in want:
        d = folder(out, r)
        d.mkdir(parents=True, exist_ok=True)
        if before == iso(r) and old_run(d / last) != before:
            for name, b in was.items():
                (d / name).write_bytes(b)
        if old_run(d / last) == iso(r):             # here already: nothing to ask the network, so nothing that can fail
            continue
        try:
            part(d, now, False, r)
        except Exception as e:  # noqa: BLE001  the newest maps don't wait for an old one
            bad.append(f"{kind} {iso(r)}: {type(e).__name__}: {e}")
            for p in files(d, kind):
                p.unlink()
    return bad


def held_short(out, kind):
    """The 06z and 18z runs of this kind in runs/, newest first."""
    return sorted((r for d in (out / "runs").glob("*") if is_short(r := folder_run(d)) and old_run(d / KINDS[kind][2]) == iso(r)), reverse=True)


def short_runs(out, now, part, wanted=SINGLE):
    """Bring runs/ to the EARLIER newest 06z and 18z runs of the single run. Returns what went wrong; a run that can't be had is left out."""
    try:
        newest = newest_single(now, upper=True, short=True)
    except RuntimeError as e:                       # nothing posted, or no answer: what is here stays
        return [f"06z and 18z: {e}"]
    newest, bad = max([newest, *held_short(out, "total")]), []
    for r in (newest - dt.timedelta(hours=12 * k) for k in range(EARLIER)):
        d = folder(out, r)
        d.mkdir(parents=True, exist_ok=True)
        for kind in wanted:                         # both maps of a run in turn, so that its water is read once
            if old_run(d / KINDS[kind][2]) != iso(r):
                try:
                    part[kind](d, now, False, r)
                except Exception as e:  # noqa: BLE001  the other maps don't wait for it
                    bad.append(f"{kind} {iso(r)}: {type(e).__name__}: {e}")
    for kind in SINGLE:
        for r in held_short(out, kind)[EARLIER:]:   # the newest that are here, so a run that can't be had costs none
            for p in files(folder(out, r), kind):
                p.unlink()
    for d in (out / "runs").glob("*"):
        if not any(d.iterdir()):
            d.rmdir()
    return bad


def list_runs(out, tidy=True):
    """runs.json: what the page can offer, newest first, whole runs only. tidy: pictures of runs no longer listed go."""
    got = {"sites": []}
    for kind, (gap, _, last) in KINDS.items():
        newest = old_run(out / last)
        got[kind] = [newest] if newest else []
        for k in range(1, EARLIER + 1) if newest else ():
            r = when(newest) - dt.timedelta(hours=gap * k)
            if old_run(folder(out, r) / last) == iso(r):
                got[kind].append(iso(r))
    got["ai"] = [r for r in got["ai"] if r in got["flow"]]
    # none from days ago, should ECMWF stop posting them
    got["short"] = {k: [iso(r) for r in held_short(out, k)[:EARLIER] if got[k] and when(got[k][0]) - r < dt.timedelta(days=3)] for k in SINGLE}
    for r in got["snow"]:
        d, sites = out if r == got["snow"][0] else folder(out, when(r)), {}
        for k in REGIONS:
            j = json.loads((d / f"snow-{k}.json").read_text())
            sites |= {c: dict(zip([f["morning"] for f in j["frames"]], v)) for c, v in j["sites"].items()}
        got["sites"].append(sites)
    (out / "runs.json").write_text(json.dumps(got, separators=(",", ":")))
    for kind in SINGLE if tidy else ():
        keep = {f"{when(r):%Y%m%d%H}" for r in got[kind] + got["short"][kind]}
        for p in (out / kind).glob("*.webp"):
            if keep and p.name[:10] not in keep:
                p.unlink()
    print("runs:", {k: len(got[k]) for k in KINDS})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", choices=tuple(KINDS))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bad, now, part = [], dt.datetime.now(UTC), {"flow": flow, "ai": flow_ai, "track": track, "total": total, "snow": snow}
    was = {k: {p.name: p.read_bytes() for p in files(out, k)} for k in KINDS}
    for name, f in part.items():
        if a.only in (None, name):
            try:
                f(out, now, a.force)
            except Exception as e:  # noqa: BLE001  one part failing must not stop the others
                bad.append(name)
                print(f"::error::{name} map not updated: {type(e).__name__}: {e}", file=sys.stderr)
    list_runs(out, tidy=False)                      # so the list is right even if the job is stopped while it reads another run
    if a.only in (None, *SINGLE):
        for e in short_runs(out, now, part, [k for k in SINGLE if a.only in (None, k)]):
            print(f"::warning::an 06z or 18z run is left out: {e}", file=sys.stderr)
    for kind in KINDS:                              # after all the newest ones
        if a.only in (None, kind) and kind not in bad:
            for e in earlier(out, now, kind, part[kind], was[kind]):
                print(f"::warning::an earlier run is left out: {e}", file=sys.stderr)
    list_runs(out)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
