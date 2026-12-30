#!/usr/bin/env python3
"""Which parts of the app a data site kept from updating, and for how long: one miss is a warning, the same part missed again in the next build ends the run red, which is the mail Aybars gets.

Usage: python3 pipeline/app_missed.py SITE PART=OUTCOME ...      (run by app.yml before it publishes; OUTCOME is the step's own: success, failure, ...)
SITE/data/missed.json: {part: the time of the first build in a row that missed it}. It goes out with the site, so the next build finds it; a part that works again is taken off.
Writes again=true or false to $GITHUB_OUTPUT. Only the parts below, which keep their last good data while a source is away. Anything else that fails is red at once (app.yml).
"""
import datetime as dt
import json
import os
import pathlib
import sys

PARTS = {
    "maps": "a map could not be updated; the page still shows the last good one with its run time",
    "lows": "where each model has the low could not be updated; the new app shows the last ones with their run, for a day and a half, then none",
    "runs": "the open and groomed runs could not be updated; the storm maps show older ones with their day",
    "bands": "the snow bands could not be updated; the storm maps keep the last ones with their age",
    "far": "the word past the end of NBM could not be updated everywhere; Colorado's keeps the last run both ensembles have, for two days",
}


def look(had, outcomes, now):
    """({part: since when}, [parts missed again]) from what the last build left and how this one's steps ended. A step that didn't run changes nothing."""
    left = {k: v for k, v in had.items() if k in PARTS and outcomes.get(k) != "success"}
    failed = [k for k in PARTS if outcomes.get(k) == "failure"]
    return {**{k: now for k in failed}, **left}, [k for k in failed if k in left]


def main(site, *said):
    outcomes = dict(x.split("=", 1) for x in said)
    if set(outcomes) != set(PARTS):
        raise SystemExit(f"wanted the outcomes of {', '.join(PARTS)}, got {', '.join(outcomes)}")
    f = pathlib.Path(site) / "data" / "missed.json"
    try:
        had = json.loads(f.read_text())
        had = had if isinstance(had, dict) else {}
    except (OSError, ValueError):
        had = {}
    now, again = look(had, outcomes, dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))
    f.write_text(json.dumps(now))
    for k, v in outcomes.items():
        if v == "failure":
            print(f"::error::{PARTS[k]} (missed since the build of {now[k]})" if k in again else f"::warning::{PARTS[k]} (the first miss: red if the next build misses it too)")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        out.write(f"again={'true' if again else 'false'}\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
