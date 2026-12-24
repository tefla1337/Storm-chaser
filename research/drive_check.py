#!/usr/bin/env python3
"""Does app_drive.py know what the road will be like?   python3 research/drive_check.py CACHE_DIR FIRST LAST [FIRST LAST ...]      (dates; one file a day is kept)

Truth: Colorado DOT's pavement sensors at the 11 spots below (Iowa State's archive): an hour is snowy when at least half its readings say Snow, Ice or Frost, else dry when Dry
  is the state most often read, else wet.
Forecast: the 2 am Mountain runs of HRRR and NBM, as a 3:55 am check has them. Sensor: the hour before 2:55 am, since readings reach the archive an hour or so late.
Scored: app_drive.road() itself, for the hours 5 to 8 am (up) and noon to 3 pm (home). Also NBM's and HRRR's 0.02" or more an hour at three Denver airports against snow in their reports.

HOW THE RULE CAME ABOUT (Dec 24 2026; the author's account, which the commits can't all show)
  1. NBM or the sensor going up, HRRR alone going home, snow yes or no: chosen on Dec 8 to 23 2026, tested on Nov 10 to Dec 7 (commit 4c9b3b7 has it and its counts: up 125 of 144
     snowy hours caught, 45 of the 170 called snowy were not).
  2. Aybars found that too many. Most of the false hours were wet roads, few dry, and pavement temperature told many of them apart. The levels and the numbers in road() were
     then set on SET below, which includes every day looked at before.
  3. TEST: the winter before, read once, after the rule was written down.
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


def score(first, last, cache, counts):
    days = [first + dt.timedelta(d) for d in range((last - first).days + 1)]
    span = [("sts", f"{first}T07:00Z"), ("ets", f"{last + dt.timedelta(1)}T07:00Z")]

    def safe(d):
        try:
            return forecasts(d, cache)
        except Exception as e:  # noqa: BLE001
            print(f"{d} left out: {type(e).__name__}: {e}")
    with cf.ThreadPoolExecutor(8) as pool:
        road = pool.submit(ask, "rwis.py", [("network", "CO_RWIS"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"), ("vars", "tfs0"), ("vars", "tfs0_text"), *span] + [("stations", s) for s in SENSORS])
        sky = pool.submit(ask, "asos.py", [("data", "wxcodes"), ("tz", "UTC"), ("format", "onlycomma"), ("latlon", "no"), *span] + [("station", s) for s in AIRPORTS])
        got = {d: x for d, x in zip(days, pool.map(safe, days)) if x}
    seen, table, snowing, snowy = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(bool), set()
    for r in road.result():
        if r["tfs0_text"]:
            seen[r["station"], r["obtime"][:13]].append(r["tfs0_text"])
            table[r["obtime"][:10]].append(r)
    for r in sky.result():
        snowing[r["station"], r["valid"][:13]] |= "SN" in r["wxcodes"]
    for d, x in got.items():
        run = ad.at(d, dt.time(2))
        text = "station,obtime,tfs0,tfs0_text\n" + "".join(f"{r['station']},{r['obtime']},{r['tfs0']},{r['tfs0_text']}\n" for r in table[f"{run:%Y-%m-%d}"])
        read = ad.pavement(text, run + dt.timedelta(minutes=55))
        total = lambda s, f: x["hrrr"][f"{f}"][s][0] if f else 0  # noqa: E731
        for f in (4, 5, 6, 11, 12, 13):
            up = f < 9
            for s in SENSORS:
                states = seen.get((s, f"{run + (f - 1) * H:%Y-%m-%d %H}"))
                try:
                    h, n = max(0, total(s, f) - total(s, f - 3)), sum(x["nbm"][f"{g}"][s] for g in (f - 2, f - 1, f))
                    hour = {"last3": n if up else h, "both3": min(h, n), "most3": max(h, n), "temp": x["hrrr"][f"{f}"][s][1]}
                except (KeyError, TypeError):
                    continue
                if not states or s not in read or read[s]["at"] < ad.am.iso(run - H):
                    continue
                truth = "snow" if 2 * sum(y in ad.SLICK for y in states) >= len(states) else "dry" if max(states, key=states.count) == "Dry" else "wet"
                snowy |= {d} if truth == "snow" else set()
                counts["up" if up else "home", ad.road(hour, read[s], None, run + (f - 0.5) * H, up)][truth] += 1
            for s in AIRPORTS:
                key = s, f"{run + (f - 1) * H:%Y-%m-%d %H}"
                if key in snowing and f"{f}" in x["nbm"] and x["hrrr"].get(f"{f}"):
                    for m, v in (("NBM", x["nbm"][f"{f}"][s]), ("HRRR", total(s, f) - total(s, f - 1))):
                        counts["up" if up else "home", f"Denver airports, {m}"][("snow " if v >= 0.02 else "none ") + ("fell" if snowing[key] else "didn't")] += 1
    return len(got), len(snowy)


def main():
    cache, dates = pathlib.Path(sys.argv[1]), [dt.date.fromisoformat(a) for a in sys.argv[2:]]
    cache.mkdir(parents=True, exist_ok=True)
    counts = collections.defaultdict(collections.Counter)
    days = [score(a, b, cache, counts) for a, b in zip(dates[::2], dates[1::2])]
    print(sum(d for d, _ in days), "days,", sum(n for _, n in days), "with a snowy road")
    for way in ("up", "home"):
        whole = sum(c["snow"] for (w, _), c in counts.items() if w == way)
        for level in ("snow", "maybe", "wet", "clear", "unknown"):
            if c := counts.get((way, level)):
                print(f"{way:5}{level:8}{sum(c.values()):5} hours: " + ", ".join(f"{k} {c[k]} ({c[k] / sum(c.values()):.0%})" for k in ("snow", "wet", "dry")) + f"; {c['snow'] / whole:.0%} of all snowy hours")
        for m in ("NBM", "HRRR"):
            c, no = counts[way, f"Denver airports, {m}"], "snow didn't"
            print(f"{way:5}Denver airports, {m}: caught {c['snow fell']} of {c['snow fell'] + c['none fell']} hours of snow; {c[no]} false")


if __name__ == "__main__":
    main()

# RESULT (Dec 24 2026)
# SET: 2025-12-01 to 2026-03-07 and 2026-11-10 to 2026-12-23
#   141 days, 67 with a snowy road
#   up   snow      764 hours: snow 630 (82%), wet 110 (14%), dry 24 (3%); 76% of all snowy hours
#   up   maybe     247 hours: snow 124 (50%), wet 91 (37%), dry 32 (13%); 15% of all snowy hours
#   up   wet       689 hours: snow 48 (7%), wet 570 (83%), dry 71 (10%); 6% of all snowy hours
#   up   clear    2893 hours: snow 28 (1%), wet 167 (6%), dry 2698 (93%); 3% of all snowy hours
#   up   Denver airports, NBM: caught 51 of 85 hours of snow; 8 false
#   up   Denver airports, HRRR: caught 38 of 85 hours of snow; 7 false
#   home snow      117 hours: snow 87 (74%), wet 21 (18%), dry 9 (8%); 42% of all snowy hours
#   home maybe     233 hours: snow 82 (35%), wet 76 (33%), dry 75 (32%); 39% of all snowy hours
#   home wet       399 hours: snow 20 (5%), wet 170 (43%), dry 209 (52%); 10% of all snowy hours
#   home clear    3809 hours: snow 19 (0%), wet 383 (10%), dry 3407 (89%); 9% of all snowy hours
#   home Denver airports, NBM: caught 20 of 40 hours of snow; 8 false
#   home Denver airports, HRRR: caught 22 of 40 hours of snow; 12 false
# TEST: 2024-12-05 to 2025-02-28
#   86 days, 50 with a snowy road
#   up   snow      782 hours: snow 647 (83%), wet 111 (14%), dry 24 (3%); 93% of all snowy hours
#   up   maybe      73 hours: snow 32 (44%), wet 25 (34%), dry 16 (22%); 5% of all snowy hours
#   up   wet       483 hours: snow 9 (2%), wet 387 (80%), dry 87 (18%); 1% of all snowy hours
#   up   clear    1477 hours: snow 9 (1%), wet 65 (4%), dry 1403 (95%); 1% of all snowy hours
#   up   unknown     2 hours: snow 0 (0%), wet 0 (0%), dry 2 (100%); 0% of all snowy hours
#   up   Denver airports, NBM: caught 44 of 100 hours of snow; 2 false
#   up   Denver airports, HRRR: caught 42 of 100 hours of snow; 4 false
#   home snow       52 hours: snow 39 (75%), wet 11 (21%), dry 2 (4%); 24% of all snowy hours
#   home maybe     169 hours: snow 51 (30%), wet 77 (46%), dry 41 (24%); 31% of all snowy hours
#   home wet       318 hours: snow 52 (16%), wet 137 (43%), dry 129 (41%); 32% of all snowy hours
#   home clear    2251 hours: snow 22 (1%), wet 451 (20%), dry 1778 (79%); 13% of all snowy hours
#   home Denver airports, NBM: caught 13 of 61 hours of snow; 1 false
#   home Denver airports, HRRR: caught 29 of 61 hours of snow; 7 false
# "snow" going up held at 83% and "maybe" is a real middle. Going home the levels rank rightly, but two snowy hours in five sat under wet or clear: the forecast had too little snow.
# Hours in a row and neighboring sensors go together, so these are dozens of storms, not thousands of cases.
