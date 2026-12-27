#!/usr/bin/env python3
"""Which runs are open and which were groomed, for the experimental storm maps, from each resort's own public run list.

  python3 pipeline/app_runs.py SITE_DIR      after the storm maps are copied into SITE_DIR/maps

The lists need no key or sign-in. The request says it is a script, and all nine answered that on Dec 23 2026; no robots.txt rules the addresses out
(Copper and Snowbird have none). One that stops answering is left alone, not worked around. Each is read about every three hours from 6 am to 2 pm
Mountain, or the next hour after a reading that failed; not later, because resorts mark runs closed from early afternoon (Highlands: 37 at 2:13 pm, 43 at 2:39).
WHAT IS REFUSED, so a changed list can't pass as "all closed" or "nothing groomed": a list with a word the tables below don't know on more than five of
its runs, with fewer than 80 runs, with fewer than half of the map's runs in it, or with nothing open (before the lifts start; a whole mountain on hold
looks the same). Up to five runs with such a word get no code, and a warning names them (Dec 24 2026: Copper's new "expected" on three runs had held back
the other 159); Alta and Aspen send true or false, where anything else refuses the list. A refused mountain
keeps its last reading with that day on it. The day is the list's own where it gives one (DATED: the snow report's; at Alta the newest run's, as nearly all are
stamped each morning). Copper and Snowbird stamp a run only when it changes, so a quiet day looked like an old list (Dec 26 2026); Jackson and Aspen's two
give nothing. A list that stopped being updated at one of those five would pass as today's.
Writes, and app.yml publishes:
  data/run-status.json {mountain: {"at": when it was read, "d": its day, "r": {run on our map: code}}}, copied to maps/status.json, where the maps read it.
                       Codes: g open and groomed, p partly groomed, o open and not groomed, h partly open, c closed. A run the list lacks is left out.
                       "seen": {run: the last day any reading had it open}, so a bowl shut for a day by wind or patrol can be told from one that has not opened yet
                       (Jackson's Headwall: open Dec 24 and 25 2026, closed Dec 26). maps/status.json has "seen" for closed runs only, from the last LATELY days.
                       "wait": runs the list has on hold or expected to open. They count as closed.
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
LATELY = 14                                         # days a closed run keeps its last open day on the maps; the maps decide how many they use
FROM, UNTIL, EVERY, KEEP_AT = 6, 14, 2.75, 8        # hours, Mountain; EVERY is a little under 3 because the job is hourly and drifts
ODD = 5                                             # runs with an unknown word a list may have
FEWEST, SHARE = 80, 0.5                             # runs in a list that was read whole (the shortest, Highlands', has 126), and the map's runs found in it (84% or more on Dec 23)
NIGHT = 6                                           # before this hour a reading still belongs to the day before
CODES = "gpohc"
ASPEN = "https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain="
URL = {"winterpark": "https://mtnpowder.com/feed?resortId=5", "steamboat": "https://mtnpowder.com/feed?resortId=6", "abasin": "https://mtnpowder.com/feed?resortId=93",
       "copper": "https://api.coppercolorado.com/api/v1/dor/drupal/trails", "snowbird": "https://api.snowbird.com/api/v1/dor/drupal/trails",
       "alta": "https://www.alta.com/lift-terrain-status", "jackson": "https://jacksonhole-prod.zaneray.com/api/all.json",
       "snowmass": ASPEN + "Snowmass", "highlands": ASPEN + "AspenHighlands"}
PARTS = {"altabird": ("alta", "snowbird")}           # one map, two lists


# ------------------------------------------------------------------ reading: each gives [(name, open: True, False or "part", groomed)], None for a word we don't know
OPEN = {"open": True, "OPEN": True, "closed": False, "CLOSED": False, "lower_open": "part", "upper_open": "part", "partially_open": "part", "closed_race_in_progress": False,
        "open_ski_school_only": False, "hold": False, "on_hold": False, "expected": False}      # expected to open, not open yet
WAIT = {"hold", "on_hold", "expected"}               # closed for now, by the list's own word
GROOMED = {"Yes": True, "No": False, "groomed": True, "not_groomed": False, "": False, "Groomed AM": True, "Groomed PM": True}
YES = {"true": True, "false": False, True: True, False: False}
DATED = {**dict.fromkeys(("winterpark", "steamboat", "abasin"), re.compile(r'"SnowReport":\{"LastUpdate":"(\d{4}-\d\d-\d\d)')), "alta": re.compile(r'"updated_at":"(\d{4}-\d\d-\d\d)')}


class NothingOpen(Exception):
    pass


def powder(s):
    return [(t["Name"], OPEN.get(t["StatusEnglish"]), GROOMED.get(t["Grooming"])) for a in json.loads(s)["MountainAreas"] for t in a["Trails"]]


def powdr(s):
    return [(t["name"], OPEN.get(t["status"]), GROOMED.get(t["groom_status"])) for t in json.loads(s) if t["type"] == "alpine_trail"]


def alta(s):
    found = re.findall(r'"name":("(?:[^"\\]|\\.)*"),"slug":"[^"]*","open":(\w+),"groomed":(\w+),"difficulty":"(?:green|blue|black)"', s)
    return [(json.loads(n), YES[o], YES[g]) for n, o, g in found]


def jackson(s):
    return [(t["name"], OPEN.get(t["openingStatus"]), GROOMED.get(t["groomingStatus"])) for t in json.loads(s)["trails"].values() if t.get("trailLevel") and "openingStatus" in t]


def aspen(s):
    return [(t["name"], YES[t["isOpen"]] or YES[t["isDayOpen"]], YES[t["isGroomed"]]) for a in json.loads(s)["areas"] or [] for t in a["trails"] or []]


def waiting(k, s):
    """The names a list has on hold or expected to open. Only these four kinds of list have such a word."""
    if k in ("winterpark", "steamboat", "abasin"):
        return {t["Name"] for a in json.loads(s)["MountainAreas"] for t in a["Trails"] if t["StatusEnglish"] in WAIT}
    return {t["name"] for t in json.loads(s) if t["status"] in WAIT} if k in ("copper", "snowbird") else set()


READ = {"winterpark": powder, "steamboat": powder, "abasin": powder, "copper": powdr, "snowbird": powdr, "alta": alta, "jackson": jackson, "snowmass": aspen, "highlands": aspen}


def get(k):
    q = urllib.request.Request(URL[k], headers={"User-Agent": "ski-run-status-script/1.0"})
    return urllib.request.urlopen(q, timeout=30).read().decode("utf-8", "replace")


def listed(mountain, get):
    """(its runs, the oldest of its lists' own days or None, the names on hold). Each list is judged alone: one resort's error page can't hide behind its neighbor's list."""
    out, days, wait = [], [], set()
    for k in PARTS.get(mountain, (mountain,)):
        s = get(k)
        rows = READ[k](s)
        odd = [r[0] for r in rows if None in r[1:]]
        if len(odd) > ODD:
            raise ValueError(f"{len(odd)} runs in {k}'s list have a word we don't know")
        if odd:
            print(f"::warning::{k}: left out for a word we don't know: {', '.join(odd)}", file=sys.stderr)
        if len(rows) < FEWEST:
            raise ValueError(f"only {len(rows)} runs in {k}'s list")
        if not any(on for _, on, _ in rows):
            raise NothingOpen(k)
        stamps = DATED[k].findall(s) if k in DATED else []
        out += rows
        wait |= waiting(k, s)
        days += [max(stamps)] if stamps else []
    return out, min(days, default=None), wait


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


def half(s):
    """Which part of a run a name means: upper, lower, middle or none."""
    w = set(re.findall(r"[a-z]+", s.lower()))
    return {p for p, q in (("upper", {"upper", "u"}), ("lower", {"lower", "l"}), ("middle", {"middle", "mid"})) if w & q}


def code(hit):
    on, groomed = [r[1] for r in hit], [r[2] for r in hit]
    if not any(on):
        return "c"
    if any(x is not True for x in on):
        return "h"
    return "g" if all(groomed) else "p" if any(groomed) else "o"


def matched(mountain, names, rows):
    """{name on our map: code}, for those the list has. A run whose lower part has a line of its own on the map is matched to the rest of it only."""
    by, own = [collections.defaultdict(list) for _ in WAYS], {plain(n) for n in names}
    for r in rows:
        for way, d in zip(WAYS, by):
            d[way(r[0])].append(r)
    out = {}
    for name in names:
        want = ALIAS.get(mountain, {}).get(name, name)
        way, d = next(((way, d) for way, d in zip(WAYS, by) if way(want) and way(want) in d), (None, None))
        hit = d[way(want)] if d else []
        if d is by[-1]:
            hit = [r for r in hit if not half(r[0])] if half(want) else [r for r in hit if plain(r[0]) not in own]
        if hit and not any(None in r[1:] for r in hit):          # a word we don't know: no code, and never a similar name's
            out[name] = code(hit)
    if len(out) < SHARE * len(set(names)):
        raise ValueError(f"only {len(out)} of the map's {len(set(names))} runs are in the list")
    return out


# ------------------------------------------------------------------ keeping
def due(now, had):
    """Is it time to read this mountain's list again? had: its last reading."""
    last = had and dt.datetime.fromisoformat(had["at"])
    return FROM <= now.astimezone(MT).hour < UNTIL and not (last and now - last < dt.timedelta(hours=EVERY))


def keep(log, day, now_read):
    """Adds the morning's reading to the record, once a day a mountain."""
    for k, r in now_read.items():
        m = log.setdefault(k, {"runs": [], "days": {}})
        if day not in m["days"]:
            m["runs"] += [n for n in r if n not in m["runs"]]
            m["days"][day] = "".join(r.get(n, "-") for n in m["runs"])      # an older day is shorter: the runs added since weren't listed


def last_open(before, log, day, codes):
    """{run: the last day a reading had it open}. before: the same from the reading before this one, or None the first time, when the mornings kept so far stand in."""
    seen = dict(before or {})
    if before is None:
        for d in sorted((log or {}).get("days", {})):
            seen |= {n: d for n, c in zip(log["runs"], log["days"][d]) if c in "gpoh"}
    return seen | {n: day for n, c in codes.items() if c != "c"}


def for_maps(x):
    """What the maps get of a reading: the last open day only of runs closed now, and only if it was lately."""
    oldest = (dt.date.fromisoformat(x["d"]) - dt.timedelta(days=LATELY)).isoformat()
    seen = {n: d for n, d in x.get("seen", {}).items() if x["r"].get(n) == "c" and d >= oldest}
    more = {k: v for k, v in (("seen", seen), ("wait", x.get("wait"))) if v}
    return {"d": x["d"], "r": x["r"], **({"at": x["at"], **more} if more else {})}


def main(site, now=None, get=get):
    """0, or 1 when more than half of the mountains could not be read: one resort being down is its own trouble, and a warning."""
    now = now or dt.datetime.now(dt.timezone.utc)
    maps, held_at, log_at = site / "maps", site / "data" / "run-status.json", site / "data" / "groomed.json"
    if not (maps / "data.json").exists():
        print("no storm maps this time: run lists not read")
        return 0
    held = json.loads(held_at.read_text(encoding="utf-8")) if held_at.exists() else {}
    log = json.loads(log_at.read_text(encoding="utf-8")) if log_at.exists() else {}
    day = (now.astimezone(MT) - dt.timedelta(hours=NIGHT)).date().isoformat()
    ours = {k: [r[0] for r in m["runs"] if r[0] not in ("", "-")] for k, m in json.loads((maps / "data.json").read_text(encoding="utf-8")).items()}

    def one(k):
        rows, own, wait = listed(k, get)
        d, r = min(day, own or day), matched(k, ours[k], rows)
        held_up = [n for n, c in matched(k, ours[k], [(n, n in wait, False) for n, _, _ in rows]).items() if c == "o" and r.get(n) == "c"] if wait else []
        return {"at": now.isoformat(timespec="seconds"), "d": d, "r": r, "seen": last_open(held.get(k, {}).get("seen"), log.get(k), d, r), **({"wait": held_up} if held_up else {})}
    with cf.ThreadPoolExecutor(4) as pool:
        jobs = {k: pool.submit(one, k) for k in ours if due(now, held.get(k))}
    read, failed = {}, 0
    for k, j in jobs.items():
        try:
            read[k] = j.result()
        except NothingOpen as e:
            print(f"{k}: nothing open on {e}'s list, so it is read again next hour")
        except Exception as e:                  # one resort's list, whatever is wrong with it, never holds up the rest
            failed += 1
            print(f"::warning::{k}: run list not used ({type(e).__name__}: {e})", file=sys.stderr)
    if read:
        held |= read
        held_at.write_text(json.dumps(held, separators=(",", ":")), encoding="utf-8")
        if now.astimezone(MT).hour >= KEEP_AT:
            keep(log, day, {k: x["r"] for k, x in read.items() if x["d"] == day})
            log_at.write_text(json.dumps(log, separators=(",", ":"), sort_keys=True), encoding="utf-8")
        print("run lists:", {k: {c: list(x["r"].values()).count(c) for c in CODES} for k, x in read.items()})
    # A mountain never read keeps the copy the maps came with
    came = json.loads((maps / "status.json").read_text(encoding="utf-8")) if (maps / "status.json").exists() else {}
    (maps / "status.json").write_text(json.dumps(came | {k: for_maps(x) for k, x in held.items() if k in ours}, separators=(",", ":")), encoding="utf-8")
    return int(failed > len(ours) / 2)


if __name__ == "__main__":
    sys.exit(main(pathlib.Path(sys.argv[1])))
