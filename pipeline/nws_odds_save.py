#!/usr/bin/env python3
"""The Weather Service's experimental snow odds at named peaks, saved forecast by forecast on runs-<season> under nws-odds/, so that a winter of them can be graded.
Forecast numbers only: nothing here reads a snow report or scores anything, and no forecast, call or page uses them.

  nws_odds_save.py --out DIR      DIR is a checkout of runs-<season> that holds nws-odds/runs.csv and nws-odds/cottonwoods.jsonl if the branch has them.

SOURCE. The offices' mountain weather pages (weather.gov/<slc|bou|riw>/AvalancheWeather) draw their "low end", "most likely" and "high end" from one small file a
place, https://www.weather.gov/source/<office>/snow/js/<place>.json: water and snow at 5, 25, 75 and 95% for two 12-hour periods, and 25 hours of temperature,
snow level, snow ratio, water and wind. The page shows 5% as low, 25 to 75% as most likely, 95% as high. By playbook/sources.md the spread is WPC's 61-member ensemble
moved to fit the office's own number; the files carry NBM's hourly water beside it. They cover 24 hours from the 5 am or 5 pm (MST) before they were made, so
part of the first period can be over by then: one made at 1:41 pm on Dec 29 2026 began at 5 am that day. Compare made and start before using period 1.
A file holds the newest forecast only, and no archive of the old ones was found (the Wayback Machine's lookup had none of Alta's on Dec 30 2026; its full list
didn't answer): count a forecast not saved as lost.
The offices' WRITTEN peak forecasts, from the same forecasters, are archived back to 2020: research/nws_peak_text.py.

ALTA has two. LCC is made like the rest. ALTA is the Cottonwood Canyons page, "a mix of the winter probabilistic forecast with influence from a human forecaster". Its
file is an older kind that names no time: made is then the file's Last-Modified, and the start comes from the canyon forecast published with it (FirstPeriod, AM or
PM); one with the start and numbers of the last is taken as the same forecast stamped again. While the two are over an hour apart it is not saved; WAIT_H after it was made it is, with the start left empty. That canyon forecast (MtnWx.json, a person's: amounts more and less likely than not, wind, storm total) is kept too.

FILES
  nws-odds/runs.csv                         one line a forecast: run_utc (when it was MADE, YYYYMMDDHHMM), site (a key of SITES), fetched_utc, lat, lon (as the file
                                             gives them; empty for ALTA), start_utc (of the first 12 hours), then inches as served: snow1_5 ... snow1_95 (first 12 hours),
                                             snow2_* (the next 12), swe1_*, swe2_* (water). The 75% can be under the 25%; the page swaps them, this doesn't.
  nws-odds/<YYYYMM>/<run_utc>_<SITE>.json.gz    the file as served
  nws-odds/cottonwoods.jsonl                 one line a canyon forecast: made_utc (Last-Modified), fetched_utc, forecast (as served)
  nws-odds/unread/<SITE>.txt                 the newest file we could not read, for repairs
A file that can't be fetched or read is a warning on the run, not a red one; check_freshness.py speaks up when a place falls behind. Ten small files a check.
"""
import argparse
import csv
import datetime as dt
import email.utils
import gzip
import http.client
import json
import math
import pathlib
import urllib.request

BASE = "https://www.weather.gov/source/"
UA = "snow-forecast-save/1.0 (personal, ten small files an hour)"
# our name: (office, their file). Beside each, the resort it is nearest to.
SITES = {
    "ALTA": ("slc", "alta"),                            # Alta, the canyon page
    "LCC": ("slc", "LCC_-_Alta_and_Snowbird"),          # Alta and Snowbird, 9,436 ft
    "RENDEZVOUS": ("riw", "Rendezvous_Mountain"),       # Jackson, 10,318 ft
    "WERNER": ("bou", "Mt_Werner"),                     # Steamboat, 9,728 ft
    "BERTHOUD": ("bou", "Berthoud_Pass"),               # Winter Park, 11,749 ft
    "LOVELAND": ("bou", "Loveland_Pass"),               # A-Basin, 11,398 ft
    "VAILPASS": ("bou", "Vail_Pass"),                   # Copper from the west, 10,584 ft
    "FREMONT": ("bou", "Fremont_Pass"),                 # Copper from the south, 11,496 ft
    "SNOWMASS": ("bou", "Snowmass"),                    # Snowmass, 11,598 ft
}
CANYON = "slc/snow/files/MtnWx.json"
LAST = dt.date(2027, 4, 30)      # the last day anything is asked for, as for the other saves
SHARES = ["5", "25", "75", "95"]
FIELDS = [("snow", "snowamount", 150), ("swe", "swe", 15)]      # our name, theirs, more inches than 12 hours can hold
RUNS = ["run_utc", "site", "fetched_utc", "lat", "lon", "start_utc"] + [f"{ours}{p}_{s}" for ours, _, _ in FIELDS for p in (1, 2) for s in SHARES]
MST = dt.timedelta(hours=7)      # the page says "MST" all year
WAIT_H = 3


class PageError(Exception):
    """The file is not the one we know."""


def fetch(path):
    """(the body as bytes, its Last-Modified in UTC or None)."""
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": UA}), timeout=30) as r:
            stamp = r.headers.get("Last-Modified")
            return r.read(), email.utils.parsedate_to_datetime(stamp).astimezone(dt.timezone.utc).replace(tzinfo=None) if stamp else None
    except http.client.HTTPException as e:              # cut off part way: no OSError
        raise OSError(f"cut off: {e!r}")


