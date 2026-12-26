#!/usr/bin/env python3
"""How it'll ski, for the page of a GO day: cold, wind, light and lifts at Winter Park, Copper and A-Basin, 9 am to 3 pm.

Usage: python3 pipeline/ski_day.py --day 2026-12-22 --into FILE --lifts STATUS.csv [--run 2026122209] [--lists 2026-12-23]     (needs numpy and pygrib)
FILE is the page's file (app/app.js, "the morning of a GO day"); its "ski" is replaced, except "say", which is written by hand. STATUS.csv is lifts/status-YYYY-MM.csv on
the `summit-wind` branch. Without --run: the newest HRRR run that reaches 3 pm. --lists: the first day of the lift lists, where they are not the day's own.

WIND, COLD, LIGHT. All HRRR, through app_wind.py (its factors, and how far each mountain is trusted) and app_light.py (its rule for flat light). Copper and A-Basin have
factors of their own for ski hours (BY), since app_wind.py's were learned day and night together and ran too strong here: research/backtest.md, "Is HRRR's wind on top right on
past powder mornings". Beside the station on 82 to 103 such mornings the wind misses by 4 to 5.5 mph an hour, and "mostly" by about 3 F at Winter Park and
A-Basin. At Copper that can't be said from its own station (7.5 F), whose thermometer seems to have read about 8 F warm; on its neighbors' air it is about 3 F too. The wind is an average, not a
gust. "Feels like" is the NWS wind chill (weather.gov/safety/cold-wind-chill-chart: at or under 50 F and over 3 mph; else the air's own): the coldest hour with its
time, and "mostly", the middle of the seven hours, since one windy hour can make the coldest. Both are for the top, not the trees.

NOT OPEN YET. A lift on the resort's own list that was closed on every look kept. It can't tell a lift that hasn't opened this season from one shut for days for another reason.

COULD BE ON HOLD. Our estimate. Tested only on the gusts behind it, never on lifts: no resort here publishes a rule that we found, and no record of holds is kept to test one on.
  Mt. Ashland does publish one (mtashland.com/wind-holds-delays): gusts of 35 mph and up can hold its upper chairs (it says so for southeast and east winds), at 45 expect
  some lifts to close. We have no trustworthy gust forecast, so the average wind is turned into one: on tops here a gust ran 1.72 times the average (middle of 246 readings
  with 17.5 to 35 mph, Nov 1 to Dec 22 2026, branch summit-wind: Berthoud Pass 1.85, Loveland Pass 1.82, Breckenridge Horseshoe Bowl 1.65, A-Basin's summit 1.56).
  So about 20.4 mph of average wind is "possible" and 26.2 is "likely". The strongest hour from 9 am to 3 pm decides. Set after the wind for Dec 22 had been read: Winter
  Park's strongest hour, 20 mph at 9 am, falls just short.
  On those past mornings "likely" got 45 mph gusts 42 times of 51 at Winter Park, 7 of 11 at Copper and only 26 of 47 at A-Basin, where 42 had 35: so A-Basin's word stops at
  "possible" (CAP). "None" missed one such morning of 104.
  Which lifts: the running ones whose top is within 500 ft of the highest running one. Tops are read off the storm maps' own ground (branch storm-maps, maps/data.json and
  <resort>-h.png, the upper end of each lift's line), to the nearest 10 ft.
SLIDES. 6 inches or more of new snow by 9 am, at the top of the range: upper lifts may open late while patrol does its work. A maybe, never a forecast.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import app_wind as aw  # noqa: E402

RESORTS = {"CABTP": ("Winter Park", "winterpark"), "CO070": ("Copper", "copper"), "SCEC2": ("A-Basin", "abasin")}
# the resort's own list's name: (ours, its top in feet). Carpets, tows, tubing, the school's and the beginners' lifts are left out: a lift not here is never named.
LIFTS = {
    "Winter Park": {"Panoramic Express": ("Panoramic", 11990), "Eagle Wind": ("Eagle Wind", 11500), "Sunnyside Express": ("Sunnyside", 11220),
                    "Super Gauge Express": ("Super Gauge", 11220), "Hi-Lonesome Express": ("High Lonesome", 11220), "Iron Horse": ("Iron Horse", 11140),
                    "Challenger": ("Challenger", 11040), "Olympia Express": ("Olympia", 10810), "Explorer Express": ("Explorer", 10710), "Wild Spur Express": ("Wild Spur", 10700),
                    "Gondola": ("the Gondola", 10690), "Pony Express": ("Pony", 10510), "Prospector Express": ("Prospector", 10170), "Looking Glass": ("Looking Glass", 10160)},
    "Copper": {"Three Bears": ("Three Bears", 12320), "Storm King": ("Storm King", 12310), "Mountain Chief": ("Mountain Chief", 12310),
               "Celebrity Ridge": ("Celebrity Ridge", 12310), "Sierra": ("Sierra", 12140), "Excelerator": ("Excelerator", 12010), "Super Bee": ("Super Bee", 12000),
               "Resolution": ("Resolution", 11970), "Black Jack": ("Black Jack", 11910), "Rendezvous": ("Rendezvous", 11850), "American Flyer": ("American Flyer", 11670),
               "Timberline Express": ("Timberline", 11580), "Alpine": ("Alpine", 11520), "American Eagle": ("American Eagle", 11210), "Woodward Express": ("Woodward", 10820)},
    "A-Basin": {"Zuma Lift": ("Zuma", 12470), "Lenawee Express Lift": ("Lenawee", 12470), "Beavers": ("Beavers", 12460), "Pallavicini Lift": ("Pallavicini", 12120),
                "Black Mountain Express Lift": ("Black Mountain", 11560)}}
BY, CAP = {"copper": 0.72, "abasin": 0.97}, ("A-Basin",)
GUST, POSSIBLE, LIKELY, UPPER, SLIDES = 1.72, 35, 45, 500, 6
FIELDS = {k: aw.FIELDS[k] for k in ("u", "v", "sun", "temp")} | {"sky": al.FIELDS["sky"]}
WAYS = ("north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest")
LIGHT = {"flat": "Flat most of the day", "am": "Flat until noon", "pm": "Flat after noon", "good": "Good", "soft": "Soft"}


def chill(f, mph):
    """NWS wind chill, F."""
    return f if f > 50 or mph <= 3 else 35.74 + 0.6215 * f - 35.75 * mph**0.16 + 0.4275 * f * mph**0.16


def ways(hours):
    """Where the wind comes from: "northeast", or "southeast, then north" when the second half of the day differs from the first by 60 degrees or more; stronger hours count more."""
    def mean(hs):
        return math.degrees(math.atan2(*(sum(h["mph"] * f(math.radians(h["dir"])) for h in hs) for f in (math.sin, math.cos)))) % 360
    a, b = mean(hours[:4]), mean(hours[4:])
    word = [WAYS[round(x / 45) % 8] for x in (a, b, mean(hours))]
    return f"{word[0]}, then {word[1]}" if abs((a - b + 180) % 360 - 180) >= 60 else word[2]


def lifts(rows, resort):
    """(never seen running, seen running): each a list of (name, top), highest first. rows: the changes kept in lifts/status-*.csv."""
    seen = {}
    for r in rows:
        if r["resort"] == resort and r["lift"] in LIFTS[resort]:
            seen.setdefault(LIFTS[resort][r["lift"]], []).append(r["status"].strip().lower() == "closed")
    tops = sorted(seen, key=lambda x: -x[1])
    return [x for x in tops if all(seen[x])], [x for x in tops if not all(seen[x])]


def hold(hours, running, cap=False):
    """{"word": none, possible or likely, "lifts"} from the strongest hour. cap: never likely."""
    gust = max(h["mph"] for h in hours) * GUST
    if gust < POSSIBLE or not running:
        return {"word": "none", "lifts": []}
    return {"word": "likely" if gust >= LIKELY and not cap else "possible", "lifts": [n for n, ft in running if ft >= running[0][1] - UPPER]}


def fresh(r):
    """New snow by 9 am at the top of the range: the stake's, else the gauge's, and what is still to come. None when any of it wasn't read."""
    had, more = r["stake"]["in"][1] if r.get("stake") else r.get("gauge_in"), (r.get("more") or {}).get("9")
    return None if had is None or not more else had + more[1]


