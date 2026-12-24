#!/usr/bin/env python3
"""Measured wind at and around the tops of our mountains, the resorts' live lift status, and HRRRCast's forecast there, saved for the 3D storm maps.

Aybars, Dec 23 2026 (DECISIONS.md): save it "and ensure that data is earmarked for this purpose". Raw: nothing here is scored or
shown. Branch `summit-wind`, never pruned, never force-pushed (its README is README below; it lists every file).

`wind`: NOAA's MADIS public archive, one file an hour (~33 MB down, ~450 MB unpacked, not kept). Seen Dec 23 2026: each file is
  written until about 2 h 41 min after its hour starts, sits in the live folder about two days, and moves to archive/ about 49 h after its
  hour. Only archive/ is read, so our wind runs about two days behind and every file read is final. The archive goes back past 2010.
  An automatic run takes the hours since START not held yet, newest first, at most --max-hours. Older hours are read only when asked
  for (--since, --until, --every). An hour NOAA does not have is `missing` in hours.csv and asked for again until it is
  RETRY_DAYS old. Each reading: station, time, wind, gust, direction, temperature, and NOAA's two check letters (speed, then direction:
  V, S, C passed; Q questioned; X failed; Z not checked). Questioned readings are kept.
  A reading counts only within NEAR_DEG of the position in STATIONS, so another station reusing an id cannot slip in. No id came
  from two providers in the seven hours looked at (Jan 2024, Feb 2025, Nov and Dec 2026).
  Left out: KCCU (Copper's top) and K0CO (Berthoud Pass), airport stations with an open archive at Iowa State, read by
  research/top_wind_check.py.
`lifts`: seven public resort feeds, no key. Values as printed, "--" stored empty. Lift status is written only when it changes; log.csv
  says every time each feed was looked at. Alta's status is the page's own true/false per lift, stored as open/closed.
  Known oddities, kept as printed: Winter Park's Summit sensor read 31F with -11F and -28F around it (Dec 23 2026); Jackson prints no
  direction or gust.
`cast`: HRRRCast, NOAA's experimental AI version of HRRR, at the same stations and the two airport ones, so that it can one day be tested
  beside HRRR (Aybars, Dec 23 2026: which other models would be good additions to our blend). A forecast, not a measurement.
  On Dec 23 2026 at 22z its bucket held nothing posted before Dec 22 00z, so a 00z run seems to go about 48 h after it starts. No other
  archive was looked for: a run not saved in time is lost.
  The 00z run only, CAST_LEADS: wind 80 m above the model's ground (as app_wind.py, with no hill factor) and water since the run began.
  member `avg` is the mean of the members' u and v: where they disagree on direction it reads slower than they do, so its speed is
  not a fair match for HRRR's. `m00` is one member, saved for that. Read by byte range, three records of ~2 MB a file.
  Posted about 7.5 h after the run starts. An automatic run takes every 00z run under CAST_KEEP_H old that is not whole, oldest first
  since it goes first, and asks only for the leads not held. Its grid is HRRR's; read_lead() refuses any other.

Usage:
  summit_wind.py due   --out DIR                       (prints wind=yes or no, and cast=yes or no: is a save due?)
  summit_wind.py lifts --out DIR [--publish] [--min-minutes 50]
  summit_wind.py wind  --out DIR [--publish] [--max-hours 30] [--since YYYY-MM-DD[THH]] [--until ...] [--every N]
  summit_wind.py cast  --out DIR [--publish]           (needs numpy and pygrib)
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import math
import os
import pathlib
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request

from aspen_stations import FetchError, LayoutError, _append, _NoRedirect, _read, _write, git

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
UA = "summit-wind-save/1.0"
BRANCH = "summit-wind"

# ---- wind
ARCHIVE = "https://madis-data.ncep.noaa.gov/madisPublic1/data/archive/{t:%Y/%m/%d}/LDAD/mesonet/netCDF/{t:%Y%m%d_%H}00.gz"
START = dt.datetime(2026, 12, 22, tzinfo=UTC)   # the first hour an automatic run asks for
LAG_H = 50          # an hour's file reaches archive/ about 49 h after the hour
SETTLED_H = 3       # and is not read if it was written more recently than this
RETRY_DAYS = 10
RECENT_DAYS = 5     # an hour read this soon after it happened is the daily save at work, not a fill of old hours
MIN_AGE_H = 20
WORKERS = 3
CHUNK = 30          # hours published at a time, so a long fill that is cut off keeps what it had
NEAR_DEG = 0.03     # about 2 miles
MPH = 2.2369363

# id: (mountain, name, height ft, lat, lon, note). Heights and positions are the ones in NOAA's files.
STATIONS = {
    "STORM": ("Steamboat", "Storm Peak Laboratory", 10531, 40.4551, -106.7443, "every 5 minutes"),
    "AMB": ("Alta/Snowbird", "Mt Baldy", 11066, 40.5677, -111.6374, ""),
    "ALT": ("Alta/Snowbird", "top of Collins", 10443, 40.5710, -111.6310, ""),
    "CLN": ("Alta/Snowbird", "Collins", 9662, 40.5763, -111.6383, "mid-mountain, sheltered"),
    "HDP": ("Alta/Snowbird", "Hidden Peak", 11000, 40.5611, -111.6452, ""),
    "IFF": ("Alta/Snowbird", "Cardiff Peak", 10059, 40.5950, -111.6519, "across the road from Alta"),
    "SOLHP": ("Alta/Snowbird", "Honeycomb Peak (Solitude)", 10488, 40.6017, -111.6142, "one ridge north"),
    "JHS": ("Jackson", "top of the tram", 10328, 43.5965, -110.8691, ""),
    "JHR": ("Jackson", "Raymer", 9657, 43.6038, -110.8559,
            "below the summit; read southeast while the tram top read northwest (Dec 12 and 17 2026)"),
    "JHBRG": ("Jackson", "Bridger", 9080, 43.6010, -110.8540, "below the summit"),
    "JHTTP": ("Jackson", "Teton Top", 8900, 43.6080, -110.8400, "below the summit"),
    "JHSSR": ("Jackson", "summit, summer station", 10400, 43.5970, -110.8710, "stuck at zero much of Dec 2026: do not trust its zeros"),
    "MGSWY": ("Jackson", "Mt Glory (Teton Pass)", 10059, 43.5070, -110.9500, "6 miles southwest of the resort"),
    "CAABT": ("A-Basin", "summit", 12462, 39.6245, -105.8763, "stopped reporting about Dec 12 2026"),
    "CAABP": ("A-Basin", "Pallavicini", 11920, 39.6333, -105.8787, "reported in Jan 2024 and Feb 2025; not seen in Nov or Dec 2026"),
    "CALVP": ("A-Basin", "Loveland Pass", 11890, 39.6747, -105.8939, "3 miles north of the resort"),
    "CABTP": ("Winter Park", "Berthoud Pass", 11861, 39.8019, -105.7839, "6 miles south of the resort"),
    "DDWPE": ("Winter Park", "Eagle Wind", 11516, 39.8550, -105.7820,
              "not seen in Nov or Dec 2026; the resort's own feed (lifts/) has an Eagle Wind sensor"),
    "CAHSB": ("Copper", "Breckenridge Horseshoe Bowl", 11900, 39.4753, -106.0915, "next ridge east of Copper"),
    "CABP6": ("Copper", "Breckenridge Peak 6", 12573, 39.4936, -106.1114, "next ridge east of Copper; long runs of zeros in Dec 2026"),
    "CABP8": ("Copper", "Breckenridge Peak 8", 12998, 39.4727, -106.1025, "next ridge east of Copper; some runs of zeros"),
    "CAALP": ("Aspen", "Snowmass Alpine", 11970, 39.1682, -106.9522, ""),
    "CABRN": ("Aspen", "Snowmass Big Burn", 11933, 39.1694, -106.9711, ""),
    "CAELK": ("Aspen", "Snowmass Elk Camp", 11379, 39.1687, -106.9262, ""),
    "CAHPK": ("Aspen", "Highlands Peak", 12392, 39.1292, -106.8769, ""),
    "CALOG": ("Aspen", "Highlands Loge", 11625, 39.1426, -106.8736, ""),
}
WIND_FIELDS = ["time_utc", "station", "mph", "gust_mph", "dir", "temp_f", "flags"]
HOUR_FIELDS = ["hour", "status", "rows", "read_utc"]

# ---- cast
CAST = "https://noaa-gsl-experimental-pds.s3.amazonaws.com/HRRRCast/{t:%Y%m%d}/{t:%H}/hrrrcast.{m}.t{t:%H}z.pgrb2.f{f:02d}"
CAST_LEADS = (*range(12, 34, 3), 36, 42, 48)        # to 33: what research/top_wind_check.py reads of HRRR
CAST_MEMBERS = ("avg", "m00")
CAST_READY_H, CAST_KEEP_H = 8, 60
CAST_POINTS = {k: {"lat": v[3], "lon": v[4]} for k, v in STATIONS.items()} | {
    "KCCU": {"lat": 39.47523, "lon": -106.15228}, "K0CO": {"lat": 39.79453, "lon": -105.76393}}
CAST_FIELDS = ["run_utc", "lead_h", "station", "member", "mph", "dir", "water_in"]
RUN_FIELDS = ["run", "status", "rows", "read_utc"]

# ---- lifts
SENSOR_FIELDS = ["fetched_utc", "feed_time", "resort", "sensor", "mph", "gust_mph", "dir", "temp_f"]
STATUS_FIELDS = ["fetched_utc", "resort", "lift", "status", "feed_updated"]
LOG_FIELDS = ["fetched_utc", "resort", "status", "detail"]
GONE = "(not in feed)"
MAX_BYTES = 20_000_000

README = """# Summit wind and lift status, kept for the storm maps

