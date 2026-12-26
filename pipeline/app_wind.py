#!/usr/bin/env python3
"""The next two days on top of each mountain, hour by hour, from HRRR: wind, new snow, sun and temperature, for the web app.

Used by app_data.py. Needs numpy and pygrib (through app_maps). Writes DIR/storm.json, which the experimental storm maps read (branch storm-maps) and from
which the page takes the wind on top of Copper and Winter Park. A run already held is not read again. About 270 MB a run, four runs a day.

WHICH WIND. HRRR's wind 80 m above its ground, times one factor a mountain: HRRR's ground is smoother than the real one, so each leans its own way. Factors were
learned from the summit weather stations in November 2026 and tested on Dec 1 to 15: research/top_wind_check.py (Copper, Winter Park), summit_test.py and
high_cell.py (the others). In Colorado they were then checked on six winters of storms at the mountains' own stations (Dec 26 2026, research/storm_map_wind.py and
research/backtest.md, "Is HRRR's wind on top right for the storm maps"): A-Basin and Highlands took new factors, the other four stood, and the trust words follow it.
At Copper and Steamboat, when HRRR says southwest (203 to 247 degrees) the station mostly has south, so those hours are turned 45 degrees toward south, only with 0.02"+ of snow
in them: that is what was tested, and on dry nights at Copper the turn does harm.
Alta, Snowbird and Jackson had the same check (research/storm_map_west.py): factors, cells and directions stood, and strength went from rough to good at Alta and Jackson, though
Jackson's runs 17% strong while lifts run on storm days, which the maps say.
Highlands' direction stays rough: its station's vane was off for months at a time. Read at the station's own cell at Copper, Winter Park, Alta, Jackson and A-Basin, and on the highest model ground within 6 miles at
Steamboat, Snowbird, Snowmass and Highlands. That rule passed for six stations together, Highlands not among them. Leaving Jackson and A-Basin out was decided after seeing that it did worse there.
Alta's speed is the University of Utah's (Steenburgh group, experimental: an hourly text for Mt Baldy made from the same HRRR run), which missed by 6.4 mph
against 9.1 (research/utah_wind_product.py), and by 5.1 against 6.8 on January to March 2026. Its direction stays HRRR's. Without a file for the run HRRR's speed stands in (at the station's own cell, missing
by 6.8 in storms over six winters), "source" says so, and the file is asked for again hourly.
  "speed", "side"  how far to trust the strength and the direction: good, fair or rough. Judgments made after seeing the results: roughly, passed clearly, passed thinly or
                   just missed, failed; since Dec 26 by the fixed rules of research/PLAN.md, sections 53 and 55. "tested" is whether the speed is better than rough.
HRRR's strong hours are under-called at most places and called too often at Jackson. The wind at the summit's pressure level ran 12 to 17 mph too
strong in Colorado. No gusts: HRRR's failed and Utah's have not been tested. The page shows the wind of Copper and Winter Park only; the maps, marked
experimental, use all of them.
KEPT. The maps say where to ski first from this feed, and the feed is replaced every six hours. So that they can be graded against what was skied, keep() saves
DIR/storm-days/YYYY-MM-DD.json once a day: the first feed between 5 and 11 am Mountain with BIG inches at any mountain from 4 pm the day before to 4 pm that day.
Every mountain is in it, since a drier one can catch up; one with missing hours waits until 9 for a whole one.
THE REST. Snow is HRRR's own snowfall in the hour, the difference of two run totals. Sun is the direct beam on a surface facing it, clouds included (app_light.py).
Temperature is the 2 m one, brought from HRRR's ground up to the summit at 3.6 F a thousand feet. None of the three was tested here.
"""
import concurrent.futures as cf
import datetime as dt
import http.client
import json
import math
import pathlib
import re
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402

