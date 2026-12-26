#!/usr/bin/env python3
"""Snow along the drive from Denver to Winter Park, Copper and A-Basin, up early and home from noon, for the web app's GO-day page.

  app_drive.py --out DIR [--now 2026-12-22T10:55Z]      writes DIR/drive.json. app_data.py calls drive() at every hourly build.
Needs numpy and pygrib (through app_maps). A run already held is not read again; the pavement sensors are asked every time.

THE DAY is today until 4 pm Mountain, then tomorrow: the forecast covers 4 am to 6 pm.
FORECAST  One value an hour at each road spot. Snow in the hour ending at the time shown is NBM's until 9 am and HRRR's after (why: below); temperature, gust and
          visibility are HRRR's; "lo" and "hi" are the lower and higher of the two models. Runs used: 00/06/12/18z and the ones that start at 2 and 3 am Mountain (NBM: 2 am), so that the 4 am check has a fresh one; the
          newest that NOAA has posted through the last hour needed. An hour needs the three hours up to it from the same run (below); hours a newer run can't
          give that for stay as an earlier run had them. Without NBM, HRRR's snow stands in and "problems" says so.
MEASURED  Colorado DOT's own pavement sensors, through Iowa State's public archive (no key): Dry, Moist, Wet, Snow, Ice or Frost, and the pavement's temperature. The state most often read in
          the last hour of readings. Readings reach the archive up to an hour or two late, so "at" is part of the answer; one over MAX_AGE hours old counts as none.
          The archive's names for the sensors numbered 069 to 191 are out of date; the places here are by their coordinates, which match the National Weather
          Service's current list. No sensor sits on Berthoud Pass, Loveland Pass, at Floyd Hill, the Eisenhower Tunnel itself, Winter Park, Keystone or A-Basin. Those are ESTIMATED from the
          two sensors either side ("beside") and the spot's own forecast, and marked "estimated"; "now" is then the first of the two that reads.
LOOKED AT Colorado's road reports and road cameras, from live/road-now.json (road_now.py: read in the browser on Aybars's PC; SCAN-EARLY.md step 4). Where
          there is one it stands in for the sensors ("look"; of several, the worst), and the forecast is laid on top: more snow on the way still raises it. A sensor there or beside it that has
          turned snowy since is believed over it. Snow or icy spots the state still lists count for LISTED hours after its time stamp, wet and dry for CARRY; none once the list itself is CARRY old.
SNOWING   Whether snow is falling now at the seven airports around Denver, as they report it ("air").

WHAT THE ROAD IS LIKE when you pass ("road"). Falling snow alone doesn't say: on cold pavement it mostly stays, above freezing it mostly melts. SNOWY is 0.3" and SOME 0.1" forecast in the three hours up to then, in air at COLD F or below; a reading counts for CARRY hours, and on the way up only.
  up    snow     the sensor says Snow, Ice or Frost, and SOME is forecast or its pavement is at HARD F or colder; or SNOWY is forecast on pavement that cold
        maybe    either of those two without the rest; or SOME on pavement that cold, or where no reading counts
        wet      the sensor says Wet or Moist, or SOME is forecast
        unknown  no snow forecast, and no reading that counts: early on, the snow can be down already
  up, estimated  (Aybars: snowy road below a pass likely means a snowy pass, and a colder pass can hold snow where the interstate is only wet)
        snow     both sensors say Snow, Ice or Frost; or one does, and SOME is forecast at the spot; or one says Wet or Moist, and SNOWY is forecast there
        maybe    one of the two is snowy, or SOME is forecast
        wet      either is damp        clear  both dry        unknown  one of the two has no reading that counts, and nothing above applies
  up, looked at  snow (covered) or spots (icy or snow-packed spots, slush) as seen; "spots", "wet" and "clear" go to snow or maybe if the forecast alone would
  up, Denver and Golden  maybe, not wet or clear, when an airport reported snow in the last hour, either model has TRACE in the three hours, and the air is at COLD F or below
  home  snow     both models have BOTH inches or more in the three hours, in air at FROZEN F or colder
        maybe    HRRR has SNOWY
        wet      either has SOME
        unknown  none of these, but NBM is missing: HRRR alone misses too much to call a road clear
  home, second look   where the spot's own sensor has read since LATE that morning, and both models are there; "average" is the two models' over the three hours
        one step down (snow to maybe, maybe to wet) if the sensor isn't snowy and the average is under MUCH: a road kept clear all morning mostly stays so
        maybe, not wet or clear, if it is snowy on pavement at CHILL F or colder and the average is LITTLE or more; under LITTLE, wet and not clear: "dry" is no word for a road with snow on it
  clear  none of these: the road is likely dry. Never "good"
HOW IT DID  research/drive_check.py runs this very function against the pavement at 11 sensors, from the 2 am runs and a reading of about 3 am. The numbers were set on Dec 2025
to Mar 2026 and Nov 10 to Dec 23 2026, then tested on Dec 5 2024 to Feb 28 2025, 50 of 86 days with a snowy road. What the pavement was:
                          snow or ice   wet    dry      share of all snowy hours
  up    snow                 83%        14%     3%         93%
        maybe                44%        34%    22%          5%
        wet                   2%        80%    18%          1%
        clear                 1%         4%    95%          1%
  home  snow                 75%        21%     4%         24%
        maybe                29%        46%    25%         30%
        wet                  16%        42%    42%         32%
        clear                 1%        20%    79%         13%
So going home is much less sure at 4 am. A SECOND LOOK is better (research/PLAN.md section 28: tuned on 225 days, then read once on Dec 2023 to Feb 2024, 16 of 70 days with a snowy road
at home time), with the sensors as a build at 11:30 has them. On those 70 days, in brackets without the second look:
  home  snow              81% (68%)     15%     4%         43% (43%)
        maybe             52% (25%)     36%    12%         36% (21%)
        wet                4% (14%)     55%    41%          7% (22%)
        clear              1%           26%    73%         14%
(Counted before Dec 26 2026, when a snowy sensor on cold pavement under LITTLE was still "clear"; it is "wet" now.)
Untested: a build between 4 and 11:30 am, readings later than 10:30, and the spots with no sensor, which keep the 4 am rule.
ESTIMATED spots were tested by hiding a sensor and estimating it from its neighbors: Vail Pass, Herman Gulch, the climb west of the tunnel and US-6's foot of Loveland Pass (no
readings there in the test winter), and four lower spots. Same days, rule fixed first; in brackets, what the hidden sensor itself would have given:
                          snow or ice   wet    dry      share of all snowy hours
  high  snow              72% (75%)      8%    21%         75% (97%)
        maybe             35%  (9%)     35%    30%         24%  (1%)
        wet or clear     0.6%  (1%)     14%    86%          1%  (2%)
  lower snow              72% (79%)     23%     5%         79% (88%)
Vail Pass alone was poor (40%, its pavement often dry in snow); the other two were 97% and 88%. How much colder the pass was added nothing once its own forecast was in: that forecast carries
the cold. Untested: the spots themselves (nothing measures them), 4 am, and a drive read the evening before.
DEC 22 2026, Aybars's drive: snow falling and the road variable to snow-covered from downtown Denver to Copper. The first version said "dry" in Denver, wrongly: its sensor was dry until 5:17 and
snowy from 5:28, and the models had 0.04" an hour. Snow had begun at the Denver airport at 3:53 and at Fort Collins at 3:30. Hence SNOWING, and the rule for Denver. That rule was made for that day:
over the two winters it turned 22 hours from wet or clear to maybe, 4 of them snowy (3 on Dec 22), 8 wet, 10 dry; without it 6 snowy hours in Denver and Golden were called wet or clear.
"falling" is the snow in the hour: none under 0.02", light, steady from 0.3", heavy from 1". Light snow in Denver is missed about
as often as it is caught: NBM had 44 of 100 snowy airport hours on the way up in the test. So "none forecast" is not "none".
TIMES are dry-road estimates from Denver, by the mile posts; in snow every one is later. Leaving at 5:15 is SCAN-EARLY.md's; heading home at noon is the weekday habit.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import blend_archive_fetch as baf  # noqa: E402
import road_now as rn  # noqa: E402
import shortrange_save as srs  # noqa: E402

MT, UTC, H = al.MT, dt.timezone.utc, dt.timedelta(hours=1)
FIRST, SWITCH, LAST = 5, 9, 18      # the hours ending 5 am to 6 pm; NBM's snow through the one ending 9 am
SNOWY, SOME, BOTH, COLD, HARD, FROZEN, CARRY, MAX_AGE, TRACE, LISTED = 0.3, 0.1, 0.5, 33, 28, 25, 5, 3, 0.02, 12
LATE, MUCH, LITTLE, CHILL = dt.time(9, 30), 1.0, 0.05, 25      # the second look at the drive home
WAIT = 1.5
SURE = {"up": "Tested on 86 winter days. Where it says likely, the pavement was snowy or icy 83% of the time, wet 14% and dry 3%. Possible: snowy 44%. The two together caught 98% of the snowy hours.",
        "home": "Tested on 86 winter days. Where it says likely, the pavement was snowy or icy 75% of the time, wet 21% and dry 4%. Possible: snowy 29%. The two together caught only 54% of the snowy hours.",
        "again": "Uses the pavement sensors' readings since 9:30 this morning. Tested on 70 winter days it had not seen, with readings of about 10 am: where it says likely, the pavement was snowy or icy 81% of the time. Possible: snowy 52%. The two together caught 79% of the snowy hours. "
                 "Spots without a sensor or a reading go by the forecast alone, which is less sure.",
        "estimated": "No sensor sits here. Estimated from the two either side and the forecast. Tested by hiding high sensors for a winter: where it said likely, the road was snowy or icy 72% of the time, "
                     "against 75% with the sensor itself. Where it said wet or dry, 1% was snowy. The spots themselves can't be checked, and one of the high sensors (Vail Pass) was right only 40% of the time."}
UP, HOME = dt.time(5, 15), dt.time(12)
SLICK, DAMP = ("Snow", "Ice", "Frost"), ("Wet", "Moist")
# name, road, where, height in feet, and the pavement sensors: its own (None), or the two either side with where they are
SPOTS = {
    "denver": ("Denver", "I-70", 39.7830, -105.0061, 5230, {"CO220": None}),
    "golden": ("Golden", "I-70", 39.7125, -105.1948, 6170, {"CO008": None}),
    "floyd": ("Floyd Hill", "I-70", 39.7209, -105.4101, 7880, {"CO190": "Idaho Springs", "CO008": "Golden"}),
    "idaho": ("Idaho Springs", "I-70", 39.7434, -105.5323, 7620, {"CO190": None}),
    "empire": ("the Empire turnoff", "I-70", 39.7571, -105.6571, 8280, {"CO191": None}),
    "georgetown": ("Georgetown", "I-70", 39.7040, -105.7041, 8780, {"CO164": None}),
    "herman": ("Herman Gulch", "I-70", 39.7018, -105.8615, 10400, {"CO124": None}),
    "tunnel": ("the climb west of the tunnel", "I-70", 39.6741, -105.9659, 10590, {"CO157": None}),
    "eisenhower": ("Eisenhower Tunnel", "I-70", 39.6790, -105.9200, 11050, {"CO157": "1.7 miles west of the tunnel", "CO124": "Herman Gulch"}),
    "silverthorne": ("Silverthorne", "I-70", 39.6245, -106.0559, 9020, {"CO069": None}),
    "frisco": ("Frisco", "I-70", 39.5632, -106.1296, 9280, {"CO155": None}),
    "copper": ("Copper", "I-70", 39.5150, -106.1455, 9680, {"CO154": None}),
    "berthoud": ("Berthoud Pass", "US-40", 39.7984, -105.7769, 11310, {"CO191": "the Empire turnoff", "CO124": "Herman Gulch"}),
    "winterpark": ("Winter Park", "US-40", 39.8868, -105.7625, 9000, {"CO139": "Fraser Flats", "CO191": "the Empire turnoff"}),
    "loveland": ("Loveland Pass", "US-6", 39.6636, -105.8790, 11990, {"CO125": "the foot of the pass", "CO157": "west of the Eisenhower Tunnel"}),
    "keystone": ("Keystone", "US-6", 39.6050, -105.9550, 9280, {"CO069": "Silverthorne", "CO125": "the far foot of Loveland Pass"}),
    "abasin": ("A-Basin", "US-6", 39.6425, -105.8720, 10780, {"CO125": "the far foot of Loveland Pass", "CO157": "west of the Eisenhower Tunnel"})}
OWN = {k for k, v in SPOTS.items() if None in v[5].values()}
TABLE = {"denver": 0, "floyd": 26, "berthoud": 63, "eisenhower": 57}      # the page's hour-by-hour table: 4 to 8 am, then noon to 3 pm in one. Minutes from Denver
START = [("denver", 0), ("golden", 13), ("floyd", 26), ("idaho", 33), ("empire", 40)]        # minutes from Denver on a dry road
WEST = START + [("georgetown", 44), ("herman", 53)]
TRIPS = {
    "CABTP": ("Winter Park", "over Berthoud Pass", START + [("berthoud", 63), ("winterpark", 82)]),
    "CO070": ("Copper", "through the tunnel", WEST + [("tunnel", 60), ("silverthorne", 67), ("frisco", 73), ("copper", 78)]),
    "SCEC2": ("A-Basin", "over Loveland Pass", WEST + [("loveland", 67), ("abasin", 76)]),
    "SCEC2-tunnel": ("A-Basin", "through the tunnel and Keystone, when Loveland Pass is closed", WEST + [("tunnel", 60), ("silverthorne", 67), ("keystone", 80), ("abasin", 92)])}
# the roads each trip uses, by the state's miles, and which way is up
LEGS = {"CABTP": [("I-70", 231, 275, "westbound"), ("US 40", 231, 259, "westbound")], "CO070": [("I-70", 194, 275, "westbound")],
        "SCEC2": [("I-70", 213, 275, "westbound"), ("US 6", 222, 230, "westbound")], "SCEC2-tunnel": [("I-70", 204, 275, "westbound"), ("US 6", 208, 222, "eastbound")]}
FIELDS = {"snow": ("ASNOW", "surface", "total"), "temp": ("TMP", "2 m above ground"), "gust": ("GUST", "surface"), "vis": ("VIS", "surface")}
# "road": app_light.py remembers a point's grid cell by its name, and app_wind.py has a "copper" on the summit
POINTS = {"road " + k: {"lat": v[2], "lon": v[3]} for k, v in SPOTS.items()}
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/"
AIR = {"DEN": "Denver's airport", "BJC": "Broomfield", "APA": "Centennial", "BKF": "Aurora", "EIK": "Erie", "LMO": "Longmont", "FNL": "Fort Collins"}
SNOW = re.compile(r"(?<!BL)(?<!DR)SN")           # not snow only blown or drifted
METRO = ("denver", "golden")
SENSORS = "https://mesonet.agron.iastate.edu/cgi-bin/request/rwis.py?"


# ------------------------------------------------------------------ the forecast
def the_day(now):
    t = now.astimezone(MT)
    return t.date() + dt.timedelta(t.hour >= 16)


def when(t):
    return dt.datetime.fromisoformat(t.replace("Z", "+00:00"))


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
    """NBM's reader with less patience than its own: a server that never answers costs about two minutes, inside the build's five."""
    return baf.Client(threads=8, retries=2, opener=lambda req: urllib.request.urlopen(req, timeout=12).read())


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
    """The hours the page uses: HRRR's, with NBM's snow through SWITCH, and what the two say between them (None and "both3" 0 without NBM)."""
    early, out = {t for t in h if when(t).astimezone(MT).hour <= SWITCH}, {}
    for t, x in sorted(h.items()):
        spots, mine = {}, t in early and t in n
        for k, v in x["spots"].items():
            b = n[t]["spots"][k] if t in n else None
            spots[k] = v | (b if mine else {}) | {"hrrr": v["snow"], "nbm": b and b["snow"], "lo": b and min(v["snow"], b["snow"]), "hi": b and max(v["snow"], b["snow"]), "both3": min(v["last3"], b["last3"]) if b else 0,
                                                  "most3": max(v["last3"], b["last3"] if b else 0)}
        out[t] = {"run": x["run"], "snowFrom": "NBM" if mine else "HRRR", "snowRun": n[t]["run"] if mine else x["run"], "spots": spots}
    return out


# ------------------------------------------------------------------ the pavement
def ask(now):
    codes = sorted({c for v in SPOTS.values() for c in v[5]})
    q = [("network", "CO_RWIS"), ("sts", f"{now - (MAX_AGE + 1) * H:%Y-%m-%dT%H:%MZ}"), ("ets", f"{now:%Y-%m-%dT%H:%MZ}"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"),
         ("vars", "tfs0"), ("vars", "tfs0_text")] + [("stations", c) for c in codes]
    req = urllib.request.Request(SENSORS + urllib.parse.urlencode(q), headers={"User-Agent": "road-snow-script/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def pavement(text, now):
    """{sensor: {"state", "temp", "at"}}: the state most often read in the hour up to its newest reading (the newest on a tie) and the pavement's mean temperature then,
    None where the sensor gives none. Sensors with nothing recent are absent."""
    if not text.startswith("station,obtime,"):
        raise ValueError("not the table expected")
    rows = {}
    for r in csv.DictReader(io.StringIO(text)):
        t = dt.datetime.strptime(r["obtime"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
        if r["tfs0_text"] in SLICK + DAMP + ("Dry",) and now - MAX_AGE * H <= t <= now:
            rows.setdefault(r["station"], []).append((t, r["tfs0_text"], r["tfs0"]))
    out = {}
    for code, x in rows.items():
        last = max(x)[0]
        x = [y for y in sorted(x, reverse=True) if y[0] > last - H]
        states, temps = [y[1] for y in x], [float(y[2]) for y in x if y[2]]
        out[code] = {"state": max(states, key=states.count), "temp": round(sum(temps) / len(temps)) if temps else None, "at": am.iso(last)}
    return out


# ------------------------------------------------------------------ is it snowing now
def reports(now):
    """[(airport, time, weather, visibility)] of the last hour and a bit: from the National Weather Service's aviation site, or for a past moment from Iowa State's archive."""
    get = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "road-snow-script/1.0"}), timeout=30).read().decode("utf-8", "replace")  # noqa: E731
    if dt.datetime.now(UTC) - now < 2 * H:
        got = json.loads(get("https://aviationweather.gov/api/data/metar?format=json&hours=2&ids=" + ",".join("K" + a for a in AIR)) or "[]")
        return [(x["icaoId"][1:], dt.datetime.fromtimestamp(x["obsTime"], UTC), x.get("wxString") or "", str(x.get("visib", ""))) for x in got]
    q = [("data", "wxcodes"), ("data", "vsby"), ("tz", "UTC"), ("format", "onlycomma"), ("latlon", "no"), ("sts", f"{now - 2 * H:%Y-%m-%dT%H:%MZ}"), ("ets", f"{now + H:%Y-%m-%dT%H:%MZ}")]
    text = get("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?" + urllib.parse.urlencode(q + [("station", a) for a in AIR]))
    return [(r["station"], dt.datetime.strptime(r["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC), r["wxcodes"].replace("M", ""), r["vsby"]) for r in csv.DictReader(io.StringIO(text))]


def snowing(got, now):
    """{"now": the airports whose newest report has snow, "hour": those with snow in the last hour, "at": the newest report, "read": how many reported, "says"}."""
    got = sorted(x for x in got if x[0] in AIR and now - 75 * dt.timedelta(minutes=1) <= x[1] <= now)
    if not got:
        return None
    last = {a: (t, w, v) for a, t, w, v in sorted(got, key=lambda x: x[1])}
    on = [a for a in AIR if a in last and SNOW.search(last[a][1])]
    hour = [a for a in AIR if any(x[0] == a and SNOW.search(x[2]) and x[1] >= now - H for x in got)]
    names = [AIR[a] for a in on]
    at = max(t for t, _, _ in last.values())
    text = (f"Snowing now at {', '.join(names[:-1]) + ' and ' if len(names) > 1 else ''}{names[-1]}" if on else "No snow falling at the airports around Denver") + f" as of {stamp(at, now)}."
    return {"now": on, "hour": hour, "at": am.iso(at), "read": len(last), "visibility": {a: last[a][2] for a in on}, "says": text}


# ------------------------------------------------------------------ a trip
def falling(snow):
    return "none" if snow < 0.02 else "light" if snow < 0.3 else "steady" if snow < 1 else "heavy"


def word(x):
    """Falling snow by both models, in a word (table()). None when a model is missing."""
    if not x or x["hi"] is None:
        return None
    return "Snow" if x["lo"] >= SOME else "Maybe" if x["hi"] >= SOME else "Light" if x["hi"] >= 0.02 else "None"


def readings(k, sensors, passed):
    """The readings that count at a spot when you pass: its own sensor's, or those of the two either side."""
    return [sensors[c] for c in SPOTS[k][5] if c in sensors and passed - when(sensors[c]["at"]) <= CARRY * H]


