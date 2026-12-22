#!/usr/bin/env python3
"""Map data for the web app: the European ensemble's large-scale flow, and NBM snowfall around our resorts.

Usage: python3 pipeline/app_maps.py --out DIR [--only flow|snow] [--force]      (needs numpy and pygrib)
Run by .github/workflows/app.yml. Writes small number grids, never pictures; app/app.js draws them. A file whose run is
already the newest is left alone, so an hourly check costs a few index requests. Each part writes its files only once
everything it needs has been read: a failed part leaves the last good files, and the page prints each run's age.

DIR/flow.json, flow-<layer>.json: ECMWF IFS ensemble (51 members), ECMWF open data, CC BY 4.0, read by byte range from
the Google mirror. The newest 00z or 12z run whose 15-day file is posted (06z and 18z stop at day 6), every 12 h:
  height  ensemble-mean 500 hPa height, m. The mean, not one member: past a few days it keeps only what the members agree on.
  spread  standard deviation of the members' 500 hPa height, m
  jet     ensemble-mean 250 hPa wind speed, kt
  wet     share of members with 5 mm (0.2") or more of water in the 24 h ending then, % (first frame: hour 24)
DIR/snow-<region>.json: NBM snowfall (ASNOW, the blend's own snow ratio), inches per report morning: the four 6 h periods
from 12Z to 12Z (5 am to 5 am MST), read from the newest 00/06/12/18z run that is posted through the last hour (hours of the
current day that are already past come from the run that started them), resampled from its 2.5 km grid. "sites" holds each resort's own number per morning: the NBM cell nearest its point (flow.json,
`fcst_point` where it has one), not the resampled map. It is the NBM, not our forecast: the page says so on the map.

Grid format: {"w","n","dx","dy","nx","ny", "frames":[{...,"b":base64}]}; row by row from the north-west. Bytes are
value / scale; "delta" layers store each row's first value, then differences (int16, little-endian). 255 = no value.
Snow grids are even in Web Mercator y ("merc": true), so they lay straight over the terrain picture.
"""
import argparse
import base64
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import sys
import time
import urllib.error
import urllib.request

FLOW = {"w": -200, "e": -70, "s": 15, "n": 75, "step": 1.0}
FLOW_HOURS = list(range(0, 361, 12))
WET = "tpg5"
REGIONS = {
    "colorado": {"w": -109.2, "e": -104.4, "s": 36.9, "n": 41.1, "nx": 240, "tile_zoom": 8},
    "utah": {"w": -112.75, "e": -110.55, "s": 39.95, "n": 41.65, "nx": 120, "tile_zoom": 9},
    "wyoming": {"w": -111.75, "e": -109.65, "s": 42.95, "n": 44.55, "nx": 120, "tile_zoom": 9},
}
MORNINGS = 10
EC = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p25/enfo/{d:%Y%m%d%H}0000-{f}h-enfo-ep"
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.{d:%Y%m%d}/{d:%H}/core/blend.t{d:%H}z.core.f{f:03d}.co.grib2"
UTC = dt.timezone.utc
SNOW_SCALE = 0.2
SITES = {s["code"]: s.get("fcst_point") or s for s in json.loads(pathlib.Path(__file__).with_name("flow.json").read_text(encoding="utf-8"))["sites"]}


def get(url, span=None, tries=4):
    """Bytes of url (or of an inclusive byte span); None on 404. A short answer to a span is an error, never used."""
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={span[0]}-{span[1]}"} if span else {})
            with urllib.request.urlopen(req, timeout=60) as r:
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


