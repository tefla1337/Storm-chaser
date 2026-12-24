#!/usr/bin/env python3
"""The snow stake cams at 3:40 am: python3 pipeline/stake_cams.py CABTP CO070 SCEC2   (site codes: the pick, and the resorts beside it)

It saves the pictures of Copper, Snowbird and Jackson in a new temp folder and prints each one's age and what the wipe means; the run then LOOKS at
them (pipeline/SCAN-EARLY.md, "The stake"). It reads no number itself. Delete the folder after: no picture is committed, posted or kept. For every
other resort it fetches nothing: it says when that stake is wiped and points Aybars to the tool he starts himself (tools/stakes/, if it is there).

Who is fetched. Copper and Snowbird (robots.txt and terms, Dec 23 2026): img.hdrelay.com has no robots.txt, and the resorts' own sites allow every
agent. Jackson: robots.txt of cams.jacksonhole.com (Dec 23 2026) allows every agent on /webcam/ and names none; the resort's terms say personal use, which
Aybars says this is (DECISIONS.md, Dec 23). ONE request a run there, never a second after a refusal. Never fetched: Winter Park, A-Basin, Steamboat and
Alta bar bots; the player of Snowmass and Highlands (ipcamlive.com) names ClaudeBot, Claude-Web and anthropic-ai. Don't add one without its robots.txt.

Copper's and Snowbird's host keeps about 6 hours (every frame asked for up to 6 h back came, none from 7 h on; Dec 23 2026), so the 4 pm one is gone by
3:40. Asked for one it doesn't have, it sends the CURRENT picture and says nothing: so a picture counts only by its own Last-Modified time. No time, or
more than STALE old: refused. Jackson has only the current one; its Last-Modified was 16 s after the time inside the file (Dec 23 2026, 8:58 pm).
None of the three was ever tested against a report (research/stake_test.py: Aspen's only). Standard library only. Tests: test_stake_cams.py."""
import argparse
import datetime as dt
import email.utils
import pathlib
import sys
import tempfile
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
AGENT = "stake-cam-script/1.0"           # a plain script name, no project and no person in it
HOST = "https://img.hdrelay.com/frames/{}/default/"
JACKSON = "https://cams.jacksonhole.com/webcam/raymersnowstake.jpg"
STALE = dt.timedelta(minutes=20)         # a new picture every 5 minutes at Copper and Snowbird
BACK = dt.timedelta(hours=5, minutes=30)
# code: (name, its slug in live/stakes.csv, the picture's folder or its whole address, what to know when reading it)
CAMS = {"CO070": ("Copper", "copper", HOST.format("fb469125-f1f3-459f-aeb4-98cb674e395f"),
                  "wiped about 4 to 4:30 am, so until then it holds the snow since about 4:30 YESTERDAY morning, not overnight. The lowest number showing is 2; "
                  "less now than in the earlier picture: it has been wiped, so no reading"),
        "CLN": ("Snowbird", "snowbird", HOST.format("8611e276-7ee5-42c0-b8cd-d9e1890e1cd4"),
                "wiped some time between 4 and 6 pm (inferred, not stated). The foot of the scale is hidden, and a pile of old snow can be left on the board "
                "(Dec 23 2026): read the wiped part, or only what was added since the earlier picture"),
        "JHRV": ("Jackson (Raymer)", "jacksonhole-raymer", JACKSON,
                 "Raymer, 9,360 ft, not Rendezvous Bowl. When it is wiped is NOT KNOWN, so say \"on the board\", never \"overnight\" or \"new\". Read the post on the "
                 "right: 2 is its lowest number, a mark every 2 inches")}
OTHERS = {"CABTP": ("Winter Park", "wiped 4 pm"), "SCEC2": ("A-Basin", "wiped 5 am"), "SMASS": ("Snowmass and Highlands", "wiped 4 pm"),
          "STORM": ("Steamboat", "wipe not settled, 4 pm or 5 am"), "GTFM": ("Targhee", "wipe not known")}
TOOL = pathlib.Path(__file__).resolve().parent.parent / "tools" / "stakes"


def fetch(url):
    """(bytes, when the picture was taken or None). One request; a refusal is an error, never tried again."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=10) as r:
        body, when = r.read(), r.headers.get("Last-Modified")
    return body, email.utils.parsedate_to_datetime(when) if when else None


def picture(url, want, folder, name, get):
    """(path, when it was taken): refused unless it is a picture taken within STALE of `want`."""
    body, when = get(url)
    if body[:2] != b"\xff\xd8":
        raise ValueError("not a picture")
    if when is None:
        raise ValueError("no time on it")
    if abs(when - want) > STALE:
        raise ValueError(f"the picture sent is from {when.astimezone(MT):%a %-H:%M}")
    path = pathlib.Path(folder) / f"{name}.jpg"
    path.write_bytes(body)
    return path, when


def look(code, now, folder, get=fetch):
    name, slug, cam, wipe = CAMS[code]
    t = (now - BACK).astimezone(MT)
    out = [f"{name} stake (`{slug}` in live/stakes.csv): {wipe}."]
    asks = [("now", now, cam)] if cam.endswith(".jpg") else [
        ("now", now, cam + "last.jpg"),
        ("earlier", now - BACK, cam + "after.jpg?" + urllib.parse.urlencode({"h": round(t.hour + t.minute / 60, 3), "tz": "America/Denver"}))]
    for tag, want, url in asks:
        try:
            path, when = picture(url, want, folder, f"{code}-{tag}", get)
            out.append(f"- {tag}: {path}, taken {when.astimezone(MT):%a %-H:%M} MT, {max(0, round((now - when).total_seconds() / 60))} min ago")
        except Exception as e:  # noqa: BLE001  one picture or cam missing stops nothing
            out.append(f"- {tag}: NO PICTURE ({e})" + ("; no reading, say so" if tag == "now" else "; how much of it is new can't be told"))
    return out


def main(argv=None, now=None, get=fetch):
    ap = argparse.ArgumentParser()
    ap.add_argument("codes", nargs="+")
    codes = list(dict.fromkeys(ap.parse_args(argv).codes))
    now = now or dt.datetime.now(UTC)
    if set(codes) & set(CAMS):
        folder = tempfile.mkdtemp(prefix="stake-")
        print(f"Pictures in {folder}: look at them, then rm -r {folder}", flush=True)     # first, in case the time cap cuts the rest
    for c in codes:
        if c in CAMS:
            print("\n".join(look(c, now, folder, get)), flush=True)
        else:
            print("{}: never fetched; {} (pipeline/obs.json)".format(*OTHERS[c]) if c in OTHERS else f"{c}: no stake cam known", flush=True)
    names = [OTHERS[c][0] for c in codes if c in OTHERS]
    if names and TOOL.is_dir():
        print(f"For the message: {', '.join(names)}: start \"Snow stakes\" on your computer and paste the sheet here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