def nearby(k, sensors):
    """What the sensors at or beside a spot last read, "station" saying where each is, and the first of them as "now"."""
    beside = [sensors[c] | {"near": near, "station": near or SPOTS[k][0]} for c, near in SPOTS[k][5].items() if c in sensors]
    return {"now": beside[0] if beside else None, "beside": beside}


def road(x, read, own, up):
    """How the road is likely to be (header). x: an hour from together() or None; read: readings(); own: they are the spot's own."""
    some, snowy = (bool(x) and x["temp"] <= COLD and x["last3"] >= k for k in (SOME, SNOWY))
    if not up:
        if not x:
            return "unknown"
        return "snow" if x["both3"] >= BOTH and x["temp"] <= FROZEN else "maybe" if snowy else "wet" if x["most3"] >= SOME else "unknown" if x["nbm"] is None else "clear"
    if not read:
        return "maybe" if some else "unknown"
    slick, damp = (sum(r["state"] in kind for r in read) for kind in (SLICK, DAMP))
    if not own:
        if slick == 2 or slick and some or damp and snowy:
            return "snow"
        return "maybe" if slick or some else "unknown" if len(read) < 2 or not x else "wet" if damp else "clear"
    hard = read[0]["temp"] is not None and read[0]["temp"] <= HARD
    if slick and (some or hard) or snowy and hard:
        return "snow"
    if slick or snowy or some and hard:
        return "maybe"
    return "unknown" if not x else "wet" if damp or some else "clear"


