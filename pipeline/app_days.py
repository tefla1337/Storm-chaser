"""What the web app says about single ski days: the weather of each day, the next day's snow by part of the day, avalanche danger, and
weather alerts on the way. Used by app_data.py; standard library only (snow_by_part also needs snow_hours.py's own imports).

A SKI-DAY READ, NOT A CHASE CALL. A day's word says how good the skiing should be for someone already there. Our GO / WATCH / SKIP comes only from
live/decisions.csv. New snow counts since Dec 26 2026 (Aybars: calling 12" on a cold morning "only okay because of patchy light is crazy"; with 2 or 3
inches he does mind flat light); before that the word was about the weather alone. The rule for new snow, why, and how it did: research/PLAN.md section 54.

THE WEATHER. From the NWS forecast grid at the resort's forecast point, the two 6 h steps that start at 12Z and 18Z (5 am to 5 pm MST, 6 to 6 in summer time):
  sky     mean cloud cover of the last three of the four 3 h blocks (8 am to 5 pm MST), in the NWS's own words for it: sunny up to 3/8
          (37%), partly sunny up to 5/8 (62%), mostly cloudy up to 7/8 (87%), cloudy above.
  feels   the NWS wind chill at the 18Z step's mean temperature and wind; the temperature itself above 50 F or at 3 mph or less.
  gusts   the higher of the two steps.
  flat light likely: cloudy, or mostly cloudy with 0.1"+ of snow falling in those 12 h. An inference from cloud and snow, not a forecast
          of visibility.
          Where app_light.py has a reading of HRRR's direct sun for the day (today and usually the next one or two), that decides both this
          and "enough sun" for a quiet day's GOOD, and its words stand in for the sky's: it sees thin cloud from thick, which cloud cover can't.

THE SNOW. new = the morning report's inches plus what the NWS grid adds from 5 to 11 am, the sum to the nearest inch. The report's inches are the resort's
once it is in, else our own number's part for that morning (day_split.by_morning()), else NBM's.
  powder  6"+ new (Aybars's bar for a drive), or 10"+ on the last two reports together: a clearing day after a storm.
  deep    10"+ new.
  heavy   on a powder day only: under 11 inches of snow per inch of water where the report gives the water; else the snow of the 24 h to that morning falls
          with the air at 700 mb (about 10,000 ft) warmer than -7.5 C (European ensemble, each 6 h counted by its share of wet members); or that air is
          -3 C or warmer at 11 am. With under 3" on the report it is the snow of the report before that is judged. Not known, not counted. In Colorado
          700 mb lies near or under the model's smoothed ground, so its temperature there is partly worked out by the model, not forecast. When that line
          called Colorado snow heavy on past mornings, observers measured under 11 to 1 on 12% (research/backtest.md, PLAN section 85), so there it reads
          "milder storm". The step it takes off is the same. A thaw (-3 C by 11 am) still reads
          "heavy snow", and where the report gives the water, its ratio gets the word of our one scale (DENSITY); the step comes at under 11 either way.

A QUIET DAY, under 6 inches (fixed Dec 22 2026; the word GOOD was "nice" until Dec 26, nothing else changed):
  ROUGH   gusts of 45 mph or more (about where the NWS issues a wind advisory, and where exposed lifts start to go on hold); or feels
          like -18 F or colder (frostbite inside 30 minutes on the NWS chart); or rain; or flat light together with gusts of 35+ or
          a feel of 0 F or colder.
  GOOD    sunny or partly sunny up to half cloud (50%), or a "good light" reading; gusts under 30, feels 5 F or warmer.
  OK      everything else. Reasons are listed for every word.
A POWDER DAY starts at GREAT and each trouble takes a step off: flat light (here also when only the morning is flat, since he skis about 9 to 1), gusts of
35+, feels 0 F or colder, heavy snow. Gusts of 45+ and -18 F or colder take two each, and leave OK at best. Deep snow that isn't heavy gives one step back and
is never under OK, but GREAT needs a day with no trouble at all. GREAT, GOOD, OK, then ROUGH. Rain is ROUGH whatever fell. No powder day gets a worse word
than its weather alone would.
WHAT TO SKI: on a powder day with flat light or gusts of 35+, one line that names the resort's trees (TREES).
A day missing any of the weather's numbers has no word. The flat-light line
was checked against measured sunshine and kept: research/cloud_line_check.py.

THE NEXT SKI DAY is today until 11 am Mountain, then tomorrow.
SNOW BY PART OF THE DAY: snow_hours.py's own windows and reader, HRRR and NBM as {model: [since the lifts closed (4 pm to 5 am), 5 to 9 am,
9 am to noon, noon to 4 pm]}. A window missing an hour is None, never 0. The two are the models' own hourly snowfall, not our call.
AVALANCHE: avalanche.py's reading, one per resort: the backcountry zone's danger, not the ski area's.
ALERTS: the NWS alerts in force or coming at points on the drives below, by route, plus the resorts themselves. They are weather, not
road status: there is no open source for that without a key, so the page links to the official one.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import math
import pathlib
import tempfile
import time
import urllib.request
from zoneinfo import ZoneInfo

import avalanche as av

MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
SUNNY, PARTLY, MOSTLY = 37.5, 62.5, 87.5
NICE_SKY, NICE_GUST, NICE_FEEL = 50, 30, 5
WINDY, VERY_WINDY, COLD, BITTER, FALLING = 35, 45, 0, -18, 0.1
SWITCH_H, AHEAD = 11, 7
POWDER, DEEP, TWO_DAYS = 6, 10, 10       # inches
HEAVY_RATIO, HEAVY_C, WARM_C = 11, -7.5, -3
WORDS = ("great", "good", "ok", "rough")
# inches of snow to one of water, rounded to a whole number: the word it gets everywhere we write, at every mountain (Aybars, Dec 29 2026: DECISIONS.md, where the sources are)
DENSITY = ((9, "heavy"), (11, "dense"), (14, "medium"), (19, "light"), (math.inf, "blower"))
FELT = {"heavy": "heavy snow", "dense": "dense snow", "medium": "medium-density snow", "light": "light, dry snow", "blower": "blower snow"}      # the same in a day's reasons, where "light snow" would read as a forecast of it
# where the trees are, by resort: Aybars's own (Snowbird, Jackson's Alta Chutes, Wildcat: playbook/sites/), else trip reports and guides read Dec 26 2026 (PLAN section 54). None of it knows what is open
TREES = {
    "CLN": "the trees off Gad 2 at Snowbird (S.T.H.), or Wildcat at Alta", "JHRV": "the Alta Chutes off Sublette, with trees on both sides",
    "GTFM": "the trees", "STORM": "Shadows and Closet, the trees off Sundown", "CABTP": "the trees on the Mary Jane side", "CO070": "17 Glade and the trees lower down",
    "SCEC2": "the trees off the Beavers lift (most of A-Basin is above the trees)", "SMASS": "the trees (at Highlands, Hyde Park and Canopy Cruiser)"}
LOW = {"JHRV": "Saratoga Bowl and the trees off Apres Vous"}       # less exposed to wind holds than the usual trees; no other resort has one we could check
ROUTES = {
    "colorado": {"name": "I-70 and US-40 from Denver", "status": ["COtrip", "https://www.cotrip.org"],
                 "points": {"Floyd Hill": (39.7209, -105.4101), "Eisenhower Tunnel": (39.68, -105.92), "Vail Pass": (39.53, -106.22),
                            "Berthoud Pass": (39.80, -105.78), "Rabbit Ears Pass": (40.38, -106.61)}},
    "utah": {"name": "Little Cottonwood Canyon (SR-210)", "status": ["UDOT Cottonwood Canyons", "https://cottonwoodcanyons.udot.utah.gov/road-information/#traffic-info"],
             "points": {"the canyon": (40.57, -111.71)}},
    "wyoming": {"name": "Teton Village and Teton Pass (WY-22)", "status": ["WYDOT", "https://www.wyoroad.info/pls/Browse/WRR.RoutesResults?SelectedRoute=WY22"],
                "points": {"Teton Village": (43.587, -110.827), "Teton Pass": (43.497, -110.955)}}}


def next_day(now):
    t = now.astimezone(MT)
    return t.date() + dt.timedelta(t.hour >= SWITCH_H)


def feels(temp, wind):
    """NWS wind chill, F and mph."""
    if temp > 50 or wind <= 3:
        return round(temp)
    return round(35.74 + 0.6215 * temp - 35.75 * wind ** 0.16 + 0.4275 * temp * wind ** 0.16)


def density(ratio):
    """The word for a snow ratio: heavy, dense, medium, light or blower."""
    return next(w for top, w in DENSITY if math.floor(ratio + 0.5) <= top)


def powder(snow):
    """(new inches, to the whole one, is it a powder day, is it deep) of one day's snow: {"in", "more", "before"}, any of them None."""
    new = math.floor((snow.get("in") or 0) + (snow.get("more") or 0) + 0.5)
    return new, new >= POWDER or (snow.get("in") or 0) + (snow.get("before") or 0) >= TWO_DAYS, new >= DEEP


