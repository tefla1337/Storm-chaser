#!/usr/bin/env python3
"""What the road from Denver looks like right now: Colorado's own road reports and its road cameras, both on COtrip, for app_drive.py.

  road_now.py PAGE.txt [--camera SPOT=LEVEL:WHAT ...] [--at 2026-12-24T10:50Z] [--out live/road-now.json]
COtrip's data feed needs a key we don't have, and its pages are drawn by script, so a run that has the browser on Aybars's PC opens the site as he would (his ask, Dec 24 2026),
saves the text of its lists to PAGE.txt, and looks at the cameras itself. How: "Reading COtrip" below.
PAGE.txt  The text of the Road Conditions list, with the Closures and traction law lists pasted after it if read. Every row on I-70, US 40 and US 6 is kept: its mile posts, its words, its time.
CAMERAS   SPOT is a name in app_drive.SPOTS; LEVEL is what the pavement looks like: snow (covered), spots (some of it, or slush), wet, clear (dry). WHAT names the camera. Leave out a
          spot whose cameras are dark, iced over or unclear: never guess.
LEVELS    snow: the state's words say snow packed, icy or snow on the road without "spots". spots: icy, slushy or snow-packed spots. wet, clear: "Wet", "Dry". A road the list doesn't
          name is not known, not clear: the state lists only stretches with something to say, and Denver itself is rarely among them. That is what its cameras are for.

READING COTRIP (about a minute; tried Dec 24 2026 at noon)
  1. Browser at 1200 x 1600. Open https://www.cotrip.org/?layers=road_conditions&view=list , close the welcome box, type "I-70" in "Search List...", wait 3 s, read the page's text. That also
     lists US 40 over Berthoud Pass and US 6 over Loveland Pass, which name I-70. Then the Closures button, the same way.
  2. The Cameras button, then collapse the left panel: 24 pictures fit one screenshot. Search in turn "I-70 MP 27" (Denver), "I-70 MP 26" (Golden), "I-70 MP 24" (Floyd Hill, Idaho Springs),
     "I-70 MP 22" (Georgetown), "I-70 MP 21" (the tunnel), "I-70 MP 20" and "I-70 MP 19" (Silverthorne to Copper), "US 40 MP 2" (Berthoud Falls, Winter Park) and "US 6 MP 226" (Loveland Pass).
     Berthoud Pass's top has no camera. At 4 am look for lane lines: hidden ones mean snow on the road.
"""
import argparse
import datetime as dt
import json
import pathlib
import re

UTC = dt.timezone.utc
FILE = pathlib.Path(__file__).resolve().parents[1] / "live" / "road-now.json"
LEVELS = ("clear", "wet", "spots", "snow")                     # from best to worst
ZONES = {"EST": 5, "EDT": 4, "CST": 6, "CDT": 5, "MST": 7, "MDT": 6}
# where each of app_drive.py's spots is, by road and mile post
PLACES = {"denver": ("I-70", 274), "golden": ("I-70", 261), "floyd": ("I-70", 246), "idaho": ("I-70", 240), "empire": ("I-70", 232.5), "georgetown": ("I-70", 228), "herman": ("I-70", 218),
          "tunnel": ("I-70", 211.5), "eisenhower": ("I-70", 214), "silverthorne": ("I-70", 205.5), "frisco": ("I-70", 201.5), "copper": ("I-70", 195.3), "berthoud": ("US 40", 243),
          "winterpark": ("US 40", 232), "loveland": ("US 6", 225), "keystone": ("US 6", 216), "abasin": ("US 6", 222)}
ROW = re.compile(r"^(I-70|US 40|US 6)( [a-z ]+)?: (.+)$")
STAMP = re.compile(r"^(\d+)/(\d+)/(\d\d) (\d+):(\d\d) ?([AP]M) (\w+)$")
MILES = re.compile(r"from Mile Point ([\d.]+) to Mile Point ([\d.]+)\.")