# the storm maps' keys: where snow, sun and temperature are read; the height it is for; HRRR's own ground there (read Dec 23 2026); "at": where the wind is read, if
# that is another place; its speed factor; "turn": degrees its southwest wind is turned toward south in an hour with snow; how far to trust its speed and its direction
TOPS = {"copper": {"lat": 39.47523, "lon": -106.15228, "ft": 12030, "ground": 10931,
                   "by": 0.81, "turn": 45, "speed": "good", "side": "good"},
        "winterpark": {"lat": 39.79453, "lon": -105.76393, "ft": 12480, "ground": 11523,
                       "by": 0.92, "speed": "good", "side": "good"},
        "abasin": {"lat": 39.6297, "lon": -105.8549, "ft": 13199, "ground": 12198,
                   "at": (39.6245, -105.8763), "by": 0.87, "speed": "good", "side": "good"},
        "steamboat": {"lat": 40.4560, "lon": -106.7402, "ft": 10572, "ground": 9758,
                      "at": (40.4968, -106.6689), "by": 0.70, "turn": 45, "speed": "good", "side": "good"},
        "snowmass": {"lat": 39.1574, "lon": -106.9662, "ft": 12685, "ground": 11410,
                     "at": (39.1169, -106.9804), "by": 0.45, "speed": "good", "side": "good"},
        "highlands": {"lat": 39.1291, "lon": -106.8769, "ft": 12383, "ground": 10942,
                      "at": (39.1169, -106.9804), "by": 0.60, "speed": "good", "side": "rough"},
        "alta": {"lat": 40.5520, "lon": -111.6567, "ft": 11481, "ground": 9986,
                 "at": (40.5677, -111.6374), "by": 0.92, "speed": "good", "side": "good"},
        "snowbird": {"lat": 40.5520, "lon": -111.6567, "ft": 11481, "ground": 9986,
                     "at": (40.5274, -111.6798), "by": 1.06, "speed": "good", "side": "good"},
        "jackson": {"lat": 43.5973, "lon": -110.8713, "ft": 10444, "ground": 8921,
                    "at": (43.5965, -110.8691), "by": 0.91, "speed": "good", "side": "good"}}
BIG = 3
# the two whose wind the page shows: the average miss in the test, mph
HILLS = {"CO070": {"top": "copper", "miss": 4, "at": "the weather station on top of Copper", "note": "In hours with snow, HRRR's southwest wind is drawn 45 degrees nearer south, where the station mostly had it."},
         "CABTP": {"top": "winterpark", "miss": 7, "at": "the weather station above Berthoud Pass, a few miles from the lifts"}}
WIND = " wind"              # a mountain's second point, its station
POINTS = TOPS | {k + WIND: dict(zip(("lat", "lon"), p.get("at") or (p["lat"], p["lon"]))) for k, p in TOPS.items()}
FIELDS = {"u": ("UGRD", "80 m above ground"), "v": ("VGRD", "80 m above ground"), "snow": ("ASNOW", "surface", "total"),
          "sun": ("VBDSF", "surface"), "temp": ("TMP", "2 m above ground")}
MPH = 2.23694
UTAH = "https://home.chpc.utah.edu/~steenburgh/ml/hrrrlccforecast_{:%Y%m%d%H}.txt"


def wind(u, v, lon):
    """(mph, direction it comes from) of a wind in m/s. HRRR's u and v run along its own grid; this turns them to true north."""
    a = math.radians(math.sin(math.radians(38.5)) * (lon + 97.5))
    e, n = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    return math.hypot(u, v) * MPH, math.degrees(math.atan2(-e, -n)) % 360