def tag(sky, gust, feel, falling, rain, light=None, snow=None):
    """(word, reasons) by the header's rule. falling: the NWS's inches while it is light. light: app_light.py's reading for the day, or None.
    snow: {"in": the morning report, "more": 5 to 11 am, "before": the report before, "heavy": True, False or None, "guess": heavy() said so
    from the storm's temperature alone, in Colorado, "ratio": the report's own, inches to one of water}, or None."""
    snow = snow or {}
    new, pow_day, deep = powder(snow)
    word = "sunny" if sky <= SUNNY else "partly sunny" if sky <= PARTLY else "mostly cloudy" if sky <= MOSTLY else "cloudy"
    flat_day = light["kind"] == "flat" if light else word == "cloudy" or word == "mostly cloudy" and falling >= FALLING
    flat = flat_day or pow_day and bool(light) and light["kind"] == "am"
    sunny = light["kind"] == "good" if light else sky <= NICE_SKY
    why = []
    if pow_day:
        had = snow.get("in") or 0
        more = new - math.floor(had + 0.5)
        had = had if snow.get("from") != "nbm" else math.floor(had + 0.5)      # NBM's tenths say more than it knows
        why.append((f'{had:g}" new' + (f', {more}" more by 11 am' if more > 0 else "") if had else f'{new}" new by 11 am') if new >= POWDER else f'{had:g}" new on {snow["before"]:g}" the day before')
        if snow.get("heavy") is not None:
            why.append(FELT[density(snow["ratio"])] if snow.get("ratio") else ("milder storm" if snow.get("guess") else "heavy snow") if snow["heavy"] else "dry snow")
    if rain:
        why.append("rain")
    if gust >= NICE_GUST:
        why.append("very windy" if gust >= VERY_WINDY else "windy" if gust >= WINDY else "breezy")
    if feel < NICE_FEEL:
        why.append("bitter cold" if feel <= BITTER else "very cold" if feel <= COLD else "cold")
    why.append(light["says"] if light else "flat light likely" if flat else word)
    alone = ("rough" if rain or gust >= VERY_WINDY or feel <= BITTER or flat_day and (gust >= WINDY or feel <= COLD)
             else "good" if sunny and gust < NICE_GUST and feel >= NICE_FEEL else "ok")
    if pow_day and not rain:
        fluff = deep and not snow.get("heavy")
        off = [flat, 2 if gust >= VERY_WINDY else gust >= WINDY, 2 if feel <= BITTER else feel <= COLD, bool(snow.get("heavy"))]
        steps = max(sum(off) - fluff, min(1, sum(off)), 2 if 2 in off[1:3] else 0)
        return WORDS[min(steps, 2 if fluff else 3, WORDS.index(alone))], why
    return alone, why