def second(k, x, read, passed):
    """The reading a second look at the drive home goes by (header), or None."""
    own = read[0] if read and k in OWN else None
    return own if own and x and x["nbm"] is not None and when(own["at"]) >= at(passed.astimezone(MT).date(), LATE) else None


def again(level, x, r):
    """road()'s level for the drive home after a second look."""
    average, snowy = (x["both3"] + x["most3"]) / 2, r["state"] in SLICK
    if not snowy and average < MUCH:
        return {"snow": "maybe", "maybe": "wet"}.get(level, level)
    if snowy and r["temp"] is not None and r["temp"] <= CHILL and level in ("wet", "clear"):
        return "maybe" if average >= LITTLE else "wet"
    return level


def expect(k, x, sensors, looked, air, passed, up):
    """road() at a spot when you pass, corrected by what was seen there and, around Denver, by snow already falling (header)."""
    read = readings(k, sensors, passed)
    level = road(x, read, k in OWN, up)
    if not up:
        return again(level, x, r) if (r := second(k, x, read, passed)) else level
    if look := looking(k, sensors, looked, passed):
        if look["level"] == "snow" or level == "snow" and turned(k, sensors, look):
            return "snow"
        temp = read[0]["temp"] if read and k in OWN else None
        ahead = road(x, [{"state": "Dry", "temp": temp}], True, True) if x else "unknown"          # by the forecast alone
        if look["level"] == "spots":
            level = "snow" if ahead == "snow" else "spots"
        else:
            level = "wet" if ahead == "clear" and look["level"] == "wet" else ahead
    if level in ("wet", "clear") and k in METRO and air and air["hour"] and x and x["temp"] <= COLD and x["most3"] >= TRACE:
        return "maybe"
    return level