def utah(run):
    """{time: mph on Mt Baldy} from the University of Utah's text for this HRRR run, or None: not there, for another run, or not in the form read here."""
    try:
        with urllib.request.urlopen(urllib.request.Request(UTAH.format(run), headers={"User-Agent": "summit-wind-script/1.0"}), timeout=20) as r:
            text = r.read().decode("utf-8", "replace")
        if f"BASED ON {run:%HZ %d-%b-%Y}".upper() not in text or not re.search(r"^FHR +VALID MOUNTAIN TIME +AMB ", text, re.M):
            raise ValueError("not the text expected")
        got = {am.iso(run + dt.timedelta(hours=int(f))): int(mph) for f, mph in re.findall(r"^ *(\d+) +\d\d [AP]M \w{3} \w{3} \d\d \d{4} +[NESW]*(\d+)G\d+ ", text, re.M)}
        if len(got) < al.REACH:
            raise ValueError(f"{len(got)} hours")
        return got
    except (OSError, ValueError, http.client.HTTPException) as e:
        print(f"Utah's wind for Mt Baldy {am.iso(run)}: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def with_utah(new, path):
    """Alta's speed from Utah's text for the same run, where that isn't in yet; then saved."""
    m = new["maps"].get("alta")
    if m and m["source"] == "HRRR" and (mph := utah(dt.datetime.fromisoformat(new["run"].replace("Z", "+00:00")))):
        for h in m["hours"]:
            h["mph"] = mph.get(h["t"], h["mph"])
        m |= {"source": "University of Utah", "speed": "good", "tested": True}
    path.write_text(json.dumps(new, separators=(",", ":")), encoding="utf-8")
    return new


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


def hour(k, t, x, before, by=None):
    """One hour at one mountain. by: a factor other than its own. before: the hour before it, None when that could not be read (then the snow isn't known), {} for the run's first."""
    p = TOPS[k]
    mph, way = wind(x["u"][k + WIND], x["v"][k + WIND], POINTS[k + WIND]["lon"])
    snow = None if before is None else max(0.0, x["snow"][k] - (before["snow"][k] if before else 0)) * 39.3701
    if (snow or 0) >= 0.02 and 203 <= way <= 247:
        way -= p.get("turn", 0)
    return {"t": am.iso(t), "dir": round(way) % 360, "mph": round(mph * (by or p["by"])), "snow": None if snow is None else round(snow, 2),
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
            return with_utah(had, path)
        raise
    if had.get("run") == am.iso(run) and not had.get("gaps"):
        return with_utah(had, path)
    failed = []
    with cf.ThreadPoolExecutor(6) as pool:
        got = dict(pool.map(lambda f: (f, tried(run, f, failed)), range(1, al.REACH + 1)))
    gaps = sum(x is None for x in got.values())
    if whole and gaps or had.get("run") == am.iso(run) and had["gaps"] <= gaps:
        return with_utah(had, path)
    if gaps == al.REACH:
        raise RuntimeError(f"no hour of HRRR's {am.iso(run)} run could be read")
    got[0] = {}
    new = {"run": am.iso(run), "gaps": gaps, "maps": {
        k: {"tested": p["speed"] != "rough", "speed": p["speed"], "side": p["side"], "source": "HRRR",
            "hours": past(had, k, run, now) + [hour(k, run + dt.timedelta(hours=f), got[f], got[f - 1]) for f in range(1, al.REACH + 1) if got[f]]} for k, p in TOPS.items()}}
    return with_utah(new, path)


def keep(out, feed, now):
    """The feed as it stood on a storm morning, for grading the maps; None when it isn't one, or the morning is held already. "pages": the maps' version, from
    which the advice they gave can be drawn again (app.yml writes it beside them)."""
    day = now.astimezone(al.MT)
    path = pathlib.Path(out) / "storm-days" / f"{day:%Y-%m-%d}.json"
    if not 5 <= day.hour < 11 or path.exists() or feed["gaps"] and day.hour < 9:
        return None
    first, last = (am.iso(dt.datetime.combine(day.date() + dt.timedelta(days=d), dt.time(16), al.MT).astimezone(al.UTC)) for d in (-1, 0))
    maps = {k: m | {"hours": [h for h in m["hours"] if first < h["t"] <= last]} for k, m in feed["maps"].items()}
    if all(sum(h["snow"] or 0 for h in m["hours"]) < BIG for m in maps.values()):
        return None
    version = pathlib.Path(out).parent / "maps" / "version.txt"
    got = {"made": am.iso(now), "run": feed["run"], "gaps": feed["gaps"], "pages": version.read_text().strip() if version.exists() else None, "maps": maps}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(got, separators=(",", ":")), encoding="utf-8")
    return got
