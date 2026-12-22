#!/usr/bin/env python3
"""Avalanche danger at our resorts, one paste-ready line each: python3 pipeline/avalanche.py [CODE ...]  (codes: flow.json; none = all)

Source: the avalanche.org map feed (URL below; public, no key), which carries CAIC, UAC and Bridger-Teton alike. A site is
read at its fcst_point in flow.json, else at its own lat/lon, and takes the one zone that point falls in.
Times: the feed prints no offset. They are UTC, checked Dec 22 2026 two ways: avalanche.org's own /v2/public/products gives
CAIC's Dec 21 forecast the same clock time with +00:00; and CAIC's start reads 23:30 in winter and 22:30 on Apr 28 2026
(?day=2026-04-28), which is 4:30 pm in Denver both times.
Limits: a rating is the zone's backcountry danger for its valid period, not a ski area's own terrain. CAIC's ends 4:30 pm, so a
morning read does not cover tomorrow. The feed has no avalanche problem and names no CAIC zone: both are at the link.
Never a guess: a failed fetch, no zone, no rating, off season, or a period that is over or not begun prints "unavailable" and why.
Standard library only; writes nothing. Exit 0 with or without ratings, so it never blocks a brief. Tests: test_avalanche.py."""
import argparse
import datetime as dt
import json
import pathlib
import urllib.request
from zoneinfo import ZoneInfo

URL = "https://api.avalanche.org/v2/public/products/map-layer"
UA = "snow-forecast-script/1.0"
MT = ZoneInfo("America/Denver")
LEVELS = {1: "low", 2: "moderate", 3: "considerable", 4: "high", 5: "extreme"}
UTAH, TETONS = ("UAC", "https://utahavalanchecenter.org/forecast/salt-lake"), ("BTAC", "https://bridgertetonavalanchecenter.org/")
LOOK = {"CLN": UTAH, "JHRV": TETONS, "GTFM": TETONS}     # where to look when the feed gives no zone; every other site is Colorado
CAIC = ("CAIC", "https://avalanche.state.co.us/")


def sites():
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "flow.json").read_text(encoding="utf-8"))
    return {s["code"]: (s["for"], s.get("fcst_point") or s) for s in cfg["sites"]}


def fetch():
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=40) as r:
        zones = json.load(r)["features"]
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


def rating(p, now):
    """(rating and valid period, None) or (None, why not)."""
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
    return f"{word} ({level} of 5), valid {clock(start)} to {clock(end)} MT", None


def line(code, name, point, zones, now, failed=None):
    center, link = LOOK.get(code, CAIC)
    zone, got, why, warn = "zone", None, failed, ""
    if not failed:
        try:
            hits = [z["properties"] for z in zones if z.get("geometry") and inside(z["geometry"], point["lat"], point["lon"])]
            if len(hits) != 1:
                why = f"{len(hits) or 'no'} zones at this point in the feed"
            else:
                p = hits[0]
                center, link = p["center_id"], p.get("link") or link
                zone = "zone" if p["name"] == "CAIC zone" else p["name"]
                product = (p.get("warning") or {}).get("product")
                warn = f" **The feed also shows an avalanche {product} here: read it.**" if product else ""
                got, why = rating(p, now)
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