def level(words):
    """The worst thing the state's words say of the pavement, or None when they say nothing of it."""
    said = set()
    for part in re.split(r"[.;]\s*", words.lower()):
        if re.search(r"\b(snow|ic[ey]+|slush\w*|frost)\b", part) and "blowing" not in part:
            said.add("spots" if "spots" in part and not part.startswith("snow with") or "slush" in part or "in areas" in part else "snow")
        elif re.search(r"\bwet\b", part):
            said.add("wet")
        elif re.search(r"\bdry\b", part):
            said.add("clear")
    return max(said, key=LEVELS.index) if said else None


def rows(text):
    """The list's rows on our three roads: {"road", "way", "says", "from", "to", "words", "level", "at", "weather"}. A row whose time or mile posts can't be read is left out."""
    lines, out = [x.strip() for x in text.splitlines()], []
    starts = [i for i, x in enumerate(lines) if ROW.match(x)]
    for i, j in zip(starts, starts[1:] + [len(lines)]):
        m, body = ROW.match(lines[i]), [x for x in lines[i + 1:j] if x]
        when = next((s for x in body if (s := STAMP.match(x))), None)
        said = next((x for x in body if MILES.search(x)), None)
        if not when or not said or when[7] not in ZONES:
            continue
        mo, day, yr, h, mi = (int(when[n]) for n in range(1, 6))
        at = dt.datetime(2000 + yr, mo, day, h % 12 + 12 * (when[6] == "PM"), mi, tzinfo=UTC) + dt.timedelta(hours=ZONES[when[7]])
        miles, words = MILES.search(said), said[MILES.search(said).end():].strip()
        a, b = sorted((float(miles[1]), float(miles[2])))
        out.append({"road": m[1], "way": (m[2] or "").strip() or None, "says": m[3], "from": a, "to": b, "words": words, "level": level(m[3] + " " + words), "at": f"{at:%Y-%m-%dT%H:%MZ}"})
    return out


def read(text, cameras, now):
    found = rows(text)
    shut = [r for r in found if "closed" in r["says"].lower() or "closure" in r["says"].lower()]
    law = [r for r in found if "law" in r["says"].lower() and "lifted" not in r["says"].lower()]
    return {"read": f"{now:%Y-%m-%dT%H:%MZ}", "source": "Colorado's road reports and cameras, on COtrip", "reports": [r for r in found if r["level"] and r not in shut + law], "closed": shut, "law": law,
            "cameras": cameras}


def looks(got):
    """{spot: {"level", "words", "at", "from"}}: the worse of the state's report and the cameras at each spot. {} for None."""
    out = {}
    for k, (route, mile) in PLACES.items() if got else ():
        on = [{"level": r["level"], "words": r["words"], "at": r["at"], "from": "state road report"} for r in got["reports"] if r["road"] == route and r["from"] <= mile <= r["to"]]
        if cam := got["cameras"].get(k):
            on.append({"level": cam["level"], "words": cam["what"], "at": got["read"], "from": "road camera"})
        if on:
            out[k] = max(on, key=lambda x: LEVELS.index(x["level"]))
    return out


def held(path=FILE):
    """The last reading saved, or None."""
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("page", type=pathlib.Path)
    ap.add_argument("--camera", action="append", default=[])
    ap.add_argument("--at")
    ap.add_argument("--out", type=pathlib.Path, default=FILE)
    a = ap.parse_args(argv)
    cameras = {}
    for x in a.camera:
        m = re.match(r"(\w+)=(\w+):(.+)", x)
        if not m or m[1] not in PLACES or m[2] not in LEVELS:
            ap.error(f"--camera {x}: SPOT=LEVEL:WHAT, with a spot of {', '.join(PLACES)} and a level of {', '.join(LEVELS)}")
        cameras[m[1]] = {"level": m[2], "what": m[3].strip()}
    got = read(a.page.read_text(encoding="utf-8"), cameras, dt.datetime.fromisoformat(a.at.replace("Z", "+00:00")) if a.at else dt.datetime.now(UTC))
    if not got["reports"] and not cameras:
        ap.error("no road report and no camera in that: nothing saved")
    a.out.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
    for k, x in looks(got).items():
        print(f"{k:13}{x['level']:6} {x['words']} ({x['from']}, {x['at'][11:]})")
    print(f"not known: {', '.join(k for k in PLACES if k not in looks(got)) or 'none'} | closed: {len(got['closed'])} | traction law: {len(got['law'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