def where(code, gust, why, snow):
    """What to ski on a powder day with flat light or wind, in one line, or None."""
    flat = any("flat light" in x for x in why) and "flat light after about noon" not in why
    if not powder(snow or {})[1] or "rain" in why or not (flat or gust >= WINDY):
        return None
    if gust >= VERY_WINDY:
        return f"Upper lifts may be on hold. Plan on {LOW.get(code) or 'the lower lifts and the trees'}, if open."
    back = f". If wind holds that lift: {LOW[code]}" if gust >= WINDY and code in LOW else ""
    return f"{'Flat light and wind' if flat and gust >= WINDY else 'Flat light' if flat else 'Wind'}: ski {TREES[code]}, once open{back}."


def heavy(day, steps, ratio=None, ski=None):
    """Is the new snow on the report of `day` heavy on the ski day (`ski`, else the same)? steps: {time (Z): (700 mb C, share of members wet)}. None when nothing says."""
    noon = steps.get(f"{ski or day}T18:00Z")
    if noon and noon[0] >= WARM_C:
        return True
    if ratio:
        return ratio < HEAVY_RATIO
    ends = [dt.datetime.combine(day, dt.time(12)) - dt.timedelta(hours=h) for h in (18, 12, 6, 0)]
    got = [steps[k] for k in (f"{t:%Y-%m-%dT%H:%MZ}" for t in ends) if k in steps]
    wet = sum(w for _, w in got)
    return sum(c * w for c, w in got) / wet > HEAVY_C if wet else None