def checked(got):
    """A COtrip reading whose closures can be used, as it came; raises for any other."""
    when(got["read"])
    if not isinstance(got["closed"], list):
        raise ValueError("closures aren't a list")
    for x in got["closed"]:
        when(x["at"])
        if not (isinstance(x["road"], str) and x["way"] in (None, "eastbound", "westbound") and x["from"] <= x["to"] + 0.0):
            raise ValueError(f"a closure that can't be read: {x}")
    return got


def shut(got, code, leave, up, now):
    """A sentence on each closure along a trip, in its direction, from a list read on the day of the drive. "Was" when the list is over CARRY hours old by then, or by now."""
    out = []
    for x in got["closed"] if got and when(got["read"]).astimezone(MT).date() == leave.date() else ():
        for name, low, high, way in LEGS[code]:
            against = {"westbound": "eastbound", "eastbound": "westbound"}[way] if up else way
            if code == "SCEC2-tunnel" and name == "US 6" and x["from"] >= 219 and x["to"] > 224:
                continue                         # Loveland Pass's own row, from below A-Basin over the top: this is the way around it
            if x["road"] == name and x["from"] < high and x["to"] > low and x["way"] != against:
                old = max(leave, now) - when(got["read"]) > CARRY * H
                out.append(f"{name} {'was' if old else 'is'} closed{' ' + x['way'] if x['way'] else ''} from milepost {x['from']:g} to {x['to']:g}, as of {stamp(when(got['read'] if old else x['at']), leave)}. ")
    return "".join(out)