def utc(text):
    when = dt.datetime.fromisoformat(text)
    if when.tzinfo is None:
        raise ValueError(f"no zone in {text}")
    return when.astimezone(dt.timezone.utc).replace(tzinfo=None)


def amounts(data):
    """The 16 numbers in the order of RUNS."""
    out = []
    for _, theirs, most in FIELDS:
        for period in ("0", "1"):
            for share in SHARES:
                x = float(data[theirs][0][period][share])
                if not (math.isfinite(x) and 0 <= x <= most):
                    raise ValueError(f"{theirs} at {share}% reads {x}")
                out.append(f"{x:g}")
    return out


def canyon_start(made, canyon):
    """The start of ALTA's first period: the 5 am or 5 pm MST nearest to when it was made. None when the canyon forecast isn't the one published with it."""
    if canyon is None or abs(canyon[0] - made) > dt.timedelta(hours=1):
        return None
    hour = {"AM": 5, "PM": 17}[canyon[1]["FirstPeriod"]]
    day = (made - MST).replace(hour=hour, minute=0)
    return min((day + dt.timedelta(days=d) + MST for d in (-1, 0, 1)), key=lambda s: abs(s - made))


def parse(body, stamp, place, canyon=None):
    """(made, [lat, lon, start_utc and the 16 numbers]) from one file. Raises PageError on anything unexpected."""
    try:
        page = json.loads(body)
        if "data_v3" in page:
            data = page["data_v3"]
            where, when = data["metadata"]["location"], data["metadata"]["forecast"]
            if where["name"] != place:
                raise ValueError(f"names the place {where['name']}")
            made, start = utc(when["generation_time"]).replace(second=0, microsecond=0), utc(when["forecast_start"])
            spot = [float(where["lat"]), float(where["lon"])]
            if abs(made - start) > dt.timedelta(hours=36):
                raise ValueError(f"made {made}, starts {start}")
        else:
            data, spot = page["data_v2"], ["", ""]
            if stamp is None:
                raise ValueError("no time on it")
            made = stamp.replace(second=0, microsecond=0)
            start = canyon_start(made, canyon)
        return made, spot + [f"{start:%Y%m%d%H}" if start else ""] + amounts(data)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
        raise PageError(f"{type(e).__name__} {e}")


def keep_unread(folder, name, body):
    (folder / "unread").mkdir(parents=True, exist_ok=True)
    (folder / "unread" / f"{name}.txt").write_bytes(body)


def save_canyon(folder, now, get):
    """The canyon forecast as (made, forecast), its line added if it is new."""
    body, stamp = get(CANYON)
    try:
        forecast = json.loads(body)["cottonwood"]
        if stamp is None or forecast["FirstPeriod"] not in ("AM", "PM"):
            raise ValueError(f"time {stamp}, first period {forecast['FirstPeriod']}")
    except (ValueError, KeyError, TypeError) as e:
        keep_unread(folder, "CANYON", body)
        raise PageError(f"{type(e).__name__} {e}")
    made, log = stamp.replace(second=0, microsecond=0), folder / "cottonwoods.jsonl"
    name = f"{made:%Y%m%d%H%M}"
    if not log.exists() or name not in {json.loads(line)["made_utc"] for line in log.read_text().splitlines()}:
        folder.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps({"made_utc": name, "fetched_utc": f"{now:%Y-%m-%dT%H:%MZ}", "forecast": forecast}) + "\n")
    return made, forecast


def save(root, now, get=fetch):
    """Returns (forecasts saved, [what went wrong])."""
    if now.date() > LAST:
        return 0, []
    folder = pathlib.Path(root) / "nws-odds"
    log = folder / "runs.csv"
    rows = list(csv.DictReader(log.open(newline=""))) if log.exists() else []
    saved, last = {(r["run_utc"], r["site"]) for r in rows}, max((r for r in rows if r["site"] == "ALTA"), key=lambda r: r["run_utc"], default={})
    done, wrong, canyon = 0, [], None
    try:
        canyon = save_canyon(folder, now, get)
    except (OSError, PageError) as e:
        wrong.append(f"canyon forecast: {e}")
    for site, (office, place) in SITES.items():
        body = None
        try:
            body, stamp = get(f"{office}/snow/js/{place}.json")
            made, row = parse(body, stamp, place, canyon)
        except (OSError, PageError) as e:
            wrong.append(f"{site}: {e}")
            if body is not None:
                keep_unread(folder, site, body)
            continue
        name = f"{made:%Y%m%d%H%M}"
        if (name, site) in saved:
            continue
        if not row[2] and now - made < dt.timedelta(hours=WAIT_H):
            wrong.append(f"{site}: made {name}, waiting for the canyon forecast that goes with it")
            continue
        if site == "ALTA" and [last.get(c) for c in RUNS[5:]] == row[2:]:
            continue                                        # the same forecast stamped again
        page = folder / name[:6] / f"{name}_{site}.json.gz"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_bytes(gzip.compress(body, mtime=0))
        new = not log.exists()
        with log.open("a", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            if new:
                w.writerow(RUNS)
            w.writerow([name, site, f"{now:%Y-%m-%dT%H:%MZ}"] + row)
        done += 1
    return done, wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    done, wrong = save(ap.parse_args().out, dt.datetime.now(dt.timezone.utc).replace(tzinfo=None))
    print(f"Weather Service peak odds: saved {done} of {len(SITES)} places' newest forecasts, {len(wrong)} not read")
    for w in wrong:
        print(f"::warning::Weather Service peak odds, {w}")


if __name__ == "__main__":
    main()
