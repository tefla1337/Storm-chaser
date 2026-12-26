#!/usr/bin/env python3
"""Files a "did you ski" answer sent from the web app: a GitHub issue becomes one `did` row in live/decisions.csv.

  log_answer.py EVENT.json [--main DIR]     run by .github/workflows/answers.yml when an issue is opened
The app's form (app/app.js, "Did you ski") opens a filled-in GitHub issue; the owner presses Create there. Title `Ski day YYYY-MM-DD`,
body one `name: value` line each:
  did: skied | not        where: a site code (score_forecasts.SLICE_REGION), or a resort's name        region: Utah | Jackson | Colorado
  worth: 1-5, halves fine (4 or 4.5), or blank    note: free text, optional
Only an issue opened by the repo's owner counts: the repo is public and anyone can open one. Everything in the issue is text to
check, never something to run. The row must pass the scorer's own reader (score_forecasts.dlog_row) before it is written, so a
bad answer is refused with the reason and nothing is filed. A second answer for a day adds a row; the log's rule is that the last one wins.
Prints the reply for the issue on its last line. Exit 0 filed, 3 refused (the reply says why), 1 broken.
"""
import argparse
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

MT = ZoneInfo("America/Denver")
COLS = "kind issued time region site alt_sites ski_from ski_to best_day call conf tier method writer did where worth note".split()
FIELDS = ("did", "where", "region", "worth", "note")
NOTE_MAX = 400


def clean(text, n=NOTE_MAX):
    """One line, no commas or quotes, no formula or comment mark in front."""
    text = re.sub(r"\s+", " ", "".join(ch if ch.isprintable() else " " for ch in text)).replace(",", ";").replace('"', "in ").strip()
    return re.sub(r"\s+", " ", text).lstrip("=+@#").strip()[:n]


def row(event):
    """The `did` row of an issue event. Raises ValueError, with words for the person, when it can't be one."""
    issue = event["issue"]
    if issue["user"]["login"] != event["repository"]["owner"]["login"]:
        raise ValueError("only the owner's answers are filed")
    m = re.fullmatch(r"Ski day (\d{4}-\d\d-\d\d)", issue["title"].strip())
    if not m:
        raise ValueError("the title should be 'Ski day' and a date, like Ski day 2026-12-22")
    got, last = {}, None
    for line in (issue.get("body") or "").splitlines():
        f = re.match(r"\s*(\w+)\s*:\s*(.*)", line)
        if f and f[1].lower() in FIELDS and f[1].lower() not in got and last != "note":
            last = f[1].lower()
            got[last] = f[2].strip()
        elif last == "note":
            got["note"] += " " + line
    at = dt.datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00")).astimezone(MT)
    where, skied = clean(got.get("where", ""), 60), got.get("did", "").lower() == "skied"
    if where.upper() in sf.SLICE_REGION:
        where = where.upper()
    region = sf.SLICE_REGION.get(where) or got.get("region", "")
    if skied and not where:
        raise ValueError("it doesn't say where you skied")
    out = dict.fromkeys(COLS, "")
    out.update(kind="did", issued=f"{at:%Y-%m-%d}", time=f"{at:%H:%M}", region=region, ski_from=m[1], ski_to=m[1], did=got.get("did", "").lower(),
               where=where if skied else "", worth=got.get("worth", "") if skied else "", note=clean(got.get("note", "")))
    sf.dlog_row(out, 0)
    return out


def add(path, r):
    """Append the row. The header must be the one we write for, and the file must end in a line break."""
    text = path.read_text(encoding="utf-8")
    head = next(x for x in text.splitlines() if x and not x.startswith("#"))
    if head.split(",") != COLS:
        raise RuntimeError("live/decisions.csv has other columns than this script writes")
    s = io.StringIO()
    csv.DictWriter(s, COLS, lineterminator="\n").writerow(r)
    with path.open("a", encoding="utf-8", newline="") as f:
        f.write(("" if text.endswith("\n") else "\n") + s.getvalue())


def reply(r):
    day = dt.date.fromisoformat(r["ski_from"])
    what = f"skied {r['where']}" + (f", worth {r['worth']} of 5" if r["worth"] else "") if r["did"] == "skied" else "not skied"
    return f"Filed: {day:%a %b} {day.day}, {what}. It's in live/decisions.csv; the app drops the question at its next hourly update."


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("event")
    ap.add_argument("--main", default=str(HERE.parent))
    a = ap.parse_args(argv)
    try:
        r = row(json.loads(pathlib.Path(a.event).read_text(encoding="utf-8")))
    except ValueError as e:
        print(f"Not filed: {clean(str(e), 200)}. Nothing was changed; send it again from the app, or tell a chat.")
        return 3
    add(pathlib.Path(a.main) / "live" / "decisions.csv", r)
    print(reply(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