def turned(k, sensors, look):
    """Has a sensor at the spot, or one of the two beside it, read snow or ice since the look?"""
    return any(c in sensors and sensors[c]["state"] in SLICK and sensors[c]["at"] > look["at"] for c in SPOTS[k][5])


def looking(k, sensors, looked, passed):
    """What was seen at a spot, the worst of what still counts when you pass (header), or None."""
    ok = [x for x in looked.get(k, ()) if -H <= passed - when(x["read"]) <= CARRY * H
          and (when(x["read"]) - when(x["at"]) <= LISTED * H if x["level"] in ("snow", "spots") else passed - when(x["at"]) <= CARRY * H and not turned(k, sensors, x))]
    return rn.worst(ok) if ok else None


def clock(t):
    x = t.astimezone(MT)
    return f"{x.hour % 12 or 12}:{x:%M}"


def stamp(t, day):
    """A clock time with am or pm, and its day when it isn't the day of `day`."""
    x, ago = t.astimezone(MT), (day.astimezone(MT).date() - t.astimezone(MT).date()).days
    return f"{clock(t)} {'am' if x.hour < 12 else 'pm'}" + {0: "", 1: " yesterday"}.get(ago, f" on {x:%b} {x.day}")


def spread(names, places):
    """Where along a trip, in words, from Denver up."""
    a, b = names[0], names[-1]
    if len(names) == 1:
        return f"at {a}"
    where = "all the way from Denver" if names == places else f"from {a} up" if b == places[-1] else f"from {a} to {b}"
    return where if names == places[places.index(a):places.index(b) + 1] else "in places " + where