def thaw(steps, ski):
    """Is the air on the ski day warm enough by 11 am to make any new snow heavy?"""
    noon = steps.get(f"{ski}T18:00Z")
    return bool(noon and noon[0] >= WARM_C)


def weather(steps, first, light=None, snow=None, code=None):
    """[{d, tag, why, lo, hi, feel, gust, sky, snow, light, new, ski}] (light: each hour's word, where read; new: {in, from, thaw: the air by 11 am makes it heavy, measured: its ratio is the report's own; each only where so} on the morning report; ski: what to
    ski, or None) for the ski days from `first` that the NWS grid covers whole. snow: {day: tag()'s, with "from"}."""
    at, out = {s["t"]: s for s in steps}, []
    for n in range(AHEAD):
        d = first + dt.timedelta(n)
        a, b = at.get(f"{d}T12:00Z"), at.get(f"{d}T18:00Z")
        if not a or not b:
            continue
        sky = [a["sky"][1], *b["sky"]]
        need = [a["lo"], b["lo"], b["hi"], a["hi"], a["gust"], b["gust"], b["wind"], a["snow"], b["snow"], *sky]
        if any(x is None for x in need):
            continue
        cloud, gust, fell = sum(sky) / 3, max(a["gust"], b["gust"]), a["snow"] + b["snow"]
        feel = feels((b["lo"] + b["hi"]) / 2, b["wind"])
        rain = any("rain" in (s["wx"] or "").lower() for s in (a, b))
        seen = (light or {}).get(d.isoformat())
        got = {**((snow or {}).get(d.isoformat()) or {}), "more": a["snow"]}
        t, why = tag(cloud, gust, feel, fell, rain, seen, got)
        out.append({"d": d.isoformat(), "tag": t, "why": why, "lo": min(a["lo"], b["lo"]), "hi": max(a["hi"], b["hi"]), "feel": feel,
                    "gust": gust, "sky": round(cloud), "snow": round(fell, 1), "light": seen and seen["hours"],
                    "new": {"in": got["in"], "from": got["from"], **({"thaw": True} if got.get("thaw") else {"measured": True} if got.get("ratio") else {})} if got.get("in") is not None else None, "ski": code and where(code, gust, why, got)})
    return out


def hour_store(git):
    """snow_hours.py's saved runs, {model: {run: file}}, from the `flow` branch's hours/."""
    import snow_hours as sh
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "hours").mkdir()
        for p in git.newest("flow", "hours", 99, r"/(hrrr|nbm)-\d{10}\.json$"):
            (pathlib.Path(t) / p).write_text(git.read("flow", p), encoding="utf-8")
        return sh.load(pathlib.Path(t))