def grib(b):
    """(values north to south, lats, lons as -180..180) of one GRIB message."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(b)
    v, (lat, lon) = np.ma.filled(g.values.astype("f8"), np.nan), g.latlons()
    if lat[0, 0] < lat[-1, 0]:
        v, lat, lon = v[::-1], lat[::-1], lon[::-1]
    return v, lat, np.where(lon >= 180, lon - 360, lon), g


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


# ------------------------------------------------------------------ flow
def flow_index(run):
    """{(param, level, type, step): (url, first byte, last byte)} of a run's two ensemble-product files, or None."""
    out = {}
    for f in (240, 360):
        base = EC.format(d=run, f=f)
        b = get(base + ".index")
        if b is None:
            return None
        for line in b.decode().splitlines():
            r = json.loads(line)
            out[r["param"], r.get("levelist"), r["type"], r["step"]] = (base + ".grib2", r["_offset"], r["_offset"] + r["_length"] - 1)
    return out


def crop(v, lat, lon):
    """The FLOW box at 1 degree from ECMWF's global 0.25 degree grid (every fourth point: no smoothing)."""
    import numpy as np
    la, lo = lat[:, 0], np.round(lon[0], 4)
    want = [((x + 180) % 360) - 180 for x in np.arange(FLOW["w"], FLOW["e"] + 1e-6, FLOW["step"])]
    i = [int(np.argmin(abs(lo - x))) for x in want]
    j = [int(np.argmin(abs(la - y))) for y in np.arange(FLOW["n"], FLOW["s"] - 1e-6, -FLOW["step"])]
    if max(abs(lo[i] - want)) > 1e-3 or abs(la[j[0]] - FLOW["n"]) > 1e-3:
        raise ValueError("ECMWF grid is not the 0.25 degree one this expects")
    return v[np.ix_(j, i)]


def flow(out, now, force):
    run = now.replace(minute=0, second=0, microsecond=0, hour=now.hour // 12 * 12)
    for _ in range(5):
        idx = flow_index(run)
        if idx:
            break
        run -= dt.timedelta(hours=12)
    else:
        raise RuntimeError("no complete ECMWF ensemble run in the last 60 h")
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


def snow(out, now, force):
    import numpy as np
    run = now.replace(minute=0, second=0, microsecond=0, hour=now.hour // 6 * 6)
    for _ in range(6):
        days = snow_hours(run)
        if get(NBM.format(d=run, f=days[-1][1][-1][1]) + ".idx"):
            break
        run -= dt.timedelta(hours=6)
    else:
        raise RuntimeError("no complete NBM run in the last 36 h")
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
            cells = {c: nearest(lat, lon, q) for c, q in SITES.items()}
        at[p] = {c: float(v.ravel()[i]) * 39.3701 for c, i in cells.items()}
        val[p] = {k: (v.ravel()[ids] * w).sum(1) * 39.3701 for k, (ids, w) in grid.items()}
    for k, r in REGIONS.items():
        nx, ny, step = shape(r)
        frames = [{"morning": day.isoformat(), "b": pack8(sum(val[p][k] for p in ps).reshape(ny, nx), SNOW_SCALE)}
                  for day, ps in days]
        (out / f"snow-{k}.json").write_text(json.dumps(
            {"run": iso(run), "made": iso(now), "merc": True, "w": r["w"], "e": r["e"], "s": r["s"], "n": r["n"], "nx": nx, "ny": ny,
             "scale": SNOW_SCALE, "sites": {c: [round(sum(at[p][c] for p in ps), 1) for _, ps in days] for c, q in SITES.items()
                                            if r["w"] < q["lon"] < r["e"] and r["s"] < q["lat"] < r["n"]}, "source": "NOAA National Blend of Models", "frames": frames}, separators=(",", ":")))
    print("snow: wrote", iso(run), "mornings", days[0][0], "to", days[-1][0])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", choices=("flow", "snow"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bad, now = [], dt.datetime.now(UTC)
    for name, f in (("flow", flow), ("snow", snow)):
        if a.only in (None, name):
            try:
                f(out, now, a.force)
            except Exception as e:  # noqa: BLE001  one part failing must not stop the other
                bad.append(name)
                print(f"::error::{name} map not updated: {type(e).__name__}: {e}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
