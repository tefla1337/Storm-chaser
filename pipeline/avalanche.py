#!/usr/bin/env python3
"""Avalanche danger at our resorts, one paste-ready line each: python3 pipeline/avalanche.py [CODE ...]  (codes: flow.json; none = all)

Source: the avalanche.org map feed (API below, /products/map-layer; public, no key), which carries CAIC, UAC and Bridger-Teton alike. A site is
read at its fcst_point in flow.json, else at its own lat/lon, and takes the one zone that point falls in.
Times: the feed prints no offset. They are UTC, checked Dec 22 2026 two ways: avalanche.org's own /v2/public/products gives
CAIC's Dec 21 forecast the same clock time with +00:00; and CAIC's start reads 23:30 in winter and 22:30 on Apr 28 2026
(?day=2026-04-28), which is 4:30 pm in Denver both times.
Tomorrow and the top problem come from the zone's own forecast (/v2/public/product/<id>, id from the products list). Its danger is by
elevation band (lower, middle, upper): the highest counts, a null band doesn't. Settled on real forecasts, Nov 2025 to Dec 22 2026:
  CAIC issues 4:30 pm for the next day: "current" is the day the period ends, "tomorrow" the day after (its Mon Feb 16 2026 text
  speaks of Tuesday, rated 3, and of Wednesday, rated 4). BTAC issues ~7 am to midnight: "current" is that day, "tomorrow" the next.
  UAC's forecast carries neither bands nor problems, so its line has no tomorrow and no problem. No rating reads null, -1 or 0.
  A period over 25 h (CAIC before the season) can't say which day "tomorrow" is, so none is given.
If that forecast can't be read, the line is the map feed's alone, with nothing about tomorrow. If the two disagree on the current level,
the higher is printed and the line says so.
Limits: a rating is the zone's backcountry danger for its valid period, not a ski area's own terrain. The feed names no CAIC zone.
Never a guess: a failed fetch, no zone, no rating, off season, or a period that is over or not begun prints "unavailable" and why.
Standard library only; writes nothing. Exit 0 with or without ratings, so it never blocks a brief. Tests: test_avalanche.py."""
import argparse
import datetime as dt
import functools
import json
import pathlib
import urllib.request
from zoneinfo import ZoneInfo

API = "https://api.avalanche.org/v2/public"
UA = "snow-forecast-script/1.0"
MT = ZoneInfo("America/Denver")
LEVELS = {1: "low", 2: "moderate", 3: "considerable", 4: "high", 5: "extreme"}
UTAH, TETONS = ("UAC", "https://utahavalanchecenter.org/forecast/salt-lake"), ("BTAC", "https://bridgertetonavalanchecenter.org/")
LOOK = {"CLN": UTAH, "JHRV": TETONS, "GTFM": TETONS}     # where to look when the feed gives no zone; every other site is Colorado
CAIC = ("CAIC", "https://avalanche.state.co.us/")
TOMORROW = ("CAIC", "BTAC")                              # centers whose "tomorrow" has a settled day (header)


def sites():
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "flow.json").read_text(encoding="utf-8"))
    return {s["code"]: (s["for"], s.get("fcst_point") or s) for s in cfg["sites"]}


@functools.lru_cache(maxsize=None)
def get(path):
    with urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": UA}), timeout=20) as r:
        return json.load(r)


def fetch():
    zones = get("/products/map-layer")["features"]
    if not zones:
        raise ValueError("the feed holds no zones")
    return zones


def inside(geom, lat, lon):
    """Even-odd over each polygon's rings, so a hole counts as outside."""
    polys = {"Polygon": lambda c: [c], "MultiPolygon": lambda c: c}[geom["type"]](geom["coordinates"])
    for rings in polys:
        odd = False
        for ring in rings:
            for (x1, y1, *_), (x2, y2, *_) in zip(ring, ring[1:] + ring[:1]):
                if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                    odd = not odd
        if odd:
            return True
    return False


def when(text):
    t = dt.datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def clock(t):
    t = t.astimezone(MT)
    return f"{t:%a} {t.month}/{t.day} {t.hour % 12 or 12}:{t:%M} {'am' if t.hour < 12 else 'pm'}"


