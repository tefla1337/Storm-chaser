#!/usr/bin/env python3
"""Does app_drive.py know which roads are snowy?   python3 research/drive_check.py FIRST LAST CACHE_DIR      (dates; one file a day is kept)

RULES (the numbers, 0.3" in three hours at 33 F or colder, set Dec 24 2026 before any forecast was read beside a sensor)
Truth: Colorado DOT's pavement sensors at the 12 spots below (Iowa State's archive), an hour being snowy when at least half its readings say Snow, Ice or Frost.
Forecast: the 2 am Mountain runs of HRRR and NBM, as a 3:55 am check has them, for the hours ending 5 am to 6 pm.
Sensor: its state in the hour before 2:55 am, since readings reach the archive about an hour late.
FIRST LOOK, Dec 8 to 23: HRRR, NBM, their mean and the sensor, alone and together. From it: NBM or the sensor for the way up (hours ending 5 to 8 am), HRRR alone
  for the way home (noon to 3 pm). TEST, fixed before those days were read: the same choices on Nov 10 to Dec 7.
Denver's snow: the hours NBM and HRRR give 0.02" or more at three airports, against snow in their hourly reports.
RESULT: see the end of this file.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import app_drive as ad  # noqa: E402
import app_light as al  # noqa: E402
import blend_archive_fetch as baf  # noqa: E402
import shortrange_save as srs  # noqa: E402

H, UTC = ad.H, ad.UTC
SENSORS = {v[5]: {"lat": v[2], "lon": v[3]} for v in ad.SPOTS.values() if not v[6]} | {"CO139": {"lat": 39.9855, "lon": -105.8299}}
AIRPORTS = {"DEN": {"lat": 39.8466, "lon": -104.6562}, "BJC": {"lat": 39.9088, "lon": -105.1172}, "APA": {"lat": 39.5599, "lon": -104.8484}}
POINTS, LEADS = SENSORS | AIRPORTS, range(1, 17)
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/"


def ask(page, pairs):
    req = urllib.request.Request(IEM + page + "?" + urllib.parse.urlencode(pairs), headers={"User-Agent": "road-snow-script/1.0"})
    with urllib.request.urlopen(req, timeout=200) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8", "replace"))))


def forecasts(day, cache):
    """{"hrrr": {lead: {point: [run-total inches, F]}}, "nbm": {lead: {point: the hour's inches}}} of the day's 2 am runs."""
    path = cache / f"{day}.json"
    if not path.exists():
        run = ad.at(day, dt.time(2))
        h = {f: al.read(run, f, POINTS, {k: ad.FIELDS[k] for k in ("snow", "temp")}) for f in LEADS}
        n, _ = srs.nbm_hours(baf.Client(threads=3, retries=3), baf.Grid([{"code": k, **p} for k, p in POINTS.items()]), run.replace(tzinfo=None), [(f - 1, f) for f in LEADS])
        path.write_text(json.dumps({"hrrr": {f: x and {k: [x["snow"][k] * 39.3701, (x["temp"][k] - 273.15) * 1.8 + 32] for k in POINTS} for f, x in h.items()},
                                    "nbm": {b: v for (_, b), v in n.items()}}))
    return json.loads(path.read_text())


def main():
    first, last, cache = dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]), pathlib.Path(sys.argv[3])
    cache.mkdir(parents=True, exist_ok=True)
    days = [first + dt.timedelta(d) for d in range((last - first).days + 1)]
    span = [("sts", f"{first}T07:00Z"), ("ets", f"{last + dt.timedelta(1)}T07:00Z")]

    def safe(d):
        try:
            return forecasts(d, cache)
        except Exception as e:  # noqa: BLE001
            print(f"{d} left out: {type(e).__name__}: {e}")
    with cf.ThreadPoolExecutor(8) as pool:
        road = pool.submit(ask, "rwis.py", [("network", "CO_RWIS"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"), ("vars", "tfs0_text"), *span] + [("stations", s) for s in SENSORS])
        sky = pool.submit(ask, "asos.py", [("data", "wxcodes"), ("tz", "UTC"), ("format", "onlycomma"), ("latlon", "no"), *span] + [("station", s) for s in AIRPORTS])
        got = {d: x for d, x in zip(days, pool.map(safe, days)) if x}
    seen, heard = collections.defaultdict(list), collections.defaultdict(list)
    for r in road.result():
        if r["tfs0_text"]:
            seen[r["station"], r["obtime"][:13]].append(r["tfs0_text"] in ad.SLICK)
            heard[r["station"], r["obtime"][:10]].append((r["obtime"][11:16], r["tfs0_text"]))
    snowing = collections.defaultdict(bool)
    for r in sky.result():
        snowing[r["station"], r["valid"][:13]] |= "SN" in r["wxcodes"]
    score, snowy = collections.defaultdict(collections.Counter), set()
    for d, x in got.items():
        run = ad.at(d, dt.time(2))
        part = lambda f: "up" if 3 <= f <= 6 else "home" if 10 <= f <= 13 else "between"  # noqa: E731
        inches = {"hrrr": lambda s, f: (x["hrrr"][f"{f}"][s][0] - (x["hrrr"][f"{f - 1}"][s][0] if f > 1 else 0)), "nbm": lambda s, f: x["nbm"][f"{f}"][s]}
        for f in range(3, 17):
            for s in SENSORS:
                truth = seen.get((s, f"{run + f * H:%Y-%m-%d %H}"))
                lo, hi = (f"{run + k * H:%H}:55" for k in (-1, 0))
                now = [state for t, state in heard[s, f"{run:%Y-%m-%d}"] if lo < t <= hi]
                try:
                    v = {m: sum(max(0, get(s, g)) for g in (f - 2, f - 1, f)) for m, get in inches.items()}
                    cold = x["hrrr"][f"{f}"][s][1] <= ad.COLD
                except (KeyError, TypeError):
                    continue
                if not truth or not now:
                    continue
                truth, was = 2 * sum(truth) >= len(truth), max(now, key=now.count) in ad.SLICK
                snowy |= {d} if truth else set()
                for m, y in (v | {"mean": sum(v.values()) / 2}).items():
                    said = cold and y >= ad.SNOWY
                    score[part(f), m][said, truth] += 1
                    score[part(f), m + " or sensor"][said or was, truth] += 1
                score[part(f), "sensor"][was, truth] += 1
            for s in AIRPORTS:
                key = s, f"{run + (f - 1) * H:%Y-%m-%d %H}"
                if key in snowing and f"{f}" in x["nbm"] and x["hrrr"].get(f"{f}"):
                    for m, get in inches.items():
                        score[part(f), "Denver snow, " + m][get(s, f) >= 0.02, snowing[key]] += 1
    print(len(got), "days,", len(snowy), "with a snowy road")
    for (when, what), c in sorted(score.items()):
        hit, false, miss, clear = (c[k] for k in ((True, True), (True, False), (False, True), (False, False)))
        print(f"{when:8}{what:24} right {(hit + clear) / sum(c.values()):4.0%}  caught {hit} of {hit + miss} snowy hours ({hit / max(1, hit + miss):.0%})  said snowy and wasn't {false} of {hit + false}")


if __name__ == "__main__":
    main()

# RESULT (Dec 24 2026), snowy hours caught, and how many of the hours called snowy were not
#                                    Dec 8 to 23 (first look)     Nov 10 to Dec 7 (test; 12 days with a snowy road)
#   up    NBM or sensor  (used)      192 of 208, 19 of 211        153 of 183, 65 of 218        right 95%, 92%
#         HRRR or sensor             184 of 208, 21 of 205        135 of 183, 62 of 197
#         sensor alone               177 of 208, 19 of 196        118 of 183, 46 of 164
#         NBM alone                   52 of 208,  0 of 52          79 of 183, 22 of 101
#   home  HRRR alone     (used)       57 of  74, 30 of 87          28 of  35, 32 of 60         right 93%, 97%
#         NBM alone                   39 of  74, 17 of 56          25 of  35, 29 of 54
#   Denver's airports on the way up: NBM caught 6 of 16 and 21 of 24 hours of snow, HRRR 1 of 16 and 22 of 24.
# The choices held. Hours in a row and neighboring sensors go together, so these are a few storms, not hundreds of cases.
