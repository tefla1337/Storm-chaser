#!/usr/bin/env python3
"""Which runs are open and which were groomed, for the experimental storm maps, from each resort's own public run list.

  python3 pipeline/app_runs.py SITE_DIR      after the storm maps are copied into SITE_DIR/maps

The lists need no key or sign-in. The request says it is a script, and all nine answered that on Dec 23 2026; no robots.txt rules
the addresses out (Copper and Snowbird have none). One that stops answering is left alone, not worked around. Each is read about every three hours from 6 am to 3 pm Mountain, never in
the evening, when a resort may already show its runs as closed.
Writes, and app.yml publishes:
  data/run-status.json {mountain: {"d": the day it was read, "r": {run on our map: code}}}, copied to maps/status.json, where the maps read it.
                       Codes: g open and groomed, p partly groomed, o open and not groomed, c closed. A run the list lacks is left out. A mountain
                       whose list fails keeps its last one with that day on it.
  data/groomed.json    {mountain: {"runs": [names], "days": {day: one code a run, "-" for not listed}}}: one reading a morning, the first after 8 am,
                       to tell later which runs are groomed most nights.
Matching the lists' names to the map's is by hand where they differ (ALIAS), written with the maps (branch storm-maps, make/resort.py).
"""
import collections
import concurrent.futures as cf
import datetime as dt
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.request
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
FROM, UNTIL, EVERY, KEEP_AT = 6, 15, 2.75, 8        # hours, Mountain; EVERY is a little under 3 because the job is hourly and drifts
FEWEST = 40                                          # runs in a list that was read whole; the shortest (Highlands) has over 100
CODES = "gpoc"
ASPEN = "https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain="
URL = {"winterpark": "https://mtnpowder.com/feed?resortId=5", "steamboat": "https://mtnpowder.com/feed?resortId=6", "abasin": "https://mtnpowder.com/feed?resortId=93",
       "copper": "https://api.coppercolorado.com/api/v1/dor/drupal/trails", "snowbird": "https://api.snowbird.com/api/v1/dor/drupal/trails",
       "alta": "https://www.alta.com/lift-terrain-status", "jackson": "https://jacksonhole-prod.zaneray.com/api/all.json",
       "snowmass": ASPEN + "Snowmass", "highlands": ASPEN + "AspenHighlands"}
PARTS = {"altabird": ("alta", "snowbird")}           # one map, two lists


# ------------------------------------------------------------------ reading: each gives [(name, open, groomed)]
def powder(s):
    """"lower_open" is open; "open_ski_school_only" isn't, for you."""
    return [(t["Name"], "open" in t["StatusEnglish"] and "only" not in t["StatusEnglish"], t["Grooming"] == "Yes") for a in json.loads(s)["MountainAreas"] for t in a["Trails"]]


def powdr(s):
    return [(t["name"], "open" in t["status"], t["groom_status"] == "groomed") for t in json.loads(s) if t["type"] == "alpine_trail"]


def alta(s):
    found = re.findall(r'"name":("(?:[^"\\]|\\.)*"),"slug":"[^"]*","open":(\w+),"groomed":(\w+),"difficulty":"(?:green|blue|black)"', s)
    return [(json.loads(n), o == "true", g == "true") for n, o, g in found]


def jackson(s):
    return [(t["name"], t.get("openingStatus") == "OPEN", "Groomed" in (t.get("groomingStatus") or "")) for t in json.loads(s)["trails"].values() if t.get("trailLevel")]


def aspen(s):
    return [(t["name"], bool(t["isOpen"] or t["isDayOpen"]), bool(t["isGroomed"])) for a in json.loads(s)["areas"] or [] for t in a["trails"] or []]


READ = {"winterpark": powder, "steamboat": powder, "abasin": powder, "copper": powdr, "snowbird": powdr, "alta": alta, "jackson": jackson, "snowmass": aspen, "highlands": aspen}


def get(k):
    q = urllib.request.Request(URL[k], headers={"User-Agent": "ski-run-status-script/1.0"})
    return urllib.request.urlopen(q, timeout=30).read().decode("utf-8", "replace")


def listed(mountain, get):
    out = []
    for k in PARTS.get(mountain, (mountain,)):
        part = READ[k](get(k))
        if len(part) < FEWEST:
            raise ValueError(f"only {len(part)} runs in {k}'s list")
        out += part
    return out


