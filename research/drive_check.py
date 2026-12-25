#!/usr/bin/env python3
"""Does app_drive.py know what the road will be like?   python3 research/drive_check.py CACHE_DIR FIRST LAST [FIRST LAST ...]      (dates; one file a day is kept)

Truth: Colorado DOT's pavement sensors at the 11 spots below (Iowa State's archive): an hour is snowy when at least half its readings say Snow, Ice or Frost, else dry when Dry
  is the state most often read, else wet.
Forecast: the 2 am Mountain runs of HRRR and NBM, as a 3:55 am check has them. Sensor: the hour before 2:55 am, since readings reach the archive an hour or so late.
Estimates: the sensors in HIDDEN are hidden in turn, and each is estimated from its two neighbors as app_drive.py does for a spot that has none.
Scored: app_drive.road() itself, for the hours 5 to 8 am (up) and noon to 3 pm (home). Also NBM's and HRRR's 0.02" or more an hour at three Denver airports against snow in their reports.

HOW THE RULE CAME ABOUT (Dec 24 2026; the author's account, which the commits can't all show)
  1. NBM or the sensor going up, HRRR alone going home, snow yes or no: chosen on Dec 8 to 23 2026, tested on Nov 10 to Dec 7 (commit 4c9b3b7 has it and its counts: up 125 of 144
     snowy hours caught, 45 of the 170 called snowy were not).
  2. Aybars found that too many. Most of the false hours were wet roads, few dry, and pavement temperature told many of them apart. The levels and the numbers in road() were
     then set on SET below, which includes every day looked at before.
  3. TEST: the winter before, read once, after the rule was written down.
  4. The estimates for spots without a sensor: Aybars's idea. The rule was set on SET, then read once on the same TEST winter, whose days 3. had seen, though not these pairs. On SET the
     expected pavement temperature at the pass (the neighbor's, less how much colder the pass was forecast) was tried and left out: with the pass's own forecast in, it told nothing more.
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
SENSORS = {next(iter(v[5])): {"lat": v[2], "lon": v[3]} for k, v in ad.SPOTS.items() if k in ad.OWN} | {"CO139": {"lat": 39.9855, "lon": -105.8299}}
AIRPORTS = {"DEN": {"lat": 39.8466, "lon": -104.6562}, "BJC": {"lat": 39.9088, "lon": -105.1172}, "APA": {"lat": 39.5599, "lon": -104.8484}}
EXTRA = {"CO070": {"lat": 39.5296, "lon": -106.2169}, "CO125": {"lat": 39.6879, "lon": -105.8829}}          # Vail Pass, and US-6 at the foot of Loveland Pass: hidden only
HIDDEN = {"high": {"CO070": ("CO154", "CO157"), "CO124": ("CO164", "CO157"), "CO157": ("CO069", "CO124"), "CO125": ("CO164", "CO124")},
          "lower": {"CO190": ("CO008", "CO191"), "CO191": ("CO190", "CO164"), "CO155": ("CO069", "CO154"), "CO154": ("CO155", "CO157")}}
POINTS, LEADS = SENSORS | EXTRA | AIRPORTS, range(1, 17)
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
        road = pool.submit(ask, "rwis.py", [("network", "CO_RWIS"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"), ("vars", "tfs0"), ("vars", "tfs0_text"), *span] + [("stations", s) for s in SENSORS | EXTRA])
        sky = pool.submit(ask, "asos.py", [("data", "wxcodes"), ("tz", "UTC"), ("format", "onlycomma"), ("latlon", "no"), *span] + [("station", s) for s in ad.AIR])
        got = {d: x for d, x in zip(days, pool.map(safe, days)) if x}
    seen, table, snowing, snowy = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(bool), set()
    for r in road.result():
        if r["tfs0_text"]:
            seen[r["station"], r["obtime"][:13]].append(r["tfs0_text"])
            table[r["obtime"][:10]].append(r)
    reports = collections.defaultdict(list)
    for r in sky.result():
        snowing[r["station"], r["valid"][:13]] |= "SN" in r["wxcodes"]
        reports[r["valid"][:10]].append((r["station"], dt.datetime.strptime(r["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC), r["wxcodes"], ""))
    for d, x in got.items():
        run = ad.at(d, dt.time(2))
        text = "station,obtime,tfs0,tfs0_text\n" + "".join(f"{r['station']},{r['obtime']},{r['tfs0']},{r['tfs0_text']}\n" for r in table[f"{run:%Y-%m-%d}"])
        read = ad.pavement(text, run + dt.timedelta(minutes=55))
        total = lambda s, f: x["hrrr"][f"{f}"][s][0] if f else 0  # noqa: E731
        for f in (4, 5, 6, 11, 12, 13):
            up, passed = f < 9, run + (f - 0.5) * H
            use = {s: y for s, y in read.items() if y["at"] >= ad.am.iso(run - H) and (not up or passed - ad.when(y["at"]) <= ad.CARRY * H)}
            for s in SENSORS | EXTRA:
                states = seen.get((s, f"{run + (f - 1) * H:%Y-%m-%d %H}"))
                try:
                    h, n = max(0, total(s, f) - total(s, f - 3)), sum(x["nbm"][f"{g}"][s] for g in (f - 2, f - 1, f))
                    h, n = round(h, 2), round(n, 2)                      # as app_drive.py has them; so is the temperature
                    hour = {"last3": n if up else h, "both3": min(h, n), "most3": max(h, n), "nbm": n, "temp": round(x["hrrr"][f"{f}"][s][1])}
                except (KeyError, TypeError):
                    continue
                if not states:
                    continue
                truth = "snow" if 2 * sum(y in ad.SLICK for y in states) >= len(states) else "dry" if max(states, key=states.count) == "Dry" else "wet"
                if s in SENSORS and s in read and read[s]["at"] >= ad.am.iso(run - H):
                    snowy |= {d} if truth == "snow" else set()
                    counts["up" if up else "home", ad.road(hour, [use[s]] if s in use else [], True, up)][truth] += 1
                if up and s in ("CO220", "CO008") and s in read and read[s]["at"] >= ad.am.iso(run - H):
                    k = {"CO220": "denver", "CO008": "golden"}[s]
                    now = run + dt.timedelta(minutes=115)
                    for name, air in (("sensor only", None), ("with airports", ad.snowing(reports[f"{now:%Y-%m-%d}"], now))):
                        counts["Denver, " + name, ad.expect(k, hour, read, {}, air, passed, True)][truth] += 1
                for kind, pairs in HIDDEN.items():
                    if up and s in pairs:
                        level = ad.road(hour, [use[c] for c in pairs[s] if c in use], False, True)
                        counts[kind, level][truth] += 1
                        counts[s, level][truth] += 1
                        if s in use:
                            counts[kind + ", not hidden", ad.road(hour, [use[s]], True, True)][truth] += 1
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
    for way in ("up", "home", *(k + n for k in HIDDEN for n in ("", ", not hidden")), *HIDDEN["high"], "Denver, sensor only", "Denver, with airports"):
        whole = sum(c["snow"] for (w, _), c in counts.items() if w == way)
        for level in ("snow", "maybe", "wet", "clear", "unknown"):
            if c := counts.get((way, level)):
                print(f"{way:23}{level:8}{sum(c.values()):5} hours: " + ", ".join(f"{k} {c[k]} ({c[k] / sum(c.values()):.0%})" for k in ("snow", "wet", "dry")) + f"; {c['snow'] / max(whole, 1):.0%} of all snowy hours")
        for m in ("NBM", "HRRR") if way in ("up", "home") else ():
            c, no = counts[way, f"Denver airports, {m}"], "snow didn't"
            print(f"{way:5}Denver airports, {m}: caught {c['snow fell']} of {c['snow fell'] + c['none fell']} hours of snow; {c[no]} false")


if __name__ == "__main__":
    main()

# RESULT (Dec 24 2026; "up" and "home" counted again Dec 25 with the forecast rounded as the page rounds it, which moved a few hours). "high" and "lower" are estimates of a hidden sensor, "not hidden" what that sensor itself would have given when it had a reading, then each high one.
# SET: 2025-12-01 to 2026-03-07 and 2026-11-10 to 2026-12-23
#   141 days, 67 with a snowy road
#   up                     snow      764 hours: snow 630 (82%), wet 110 (14%), dry 24 (3%); 76% of all snowy hours
#   up                     maybe     247 hours: snow 124 (50%), wet 91 (37%), dry 32 (13%); 15% of all snowy hours
#   up                     wet       689 hours: snow 48 (7%), wet 570 (83%), dry 71 (10%); 6% of all snowy hours
#   up                     clear    2893 hours: snow 28 (1%), wet 167 (6%), dry 2698 (93%); 3% of all snowy hours
#   up   Denver airports, NBM: caught 51 of 85 hours of snow; 8 false
#   up   Denver airports, HRRR: caught 38 of 85 hours of snow; 7 false
#   home                   snow      126 hours: snow 88 (70%), wet 27 (21%), dry 11 (9%); 42% of all snowy hours
#   home                   maybe     229 hours: snow 81 (35%), wet 73 (32%), dry 75 (33%); 39% of all snowy hours
#   home                   wet       399 hours: snow 20 (5%), wet 168 (42%), dry 211 (53%); 10% of all snowy hours
#   home                   clear    3804 hours: snow 19 (0%), wet 382 (10%), dry 3403 (89%); 9% of all snowy hours
#   home Denver airports, NBM: caught 20 of 40 hours of snow; 8 false
#   home Denver airports, HRRR: caught 22 of 40 hours of snow; 12 false
#   high                   snow      357 hours: snow 300 (84%), wet 19 (5%), dry 38 (11%); 70% of all snowy hours
#   high                   maybe     230 hours: snow 97 (42%), wet 74 (32%), dry 59 (26%); 23% of all snowy hours
#   high                   wet       307 hours: snow 20 (7%), wet 67 (22%), dry 220 (72%); 5% of all snowy hours
#   high                   clear     617 hours: snow 9 (1%), wet 18 (3%), dry 590 (96%); 2% of all snowy hours
#   high                   unknown     6 hours: snow 0 (0%), wet 0 (0%), dry 6 (100%); 0% of all snowy hours
#   high, not hidden       snow      424 hours: snow 349 (82%), wet 41 (10%), dry 34 (8%); 82% of all snowy hours
#   high, not hidden       maybe     103 hours: snow 48 (47%), wet 20 (19%), dry 35 (34%); 11% of all snowy hours
#   high, not hidden       wet       134 hours: snow 15 (11%), wet 92 (69%), dry 27 (20%); 4% of all snowy hours
#   high, not hidden       clear     850 hours: snow 13 (2%), wet 22 (3%), dry 815 (96%); 3% of all snowy hours
#   lower                  snow      274 hours: snow 219 (80%), wet 44 (16%), dry 11 (4%); 70% of all snowy hours
#   lower                  maybe     173 hours: snow 74 (43%), wet 54 (31%), dry 45 (26%); 24% of all snowy hours
#   lower                  wet       357 hours: snow 15 (4%), wet 181 (51%), dry 161 (45%); 5% of all snowy hours
#   lower                  clear     854 hours: snow 6 (1%), wet 110 (13%), dry 738 (86%); 2% of all snowy hours
#   lower                  unknown    26 hours: snow 0 (0%), wet 14 (54%), dry 12 (46%); 0% of all snowy hours
#   lower, not hidden      snow      287 hours: snow 223 (78%), wet 50 (17%), dry 14 (5%); 71% of all snowy hours
#   lower, not hidden      maybe      97 hours: snow 59 (61%), wet 29 (30%), dry 9 (9%); 19% of all snowy hours
#   lower, not hidden      wet       274 hours: snow 20 (7%), wet 226 (82%), dry 28 (10%); 6% of all snowy hours
#   lower, not hidden      clear    1026 hours: snow 12 (1%), wet 98 (10%), dry 916 (89%); 4% of all snowy hours
#   CO070                  snow      127 hours: snow 89 (70%), wet 4 (3%), dry 34 (27%); 82% of all snowy hours
#   CO070                  maybe      40 hours: snow 16 (40%), wet 2 (5%), dry 22 (55%); 15% of all snowy hours
#   CO070                  wet       100 hours: snow 0 (0%), wet 1 (1%), dry 99 (99%); 0% of all snowy hours
#   CO070                  clear     153 hours: snow 3 (2%), wet 0 (0%), dry 150 (98%); 3% of all snowy hours
#   CO070                  unknown     3 hours: snow 0 (0%), wet 0 (0%), dry 3 (100%); 0% of all snowy hours
#   CO124                  snow       78 hours: snow 73 (94%), wet 5 (6%), dry 0 (0%); 66% of all snowy hours
#   CO124                  maybe      78 hours: snow 33 (42%), wet 31 (40%), dry 14 (18%); 30% of all snowy hours
#   CO124                  wet        86 hours: snow 4 (5%), wet 21 (24%), dry 61 (71%); 4% of all snowy hours
#   CO124                  clear     178 hours: snow 0 (0%), wet 3 (2%), dry 175 (98%); 0% of all snowy hours
#   CO124                  unknown     3 hours: snow 0 (0%), wet 0 (0%), dry 3 (100%); 0% of all snowy hours
#   CO157                  snow      101 hours: snow 91 (90%), wet 7 (7%), dry 3 (3%); 71% of all snowy hours
#   CO157                  maybe      67 hours: snow 23 (34%), wet 28 (42%), dry 16 (24%); 18% of all snowy hours
#   CO157                  wet        90 hours: snow 10 (11%), wet 38 (42%), dry 42 (47%); 8% of all snowy hours
#   CO157                  clear     158 hours: snow 5 (3%), wet 15 (9%), dry 138 (87%); 4% of all snowy hours
#   CO125                  snow       51 hours: snow 47 (92%), wet 3 (6%), dry 1 (2%); 59% of all snowy hours
#   CO125                  maybe      45 hours: snow 25 (56%), wet 13 (29%), dry 7 (16%); 32% of all snowy hours
#   CO125                  wet        31 hours: snow 6 (19%), wet 7 (23%), dry 18 (58%); 8% of all snowy hours
#   CO125                  clear     128 hours: snow 1 (1%), wet 0 (0%), dry 127 (99%); 1% of all snowy hours
#   Denver, sensor only    snow       16 hours: snow 9 (56%), wet 7 (44%), dry 0 (0%); 38% of all snowy hours
#   Denver, sensor only    maybe      23 hours: snow 9 (39%), wet 13 (57%), dry 1 (4%); 38% of all snowy hours
#   Denver, sensor only    wet        39 hours: snow 3 (8%), wet 30 (77%), dry 6 (15%); 12% of all snowy hours
#   Denver, sensor only    clear     723 hours: snow 3 (0%), wet 10 (1%), dry 710 (98%); 12% of all snowy hours
#   Denver, with airports  snow       16 hours: snow 9 (56%), wet 7 (44%), dry 0 (0%); 38% of all snowy hours
#   Denver, with airports  maybe      33 hours: snow 13 (39%), wet 18 (55%), dry 2 (6%); 54% of all snowy hours
#   Denver, with airports  wet        30 hours: snow 0 (0%), wet 25 (83%), dry 5 (17%); 0% of all snowy hours
#   Denver, with airports  clear     722 hours: snow 2 (0%), wet 10 (1%), dry 710 (98%); 8% of all snowy hours
# TEST: 2024-12-05 to 2025-02-28
#   86 days, 50 with a snowy road
#   up                     snow      782 hours: snow 647 (83%), wet 111 (14%), dry 24 (3%); 93% of all snowy hours
#   up                     maybe      73 hours: snow 32 (44%), wet 25 (34%), dry 16 (22%); 5% of all snowy hours
#   up                     wet       485 hours: snow 9 (2%), wet 387 (80%), dry 89 (18%); 1% of all snowy hours
#   up                     clear    1475 hours: snow 9 (1%), wet 65 (4%), dry 1401 (95%); 1% of all snowy hours
#   up                     unknown     2 hours: snow 0 (0%), wet 0 (0%), dry 2 (100%); 0% of all snowy hours
#   up   Denver airports, NBM: caught 44 of 100 hours of snow; 2 false
#   up   Denver airports, HRRR: caught 42 of 100 hours of snow; 4 false
#   home                   snow       53 hours: snow 40 (75%), wet 11 (21%), dry 2 (4%); 24% of all snowy hours
#   home                   maybe     170 hours: snow 50 (29%), wet 78 (46%), dry 42 (25%); 30% of all snowy hours
#   home                   wet       322 hours: snow 52 (16%), wet 136 (42%), dry 134 (42%); 32% of all snowy hours
#   home                   clear    2245 hours: snow 22 (1%), wet 451 (20%), dry 1772 (79%); 13% of all snowy hours
#   home Denver airports, NBM: caught 13 of 61 hours of snow; 1 false
#   home Denver airports, HRRR: caught 29 of 61 hours of snow; 7 false
#   high                   snow      253 hours: snow 181 (72%), wet 20 (8%), dry 52 (21%); 75% of all snowy hours
#   high                   maybe     166 hours: snow 58 (35%), wet 58 (35%), dry 50 (30%); 24% of all snowy hours
#   high                   wet       136 hours: snow 2 (1%), wet 26 (19%), dry 108 (79%); 1% of all snowy hours
#   high                   clear     204 hours: snow 0 (0%), wet 21 (10%), dry 183 (90%); 0% of all snowy hours
#   high                   unknown    12 hours: snow 0 (0%), wet 3 (25%), dry 9 (75%); 0% of all snowy hours
#   high, not hidden       snow      309 hours: snow 232 (75%), wet 44 (14%), dry 33 (11%); 97% of all snowy hours
#   high, not hidden       maybe      22 hours: snow 2 (9%), wet 8 (36%), dry 12 (55%); 1% of all snowy hours
#   high, not hidden       wet        62 hours: snow 1 (2%), wet 48 (77%), dry 13 (21%); 0% of all snowy hours
#   high, not hidden       clear     376 hours: snow 4 (1%), wet 28 (7%), dry 344 (91%); 2% of all snowy hours
#   lower                  snow      240 hours: snow 173 (72%), wet 55 (23%), dry 12 (5%); 79% of all snowy hours
#   lower                  maybe     133 hours: snow 37 (28%), wet 54 (41%), dry 42 (32%); 17% of all snowy hours
#   lower                  wet       273 hours: snow 8 (3%), wet 94 (34%), dry 171 (63%); 4% of all snowy hours
#   lower                  clear     374 hours: snow 0 (0%), wet 43 (11%), dry 331 (89%); 0% of all snowy hours
#   lower                  unknown    12 hours: snow 0 (0%), wet 0 (0%), dry 12 (100%); 0% of all snowy hours
#   lower, not hidden      snow      239 hours: snow 190 (79%), wet 38 (16%), dry 11 (5%); 88% of all snowy hours
#   lower, not hidden      maybe      36 hours: snow 18 (50%), wet 13 (36%), dry 5 (14%); 8% of all snowy hours
#   lower, not hidden      wet       215 hours: snow 7 (3%), wet 169 (79%), dry 39 (18%); 3% of all snowy hours
#   lower, not hidden      clear     541 hours: snow 2 (0%), wet 26 (5%), dry 513 (95%); 1% of all snowy hours
#   CO070                  snow       98 hours: snow 39 (40%), wet 11 (11%), dry 48 (49%); 95% of all snowy hours
#   CO070                  maybe      35 hours: snow 2 (6%), wet 7 (20%), dry 26 (74%); 5% of all snowy hours
#   CO070                  wet        48 hours: snow 0 (0%), wet 3 (6%), dry 45 (94%); 0% of all snowy hours
#   CO070                  clear      77 hours: snow 0 (0%), wet 2 (3%), dry 75 (97%); 0% of all snowy hours
#   CO124                  snow       60 hours: snow 58 (97%), wet 2 (3%), dry 0 (0%); 55% of all snowy hours
#   CO124                  maybe      74 hours: snow 45 (61%), wet 16 (22%), dry 13 (18%); 43% of all snowy hours
#   CO124                  wet        49 hours: snow 2 (4%), wet 8 (16%), dry 39 (80%); 2% of all snowy hours
#   CO124                  clear      72 hours: snow 0 (0%), wet 5 (7%), dry 67 (93%); 0% of all snowy hours
#   CO157                  snow       95 hours: snow 84 (88%), wet 7 (7%), dry 4 (4%); 88% of all snowy hours
#   CO157                  maybe      57 hours: snow 11 (19%), wet 35 (61%), dry 11 (19%); 12% of all snowy hours
#   CO157                  wet        39 hours: snow 0 (0%), wet 15 (38%), dry 24 (62%); 0% of all snowy hours
#   CO157                  clear      55 hours: snow 0 (0%), wet 14 (25%), dry 41 (75%); 0% of all snowy hours
#   CO157                  unknown    12 hours: snow 0 (0%), wet 3 (25%), dry 9 (75%); 0% of all snowy hours
#   Denver, sensor only    snow       34 hours: snow 31 (91%), wet 1 (3%), dry 2 (6%); 79% of all snowy hours
#   Denver, sensor only    maybe      13 hours: snow 8 (62%), wet 4 (31%), dry 1 (8%); 21% of all snowy hours
#   Denver, sensor only    wet        82 hours: snow 0 (0%), wet 71 (87%), dry 11 (13%); 0% of all snowy hours
#   Denver, sensor only    clear     387 hours: snow 0 (0%), wet 8 (2%), dry 379 (98%); 0% of all snowy hours
#   Denver, with airports  snow       34 hours: snow 31 (91%), wet 1 (3%), dry 2 (6%); 79% of all snowy hours
#   Denver, with airports  maybe      25 hours: snow 8 (32%), wet 7 (28%), dry 10 (40%); 21% of all snowy hours
#   Denver, with airports  wet        78 hours: snow 0 (0%), wet 68 (87%), dry 10 (13%); 0% of all snowy hours
#   Denver, with airports  clear     379 hours: snow 0 (0%), wet 8 (2%), dry 371 (98%); 0% of all snowy hours
# "snow" going up held at 83% and "maybe" is a real middle. Going home the levels rank rightly, but two snowy hours in five sat under wet or clear: the forecast had too little snow.
# Estimates: "snow" fell from 84% to 72% at the high sensors, but the sensors themselves fell to 75% there too, nearly all of it Vail Pass (CO070), whose pavement was often dry in snow. "wet" and
# "clear" together held 2 snowy hours of 340. "wet" is no better than a guess between wet and dry. The estimate says "maybe" far more often than a sensor would. CO125 had no readings that winter.
# "with airports" (Denver and Golden) was made after Dec 22 2026, for that day: on SET it moved 4 of 6 missed snowy hours to "maybe", 3 of them that day's, and on TEST it only added 12 false ones.
# Hours in a row and neighboring sensors go together, so these are dozens of storms, not thousands of cases.
