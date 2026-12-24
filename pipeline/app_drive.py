#!/usr/bin/env python3
"""Snow along the drive from Denver to Winter Park, Copper and A-Basin, up early and home from noon, for the web app's GO-day page.

  app_drive.py --out DIR [--now 2026-12-22T10:55Z]      writes DIR/drive.json. app_data.py calls drive() at every hourly build.
Needs numpy and pygrib (through app_maps). A run already held is not read again; the pavement sensors are asked every time.

THE DAY is today until 4 pm Mountain, then tomorrow: the forecast covers 5 am to 6 pm.
FORECAST  One value an hour at each road spot. Snow in the hour ending at the time shown is NBM's until 9 am and HRRR's after (why: below); temperature, gust and
          visibility are HRRR's. Runs used: 00/06/12/18z and the ones that start at 2 and 3 am Mountain (NBM: 2 am), so that the 4 am check has a fresh one; the
          newest that NOAA has posted through the last hour needed. An hour needs the three hours up to it from the same run (below); hours a newer run can't
          give that for stay as an earlier run had them. Without NBM, HRRR's snow stands in and "problems" says so.
MEASURED  Colorado DOT's own pavement sensors, through Iowa State's public archive (no key): Dry, Moist, Wet, Snow, Ice or Frost. The state most often read in
          the last hour of readings. Readings reach the archive up to an hour or two late, so "at" is part of the answer; one over MAX_AGE hours old counts as none.
          The archive's names for the sensors numbered 069 to 191 are out of date; the places here are by their coordinates, which match the National Weather
          Service's current list. No sensor sits on Berthoud Pass, Loveland Pass, at Winter Park, or past Silverthorne on US-6. There the nearest one is asked
          ("near"): snow there counts here too, a dry road there says nothing.
          Closures, chain law and traffic are not here: COtrip has them, and reading it needs a key we don't have.

WHAT THE ROAD IS LIKE when you pass ("road")
  snow     SNOWY inches or more forecast in the three hours up to then, at COLD F or colder; or, on the way up only, the sensor said Snow, Ice or Frost within CARRY hours
  maybe    a little snow (SOME inches in three hours, or any falling in freezing air), or a sensor that said Snow, Ice or Frost longer ago (on the way home, at all), or going up damp and freezing
  unknown  the early drive, no snow forecast, and no fresh sensor at the spot itself. The forecasts alone miss most snowy roads before 8 am: the snow is already down
  clear    none of these. It means wet or dry, never "good"
HOW IT DID  research/drive_check.py, against Snow, Ice or Frost on the pavement at 11 sensors, from the 2 am runs. The numbers and the choices (NBM or the sensor on the
way up, HRRR alone on the way home) came from Dec 8 to 23 2026 and were then tested on Nov 10 to Dec 7, 11 of those 28 days with a snowy road. Going up (5 to 8 am) it
caught 87% of the snowy hours, and 1 in 4 of the hours it called snowy were not; NBM alone caught 47%, HRRR alone 30%. Going home (noon to 3 pm) it caught 88%, but
nearly half of the hours it called snowy were not: plows and sun. So the words say "likely" for the way up and "possible" for the way home.
Untested: Berthoud Pass, Loveland Pass and every other spot without its own sensor, "maybe", and a drive read the evening before.
"falling" is the snow in the hour: none under 0.02", light, steady from 0.3", heavy from 1". Light snow in Denver can be missed: on the way up NBM caught 16 of 18
snowy airport hours in the first four weeks and 6 of 13 in the last two. So "none forecast" is not "none".
TIMES are dry-road estimates from Denver, by the mile posts; in snow every one is later. Leaving at 5:15 is SCAN-EARLY.md's; heading home at noon is the weekday habit.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import blend_archive_fetch as baf  # noqa: E402
import shortrange_save as srs  # noqa: E402

MT, UTC, H = al.MT, dt.timezone.utc, dt.timedelta(hours=1)
FIRST, SWITCH, LAST = 6, 9, 18      # the hours ending 6 am to 6 pm; NBM's snow through the one ending 9 am
SNOWY, SOME, COLD, CARRY, MAX_AGE = 0.3, 0.1, 33, 5, 3
WAIT = 1.5
SURE = {"up": "Tested on 28 mornings, 11 with a snowy road: caught 87% of the snowy hours; 1 in 4 it called snowy were not.",
        "home": "Tested on 28 days, 11 with a snowy road: caught 88% of the snowy hours; nearly half it called snowy were not."}
UP, HOME = dt.time(5, 15), dt.time(12)
SLICK, DAMP = ("Snow", "Ice", "Frost"), ("Wet", "Moist")
# name, road, where, height in feet, the pavement sensor, and where that is when it is not at the spot itself
SPOTS = {
    "denver": ("Denver", "I-70", 39.7830, -105.0061, 5230, "CO220", None),
    "golden": ("Golden", "I-70", 39.7125, -105.1948, 6170, "CO008", None),
    "idaho": ("Idaho Springs", "I-70", 39.7434, -105.5323, 7620, "CO190", None),
    "empire": ("the Empire turnoff", "I-70", 39.7571, -105.6571, 8280, "CO191", None),
    "georgetown": ("Georgetown", "I-70", 39.7040, -105.7041, 8780, "CO164", None),
    "herman": ("Herman Gulch", "I-70", 39.7018, -105.8615, 10400, "CO124", None),
    "tunnel": ("the climb west of the tunnel", "I-70", 39.6741, -105.9659, 10590, "CO157", None),
    "silverthorne": ("Silverthorne", "I-70", 39.6245, -106.0559, 9020, "CO069", None),
    "frisco": ("Frisco", "I-70", 39.5632, -106.1296, 9280, "CO155", None),
    "copper": ("Copper", "I-70", 39.5150, -106.1455, 9680, "CO154", None),
    "berthoud": ("Berthoud Pass", "US-40", 39.7984, -105.7769, 11310, "CO124", "Herman Gulch"),
    "winterpark": ("Winter Park", "US-40", 39.8868, -105.7625, 9000, "CO139", "Fraser Flats"),
    "loveland": ("Loveland Pass", "US-6", 39.6636, -105.8790, 11990, "CO125", "the foot of the pass"),
    "keystone": ("Keystone", "US-6", 39.6050, -105.9550, 9280, "CO069", "Silverthorne"),
    "abasin": ("A-Basin", "US-6", 39.6425, -105.8720, 10780, "CO125", "the far foot of Loveland Pass")}
START = [("denver", 0), ("golden", 13), ("idaho", 33), ("empire", 40)]        # minutes from Denver on a dry road
WEST = START + [("georgetown", 44), ("herman", 53)]
TRIPS = {
    "CABTP": ("Winter Park", "over Berthoud Pass", START + [("berthoud", 63), ("winterpark", 82)]),
    "CO070": ("Copper", "through the tunnel", WEST + [("tunnel", 60), ("silverthorne", 67), ("frisco", 73), ("copper", 78)]),
    "SCEC2": ("A-Basin", "over Loveland Pass", WEST + [("loveland", 67), ("abasin", 76)]),
    "SCEC2-tunnel": ("A-Basin", "through the tunnel and Keystone, when Loveland Pass is closed", WEST + [("tunnel", 60), ("silverthorne", 67), ("keystone", 80), ("abasin", 92)])}
FIELDS = {"snow": ("ASNOW", "surface", "total"), "temp": ("TMP", "2 m above ground"), "gust": ("GUST", "surface"), "vis": ("VIS", "surface")}
# "road": app_light.py remembers a point's grid cell by its name, and app_wind.py has a "copper" on the summit
POINTS = {"road " + k: {"lat": v[2], "lon": v[3]} for k, v in SPOTS.items()}
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/"
SENSORS = "https://mesonet.agron.iastate.edu/cgi-bin/request/rwis.py?"


# ------------------------------------------------------------------ the forecast
def the_day(now):
    t = now.astimezone(MT)
    return t.date() + dt.timedelta(t.hour >= 16)


def at(day, clock):
    return dt.datetime.combine(day, clock, MT).astimezone(UTC)


def newest(model, now, last, wait=0):
    """The newest run in use that NOAA has posted through `last`, or None. wait: hours a run is taken to need, for a past moment."""
    r = (now.astimezone(UTC) - wait * H).replace(minute=0, second=0, microsecond=0)
    for _ in range(al.MAX_AGE + 1):
        lead, whole = (last - r) // H, r.hour % 6 == 0
        if (whole or r.astimezone(MT).hour in ((2, 3) if model == "HRRR" else (2,))) and 3 <= lead <= (al.REACH if whole or model == "NBM" else 18):
            url = al.HRRR.format(d=r, f=lead) if model == "HRRR" else NBM + baf.file_path(r.date(), f"{r:%H}", "core", lead)
            if al.get(url + ".idx") is not None:
                return r
        r -= H
    return None


def hour(k, x, before, early):
    """One hour at one spot. before, early: the run totals one and three hours before it ({} at the run's start)."""
    k = "road " + k
    inches = lambda a: max(0.0, x["snow"][k] - (a["snow"][k] if a else 0)) * 39.3701  # noqa: E731
    return {"snow": round(inches(before), 2), "last3": round(inches(early), 2), "temp": round((x["temp"][k] - 273.15) * 1.8 + 32),
            "gust": round(x["gust"][k] * 2.23694), "vis": round(x["vis"][k] / 1609.34, 1)}


def hrrr(run, times):
    """{time: {spot: hour()}} for the times whose three hours lie inside the run. One that can't be read is left out."""
    leads = {t: (t - run) // H for t in times if t - run >= 3 * H}
    need, failed = sorted({n - b for n in leads.values() for b in (0, 1, 3)} - {0}), []

    def one(f):
        if len(failed) >= al.ENOUGH:
            return None
        try:
            if (x := al.read(run, f, POINTS, FIELDS)) is None:
                raise OSError("not posted")
            return x
        except Exception as e:  # noqa: BLE001
            failed.append(f)
            print(f"HRRR on the road {am.iso(run)} f{f:02d}: {type(e).__name__}: {e}", file=sys.stderr)
    with cf.ThreadPoolExecutor(6) as pool:
        got = dict(zip(need, pool.map(one, need)))
    got[0] = {}
    return {am.iso(t): {"run": am.iso(run), "spots": {k: hour(k, got[n], got[n - 1], got[n - 3]) for k in SPOTS}}
            for t, n in leads.items() if None not in (got[n], got[n - 1], got[n - 3])}


def client():
    """NBM's reader with less patience than its own: a server that never answers costs about a minute and a half, inside the build's five."""
    return baf.Client(threads=6, retries=2, opener=lambda req: urllib.request.urlopen(req, timeout=20).read())


def nbm(run, times):
    """{time: {"run", "spots": {spot: {"snow", "last3"}}}}, as hrrr(). NBM stores each hour's snow by itself."""
    pts = [{"code": k, **POINTS["road " + k]} for k in SPOTS]
    leads = {t: (t - run) // H for t in times if t - run >= 3 * H}
    need = sorted({n - b for n in leads.values() for b in (0, 1, 2)})
    got, notes = srs.nbm_hours(client(), baf.Grid(pts), run.replace(tzinfo=None), [(n - 1, n) for n in need])
    if notes:
        print("NBM on the road: " + "; ".join(notes)[:300], file=sys.stderr)
    each = lambda n, k: got.get((n - 1, n), {}).get(k)  # noqa: E731
    return {am.iso(t): {"run": am.iso(run), "spots": {k: {"snow": round(each(n, k), 2), "last3": round(sum(each(n - b, k) for b in (0, 1, 2)), 2)} for k in SPOTS}}
            for t, n in leads.items() if all(each(n - b, k) is not None for b in (0, 1, 2) for k in SPOTS)}


def bring(model, read, held, times, now, wait):
    """(the hours held with a newer run's laid over them, what went wrong or None). A whole run is read once, one with a gap again."""
    try:
        run = newest(model, now, times[-1], wait)
        if run is None:
            raise RuntimeError("no run reaches far enough")
        todo = [t for t in times if t - run >= 3 * H and held.get(am.iso(t), {"run": ""})["run"] < am.iso(run)]
        new = read(run, todo) if todo else {}
        return held | new, f"{len(todo) - len(new)} hours of {model}'s {run:%H}z run could not be read" if len(new) < len(todo) else None
    except Exception as e:  # noqa: BLE001
        return held, f"{model} not read: {type(e).__name__}: {e}"[:200]


def together(h, n):
    """The hours the page uses: HRRR's, with NBM's snow through SWITCH."""
    return {t: {"run": x["run"], "snowFrom": "NBM" if t in n else "HRRR", "snowRun": n[t]["run"] if t in n else x["run"],
                "spots": {k: v | n[t]["spots"][k] if t in n else v for k, v in x["spots"].items()}} for t, x in sorted(h.items())}


# ------------------------------------------------------------------ the pavement
def ask(now):
    codes = sorted({v[5] for v in SPOTS.values() if v[5]})
    q = [("network", "CO_RWIS"), ("sts", f"{now - (MAX_AGE + 1) * H:%Y-%m-%dT%H:%MZ}"), ("ets", f"{now:%Y-%m-%dT%H:%MZ}"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"),
         ("vars", "tfs0_text")] + [("stations", c) for c in codes]
    req = urllib.request.Request(SENSORS + urllib.parse.urlencode(q), headers={"User-Agent": "road-snow-script/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def pavement(text, now):
    """{sensor: {"state", "at"}}: the state most often read in the hour up to its newest reading (the newest on a tie). Sensors with nothing recent are absent."""
    if not text.startswith("station,obtime,"):
        raise ValueError("not the table expected")
    rows = {}
    for r in csv.DictReader(io.StringIO(text)):
        t = dt.datetime.strptime(r["obtime"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
        if r["tfs0_text"] in SLICK + DAMP + ("Dry",) and now - MAX_AGE * H <= t <= now:
            rows.setdefault(r["station"], []).append((t, r["tfs0_text"]))
    out = {}
    for code, x in rows.items():
        last = max(x)[0]
        states = [s for t, s in sorted(x, reverse=True) if t > last - H]
        out[code] = {"state": max(states, key=states.count), "at": am.iso(last)}
    return out


# ------------------------------------------------------------------ a trip
def falling(snow):
    return "none" if snow < 0.02 else "light" if snow < 0.3 else "steady" if snow < 1 else "heavy"


def road(x, sensor, near, passed, up):
    """How the road is likely to be (header). x: hour() or None; sensor: a pavement() reading or None, which on the way home can only make it "maybe"; near: it is not at the spot itself; passed: when."""
    fresh = up and sensor and passed - dt.datetime.fromisoformat(sensor["at"].replace("Z", "+00:00")) <= CARRY * H
    slick = sensor and sensor["state"] in SLICK
    if x and x["last3"] >= SNOWY and x["temp"] <= COLD or fresh and slick:
        return "snow"
    if x and (x["last3"] >= SOME or falling(x["snow"]) != "none" and x["temp"] <= 32) or slick or fresh and x and sensor["state"] in DAMP and x["temp"] <= 32:
        return "maybe"
    return "unknown" if not x or up and (not fresh or near) else "clear"


def clock(t):
    x = t.astimezone(MT)
    return f"{x.hour % 12 or 12}:{x:%M}"


def spread(names, places):
    """Where along a trip, in words, from Denver up."""
    a, b = names[0], names[-1]
    if len(names) == 1:
        return f"at {a}"
    where = "all the way from Denver" if names == places else f"from {a} up" if b == places[-1] else f"from {a} to {b}"
    return where if names == places[places.index(a):places.index(b) + 1] else "in places " + where


def says(spots, places, up, early):
    """Two or three plain sentences on a trip. Missing hours are said, never read as no snow. early: too long before the drive for a sensor reading to count."""
    if any(s["falling"] is None for s in spots):
        return "The forecast for part of this drive could not be read."
    by = {s["name"]: s for s in spots}
    on, some, blind = ([n for n in places if by[n]["road"] == k] for k in ("snow", "maybe", "unknown"))
    if on:                                   # a slick spot inside the snowy stretch adds nothing
        some = [n for n in some if not places.index(on[0]) < places.index(n) < places.index(on[-1])]
    out = [f"Snow on the road {'likely' if up else 'possible'} {spread(on, places)}."] if on else []
    if some:
        out.append(f"Maybe slick {spread(some, places)}.")
    if up and not any(s["fresh"] for s in spots):
        out.append("Too early for the pavement sensors to say what the road will be like." if early else "The pavement sensors could not be read, so the road may be worse than this.")
    else:
        for own, why in ((False, "no road sensor there"), (True, "no recent reading from the road sensor")):
            if some := [n for n in blind if by[n]["own"] == own]:
                out.append(f"Not known {spread(some, places)}: {why}.")
    if not out:
        out.append("No snow on the road expected.")
    top = max(spots, key=lambda s: s["snow"])
    out.append("No snow forecast to be falling as you pass." if top["falling"] == "none" else f"Light snow falling, most at {top['name']}." if top["falling"] == "light" else
               f"Falling hardest at {top['name']}, about {top['snow']:.1f}\" an hour.")
    return " ".join(out)


def trip(route, leave, up, hours, sensors, now):
    total, spots = route[-1][1], []
    for k, m in route if up else route[::-1]:
        t = leave + dt.timedelta(minutes=m if up else total - m)
        end = t.astimezone(UTC).replace(minute=0, second=0, microsecond=0) + H          # the hour it falls in, by its end
        x = (hours.get(am.iso(end)) or {"spots": {}})["spots"].get(k)
        read = sensors.get(SPOTS[k][5])
        spots.append({"spot": k, "name": SPOTS[k][0], "at": am.iso(t), "clock": clock(t), "snow": x and x["snow"], "last3": x and x["last3"], "temp": x and x["temp"], "gust": x and x["gust"],
                      "vis": x and x["vis"], "falling": x and falling(x["snow"]), "road": road(x, read, SPOTS[k][6], t, up),
                      "own": SPOTS[k][6] is None, "fresh": bool(read) and t - dt.datetime.fromisoformat(read["at"].replace("Z", "+00:00")) <= CARRY * H})
    return {"leave": am.iso(leave), "leaveClock": clock(leave), "arrive": am.iso(leave + dt.timedelta(minutes=total)), "spots": spots, "says": says(spots, [SPOTS[k][0] for k, _ in route], up, leave - now > (CARRY - 1) * H)}


def denver(hours, day):
    """Is it snowing down to Denver? "stretches": the hours with snow forecast, 5 am to 6 pm, as [from, to] on the 24-hour clock."""
    got = [(t, hours.get(am.iso(at(day, dt.time(t))))) for t in range(FIRST, LAST + 1)]
    if any(x is None for _, x in got):
        return {"stretches": None, "inches": None, "says": "The forecast for Denver could not be read in full."}
    runs = []
    for t, x in got:
        if falling(x["spots"]["denver"]["snow"]) != "none":
            if runs and runs[-1][1] == t - 1:
                runs[-1][1] = t
            else:
                runs.append([t - 1, t])
    inches = round(sum(x["spots"]["denver"]["snow"] for _, x in got), 1)
    word = lambda h: "noon" if h == 12 else f"{h % 12} {'am' if h < 12 else 'pm'}"  # noqa: E731
    return {"stretches": runs, "inches": inches, "says": "No snow forecast in Denver from 5 am to 6 pm." if not runs else
            f"Snow in Denver {' and '.join(f'{word(a)} to {word(b)}' for a, b in runs)}, " + (f"about {inches:.1f}\" in all." if inches >= 0.1 else "a trace.")}


def drive(out, now, sensors=ask, wait=0):
    """drive.json: see the header. Raises when there is no HRRR hour, new or held."""
    path, day = pathlib.Path(out) / "drive.json", the_day(now)
    try:
        had = json.loads(path.read_text(encoding="utf-8"))
        held = had["held"] if had["day"] == day.isoformat() else {}
        if not held:
            path.unlink()                    # another day's drive must not stay up if today's can't be made
    except (OSError, ValueError, KeyError):
        held = {}
    times = [at(day, dt.time(h)) for h in range(FIRST, LAST + 1)]
    h, bad = bring("HRRR", hrrr, held.get("hrrr", {}), times, now, wait)
    n, worse = bring("NBM", nbm, held.get("nbm", {}), times[:SWITCH - FIRST + 1], now, wait)
    if not h:
        raise RuntimeError(bad or "no HRRR hour")
    hours, problems = together(h, n), [x for x in (bad, worse) if x]
    try:
        read = pavement(sensors(now), now)
        if not read:
            problems.append(f"no pavement reading from the last {MAX_AGE} hours")
    except Exception as e:  # noqa: BLE001
        read = {}
        problems.append(f"pavement sensors not read: {type(e).__name__}: {e}"[:200])
    trips = {}
    for k, (name, via, route) in TRIPS.items():
        trips[k] = {"resort": name, "via": via, "up": trip(route, at(day, UP), True, hours, read, now), "home": trip(route, at(day, HOME), False, hours, read, now)}
    gone = ["NBM's snow"] * any(x["snowFrom"] != "NBM" for x in list(hours.values())[:SWITCH - FIRST + 1]) + ["a fresh reading from the pavement sensors"] * (not any(x["fresh"] for t in trips.values() for x in t["up"]["spots"]))
    sure = SURE | ({"up": f"Less sure than usual, without {' and '.join(gone)}: forecasts alone miss most snowy roads this early."} if gone else {})
    made = {"made": am.iso(now), "day": day.isoformat(), "run": max((x["run"] for x in hours.values()), default=None), "source": "NOAA NBM and HRRR; Colorado DOT pavement sensors through Iowa State University",
            "status": ["COtrip", "https://www.cotrip.org"], "sure": sure, "denver": denver(hours, day), "trips": trips,
            "spots": {k: {"name": v[0], "road": v[1], "lat": v[2], "lon": v[3], "ft": v[4], "now": v[5] and read.get(v[5]) and read[v[5]] | {"near": v[6]}} for k, v in SPOTS.items()},
            "hours": hours, "held": {"hrrr": h, "nbm": n}, "problems": problems}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(made, separators=(",", ":")), encoding="utf-8")
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--now", help="UTC, to rebuild a past hour: runs are then taken as posted WAIT hours after they start")
    a = ap.parse_args(argv)
    d = drive(a.out, dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")), wait=WAIT) if a.now else drive(a.out, dt.datetime.now(UTC))
    print(d["day"], "run", d["run"], "|", d["denver"]["says"], "|", *(d["problems"] or ["no problems"]))
    for t in d["trips"].values():
        for way in ("up", "home"):
            print(f"{t['resort']} {t['via']}, {way} {t[way]['leaveClock']}: {t[way]['says']}")
            print("   " + "; ".join(f"{s['clock']} {s['name']} {s['road']}/{s['falling']} {s['snow']}" for s in t[way]["spots"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
