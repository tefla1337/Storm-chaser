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

READING COTRIP (two to four minutes; tried at noon Dec 24 2026 and before dawn Dec 25, dry, and Dec 26, snowing)
  1. Browser at 1200 x 1600. Open https://www.cotrip.org/?layers=road_conditions&view=list , close the welcome box if it shows, click Road Conditions (it can open on Closures), type "I-70" in "Search List...", wait 3 s, read the page's text. That also
     lists US 40 over Berthoud Pass and US 6 over Loveland Pass, which name I-70. Then the Closures button, the same way.
  2. The Cameras button, then collapse the left panel: 24 pictures fit one screenshot. In the dark use these; each showed the road on both nights. Search:
       "I-70 MP 27"  denver 274.10, or 274.75         "I-70 MP 26"  golden 263.50, or 265.70          "I-70 MP 24"  floyd 247.10
       "I-70 MP 23"  empire 233.30                    "I-70 MP 21"  herman 217.85, eisenhower 213.45  "I-70 MP 20"  silverthorne 205.75, tunnel 209.85
     Lane lines showing: bare road, clear. A white road with wheel tracks and no lines: snow. Damp and black ice can't be told apart from dry; where the state's words are worse, they stand.
     209.85 is 1.7 miles below the spot "tunnel" (the climb west): give it for snow or spots only. Bare there doesn't clear the climb: on Dec 26 the climb's sensor read snow as that picture showed bare road.
     Silverthorne's camera turns: without lane lines or a white road in view, leave it out. A bare road doesn't last: at 209.85 it went from bare at 3:20 am to covered at 3:51 on Dec 26.
     Too dark or unclear at 4 am, so left out until daylight: Idaho Springs, Georgetown, Frisco, Copper, Winter Park, Loveland Pass. Most have a pavement sensor,
     and the state's list covers them all. No camera at all: the top of Berthoud Pass, Keystone, A-Basin. In daylight also search "I-70 MP 22", "I-70 MP 19", "US 40 MP 2" and "US 6 MP 226".
  3. The list of pictures gives no times. Open Eisenhower Tunnel's (213.45), or another that decides the drive, to see that it is from this hour: open it from the list, not by its link, and no more than two in one browser call (three ran past its 50 seconds).
HOW THE DARK PICTURES DID  Dec 26 2026, 3:20 am, light snow: "snow" at Herman Gulch and Eisenhower Tunnel, where the state's list, three minutes old, said wet with icy spots. The pavement sensors an hour
  before said Snow at Herman Gulch and Ice on the climb west of the tunnel; of the five spots called bare (209.85 aside) they said Dry at Denver, Golden and Empire and Moist at Silverthorne; Floyd Hill has none. One night, light snow, small pictures: a start, not a record.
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
# where each of app_drive.py's spots is, by road and posted mile. The state's list counts miles up to 2 lower than the posts on I-70 (exit 205 at 203.7), hence NEAR: a row with
# snow or spots counts for a spot within that many miles; a wet or dry one only where it holds the spot. The worst of them stands
NEAR = 2
PLACES = {"denver": ("I-70", 274), "golden": ("I-70", 261), "floyd": ("I-70", 246), "idaho": ("I-70", 240), "empire": ("I-70", 232.5), "georgetown": ("I-70", 228), "herman": ("I-70", 218),
          "tunnel": ("I-70", 211.5), "eisenhower": ("I-70", 214), "silverthorne": ("I-70", 205.5), "frisco": ("I-70", 201.5), "copper": ("I-70", 195.3), "berthoud": ("US 40", 243),
          "winterpark": ("US 40", 232), "loveland": ("US 6", 225), "keystone": ("US 6", 216), "abasin": ("US 6", 222)}
ROW = re.compile(r"^(I-70|US 40|US 6)( [A-Za-z ]+)?: (.+)$")
WAYS = {"": None, "eastbound": "eastbound", "westbound": "westbound", "in both directions": None, "both directions": None, "northbound": None, "southbound": None}   # any other name (a frontage or business road) isn't our road
STAMP = re.compile(r"^(\d+)/(\d+)/(\d\d) (\d+):(\d\d) ?([AP]M) (\w+)$")
MILES = re.compile(r"from Mile Point ([\d.]+) to Mile Point ([\d.]+)\.")


