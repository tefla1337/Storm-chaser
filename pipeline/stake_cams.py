#!/usr/bin/env python3
"""The snow stake cams at 3:40 am: python3 pipeline/stake_cams.py CO070 CABTP   (site codes: the pick, and the rivals the call names)

For Copper and Snowbird it saves two pictures in a new temp folder: now, and about 5 1/2 hours earlier. It prints each one's age and what the wipe
means; the run then LOOKS at them (pipeline/SCAN-EARLY.md, "The stake"). It reads no number itself. Delete the folder after: no picture is committed,
posted or kept. For every other resort it prints a link for Aybars and fetches nothing.

Who may be fetched (robots.txt and terms, read Dec 23 2026). Yes: Copper and Snowbird, both on img.hdrelay.com, which has no robots.txt; the two resorts'
own sites allow every agent. No: Winter Park, A-Basin, Steamboat, Alta (barred to bots), Jackson (personal use), Snowmass and Highlands (their
player, ipcamlive.com, turns ClaudeBot, Claude-Web and anthropic-ai away by name). Don't add one here without reading its robots.txt first.

The picture host keeps about 6 hours (every frame asked for up to 6 h back came, none from 7 h on; Dec 23 2026), so the 4 pm one is gone by 3:40. Asked for one it doesn't have,
it sends the CURRENT picture and says nothing: so a picture counts only by its own Last-Modified time. No time, or more than STALE old: refused.
Never tested against a report: research/stake_test.py tested the Aspen cams only. Standard library only. Tests: test_stake_cams.py."""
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
HOST = "https://img.hdrelay.com/frames/{}/default/"
STALE = dt.timedelta(minutes=20)         # a new picture every 5 minutes
BACK = dt.timedelta(hours=5, minutes=30)
CAMS = {"CO070": ("Copper", "fb469125-f1f3-459f-aeb4-98cb674e395f",
                  "wiped about 4 to 4:30 am, so until then it holds the snow since about 4:30 YESTERDAY morning, not overnight. The lowest number showing is 2; "
                  "less now than in the earlier picture: it has been wiped, so no reading"),
        "CLN": ("Snowbird", "8611e276-7ee5-42c0-b8cd-d9e1890e1cd4",
                "wiped some time between 4 and 6 pm (inferred, not stated). The foot of the scale is hidden, and old snow can be left on the board (Dec 23 2026): "
                "if there is any in the earlier picture, only what was added since then can be read")}
LINKS = {"CABTP": ("Winter Park", "https://www.winterparkresort.com/the-mountain/mountain-cams"), "SCEC2": ("A-Basin", "https://www.arapahoebasin.com/mountain-cams/"),
         "SMASS": ("Snowmass", "https://www.aspensnowmass.com/our-mountains/snowmass/mountain-cams"),
         "STORM": ("Steamboat", "https://opensnow.com/location/steamboat/cams"), "JHRV": ("Jackson", "https://opensnow.com/location/jacksonhole/cams")}


def fetch(url):
    """(bytes, when the picture was taken or None)."""
    with urllib.request.urlopen(url, timeout=20) as r:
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
    name, cam, wipe = CAMS[code]
    then = now - BACK
    t = then.astimezone(MT)
    out = [f"{name} stake: {wipe}."]
    for tag, want, url in (("now", now, "last.jpg"),
                           ("earlier", then, "after.jpg?" + urllib.parse.urlencode({"h": round(t.hour + t.minute / 60, 3), "tz": "America/Denver"}))):
        try:
            path, when = picture(HOST.format(cam) + url, want, folder, f"{code}-{tag}", get)
            out.append(f"- {tag}: {path}, taken {when.astimezone(MT):%a %-H:%M} MT, {max(0, round((now - when).total_seconds() / 60))} min ago")
        except Exception as e:  # noqa: BLE001  one picture or cam missing stops nothing
            out.append(f"- {tag}: NO PICTURE ({e})" + ("; no reading, say so" if tag == "now" else "; how much of it is new can't be told"))
    return out


def main(argv=None, now=None, get=fetch):
    ap = argparse.ArgumentParser()
    ap.add_argument("codes", nargs="+")
    codes = list(dict.fromkeys(ap.parse_args(argv).codes))
    now = now or dt.datetime.now(UTC)
    folder = tempfile.mkdtemp(prefix="stake-") if set(codes) & set(CAMS) else None
    for c in codes:
        if c in CAMS:
            print("\n".join(look(c, now, folder, get)))
        elif c in LINKS:
            print("Not ours to read. For the message: Look yourself: [{} stake]({})".format(*LINKS[c]))
        else:
            print(f"{c}: no stake cam known")
    if folder:
        print(f"Look at the pictures, then: rm -r {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