def report_snow(git, now, end, max_age=12):
    """({site: HRRR inches in the 24 h to `end`}, run start), by snow_hours.py's rule for which run fills which hour. A site missing an hour is left out."""
    import snow_hours as sh
    runs, b = hour_store(git)["hrrr"], end.astimezone(UTC).replace(tzinfo=None)
    a, naive = b - dt.timedelta(days=1), now.astimezone(UTC).replace(tzinfo=None)
    seg = sh.choose({r: {int(h) for h in x["snow"]} for r, x in runs.items()}, a, b)
    if not seg or naive - seg[-1][0] > dt.timedelta(hours=max_age):
        raise ValueError(f"no run of the last {max_age} h covers {end:%Y-%m-%d}")
    got = {c: sh.window([x for r, p, q in seg for x in sh.steps("hrrr", r, p, q, runs[r]["snow"], c)], a, b) for c in sh.SITES}
    return {c: round(v, 2) for c, (v, held, want) in got.items() if held == want}, seg[-1][0].strftime("%Y-%m-%dT%H:%MZ")


CENTER = {"STORM": "STEAMBOAT", "CABTP": "WINTERPARK", "SCEC2": "FWAB", "CO070": "COPPERMTN", "SMASS": "AHIGHLANDS"}     # Aspen Highlands stands in for Snowmass


def center_snow(git, runs, now, end, max_age=24, before=None):
    """({site: inches in the 24 h to `end`}, {site: newest run used}) from the Colorado avalanche center's 2 km model, as caic_save.py keeps it on the branch
    `runs`. Each hour is the newest run's that had started by then, times its run's printed total over the sum of its hours, which gives back what hourly
    rounding dropped (research/PLAN.md section 72). `before` {site: time}: only the runs that started before a site's time. A site missing an hour, or whose newest run started over `max_age` h ago, is left out: a run is up
    about 8 h after it starts, and the next one 6 h later. To look at only: no forecast or call of ours uses it."""
    import caic_save
    if now.astimezone(MT).date() > caic_save.LAST:
        return {}, {}
    start = lambda r: dt.datetime.strptime(r["run_utc"], "%Y%m%d%H").replace(tzinfo=UTC)
    log = sorted(csv.DictReader(git.read(runs, "caic/runs.csv").splitlines()), key=start, reverse=True)
    snow, used = {}, {}
    for c, name in CENTER.items():
        mine = [r for r in log if r["site"] == name and start(r) < min(end, (before or {}).get(c, end))]
        if not mine or now - start(mine[0]) > dt.timedelta(hours=max_age):
            continue
        want, total = {end - dt.timedelta(hours=h) for h in range(24)}, 0
        for r in mine:
            t0 = start(r)
            here = {t for t in want if t0 < t <= t0 + dt.timedelta(hours=caic_save.HOURS)}
            if here:
                hours = {t0 + dt.timedelta(hours=int(x["lead_h"])): float(x["snow_in"]) for x in csv.DictReader(git.read(runs, f"caic/{r['run_utc']}/{name}.csv").splitlines())}
                whole = sum(hours.values())
                total += sum(hours[t] for t in here) * (float(r["total_snow_in"]) / whole if whole else 0)
                want -= here
            if not want:
                snow[c], used[c] = round(total, 2), mine[0]["run_utc"]
                break
    if not snow:
        raise ValueError(f"no run of the last {max_age} h covers {end:%Y-%m-%d}")
    return snow, {c: dt.datetime.strptime(r, "%Y%m%d%H").strftime("%Y-%m-%dT%H:%MZ") for c, r in used.items()}