def resort(site, hours, light, rows, page):
    """One resort's words for the page. hours: app_wind.hour()'s, 9 am to 3 pm; light: app_light.hour()'s words for the same; page: the resort's entry in the page's file."""
    name, top = RESORTS[site]
    shut, running = lifts(rows, name)
    temp, mph, cold = [h["temp"] for h in hours], [h["mph"] for h in hours], [chill(h["temp"], h["mph"]) for h in hours]
    clock = lambda i: f"{(al.HOURS[i] - 1) % 12 + 1} {'am' if al.HOURS[i] < 12 else 'pm'}"  # noqa: E731
    kind, says = al.day(light)
    new = fresh(page)
    return {"temp": [min(temp), max(temp)], "feels": round(min(cold)), "feels_at": clock(cold.index(min(cold))), "mostly": round(statistics.median(cold)), "mph": [min(mph), max(mph)],
            "peak": clock(mph.index(max(mph))), "from": ways(hours),
            "rough": aw.TOPS[top]["speed"] == "rough", "light": "Flat all day" if says == "flat light all day" else LIGHT[kind],
            "shut": [n for n, _ in shut] if shut or running else None, "hold": hold(hours, running, name in CAP), "slides": new is not None and new >= SLIDES}


def newest(now, last):
    """The newest run posted through the hour `last`."""
    r = now.astimezone(al.UTC).replace(minute=0, second=0, microsecond=0)
    for _ in range(12):
        f = int((last - r).total_seconds() // 3600)
        if f <= (al.REACH if r.hour % 6 == 0 else 18) and al.get(al.HRRR.format(d=r, f=f) + ".idx") is not None:
            return r
        r -= dt.timedelta(hours=1)
    raise RuntimeError("no HRRR run reaches 3 pm")


def read(day, run=None):
    """(run, {site: (hours, light words)}). An hour that can't be read stops it: the page then shows no "How it'll ski" rather than part of a day."""
    times = [dt.datetime.combine(day, dt.time(h), al.MT).astimezone(al.UTC) for h in al.HOURS]
    run = run or newest(dt.datetime.now(al.UTC), times[-1])
    with cf.ThreadPoolExecutor(len(times)) as pool:
        got = list(pool.map(lambda t: al.read(run, int((t - run).total_seconds() // 3600), aw.POINTS, FIELDS), times))
    if None in got:
        raise RuntimeError(f"HRRR {am.iso(run)} isn't all posted")
    return run, {s: ([aw.hour(k, t, x, None, BY.get(k)) for t, x in zip(times, got)],
                     [al.hour(x["sun"][k], x["sky"][k], al.sun(t, aw.TOPS[k]["lat"], aw.TOPS[k]["lon"])) for t, x in zip(times, got)]) for s, (_, k) in RESORTS.items()}


def main():
    a = argparse.ArgumentParser()
    for x in ("--day", "--into", "--lifts"):
        a.add_argument(x, required=True)
    a.add_argument("--run")
    a.add_argument("--lists")
    a = a.parse_args()
    path = pathlib.Path(a.into)
    page = json.loads(path.read_text(encoding="utf-8"))
    with open(a.lifts, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    run, got = read(dt.date.fromisoformat(a.day), a.run and dt.datetime.strptime(a.run, "%Y%m%d%H").replace(tzinfo=al.UTC))
    for s, (hours, light) in got.items():
        print(RESORTS[s][0], *(f"{h['t'][11:13]}z {h['temp']}F {h['mph']}mph {h['dir']} {w}" for h, w in zip(hours, light)), sep=" | ")
    page["ski"] = {"say": (page.get("ski") or {}).get("say"), "run": am.iso(run), "lists": a.lists or a.day,
                   "resorts": {r["site"]: resort(r["site"], *got[r["site"]], rows, r) for r in page["resorts"] if r["site"] in got}}
    path.write_text(json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