def forecast(center, zone_id, now):
    """The zone's newest forecast in force: {"level", "problem", "tomorrow": (day, level)}, each None when not given."""
    a, b = (f"{now + dt.timedelta(days=d):%Y-%m-%d}" for d in (-2, 1))
    live = [x for x in get(f"/products?avalanche_center_id={center}&date_start={a}&date_end={b}")
            if x["product_type"] == "forecast" and x["status"] == "published" and x["start_date"] and x["end_date"]
            and any(z["id"] == zone_id for z in x["forecast_zone"]) and when(x["start_date"]) <= now < when(x["end_date"])]
    if not live:
        return None
    top = max(live, key=lambda x: when(x["start_date"]))
    start, end, p = when(top["start_date"]), when(top["end_date"]), get(f"/product/{top['id']}")

    def highest(day):
        return max((r[b] for r in p["danger"] or [] if r["valid_day"] == day for b in ("lower", "middle", "upper") if r[b] in LEVELS), default=None)
    ranked = sorted((x["rank"], x["name"]) for x in p["forecast_avalanche_problems"] or [])
    level, day = highest("tomorrow"), (end - dt.timedelta(seconds=1)).astimezone(MT).date() + dt.timedelta(days=1)
    known = level and center in TOMORROW and end - start <= dt.timedelta(hours=25)
    return {"level": max((x for x in (highest("current"), top["danger_rating"]) if x in LEVELS), default=None),
            "problem": ranked[0][1].lower() if ranked else None, "tomorrow": (day, level) if known else None}


def rating(p, now, f=None):
    """(rating and valid period, None) or (None, why not). f: forecast()'s answer, when there is one."""
    if p.get("off_season"):
        return None, "off season"
    level, word = p.get("danger_level"), p.get("danger")
    if level not in LEVELS:
        return None, "no rating posted"
    if word != LEVELS[level]:
        return None, f"the feed disagrees with itself: {word!r}, level {level}"
    if not (p.get("start_date") and p.get("end_date")):
        return None, "the rating has no valid period"
    start, end = when(p["start_date"]), when(p["end_date"])
    if now >= end:
        return None, f"the posted rating ended {clock(end)} MT"
    if now < start:
        return None, f"the posted rating starts {clock(start)} MT"
    f, note = f or {}, ""
    if f.get("level") and f["level"] != level:
        note = f"; the map feed says {level}, the center's forecast {f['level']}: the higher is shown"
        level = max(level, f["level"])
    got = f"{LEVELS[level]} ({level} of 5{note}), valid {clock(start)} to {clock(end)} MT"
    if f.get("tomorrow"):
        day, n = f["tomorrow"]
        got += f"; {day:%a} {day.month}/{day.day}: {LEVELS[n]} ({n} of 5)"
    return got + (f". Top problem: {f['problem']}" if f.get("problem") else ""), None


def line(code, name, point, zones, now, failed=None):
    center, link = LOOK.get(code, CAIC)
    zone, got, why, warn = "zone", None, failed, ""
    if not failed:
        try:
            hits = [z for z in zones if z.get("geometry") and inside(z["geometry"], point["lat"], point["lon"])]
            if len(hits) != 1:
                why = f"{len(hits) or 'no'} zones at this point in the feed"
            else:
                p = hits[0]["properties"]
                center, link = p["center_id"], p.get("link") or link
                zone = "zone" if p["name"] == "CAIC zone" else p["name"]
                product = (p.get("warning") or {}).get("product")
                kind = product if product in ("warning", "watch") else "notice"
                warn = f" **The feed also shows an avalanche {kind} here: read it.**" if product else ""
                got, why = rating(p, now)
                if got:
                    try:
                        got, why = rating(p, now, forecast(center, hits[0]["id"], now))
                    except Exception:  # noqa: BLE001  the map feed's rating stands on its own
                        pass
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            got, why = None, f"the feed could not be read: {e!r}"
    head = f"Avalanche ({center}, {zone} at {name}): "
    if got:
        return f"{head}{got}.{warn} Backcountry zone rating, not the ski area's. Problems: {link}"
    return f"{head}unavailable ({why}).{warn} Look: {link}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="avalanche danger at our resorts, one line each")
    known = sites()
    ap.add_argument("codes", nargs="*", metavar="CODE", help=" ".join(known))
    codes = ap.parse_args(argv).codes or list(known)
    if set(codes) - set(known):
        ap.error(f"unknown site; use {' '.join(known)}")
    zones, failed = [], None
    try:
        zones = fetch()
    except Exception as e:  # noqa: BLE001  whatever broke, the brief gets the reason and a place to look
        failed = f"the avalanche.org feed failed: {e!r}"
    now = dt.datetime.now(dt.timezone.utc)
    for c in codes:
        print(line(c, *known[c], zones, now, failed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
