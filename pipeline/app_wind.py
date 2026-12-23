#!/usr/bin/env python3
"""Wind on top of Copper and Winter Park for the web app, hour by hour for two days, from HRRR.

Used by app_data.py. Needs numpy and pygrib (through app_maps). Writes DIR/wind.json; a run already held is not read again.

WHICH WIND. HRRR's wind 80 m above its ground at the cell of the summit weather station, times one factor a hill: HRRR's ground is smoother than the real
one, so each hill leans its own way. The factors were learned on November 2026 and tested on Dec 1 to 15, where they missed by less than the hill's usual
wind did (research/top_wind_check.py, rules and result). The wind at the summit's pressure level ran 12 to 17 mph too strong in Colorado and is not used.
Only these two hills passed a test; the others have no open archive of summit wind, so the page shows none for them. No gusts: HRRR's failed.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402

# the station; how high it stands; the factor; its average miss in the test, mph
HILLS = {"CO070": {"id": "KCCU", "lat": 39.47523, "lon": -106.15228, "ft": 12030, "by": 0.81, "miss": 4, "at": "the weather station on top of Copper"},
         "CABTP": {"id": "K0CO", "lat": 39.79453, "lon": -105.76393, "ft": 12480, "by": 0.92, "miss": 7, "at": "the weather station above Berthoud Pass, a few miles from the lifts"}}
FIELDS = {"u": ("UGRD", "80 m above ground"), "v": ("VGRD", "80 m above ground")}
POINTS = {h["id"]: h for h in HILLS.values()}        # under the stations' names: al.cell() remembers a grid cell by name, and holds the resorts' own
MPH = 2.23694
ENOUGH = 4                  # hours that fail before the rest are left alone: each retries for up to half a minute, and the build has five


def wind(u, v, lon):
    """(mph, direction it comes from) of a wind in m/s. HRRR's u and v run along its own grid; this turns them to true north."""
    a = math.radians(math.sin(math.radians(38.5)) * (lon + 97.5))
    e, n = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    return math.hypot(u, v) * MPH, math.degrees(math.atan2(-e, -n)) % 360


def tried(run, f, failed):
    if len(failed) >= ENOUGH:
        return None
    try:
        return al.read(run, f, POINTS, FIELDS)
    except Exception as e:  # noqa: BLE001
        failed.append(f)
        print(f"HRRR wind {am.iso(run)} f{f:02d}: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def top(out, now):
    """{"run", "gaps", "hours": {hill: [{"t", "mph", "dir"}]}}: every hour of the newest whole run, from DIR/wind.json when that holds it. When NOAA
    doesn't answer, or gives only part of the run, a whole run held from the last MAX_AGE hours stays. With none held, an hour that could not be read is left out
    and counted in "gaps", and the run is read again next time."""
    path = pathlib.Path(out) / "wind.json"
    try:
        had = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        had = {}
    whole = had.get("gaps") == 0 and now - dt.datetime.fromisoformat(had["run"].replace("Z", "+00:00")) <= dt.timedelta(hours=al.MAX_AGE)
    try:
        run = al.newest(now)
    except Exception:  # noqa: BLE001
        if whole:
            return had
        raise
    if had.get("run") == am.iso(run) and not had.get("gaps"):
        return had
    failed = []
    with cf.ThreadPoolExecutor(4) as pool:
        got = list(pool.map(lambda f: (f, tried(run, f, failed)), range(1, al.REACH + 1)))
    if whole and any(x is None for _, x in got):
        return had
    hours = {c: [] for c in HILLS}
    for f, x in got:
        for c, h in HILLS.items() if x else ():
            mph, way = wind(x["u"][h["id"]], x["v"][h["id"]], h["lon"])
            hours[c].append({"t": am.iso(run + dt.timedelta(hours=f)), "mph": round(mph * h["by"]), "dir": round(way) % 360})
    new = {"run": am.iso(run), "gaps": sum(x is None for _, x in got), "hours": hours}
    if new["gaps"] == al.REACH:
        raise RuntimeError(f"no hour of HRRR's {new['run']} wind could be read")
    path.write_text(json.dumps(new, separators=(",", ":")), encoding="utf-8")
    return new
