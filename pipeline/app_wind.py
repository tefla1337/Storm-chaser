#!/usr/bin/env python3
"""The next two days on top of each mountain, hour by hour, from HRRR: wind, new snow, sun and temperature, for the web app.

Used by app_data.py. Needs numpy and pygrib (through app_maps). Writes DIR/storm.json, which the experimental storm maps read (branch storm-maps) and from
which the page takes the wind on top of Copper and Winter Park. A run already held is not read again. About 270 MB a run, four runs a day.

WHICH WIND. HRRR's wind 80 m above its ground, read at the cell of each mountain's summit weather station and
multiplied by one factor a station: HRRR's ground is smoother than the real one, so each leans its own way. Factors were learned on November 2026 and tested on
Dec 1 to 15 by two studies: research/top_wind_check.py (Copper, Winter Park) and research/summit_test.py (the others). Speed and direction are judged apart:
  "speed"  "good": missed by at least 10% less than the station's usual wind did. "fair": the same, but thinly (Copper, Steamboat, Snowmass). "rough": it didn't.
  "side"   "good": the direction was within 45 degrees in at least 80% of the hours of 10 mph or more. "fair": 70 to 80% (Steamboat, 76%). "rough": less
           (Highlands, 61%).
  "tested" is whether the speed is better than rough.
Where the speed failed, the factor is a guess. Highlands has none, because its own made December worse (seen afterwards). A-Basin's summit station stopped about
Dec 12: its speed failed and its direction had 72%, so its direction rests on Loveland Pass, 3 miles away (75 of 76 hours). Loveland Pass also passed on speed, but
with a factor of 0.63 against the summit's 1.16, so it says nothing about the speed on A-Basin's ridge.
Strong hours are under-called at most places, and called too often at Jackson. Averaging in NBM's wind cut the average miss by 12% more, under 1 mph, and half of
Jackson's false strong hours; that is not worth a second download yet. The wind at the summit's pressure level ran 12 to 17 mph too strong in Colorado. No gusts:
HRRR's failed. The page shows the wind of Copper and Winter Park only; the maps, marked experimental, use all eight.
THE REST. Snow is HRRR's own snowfall in the hour, the difference of two run totals. Sun is the direct beam on a surface facing it, clouds included (app_light.py).
Temperature is the 2 m one, brought from HRRR's ground up to the summit at 3.6 F a thousand feet. None of the three was tested here.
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

# the storm maps' keys: where snow, sun and temperature are read; the height it is for; HRRR's own ground there (read Dec 23 2026); "at": the station's place,
# where that is another one; its speed factor; how far the test bears out its speed and its direction
TOPS = {"copper": {"lat": 39.47523, "lon": -106.15228, "ft": 12030, "ground": 10931,
                   "by": 0.81, "speed": "fair", "side": "good"},
        "winterpark": {"lat": 39.79453, "lon": -105.76393, "ft": 12480, "ground": 11523,
                       "by": 0.92, "speed": "good", "side": "good"},
        "abasin": {"lat": 39.6297, "lon": -105.8549, "ft": 13199, "ground": 12198,
                   "at": (39.6245, -105.8763), "by": 1.16, "speed": "rough", "side": "good"},
        "steamboat": {"lat": 40.4560, "lon": -106.7402, "ft": 10572, "ground": 9758,
                      "at": (40.4551, -106.7443), "by": 1.08, "speed": "fair", "side": "fair"},
        "snowmass": {"lat": 39.1574, "lon": -106.9662, "ft": 12685, "ground": 11410,
                     "at": (39.1682, -106.9522), "by": 0.63, "speed": "fair", "side": "good"},
        "highlands": {"lat": 39.1291, "lon": -106.8769, "ft": 12383, "ground": 10942,
                      "at": (39.1292, -106.8769), "by": 1, "speed": "rough", "side": "rough"},
        "altabird": {"lat": 40.5520, "lon": -111.6567, "ft": 11481, "ground": 9986,
                     "at": (40.5611, -111.6452), "by": 0.96, "speed": "rough", "side": "good"},
        "jackson": {"lat": 43.5973, "lon": -110.8713, "ft": 10444, "ground": 8921,
                    "at": (43.5965, -110.8691), "by": 0.91, "speed": "rough", "side": "good"}}
# the two whose wind the page shows: the average miss in the test, mph
HILLS = {"CO070": {"top": "copper", "miss": 4, "at": "the weather station on top of Copper"},
         "CABTP": {"top": "winterpark", "miss": 7, "at": "the weather station above Berthoud Pass, a few miles from the lifts"}}
WIND = " wind"              # a mountain's second point, its station
POINTS = TOPS | {k + WIND: dict(zip(("lat", "lon"), p.get("at") or (p["lat"], p["lon"]))) for k, p in TOPS.items()}
FIELDS = {"u": ("UGRD", "80 m above ground"), "v": ("VGRD", "80 m above ground"), "snow": ("ASNOW", "surface", "total"),
          "sun": ("VBDSF", "surface"), "temp": ("TMP", "2 m above ground")}
MPH = 2.23694


def wind(u, v, lon):
    """(mph, direction it comes from) of a wind in m/s. HRRR's u and v run along its own grid; this turns them to true north."""
    a = math.radians(math.sin(math.radians(38.5)) * (lon + 97.5))
    e, n = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    return math.hypot(u, v) * MPH, math.degrees(math.atan2(-e, -n)) % 360


