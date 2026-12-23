"""Flat light for the web app: how much direct sun HRRR forecasts at each resort, hour by hour, for the ski days its run covers.

Used by app_days.py. Needs numpy and pygrib (through app_maps). Writes DIR/light.json; a run already held is not read again.

WHY DIRECT SUN. Flat light is the loss of the direct beam: under thick cloud the light comes from the whole sky and nothing casts a shadow
(Steenburgh, Mar 30 2025, wasatchweatherweenies.blogspot.com/2025/03/what-causes-flat-light.html). Cloud cover can't tell thick
cloud from thin: both read 100%. HRRR forecasts the beam (VBDSF, on a surface facing the sun) and the light from the rest of the sky (VDDSF, on
flat ground) apart.

THE RULE (fixed Dec 23 2026, before any forecast was set beside a measurement; two runs for Dec 22 and 23 had been looked at)
  an hour is FLAT   beam under 120 W/m2, the World Meteorological Organization's line for "the sun is shining"
             GOOD   beam of 120+ and at least half the light on flat ground is direct: beam x sin(sun's height) >= sky light
             SOFT   between the two
  the hours read are 9 am to 3 pm Mountain, seven of them. A day missing any has no reading, and the page keeps its cloud rule.
  the day    flat    four or more hours flat ("flat light all day" when all seven are, else "flat light most of the day")
             am      9, 10 and 11 am all flat but not the day: "flat light until about noon"
             pm      three or more of noon to 3 pm flat but not the day: "flat light after about noon"
             good    four or more hours good, and neither am nor pm: "good light"
             soft    anything else: "patchy light"
In app_days.tag() a `flat` day counts as flat light and a `good` day as enough sun; the NWS cloud does both jobs where there is no reading.
How it did against measured sunshine: research/light_check.py and the result noted there.
Limits: one model, one cell a resort; no trees, slope or aspect. A forecast of light, not of fog, though fog has no beam either.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402

MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
HRRR = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{d:%Y%m%d}/conus/hrrr.t{d:%H}z.wrfsfcf{f:02d}.grib2"
HOURS = range(9, 16)
SHINES, REACH, MAX_AGE = 120, 48, 14
ENOUGH = 4         # failed hours after which the rest of a run isn't tried: this runs in a step with five minutes, and an outage must not hold up a forecast
FIELDS = {"beam": ("VBDSF", "surface"), "sky": ("VDDSF", "surface")}
SAY = {"flat": "flat light most of the day", "am": "flat light until about noon", "pm": "flat light after about noon", "good": "good light", "soft": "patchy light"}


def sun(t, lat, lon):
    """Sine of the sun's height above the horizon (0 when it is down). Good to about half a degree."""
    d = (t - dt.datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 86400
    g = math.radians(357.529 + 0.98560028 * d)
    q = 280.459 + 0.98564736 * d
    ecl, tilt = math.radians(q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)), math.radians(23.439)
    dec, ra = math.asin(math.sin(tilt) * math.sin(ecl)), math.atan2(math.cos(tilt) * math.sin(ecl), math.cos(ecl))
    turn = math.radians((280.46062 + 360.98564737 * d + lon) % 360) - ra
    a = math.radians(lat)
    return max(0.0, math.sin(a) * math.sin(dec) + math.cos(a) * math.cos(dec) * math.cos(turn))


def hour(beam, sky, height):
    return "flat" if beam < SHINES else "good" if beam * height >= sky else "soft"


def day(hours):
    """(kind, words) of the seven hours' words, or None when any is missing."""
    if len(hours) != len(HOURS) or None in hours:
        return None
    flat, good = hours.count("flat"), hours.count("good")
    kind = ("flat" if flat >= 4 else "am" if hours[:3] == ["flat"] * 3 else "pm" if hours[3:].count("flat") >= 3 else "good" if good >= 4 else "soft")
    return kind, "flat light all day" if flat == len(HOURS) else SAY[kind]