def says(spots, places, up, early, day=None):
    """A few plain sentences on a trip. Missing hours are said, never read as no snow. early: too long before the drive for a sensor reading to count."""
    dark = any(s["falling"] is None for s in spots)
    by = {s["name"]: s for s in spots}
    on, some, wet, blind = ([n for n in places if by[n]["road"] == k] for k in ("snow", "maybe", "wet", "unknown"))
    seen, patchy = ([n for n in on if by[n]["look"] == "snow"], [n for n in places if by[n]["road"] == "spots"])
    on = [n for n in on if n not in seen]
    outside = lambda names, of: [n for n in names if not (of and places.index(of[0]) < places.index(n) < places.index(of[-1]))]  # noqa: E731
    some, wet = outside(outside(some, seen), on), outside(outside(outside(outside(wet, seen), on), patchy), some)      # a lesser spot inside a snowy stretch adds nothing
    since = lambda names: stamp(when(min(by[n]["looked"] for n in names)), day)      # the oldest of them  # noqa: E731
    out = [f"Snow-covered road {spread(seen, places)}, as of {since(seen)}."] if seen else []
    if patchy:
        out.append(f"Icy or snow-packed spots {spread(patchy, places)}" + f", as of {since(patchy)}.")
    if dark:
        return " ".join(out + ["The forecast for part of this drive could not be read."])
    if on:
        out.append(f"Snow on the road likely {spread(on, places)}.")
    if some:
        out.append(f"{'Possible' if on else 'Snow on the road possible'} {spread(some, places)}.")
    if wet:
        out.append(f"{'Wet' if up and all(by[n]['own'] for n in wet) else 'Maybe wet'} {spread(wet, places)}.")
    if up and not any(s["fresh"] for s in spots):
        out.append("Too early for the pavement sensors to say what the road will be like." if early else "No recent enough reading from the pavement sensors, so the road may be worse than this.")
    elif blind:
        out.append(f"Not known {spread(blind, places)}: {'no recent reading from the road sensors' if up else 'NBM is missing'}.")
    if not out:
        out.append("Dry road likely.")
    top = max(spots, key=lambda s: s["snow"])
    out.append(("Snow possible as you pass: one of the two models has it." if any(falling(s["hi"] or 0) != "none" for s in spots) else "No snow forecast to be falling as you pass.") if top["falling"] == "none" else f"Light snow falling, most at {top['name']}." if top["falling"] == "light" else
               f"Falling hardest at {top['name']}, about {top['snow']:.1f}\" an hour.")
    if guessed := [s["name"] for s in spots if s["estimated"] and not s["look"] and s["road"] != "unknown"]:
        out.append(f"{' and '.join([', '.join(guessed[:-1])] * (len(guessed) > 1) + guessed[-1:])} {'are' if len(guessed) > 1 else 'is'} estimated: no road sensor there.")
    return " ".join(out)