Saved so the 3D storm maps can one day use measured wind speed and direction (Aybars, Dec 23 2026), and so HRRRCast can be tested. Written by
`.github/workflows/summit_wind.yml` (`pipeline/summit_wind.py` on main). **Raw and unscored.** No forecast, brief or page uses it.
Never pruned. All `_utc` times are UTC. An empty cell means no reading; a 0 is a zero the station sent.

- `wind/YYYY-MM.csv`: every reading NOAA's public MADIS archive holds for the stations below: `time_utc, station, mph, gust_mph, dir`
  (degrees the wind comes from)`, temp_f, flags` (NOAA's check of the speed, then of the direction: V, S, C passed; Q questioned;
  X failed; Z not checked; - none). About two days behind.
- `wind/hours.csv`: each hourly NOAA file asked for: `ok`, `missing` (NOAA does not have it) or `failed`, the readings kept from it, and when.
- `lifts/sensors-YYYY-MM.csv`: wind and temperature the resorts show live, about once an hour. No archive of these was found.
  `feed_time` and `dir` as printed.
- `lifts/status-YYYY-MM.csv`: one row each time a lift's status changes, and one the first time it is seen. Status as printed
  (Alta: open or closed); `(not in feed)` = the resort stopped listing it. `feed_updated` as printed (Copper and Snowbird: unix
  seconds; Alta: mountain time; Jackson prints none per lift).