def read(run, f, points, fields=FIELDS, url=HRRR):
    """{field: {point: value}} of one forecast hour, or None if NOAA hasn't posted it. fields: {name: (variable, level)}, or (variable, level, "total") for the sum
    since the run began. A sum is given as posted (snow is in meters, so a rounded one would lose inches), the rest to one decimal."""
    link = url.format(d=run, f=f)
    index = get(link + ".idx")
    if index is None:
        return None
    lines, out = [x.split(":") for x in index.decode().splitlines()], {}
    for name, (var, level, *total) in fields.items():
        span = (f"0-{f} hour acc fcst", f"0-{f / 24:g} day acc fcst") if total else (f"{f} hour fcst",)
        hit = [i for i, p in enumerate(lines) if p[3] == var and p[4] == level and p[5] in span and not "".join(p[6:]).strip()]
        if len(hit) != 1 or hit[0] + 1 >= len(lines):
            raise ValueError(f"{link}: {len(hit)} records of {var}")
        v, lat, lon, _ = am.grib(get(link, (int(lines[hit[0]][1]), int(lines[hit[0] + 1][1]) - 1)))
        out[name] = {c: round(float(v.flat[cell(lat, lon, c, p)]), 6 if total else 1) for c, p in points.items()}
    return out


def tried(run, f, points, failed):
    """read(), or None. failed: the hours that failed so far."""
    if len(failed) >= ENOUGH:
        return None
    try:
        return read(run, f, points)
    except Exception as e:  # noqa: BLE001
        failed.append(f)
        print(f"HRRR {am.iso(run)} f{f:02d}: {type(e).__name__}: {e}", file=sys.stderr)
        return None


CELLS = {}


def cell(lat, lon, code, p):
    k = lat.shape, code
    if k not in CELLS:
        CELLS[k] = am.nearest(lat, lon, p)
    return CELLS[k]


def wanted(now, days=3):
    """[(day, [UTC time of each hour])] from today."""
    first = now.astimezone(MT).date()
    return [(d, [dt.datetime(d.year, d.month, d.day, h, tzinfo=MT).astimezone(UTC) for h in HOURS]) for d in (first + dt.timedelta(k) for k in range(days))]


def get(url, span=None):
    """A server that takes a call and never answers costs about 45 seconds, not the four and a half minutes of am.get()'s own patience."""
    return am.get(url, span, tries=2, wait=20)


def newest(now):
    """The newest 00, 06, 12 or 18z run with every hour to 48 posted."""
    r = now.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    r -= dt.timedelta(hours=r.hour % 6)
    while now - r <= dt.timedelta(hours=MAX_AGE):
        if get(HRRR.format(d=r, f=REACH) + ".idx") is not None:
            return r
        r -= dt.timedelta(hours=6)
    raise RuntimeError(f"no whole HRRR run in the last {MAX_AGE} h")


def light(out, now, points=am.SITES):
    """{"run", "days": {site: {day: {"kind", "says", "hours": [word per hour], "run"}}}}, from DIR/light.json when it already holds all of the newest run.
    A day the newest run doesn't cover, or came back with a gap in, keeps the reading it had; a run with a gap ("gaps") is read again next time."""
    path = pathlib.Path(out) / "light.json"
    try:
        had = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        had = {}
    first = now.astimezone(MT).date().isoformat()
    kept = {c: {d: x for d, x in ((had.get("days") or {}).get(c) or {}).items() if d >= first} for c in points}
    try:
        run = newest(now)
    except Exception:  # noqa: BLE001
        if not any(kept.values()):
            raise
        return had | {"days": kept}          # NOAA didn't answer: the page names the run it shows
    if had.get("run") == am.iso(run) and not had.get("gaps"):
        return had
    days = [(d, ts) for d, ts in wanted(now) if ts[0] > run and ts[-1] <= run + dt.timedelta(hours=REACH)]
    steps = sorted({t for _, ts in days for t in ts})
    failed = []
    with cf.ThreadPoolExecutor(4) as pool:
        got = dict(zip(steps, pool.map(lambda t: tried(run, int((t - run).total_seconds() // 3600), points, failed), steps)))
    new = {"run": am.iso(run), "gaps": sum(x is None for x in got.values()), "days": kept}
    for c, p in points.items():
        for d, ts in days:
            words = [got[t] and hour(got[t]["beam"][c], got[t]["sky"][c], sun(t, p["lat"], p["lon"])) for t in ts]
            if kind := day(words):
                kept[c][d.isoformat()] = {"kind": kind[0], "says": kind[1], "hours": words, "run": new["run"]}
    path.write_text(json.dumps(new, separators=(",", ":")), encoding="utf-8")
    return new