def trip(code, route, leave, up, hours, sensors, now, looked=None, air=None, look_all=None):
    total, spots, looked = route[-1][1], [], looked or {}
    for k, m in route if up else route[::-1]:
        t = leave + dt.timedelta(minutes=m if up else total - m)
        end = t.astimezone(UTC).replace(minute=0, second=0, microsecond=0) + H          # the hour it falls in, by its end
        x = (hours.get(am.iso(end)) or {"spots": {}})["spots"].get(k)
        read, look = readings(k, sensors, t), looking(k, sensors, looked, t) if up else None
        spots.append({"spot": k, "name": SPOTS[k][0], "at": am.iso(t), "clock": clock(t), "snow": x and x["snow"], "last3": x and x["last3"], "hi": x and x["hi"], "temp": x and x["temp"], "gust": x and x["gust"],
                      "vis": x and x["vis"], "falling": x and falling(x["snow"]), "road": expect(k, x, sensors, looked, air, t, up),
                      "look": look and look["level"], "looked": look and look["at"], "own": k in OWN, "estimated": up and k not in OWN and not look, "fresh": bool(read or look), "again": not up and bool(second(k, x, read, t))})
    return {"leave": am.iso(leave), "leaveClock": clock(leave), "arrive": am.iso(leave + dt.timedelta(minutes=total)), "spots": spots, "says": shut(look_all, code, leave, up, now) + says(spots, [SPOTS[k][0] for k, _ in route], up, leave - now > (CARRY - 1) * H, leave)}


def denver(hours, day, air=None):
    """Is it snowing down to Denver? "stretches": the hours when either model has snow, 4 am to 6 pm, the drive up (to 9 am) apart from the rest, as [from, to] on the 24-hour clock."""
    got = [(t, hours.get(am.iso(at(day, dt.time(t))))) for t in range(FIRST, LAST + 1)]
    if any(x is None for _, x in got):
        return {"stretches": None, "lo": None, "hi": None, "inches": None, "says": "The forecast for Denver could not be read in full."}
    x, runs = {t: y["spots"]["denver"] for t, y in got}, []
    words = {t: word(y) or ("None" if falling(y["snow"]) == "none" else "Snow" if y["snow"] >= SOME else "Light") for t, y in x.items()}       # the table's; without NBM, HRRR's
    for t, w in words.items():
        if w != "None":
            if runs and runs[-1][1] == t - 1 != SWITCH:
                runs[-1][1] = t
            else:
                runs.append([t - 1, t])
    name = lambda h: "noon" if h == 12 else f"{h % 12} {'am' if h < 12 else 'pm'}"  # noqa: E731
    kind = lambda a, b: next(say for w, say in (("Snow", "snow"), ("Maybe", "snow possible"), ("Light", "light snow")) if w in [words[t] for t in range(a + 1, b + 1)])  # noqa: E731
    both = all(y["nbm"] is not None for y in x.values())
    lo, hi = (f([round(sum(y["hrrr"] if y[m] is None else y[m] for y in x.values()), 1) for m in ("hrrr", "nbm")]) for f in (min, max))
    parts = [f"{kind(a, b)}{' in Denver' * (not i)} {name(a)} to {name(b)}" for i, (a, b) in enumerate(runs)]
    text = ", ".join(parts + ["a trace" if hi < 0.1 else f"about {hi:.1f}\" in all" if lo == hi else f"{lo:.1f} to {hi:.1f}\" in all" if lo else f"up to {hi:.1f}\" in all"]) + "." if runs else "No snow forecast in Denver from 4 am to 6 pm."
    return {"stretches": runs, "lo": lo if both else None, "hi": hi if both else None, "inches": round(sum(y["snow"] for y in x.values()), 1),
            "says": text[0].upper() + text[1:] + ("" if both else " NBM is missing for some of these hours, so snow is easier to miss.") + (" " + air["says"] if air else "")}