def level(words):
    """The worst thing the state's words say of the pavement, or None when they say nothing of it."""
    said = set()
    for part in re.split(r"[.;]\s*", re.sub(r"(patchy |areas of )?((blowing|drifting)( and |, | )?)+snow", "", words.lower())):
        rest = re.sub(r"\b((ic[ey]+|snow|snow[- ]?packed|slush\w*|packed|frost|and|or)[ ,/]+)+(spots|(in )?areas)\b", "", part)
        if rest != part or "slush" in part:
            said.add("spots")
        if re.search(r"\b(snow([- ]?(packed|covered|y))?|ic[ey]+|frost)\b", rest):
            said.add("snow")
        elif re.search(r"\bwet\b", rest):
            said.add("wet")
        elif re.search(r"\bdry\b", rest):
            said.add("clear")
    return max(said, key=LEVELS.index) if said else None


def closure(says):
    """Is the road itself shut? Not a lane, a ramp or a pass closed for the winter. Unknown wording counts as shut."""
    says = says.lower()
    if not re.search(r"\bclos(ed|ure)\b", says) or "season" in says:
        return False
    return bool(re.search(r"\broad clos|\ball\b", says)) or not re.search(r"\b(lanes?|ramps?|shoulders?|exits?|rest area|parking)\b", says)


def rows(text):
    """The list's rows on our three roads: {"road", "way", "says", "from", "to", "words", "level", "at", "weather"}. A row whose time or mile posts can't be read is left out."""
    lines, out = [x.strip() for x in text.splitlines()], []
    starts = [i for i, x in enumerate(lines) if ROW.match(x)]
    for i, j in zip(starts, starts[1:] + [len(lines)]):
        m, body = ROW.match(lines[i]), [x for x in lines[i + 1:j] if x]
        when = next((s for x in body if (s := STAMP.match(x))), None)
        said = next((x for x in body if MILES.search(x)), None)
        way = (m[2] or "").strip().lower()
        if way not in WAYS or not when or not said or when[7] not in ZONES:
            continue
        mo, day, yr, h, mi = (int(when[n]) for n in range(1, 6))
        at = dt.datetime(2000 + yr, mo, day, h % 12 + 12 * (when[6] == "PM"), mi, tzinfo=UTC) + dt.timedelta(hours=ZONES[when[7]])
        miles, words = MILES.search(said), said[MILES.search(said).end():].strip()
        a, b = sorted((float(miles[1]), float(miles[2])))
        out.append({"road": m[1], "way": WAYS[way], "says": m[3], "from": a, "to": b, "words": words, "level": level(m[3] + " " + words), "at": f"{at:%Y-%m-%dT%H:%MZ}"})
    return out


def read(text, cameras, now):
    found = rows(text)
    shut = [r for r in found if closure(r["says"])]
    law = [r for r in found if "law" in r["says"].lower() and "lifted" not in r["says"].lower()]
    return {"read": f"{now:%Y-%m-%dT%H:%MZ}", "source": "Colorado's road reports and cameras, on COtrip", "reports": [r for r in found if r["level"] and r not in shut + law], "closed": shut, "law": law,
            "cameras": cameras}


def looks(got):
    """{spot: [{"level", "words", "at", "from", "read"}]}: the state's reports and the camera at each spot; app_drive.looking() picks. {} for None."""
    out = {}
    for k, (route, mile) in PLACES.items() if got else ():
        on = [{"level": r["level"], "words": r["words"], "at": r["at"], "from": "state road report", "read": got["read"]}
              for r in got["reports"] if r["road"] == route and r["from"] - (near := NEAR if r["level"] in ("snow", "spots") else 0) <= mile <= r["to"] + near]
        if cam := got["cameras"].get(k):
            on.append({"level": cam["level"], "words": cam["what"], "at": got["read"], "from": "road camera", "read": got["read"]})
        if on:
            out[k] = on
    return out


def worst(on):
    """The worst of a spot's looks, the newest of equals."""
    return max(on, key=lambda x: (LEVELS.index(x["level"]), x["at"]))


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
    if not got["reports"] and not got["closed"] and not cameras:
        ap.error("no road report, closure or camera in that: nothing saved")
    a.out.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
    for k, on in looks(got).items():
        x = worst(on)
        print(f"{k:13}{x['level']:6} {x['words']} ({x['from']}, {x['at'][11:]})")
    print(f"not known: {', '.join(k for k in PLACES if k not in looks(got)) or 'none'} | closed: {len(got['closed'])} | traction law: {len(got['law'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
