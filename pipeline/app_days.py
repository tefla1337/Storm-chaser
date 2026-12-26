"""What the web app says about single ski days: the weather of each day, the next day's snow by part of the day, avalanche danger, and
weather alerts on the way. Used by app_data.py; standard library only (snow_by_part also needs snow_hours.py's own imports).

A SKI-DAY READ, NOT A CHASE CALL. A day's tag is about being outside: sun, wind, cold and flat light. New snow is never part of it, so a
stormy powder day can be "rough", and the snow stands beside the tag. Our GO / WATCH / SKIP comes only from live/decisions.csv.

THE TAG (fixed Dec 22 2026, before any day was tagged). From the NWS forecast grid at the resort's forecast point, the two 6 h steps that
start at 12Z and 18Z (5 am to 5 pm MST, 6 to 6 in summer time):
  sky     mean cloud cover of the last three of the four 3 h blocks (8 am to 5 pm MST), in the NWS's own words for it: sunny up to 3/8
          (37%), partly sunny up to 5/8 (62%), mostly cloudy up to 7/8 (87%), cloudy above.
  feels   the NWS wind chill at the 18Z step's mean temperature and wind; the temperature itself above 50 F or at 3 mph or less.
  gusts   the higher of the two steps.
  flat light likely: cloudy, or mostly cloudy with 0.1"+ of snow falling in those 12 h. An inference from cloud and snow, not a forecast
          of visibility.
          Where app_light.py has a reading of HRRR's direct sun for the day (today and usually the next one or two), that decides both this
          and "enough sun" for NICE, and its words stand in for the sky's: it sees thin cloud from thick, which cloud cover can't.
  ROUGH   gusts of 45 mph or more (about where the NWS issues a wind advisory, and where exposed lifts start to go on hold); or feels
          like -18 F or colder (frostbite inside 30 minutes on the NWS chart); or rain; or flat light together with gusts of 35+ or
          a feel of 0 F or colder.
  NICE    sunny or partly sunny up to half cloud (50%), or a "good light" reading; gusts under 30, feels 5 F or warmer.
  OK      everything else. Reasons are listed for every tag.
A day missing any of these numbers has no tag. The cut-offs are sensible defaults, not tested against anyone's ski days. The flat-light line
was checked against measured sunshine and kept: research/cloud_line_check.py.

THE NEXT SKI DAY is today until 11 am Mountain, then tomorrow.
SNOW BY PART OF THE DAY: snow_hours.py's own windows and reader, HRRR and NBM as {model: [since the lifts closed (4 pm to 5 am), 5 to 9 am,
9 am to noon, noon to 4 pm]}. A window missing an hour is None, never 0. The two are the models' own hourly snowfall, not our call.
AVALANCHE: avalanche.py's reading, one per resort: the backcountry zone's danger, not the ski area's.
ALERTS: the NWS alerts in force or coming at points on the drives below, by route, plus the resorts themselves. They are weather, not
road status: there is no open source for that without a key, so the page links to the official one.
"""
import concurrent.futures as cf
import datetime as dt
import json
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


def tag(sky, gust, feel, snow, rain, light=None):
    """(tag, reasons) by the header's rule. light: app_light.py's reading for the day, or None."""
    word = "sunny" if sky <= SUNNY else "partly sunny" if sky <= PARTLY else "mostly cloudy" if sky <= MOSTLY else "cloudy"
    flat = light["kind"] == "flat" if light else word == "cloudy" or word == "mostly cloudy" and snow >= FALLING
    sunny = light["kind"] == "good" if light else sky <= NICE_SKY
    why = ["rain"] if rain else []
    if gust >= NICE_GUST:
        why.append("very windy" if gust >= VERY_WINDY else "windy" if gust >= WINDY else "breezy")
    if feel < NICE_FEEL:
        why.append("bitter cold" if feel <= BITTER else "very cold" if feel <= COLD else "cold")
    why.append(light["says"] if light else "flat light likely" if flat else word)
    if rain or gust >= VERY_WINDY or feel <= BITTER or flat and (gust >= WINDY or feel <= COLD):
        return "rough", why
    if sunny and gust < NICE_GUST and feel >= NICE_FEEL:
        return "nice", why
    return "ok", why


def weather(steps, first, light=None):
    """[{d, tag, why, lo, hi, feel, gust, sky, snow, light}] (light: each hour's word, where read) for the ski days from `first` that the NWS grid covers whole."""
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
        cloud, gust, snow = sum(sky) / 3, max(a["gust"], b["gust"]), a["snow"] + b["snow"]
        feel = feels((b["lo"] + b["hi"]) / 2, b["wind"])
        rain = any("rain" in (s["wx"] or "").lower() for s in (a, b))
        seen = (light or {}).get(d.isoformat())
        t, why = tag(cloud, gust, feel, snow, rain, seen)
        out.append({"d": d.isoformat(), "tag": t, "why": why, "lo": min(a["lo"], b["lo"]), "hi": max(a["hi"], b["hi"]), "feel": feel,
                    "gust": gust, "sky": round(cloud), "snow": round(snow, 1), "light": seen and seen["hours"]})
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