# ------------------------------------------------------------------ matching names
ALIAS = {
    "winterpark": {"Baldy's": "Baldys Chute", "Jeff's": "Jeffs Chute", **{c + " Chute": "Alphabet Chutes" for c in "ABCDEFG"}},
    "copper": {"The Taco / Curecanti": "The Taco"},
    "altabird": {"Cirque Trail": "Cirque Traverse", "Three Bears": "3 Bears", "East Baldy Traverse": "East Baldy Traverse (EBT)", "West 2nd South On-Ramp": "W. 2nd S. On-Ramp"},
    "abasin": {**{f"Steep Gully {i}": f"SG {i}" for i in range(1, 6)}, **{f"{x} Tree Chute": "Tree Chutes 1-8" for x in ("1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th")},
               "David's Run": "1st Alley - David's Run", "4th Alley": "4th Alley (West Alley)", "Noth Fork": "North Fork", "West Gullly": "West Gully", "TB Glade": "TB Glades",
               "Cabin Glades": "Cabins Glades"},
    "highlands": {"Flip's Leap": "Filip's Leap", "Exibition": "Exhibition", "Riverside Dr.": "Riverside Drive", "T-Lazy Catwalk": "T-Lazy-7 Catwalk", "Troyer's Trail": "Troyer's",
                  "Heather-Bedlam": "Heatherbedlam", "Jerome": "Jerome Park"},
    "snowmass": {"West I": "West 1 & 2", "West II": "West 1 & 2"}}


def plain(s, base=False):
    """The name without accents, case, "the", "run" or "trail", its words sorted. base: also without (…), upper, lower and middle."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "and").replace("'", "")
    s = re.sub(r"\bst\b\.?", "saint", s)
    s = re.sub(r"\([^)]*\)|\b(upper|lower|middle|mid)\b", "", s) if base else re.sub(r"\((u|upper)\)", " upper", re.sub(r"\((l|lower)\)", " lower", s))
    w = re.sub(r"[^a-z0-9 ]", " ", re.sub(r"\b(the|run|trail)\b", "", s)).split()
    return " ".join(w if base else sorted(w))


# The literal name first ("Crags Run" is not "The Crags"), then looser and looser
WAYS = (lambda s: html.unescape(s).strip().lower(), plain, lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\band\b", "n", s.lower().replace("&", "and"))), lambda s: plain(s, True))


def matched(mountain, names, rows):
    """{name on our map: code}, for those the list has."""
    by = [collections.defaultdict(list) for _ in WAYS]
    for r in rows:
        for way, d in zip(WAYS, by):
            d[way(r[0])].append(r)
    out = {}
    for name in names:
        want = ALIAS.get(mountain, {}).get(name, name)
        hit = next((d[way(want)] for way, d in zip(WAYS, by) if way(want) and way(want) in d), None)
        if hit:
            groomed = [g for _, on, g in hit if on]
            out[name] = "c" if not groomed else "g" if all(groomed) else "p" if any(groomed) else "o"
    return out


# ------------------------------------------------------------------ keeping
def due(now, held):
    """Is it time to read the lists again?"""
    t = now.astimezone(MT)
    last = held.get("at") and dt.datetime.fromisoformat(held["at"])
    return FROM <= t.hour < UNTIL and not (last and now - last < dt.timedelta(hours=EVERY))


def keep(log, day, now_read):
    """Adds the morning's reading to the record, once a day a mountain."""
    for k, r in now_read.items():
        m = log.setdefault(k, {"runs": [], "days": {}})
        if day not in m["days"]:
            m["runs"] += [n for n in r if n not in m["runs"]]
            m["days"][day] = "".join(r.get(n, "-") for n in m["runs"])      # an older day is shorter: the runs added since weren't listed


def main(site, now=None, get=get):
    now = now or dt.datetime.now(dt.timezone.utc)
    maps, held_at, log_at = site / "maps", site / "data" / "run-status.json", site / "data" / "groomed.json"
    if not (maps / "data.json").exists():
        return print("no storm maps this time: run lists not read")
    held = json.loads(held_at.read_text(encoding="utf-8")) if held_at.exists() else {}
    if due(now, held):
        day = now.astimezone(MT).date().isoformat()
        ours = {k: [r[0] for r in m["runs"] if r[0] not in ("", "-")] for k, m in json.loads((maps / "data.json").read_text(encoding="utf-8")).items()}
        with cf.ThreadPoolExecutor(4) as pool:
            jobs = {k: pool.submit(lambda k=k: matched(k, ours[k], listed(k, get))) for k in ours}
        read = {}
        for k, j in jobs.items():
            try:
                read[k] = j.result()
            except Exception as e:              # one resort's list, whatever is wrong with it, never holds up the rest
                print(f"::warning::{k}: run list not read ({type(e).__name__}: {e})", file=sys.stderr)
        held = {"at": now.isoformat(timespec="seconds"), "maps": held.get("maps", {}) | {k: {"d": day, "r": r} for k, r in read.items()}}
        held_at.write_text(json.dumps(held, separators=(",", ":")), encoding="utf-8")
        if now.astimezone(MT).hour >= KEEP_AT:
            log = json.loads(log_at.read_text(encoding="utf-8")) if log_at.exists() else {}
            keep(log, day, read)
            log_at.write_text(json.dumps(log, separators=(",", ":"), sort_keys=True), encoding="utf-8")
        print("run lists:", {k: {c: list(r.values()).count(c) for c in CODES} for k, r in read.items()})
    if held.get("maps"):                        # nothing read yet: the maps keep the copy they came with
        (maps / "status.json").write_text(json.dumps(held["maps"], separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