def snow_by_part(git, now, day, max_age=12):
    """({site: {model: [inches or None, one per window]}}, {model: run start}) for one ski day, from the `flow` branch's hours/."""
    import snow_hours as sh
    store = hour_store(git)
    out, runs, naive = {}, {}, now.astimezone(UTC).replace(tzinfo=None)
    for m in sh.MODELS:
        seg, st = sh.day_steps(m, store[m], day)
        if not seg or naive - seg[-1][0] > dt.timedelta(hours=max_age):
            continue
        runs[m] = seg[-1][0].strftime("%Y-%m-%dT%H:%MZ")
        for c, x in st.items():
            got = [sh.window(x, a, b) for a, b in sh.windows(day)]
            out.setdefault(c, {})[m] = [round(v, 2) if held == want else None for v, held, want in got]
    if not runs:
        raise ValueError(f"no run of the last {max_age} h covers {day}")
    return out, runs


def avalanche(now):
    """{site: {center, link, level, word, problem, until, next: {d, level, word}, warn} or {center, link, why}}"""
    zones, out = av.fetch(), {}
    for c, (_, point) in av.sites().items():
        center, link = av.LOOK.get(c, av.CAIC)
        hits = [z for z in zones if z.get("geometry") and av.inside(z["geometry"], point["lat"], point["lon"])]
        if len(hits) != 1:
            out[c] = {"center": center, "link": link, "why": "no single zone at this point"}
            continue
        p, f = hits[0]["properties"], None
        center, link = p["center_id"], p.get("link") or link
        got, why = av.rating(p, now)
        if got:
            try:
                f = av.forecast(center, hits[0]["id"], now)
            except Exception:  # noqa: BLE001  the map feed's rating stands on its own
                pass
        x = out[c] = {"center": center, "link": link}
        product = (p.get("warning") or {}).get("product")
        if product:
            x["warn"] = product if product in ("warning", "watch") else "notice"
        if not got:
            x["why"] = why
            continue
        f = f or {}
        level = max(p["danger_level"], f.get("level") or 0)
        x.update(level=level, word=av.LEVELS[level], problem=f.get("problem"), start=av.when(p["start_date"]).astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ"),
                 until=av.when(p["end_date"]).astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ"))
        if f.get("tomorrow"):
            d, n = f["tomorrow"]
            x["next"] = {"d": d.isoformat(), "level": n, "word": av.LEVELS[n]}
    return out


def get_alerts(lat, lon):
    url = f"https://api.weather.gov/alerts/active?point={lat:.4f},{lon:.4f}"
    for wait in (2, 5, None):               # a server error passes in seconds (Dec 23 2026: one 502 in 14 questions hid every route's alerts)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": av.UA, "Accept": "application/geo+json"}), timeout=10) as r:
                return [f["properties"] for f in json.load(r)["features"]]
        except OSError:
            if not wait:
                raise
            time.sleep(wait)


def alerts(sites, now, get=get_alerts):
    """([{region, event, from, to, on: [places on the drive], at: [resort codes]}], by region, soonest first; {region: [places and codes with no answer], or True when none answered}).
    An error only when nothing answered. sites: {region: {code: (lat, lon)}}"""
    asks = [(r, "on", n, p) for r, x in ROUTES.items() for n, p in x["points"].items()]
    asks += [(r, "at", c, p) for r, x in sites.items() for c, p in x.items()]
    with cf.ThreadPoolExecutor(6) as pool:
        got = [pool.submit(get, *a[3]) for a in asks]
    out, missed = {}, {}
    if all(j.exception() for j in got):
        raise got[0].exception()
    for (region, kind, name, _), found in zip(asks, got):
        if found.exception():
            missed.setdefault(region, []).append(name)
            continue
        for p in found.result():
            end = p.get("ends") or p.get("expires")
            if p.get("status") != "Actual" or p.get("messageType") == "Cancel" or not end or dt.datetime.fromisoformat(end) <= now:
                continue
            start = p.get("onset") or p.get("effective")
            a, b = (dt.datetime.fromisoformat(t).astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ") for t in (start, end))
            x = out.setdefault((region, p["event"], a, b), {"region": region, "event": p["event"], "from": a, "to": b, "on": [], "at": []})
            if name not in x[kind]:
                x[kind].append(name)
    return sorted(out.values(), key=lambda x: (list(ROUTES).index(x["region"]), x["from"], x["event"])), {r: len(v) == sum(a[0] == r for a in asks) or v for r, v in missed.items()}