def tried(run, f, failed):
    if len(failed) >= al.ENOUGH:
        return None
    try:
        got = al.read(run, f, POINTS, FIELDS)
        if got is None:
            raise OSError("not posted")
        return got
    except Exception as e:  # noqa: BLE001
        failed.append(f)
        print(f"HRRR on top {am.iso(run)} f{f:02d}: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def hour(k, t, x, before):
    """One hour at one mountain. before: the hour before it, None when that could not be read (then the snow isn't known), {} for the run's first."""
    p = TOPS[k]
    mph, way = wind(x["u"][k + WIND], x["v"][k + WIND], POINTS[k + WIND]["lon"])
    snow = None if before is None else max(0.0, x["snow"][k] - (before["snow"][k] if before else 0)) * 39.3701
    return {"t": am.iso(t), "dir": round(way) % 360, "mph": round(mph * p["by"]), "snow": None if snow is None else round(snow, 2),
            "sun": round(x["sun"][k]), "temp": round((x["temp"][k] - 273.15) * 1.8 + 32 - 3.6 * (p["ft"] - p["ground"]) / 1000)}


def past(had, k, run, now):
    """The hours up to run's start from the file held, back to when the lifts closed yesterday."""
    close = dt.datetime.combine(now.astimezone(al.MT).date() - dt.timedelta(days=1), dt.time(16), al.MT).astimezone(al.UTC)
    return [h for h in had.get("maps", {}).get(k, {}).get("hours", []) if am.iso(close) < h["t"] <= am.iso(run)]


def top(out, now):
    """{"run", "gaps", "maps": {mountain: {"tested", "speed", "side", "source", "hours": [hour()]}}}: every hour of the newest whole run, from DIR/storm.json when that holds it, after the
    hours before it that an earlier run gave, back to 4 pm Mountain the day before (the snow since the lifts closed). When NOAA
    doesn't answer, or gives only part of the run, a whole run held from the last MAX_AGE hours stays. With none held, an hour that could not be read is left out
    and counted in "gaps", and the run is read again next time."""
    path = pathlib.Path(out) / "storm.json"
    try:
        had = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        had = {}
    old = had and now - dt.datetime.fromisoformat(had["run"].replace("Z", "+00:00")) > dt.timedelta(hours=al.MAX_AGE)
    if old:
        path.unlink()                           # the maps would go on showing it, and its hours are no record of last evening
        had = {}
    whole = had.get("gaps") == 0 and not old
    try:
        run = al.newest(now)
    except Exception:  # noqa: BLE001
        if whole:
            return had
        raise
    if had.get("run") == am.iso(run) and not had.get("gaps"):
        return had
    failed = []
    with cf.ThreadPoolExecutor(6) as pool:
        got = dict(pool.map(lambda f: (f, tried(run, f, failed)), range(1, al.REACH + 1)))
    gaps = sum(x is None for x in got.values())
    if whole and gaps or had.get("run") == am.iso(run) and had["gaps"] <= gaps:
        return had
    if gaps == al.REACH:
        raise RuntimeError(f"no hour of HRRR's {am.iso(run)} run could be read")
    got[0] = {}
    new = {"run": am.iso(run), "gaps": gaps, "maps": {
        k: {"tested": p["speed"] != "rough", "speed": p["speed"], "side": p["side"], "source": "HRRR", "hours": past(had, k, run, now) + [hour(k, run + dt.timedelta(hours=f), got[f], got[f - 1]) for f in range(1, al.REACH + 1) if got[f]]} for k, p in TOPS.items()}}
    path.write_text(json.dumps(new, separators=(",", ":")), encoding="utf-8")
    return new