def table(hours, sensors, day, looked=None, air=None):
    """The page's hour-by-hour table: {spot: {"pass": the time you pass it, "hours": [the hours from 4 to 8 am], "home": noon to 3 pm}}. "word" is about falling snow, by both models: Snow (both have SOME or
    more in the hour), Maybe (one does), Light (less than that), None; it is None when a model is missing. "road" is road() at the middle of the hour."""
    out = {}
    for k, minutes in TABLE.items():
        rows = []
        for h in range(4, 9):
            x = (hours.get(am.iso(at(day, dt.time(h + 1)))) or {"spots": {}})["spots"].get(k)
            rows.append({"hour": h, "lo": x and x["lo"], "hi": x and x["hi"], "temp": x and x["temp"], "word": word(x), "road": expect(k, x, sensors, looked or {}, air, at(day, dt.time(h, 30)), True)})
        late = [(hours.get(am.iso(at(day, dt.time(h)))) or {"spots": {}})["spots"].get(k) for h in (13, 14, 15)]
        whole = all(x and x["lo"] is not None for x in late)
        out[k] = {"pass": clock(at(day, UP) + dt.timedelta(minutes=minutes)), "estimated": k not in OWN and not looking(k, sensors, looked or {}, at(day, UP) + dt.timedelta(minutes=minutes)), "hours": rows, "home": {"lo": round(min(sum(x[m] for x in late) for m in ("hrrr", "nbm")), 1), "hi": round(max(sum(x[m] for x in late) for m in ("hrrr", "nbm")), 1)} if whole else None}
    return out


def drive(out, now, sensors=ask, wait=0, sky=None, seen=None):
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
    n, worse = bring("NBM", nbm, held.get("nbm", {}), times, now, wait)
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
    try:
        air = snowing((sky or reports)(now), now)
        if not air:
            problems.append("no airport report from the last hour")
    except Exception as e:  # noqa: BLE001
        air = None
        problems.append(f"airports not read: {type(e).__name__}: {e}"[:200])
    try:
        listed = (seen or rn.held)()
        listed = listed if listed and when(checked(listed)["read"]) <= now else None    # its closures stand all day, as "was closed"
        got = listed if listed and now - when(listed["read"]) <= CARRY * H else None
        looked, state = rn.looks(got), got and {k: got[k] for k in ("read", "source", "closed", "law")}
    except Exception as e:  # noqa: BLE001
        listed, looked, state = None, {}, None
        problems.append(f"the road reports and cameras held can't be used: {type(e).__name__}: {e}"[:200])
    trips = {}
    for k, (name, via, route) in TRIPS.items():
        trips[k] = {"resort": name, "via": via, "up": trip(k, route, at(day, UP), True, hours, read, now, looked, air, listed), "home": trip(k, route, at(day, HOME), False, hours, read, now, look_all=listed)}
    gone = ["NBM's snow"] * any(x["snowFrom"] != "NBM" for x in list(hours.values())[:SWITCH - FIRST + 1]) + ["a fresh reading from the pavement sensors"] * (not any(x["fresh"] for t in trips.values() for x in t["up"]["spots"]))
    sure = {k: v for k, v in SURE.items() if k != "again"} | ({"up": f"Less sure than usual, without {' and '.join(gone)}: forecasts alone miss most snowy roads this early."} if gone else {})
    if any(x["nbm"] is None for t in hours if when(t).astimezone(MT).hour > 12 for x in hours[t]["spots"].values()):
        sure["home"] = "Less sure than usual, without NBM's snow: the levels were tested with both models, and none can say the road is clear."
    elif any(x["again"] for t in trips.values() for x in t["home"]["spots"]):
        sure["home"] = SURE["again"]
    made = {"made": am.iso(now), "day": day.isoformat(), "run": max((x["run"] for x in hours.values()), default=None), "source": "NOAA NBM and HRRR; Colorado DOT pavement sensors through Iowa State University",
            "sure": sure, "denver": denver(hours, day, air), "trips": trips, "table": table(hours, read, day, looked, air), "air": air, "look": state,
            "spots": {k: {"name": v[0], "road": v[1], "lat": v[2], "lon": v[3], "ft": v[4], "estimated": k not in OWN and not looking(k, read, looked, now), "look": looking(k, read, looked, now)} | nearby(k, read) for k, v in SPOTS.items()},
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
    for k, x in d["table"].items():
        print(d["spots"][k]["name"], "now", d["spots"][k]["now"], *(f"| {y['hour']} {y['word']} {y['lo']}-{y['hi']} {y['road']}" for y in x["hours"]), "| home", x["home"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