- `lifts/log.csv`: each look at each resort, `ok` or `failed`. A lift with no new status row did not change on the `ok` looks.
- `cast/YYYY-MM.csv`: **a forecast, not a measurement**: HRRRCast, NOAA's experimental AI version of HRRR, 00z runs, at the stations below
  plus KCCU (Copper's top) and K0CO (Berthoud Pass): `run_utc, lead_h` (hours after the run)`, station, member, mph, dir` (80 m above the
  model's ground; true degrees the wind comes from)`, water_in` (inches of water since the run began). `avg` is the mean of the members'
  u and v, so it reads slow where they disagree on direction; `m00` is one member. The bucket keeps a run about two days.
- `cast/runs.csv`: each run asked for: `ok` (every lead of both members held), `partial` or `missing`, its rows, and when that was last so.

| Station | Mountain | Place | Height ft | Lat | Lon | Note |
|---|---|---|---|---|---|---|
""" + "".join(f"| {k} | {m} | {n} | {ft:,} | {la} | {lo} | {note} |\n" for k, (m, n, ft, la, lo, note) in STATIONS.items())


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def when(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)


# ---------------------------------------------------------------- wind

def num(v, scale=1.0, add=0.0):
    """One decimal, or "" when the file has no value. A real 0 stays 0.0."""
    import numpy as np
    if v is np.ma.masked or not math.isfinite(float(v)) or not -9000 < float(v) < 1e6:
        return ""
    return f"{float(v) * scale + add:.1f}"


def parse_nc(path):
    """The rows of our stations in one unpacked NOAA file."""
    import netCDF4
    import numpy as np
    with netCDF4.Dataset(path) as d:
        raw = np.ma.filled(d["stationId"][:], b"\0")
        ids = raw.reshape(raw.shape[0], -1).copy().view(f"S{raw.shape[1]}").ravel()
        ids = np.char.strip(ids, b"\0 ")
        idx = np.flatnonzero(np.isin(ids, [s.encode() for s in STATIONS]))
        col = {v: d[v][:][idx] for v in ("latitude", "longitude", "observationTime", "windSpeed", "windGust", "windDir",
                                         "temperature", "windSpeedDD", "windDirDD")}
        ids = ids[idx]
    rows = []

    def letter(v):
        return (v.decode("latin-1").strip("\0 ") if isinstance(v, bytes) else "") or "-"
    for i, sid in enumerate(s.decode() for s in ids):
        lat, lon = STATIONS[sid][3:5]
        t = col["observationTime"][i]
        if t is np.ma.masked or not (abs(float(col["latitude"][i]) - lat) <= NEAR_DEG
                                     and abs(float(col["longitude"][i]) - lon) <= NEAR_DEG):
            continue
        rows.append({"time_utc": f"{dt.datetime.fromtimestamp(float(t), UTC):%Y-%m-%dT%H:%M:%SZ}", "station": sid,
                     "mph": num(col["windSpeed"][i], MPH), "gust_mph": num(col["windGust"][i], MPH),
                     "dir": num(col["windDir"][i]), "temp_f": num(col["temperature"][i], 1.8, -459.67),
                     "flags": letter(col["windSpeedDD"][i]) + letter(col["windDirDD"][i])})
    return rows


def read_hour(t):
    """(status, rows, detail) of one hour. Unpacks to a temporary file, so three at once stay small in memory."""
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "hour.nc")
            req = urllib.request.Request(ARCHIVE.format(t=t), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                lm = r.headers.get("Last-Modified")
                if lm:
                    age = dt.datetime.now(UTC) - dt.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S GMT").replace(tzinfo=UTC)
                    if age < SETTLED_H * H:
                        return "missing", [], "still being written"
                with gzip.open(r) as z, open(path, "wb") as f:
                    shutil.copyfileobj(z, f, 1 << 20)   # a cut-off download raises here
            rows = parse_nc(path)
    except urllib.error.HTTPError as e:
        return ("missing" if e.code == 404 else "failed"), [], f"HTTP {e.code}"
    except Exception as e:
        return "failed", [], f"{type(e).__name__}: {e}"
    return ("ok", rows, "") if rows else ("failed", [], "none of our stations in the file")


def last_recent(hours):
    """When the daily save last read a new hour; a fill of old hours does not count. None if never."""
    got = [when(r["read_utc"]) for r in hours if r["status"] == "ok"
           and when(r["read_utc"]) - when(r["hour"]) <= dt.timedelta(days=RECENT_DAYS)]
    return max(got, default=None)


def wanted(hours, now, max_hours, since=None, until=None, every=1):
    """Hours to read now, newest first. since/until (inclusive) ask for a range by hand; without them, START to the newest."""
    end = (now - LAG_H * H).replace(minute=0, second=0, microsecond=0)
    if until:
        end = min(end, until)
    ok = {r["hour"] for r in hours if r["status"] == "ok"}
    tried = {r["hour"] for r in hours}
    out, t, first = [], end, since or START
    while t >= first and len(out) < max_hours:
        given_up = since is None and stamp(t) in tried and now - t > dt.timedelta(days=RETRY_DAYS)
        if int(t.timestamp()) // 3600 % every == 0 and stamp(t) not in ok and not given_up:
            out.append(t)
        t -= H
    return out


def wind_due(root, now):
    hours = _read(root / "wind" / "hours.csv", HOUR_FIELDS)
    last = last_recent(hours)
    return (last is None or now - last >= MIN_AGE_H * H) and bool(wanted(hours, now, 1))


def apply_wind(root, results, now):
    """results: {hour: (status, rows, detail)}. Merges into wind/; a reading or an ok hour already held is never changed."""
    files = {}
    for _, rows, _ in results.values():
        for r in rows:
            files.setdefault(root / "wind" / f"{r['time_utc'][:7]}.csv", []).append(r)
    for path, rows in sorted(files.items()):
        store = {}
        for r in _read(path, WIND_FIELDS) + rows:
            store.setdefault((r["time_utc"], r["station"]), r)
        _write(path, WIND_FIELDS, [store[k] for k in sorted(store)])
    path = root / "wind" / "hours.csv"
    held = {r["hour"]: r for r in _read(path, HOUR_FIELDS)}
    for t, (status, rows, _) in results.items():
        if held.get(stamp(t), {}).get("status") != "ok":
            held[stamp(t)] = {"hour": stamp(t), "status": status, "rows": len(rows), "read_utc": stamp(now)}
    _write(path, HOUR_FIELDS, [held[k] for k in sorted(held)])


def read_hours(todo, pool):
    """Read hours a few at a time; stop once a whole handful failed (NOAA down), leaving the rest for the next run."""
    out = {}
    for i in range(0, len(todo), WORKERS):
        batch = todo[i:i + WORKERS]
        out.update(zip(batch, pool.map(read_hour, batch)))
        if all(out[t][0] == "failed" for t in batch):
            break
    return out


# ---------------------------------------------------------------- cast

def cast_wanted(runs, now):
    """00z runs that should be posted, may still be in the bucket and are not whole, oldest first."""
    ok = {r["run"] for r in runs if r["status"] == "ok"}
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    days = [day - k * 24 * H for k in range(CAST_KEEP_H // 24, -1, -1)]
    return [t for t in days if CAST_READY_H * H <= now - t <= CAST_KEEP_H * H and stamp(t) not in ok]


def read_lead(run, f, member):
    """The rows of one forecast hour of one member, or None if it is not in the bucket."""
    import app_light as al
    import app_maps as am
    from app_wind import wind
    url = CAST.format(t=run, f=f, m=member)
    index = am.get(url + ".idx")
    if index is None:
        return None
    since = {f"0-{f} hour acc fcst"} | ({f"0-{f // 24} day acc fcst"} if f % 24 == 0 else set())
    lines, got = [x.split(":") for x in index.decode().splitlines()], {}
    for var, level, times in (("UGRD", "80 m above ground", {f"{f} hour fcst"}), ("VGRD", "80 m above ground", {f"{f} hour fcst"}),
                              ("APCP", "surface", since)):
        hit = [i for i, p in enumerate(lines) if p[3] == var and p[4] == level and p[5] in times]
        if len(hit) != 1 or hit[0] + 1 >= len(lines):
            raise ValueError(f"{len(hit)} records of {var} {level}")
        b = am.get(url, (int(lines[hit[0]][1]), int(lines[hit[0] + 1][1]) - 1))
        if b is None:
            return None
        v, lat, lon, g = am.grib(b)
        if (g.gridType, g.LoVInDegrees, g.Latin1InDegrees, g.uvRelativeToGrid) != ("lambert", 262.5, 38.5, 1):
            raise ValueError("not HRRR's grid, which app_wind.wind() turns the wind from")
        if (g.year, g.month, g.day, g.hour, g.endStep) != (run.year, run.month, run.day, run.hour, f):
            raise ValueError(f"{var} is from another run or hour")
        got[var] = {k: float(v.flat[al.cell(lat, lon, k, p)]) for k, p in CAST_POINTS.items()}
        if not all(map(math.isfinite, got[var].values())):
            raise ValueError(f"{var} has a hole at a station")
    rows = []
    for k, p in CAST_POINTS.items():
        mph, way = wind(got["UGRD"][k], got["VGRD"][k], p["lon"])
        rows.append({"run_utc": stamp(run), "lead_h": str(f), "station": k, "member": member, "mph": f"{mph:.1f}",
                     "dir": str(round(way) % 360), "water_in": f"{got['APCP'][k] / 25.4:.3f}"})
    return rows


def cast_held(root, run):
    """{(lead, member)} of a run already saved."""
    return {(int(r["lead_h"]), r["member"]) for r in _read(root / "cast" / f"{run:%Y-%m}.csv", CAST_FIELDS) if r["run_utc"] == stamp(run)}


def read_cast(run, held):
    """(rows, [what went wrong]) of the leads of a run not held yet."""
    def one(job):
        try:
            rows = read_lead(run, *job)
            return rows or [], None if rows else "not in the bucket"
        except Exception as e:   # one bad file must not cost the others
            return [], f"{type(e).__name__}: {e}"
    todo = [(f, m) for m in CAST_MEMBERS for f in CAST_LEADS if (f, m) not in held]
    with cf.ThreadPoolExecutor(4) as pool:
        got = list(pool.map(one, todo))
    return [r for rows, _ in got for r in rows], [f"{m} f{f:02d} {why}" for (f, m), (_, why) in zip(todo, got) if why]


def apply_cast(root, run, rows, now):
    """Merges into cast/. A row already held is never changed; the run's status is what the branch then holds."""
    path = root / "cast" / f"{run:%Y-%m}.csv"
    def key(r):
        return r["run_utc"], r["member"], int(r["lead_h"]), r["station"]
    store = {}
    for r in _read(path, CAST_FIELDS) + rows:
        store.setdefault(key(r), r)
    if rows:
        _write(path, CAST_FIELDS, [store[k] for k in sorted(store)])
    n = sum(k[0] == stamp(run) for k in store)
    whole = len(cast_held(root, run)) == len(CAST_LEADS) * len(CAST_MEMBERS)
    new = {"run": stamp(run), "status": "ok" if whole else "partial" if n else "missing", "rows": str(n), "read_utc": stamp(now)}
    path = root / "cast" / "runs.csv"
    log = {r["run"]: r for r in _read(path, RUN_FIELDS)}
    old = log.get(new["run"], {})
    if (old.get("status"), old.get("rows")) != (new["status"], new["rows"]):      # an hourly retry that found nothing new is no commit
        log[new["run"]] = new
        _write(path, RUN_FIELDS, [log[k] for k in sorted(log)])


def last_cast(runs):
    """Start of the newest whole run held. None if none."""
    return max((when(r["run"]) for r in runs if r["status"] == "ok"), default=None)


# ---------------------------------------------------------------- lifts

def clean(v):
    s = "" if v is None else str(v).strip()
    return "" if s == "--" else s


def number(v):
    """As printed. Something that is not a number is stored empty with a warning: an odd sensor must not cost the lift status beside it."""
    s = clean(v)
    try:
        float(s or 0)
    except ValueError:
        print(f"::warning::sensor value is not a number: {s!r}")
        return ""
    return s


def mtnpowder(name):
    def parse(text):
        d = json.loads(text)
        if d["Name"] != name:
            raise LayoutError(f"feed is for {d['Name']!r}, not {name}")
        sensors = [(clean(c["FeedSavedTime"]), clean(c["Name"]), number(c["WindStrengthMph"]), number(c["WindGustsMph"]),
                    clean(c["WindDirection"]), number(c["TemperatureF"]))
                   for c in d["CurrentConditions"].values() if clean(c["Name"])]
        return sensors, [(x["Name"], x["Status"], x["UpdateDate"], x["Id"]) for a in d["MountainAreas"] for x in a["Lifts"]]
    return parse


def jackson(text):
    d = json.loads(text)
    sensors = []
    for c in d["weather"].values():
        wind, temp = c.get("wind") or {}, c.get("temperature") or {}
        if wind.get("unit", "MPH") != "MPH" or temp.get("unit", "FAHRENHEIT") != "FAHRENHEIT":
            raise LayoutError(f"units changed: {wind.get('unit')} {temp.get('unit')}")
        sensors.append((d["respTimestamp"], clean(c["name"]), number(wind.get("value")), "", "", number(temp.get("value"))))
    return sensors, [(x["name"], x["openingStatus"], "", x["id"]) for x in d["lifts"].values()]


def drupal(text):
    return [], [(x["name"], x["status"], x["updated"], x["id"]) for x in json.loads(text)]


def alta(text):
    mark = "window.Alta = "
    if mark not in text:
        raise LayoutError("no window.Alta block")
    d, _ = json.JSONDecoder().raw_decode(text, text.index(mark) + len(mark))
    lifts = d["liftStatus"]["lifts"]
    if any(not isinstance(x["open"], bool) for x in lifts):
        raise LayoutError("lift `open` is not true/false")
    return [], [(x["name"], "open" if x["open"] else "closed", x["updated_at"], x["id"]) for x in lifts]


SOURCES = {
    "Winter Park": ("https://mtnpowder.com/feed?resortId=5", mtnpowder("Winter Park")),
    "Steamboat": ("https://mtnpowder.com/feed?resortId=6", mtnpowder("Steamboat")),
    "A-Basin": ("https://mtnpowder.com/feed?resortId=93", mtnpowder("Arapahoe Basin")),
    "Jackson": ("https://jacksonhole-prod.zaneray.com/api/all.json", jackson),
    "Copper": ("https://api.coppercolorado.com/api/v1/dor/drupal/lifts", drupal),
    "Snowbird": ("https://api.snowbird.com/api/v1/dor/drupal/lifts", drupal),
    "Alta": ("https://www.alta.com/lift-terrain-status", alta),
}


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
            body = r.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        raise FetchError(f"HTTP {e.code}")
    except Exception as e:
        raise FetchError(f"{type(e).__name__}: {e}")
    if len(body) > MAX_BYTES:
        raise FetchError("answer too large")
    return body.decode("utf-8", errors="replace")


def look(resort, get=None):
    """{"sensors", "lifts", "error"} of one resort; never raises, so one bad feed cannot stop the others."""
    url, parse = SOURCES[resort]
    try:
        sensors, lifts = parse((get or fetch)(url))
        if not lifts:
            raise LayoutError("no lifts")
        names = [str(n).strip() for n, *_ in lifts]
        status = {}
        for name, (_, st, upd, lid) in zip(names, lifts):
            if not clean(st):
                raise LayoutError(f"no status for {name}")
            status[name if names.count(name) == 1 else f"{name} [{lid}]"] = (str(st).strip(), clean(upd))
        return {"sensors": sensors, "lifts": status, "error": None}
    except FetchError as e:
        return {"error": f"fetch: {e}"}
    except Exception as e:   # a changed feed fails in many ways (missing key, wrong type, not JSON)
        return {"error": f"feed changed: {type(e).__name__}: {e}"}


def last_status(root):
    """{(resort, lift): status} as last written."""
    out = {}
    for f in sorted((root / "lifts").glob("status-*.csv")):
        for r in _read(f, STATUS_FIELDS):
            out[r["resort"], r["lift"]] = r["status"]
    return out


def lifts_due(root, now, min_minutes):
    """False when the feeds were looked at, with any result, under min_minutes ago."""
    log = _read(root / "lifts" / "log.csv", LOG_FIELDS)
    return not log or now - when(log[-1]["fetched_utc"]) >= dt.timedelta(minutes=min_minutes)


def apply_lifts(root, results, now):
    """results: {resort: look()}. Applying the same look twice adds nothing."""
    at, folder = stamp(now), root / "lifts"
    done = {(r["fetched_utc"], r["resort"]) for r in _read(folder / "log.csv", LOG_FIELDS)}
    before = last_status(root)
    sensors, status, log = [], [], []
    for resort, res in results.items():
        if (at, resort) in done:
            continue
        if res["error"]:
            log.append({"fetched_utc": at, "resort": resort, "status": "failed", "detail": res["error"]})
            continue
        sensors += [dict(zip(SENSOR_FIELDS, (at, s[0], resort, *s[1:]))) for s in res["sensors"]]
        now_is = dict(res["lifts"])
        now_is.update({k: (GONE, "") for r, k in before if r == resort and k not in now_is})
        changed = [(k, *v) for k, v in now_is.items() if before.get((resort, k)) != v[0]]
        status += [dict(zip(STATUS_FIELDS, (at, resort, *c))) for c in changed]
        log.append({"fetched_utc": at, "resort": resort, "status": "ok",
                    "detail": f"sensors={len(res['sensors'])} lifts={len(res['lifts'])} changed={len(changed)}"})
    _append(folder / f"sensors-{now:%Y-%m}.csv", SENSOR_FIELDS, sensors)
    _append(folder / f"status-{now:%Y-%m}.csv", STATUS_FIELDS, status)
    _append(folder / "log.csv", LOG_FIELDS, log)


# ---------------------------------------------------------------- publish

def publish(out, apply, message, tries=6, wait=5):
    """Apply this run's results to the branch as published and push, never forced. The jobs share the branch,
    so a rejected push starts again from the newer branch and applies the same results to it."""
    for k in range(tries):
        if k:
            time.sleep(wait * k)
        there = git(out, "ls-remote", "--exit-code", "--heads", "origin", f"refs/heads/{BRANCH}", check=False).returncode
        if there == 0:
            if git(out, "fetch", "-q", "origin", BRANCH, check=False).returncode:
                continue
            git(out, "reset", "-q", "--hard", "FETCH_HEAD")
        elif there != 2:   # 2 = the remote answered and has no such branch: this push starts it
            continue
        apply(out)
        (out / "README.md").write_text(README)
        git(out, "add", "-A")
        if git(out, "diff", "--cached", "--quiet", check=False).returncode:
            git(out, "commit", "-q", "-m", message)
        elif there == 0:
            return
        if git(out, "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", check=False).returncode == 0:
            return
    raise RuntimeError("publish failed after retries")


def save(a, apply, message):
    if a.publish:
        publish(a.out, apply, message)
    else:
        a.out.mkdir(parents=True, exist_ok=True)
        apply(a.out)
        (a.out / "README.md").write_text(README)


def cmd_lifts(a):
    now = dt.datetime.now(UTC).replace(second=0, microsecond=0)
    if not lifts_due(a.out, now, a.min_minutes):
        print(f"skip: looked under {a.min_minutes} minutes ago")
        return 0
    results = {}
    for resort in SOURCES:
        results[resort] = look(resort)
        time.sleep(1)
    save(a, lambda root: apply_lifts(root, results, now), f"Lifts and sensors {stamp(now)}")
    bad = {k: r["error"] for k, r in results.items() if r["error"]}
    print(f"lifts: {len(results) - len(bad)} of {len(results)} feeds saved")
    for k, e in bad.items():
        print(f"::warning::{k}: {e}")
    return 0          # hourly, so one changed feed would mail Aybars every hour: check_freshness.py names it twice a day instead


def cmd_wind(a):
    now = dt.datetime.now(UTC).replace(second=0, microsecond=0)
    todo = wanted(_read(a.out / "wind" / "hours.csv", HOUR_FIELDS), now, a.max_hours, a.since, a.until, a.every)
    print(f"wind: {len(todo)} hours to read" + (f", {stamp(todo[-1])} to {stamp(todo[0])}" if todo else ""))
    bad = 0
    with cf.ProcessPoolExecutor(WORKERS) as pool:
        for i in range(0, len(todo), CHUNK):
            part = todo[i:i + CHUNK]
            results = read_hours(part, pool)
            save(a, lambda root: apply_wind(root, results, now), f"Summit wind: {len(results)} hours read {stamp(now)}")
            for t, (status, rows, detail) in results.items():
                print(f"{stamp(t)} {status} {len(rows)} {detail}")
                if status == "missing":
                    print(f"::warning::{stamp(t)} is not in NOAA's archive ({detail})")
                bad += status == "failed"
            if len(results) < len(part):
                print("::warning::stopped early: NOAA's archive is not answering")
                break
    if bad:
        print(f"::warning::{bad} hours failed; the next run asks again")
    return 0          # NOAA keeps the files; check_freshness.py goes red when no new hour has come for 60 h


def cmd_cast(a):
    now = dt.datetime.now(UTC).replace(second=0, microsecond=0)
    for run in cast_wanted(_read(a.out / "cast" / "runs.csv", RUN_FIELDS), now):
        rows, bad = read_cast(run, cast_held(a.out, run))
        save(a, lambda root: apply_cast(root, run, rows, now), f"HRRRCast {stamp(run)}")
        print(f"cast {stamp(run)}: {len(rows)} new rows")
        if bad:
            print(f"::warning::HRRRCast {stamp(run)}: {len(bad)} files not read, asked for again while the run is under {CAST_KEEP_H} h old: "
                  + "; ".join(bad[:3]))
    return 0          # check_freshness.py goes red when the newest whole run is more than 60 h old


def hour_arg(s):
    """YYYY-MM-DD or YYYY-MM-DDTHH, UTC."""
    return dt.datetime.strptime(s, "%Y-%m-%dT%H" if "T" in s else "%Y-%m-%d").replace(tzinfo=UTC)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("due", "lifts", "wind", "cast"):
        p = sub.add_parser(name)
        p.add_argument("--out", required=True, type=pathlib.Path, help=f"checkout of the {BRANCH} branch")
        if name != "due":
            p.add_argument("--publish", action="store_true")
        if name == "lifts":
            p.add_argument("--min-minutes", type=float, default=0)
        if name == "wind":
            p.add_argument("--max-hours", type=positive, default=30)
            p.add_argument("--since", type=hour_arg)
            p.add_argument("--until", type=hour_arg, help="a date alone means its 00z hour")
            p.add_argument("--every", type=positive, default=1, help="take every Nth hour")
    a = ap.parse_args(argv)
    if a.cmd == "due":
        now = dt.datetime.now(UTC)
        print("wind=" + ("yes" if wind_due(a.out, now) else "no"))
        print("cast=" + ("yes" if cast_wanted(_read(a.out / "cast" / "runs.csv", RUN_FIELDS), now) else "no"))
        return 0
    if a.cmd == "wind" and a.since is None and (a.until or a.every > 1):
        ap.error("--until and --every need --since")
    return {"lifts": cmd_lifts, "wind": cmd_wind, "cast": cmd_cast}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
