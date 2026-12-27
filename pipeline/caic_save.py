#!/usr/bin/env python3
"""The Colorado Avalanche Information Center's 2 km WRF at five Colorado mountains, saved run by run on runs-<season>
under caic/. Forecast numbers only: nothing here reads a report or scores anything (rules: research/PLAN.md section 72).
It moves no forecast or call. The updates read it (center_read.py), and the app shows its next morning beside HRRR and Utah's RRFS (app_days.center_snow()).

  caic_save.py --out DIR     DIR is a checkout of runs-<season> that holds caic/runs.csv if the branch has it.

PERMISSION AND LIGHT USE. The center's terms bar robots; Aybars has its spoken permission for light use (DECISIONS.md,
Dec 27 2026). So: one page of about 8 KB per mountain and run, one at a time, PAUSE_S apart; nothing is asked before the
next run can be up; a check that finds nothing new on its first two pages stops there; a mountain the newest run lacks is asked
for again only until that run is RETRY_H old. That is about 36 pages a day, 0.3 MB; up to twice that when runs are late or
come up one mountain at a time. No high-volume pulls (its maps, its whole grid, long back-fills).
Data: Colorado Avalanche Information Center.

THE PAGE holds only the newest run, so a run missed is lost. Runs start at 00, 06, 12 and 18z; 84 hours, hourly. The 12z
run of Dec 27 2026 was stamped 20:26Z, 8.4 h after its start, on all five.

FILES
  caic/runs.csv                  one line a page saved: run_utc, site, posted_utc (the server's Last-Modified), fetched_utc,
                                 lat, lon, model_ft, then the page's own run totals: total_nc_in, total_c_in, total_snow_in
  caic/<YYYYMMDDHH>/<SITE>.csv   lead_h (hours after the run), temp_f, dewpoint_f, rh, wind_deg, wind_mph, gust_mph, nc_in
                                 (water), c_in (water from the model's shower scheme), snow_in, wetbulb_f, as printed
  caic/unread/<SITE>.txt         the newest page we could not read, for repairs
Water and snow are taken as the hour ending at the row's time (the page doesn't say). They are rounded to 0.01" and 0.1" an
hour, so very light snow is lost in them; the run totals say how much (Copper's first page: 0.3" by the hours, 0.4" in the total).
The temperature is the model's own at its own height, below the stake at Steamboat, Winter Park and Copper.
A page that could not be fetched or read is a warning on the run, not a red one; check_freshness.py speaks up when a mountain falls behind.
"""
import argparse
import csv
import datetime as dt
import email.utils
import pathlib
import re
import sys
import time
import urllib.request

URL = "https://looper.avalanche.state.co.us/weather/ptfcst/wrfhr/current/{}.txt"
SITES = ["STEAMBOAT", "WINTERPARK", "FWAB", "COPPERMTN", "AHIGHLANDS"]      # FWAB = A-Basin
UA = "snow-forecast-save/1.0 (personal, five small pages a model run)"
LAST = dt.date(2027, 4, 30)      # the last day a run is looked for: section 72 is read then, and Aybars decides on another winter
CYCLE_H, READY_H, RETRY_H, HOURS, PAUSE_S = 6, 7, 12, 84, 2
RUNS = ["run_utc", "site", "posted_utc", "fetched_utc", "lat", "lon", "model_ft", "total_nc_in", "total_c_in", "total_snow_in"]
ROWS = ["lead_h", "temp_f", "dewpoint_f", "rh", "wind_deg", "wind_mph", "gust_mph", "nc_in", "c_in", "snow_in", "wetbulb_f"]
COLUMNS = "DATE TIME TMP DPT RH WIND GST CEI VIS WEATHER NCPCP CNPCP SNOW WETB"
UNITS = {f"{z} {z} F F % Dg@MPH MPH hft mile in in in F": h for z, h in (("MST", 7), ("MDT", 6))}    # MDT not seen yet, only allowed for
NUM = r"-?\d+(?:\.\d+)?"


class PageError(Exception):
    """The page is not the one we know."""


def parse(text, site):
    """(run start in UTC, {lat, lon, model_ft, totals}, 85 rows as ROWS). Raises PageError on anything unexpected."""
    head = re.search(rf"^LOCATION:\s+(\S+)\s+LAT:\s*({NUM})\s+LON:\s*({NUM})", text, re.M)
    if not head or head[1] != site:
        raise PageError(f"names {head[1] if head else 'no place'}, not {site}")
    cyc = re.search(rf"^WRF\s+2\.0 km\s+FCST CYCLE:\s*(\d{{9}})\s.*MODEL ELEVATION:\s*({NUM}) ft", text, re.M)
    if not cyc:
        raise PageError("no 2.0 km run line")
    try:
        run = dt.datetime.strptime(cyc[1], "%y%j%H%M")
    except ValueError:
        raise PageError(f"run {cyc[1]} is no date")
    if run.hour % CYCLE_H or run.minute:
        raise PageError(f"run starts at {run:%H%M}")
    lines = [" ".join(line.split()) for line in text.splitlines()]
    behind = [UNITS[line] for line in lines if line in UNITS]
    if COLUMNS not in lines or len(behind) != 1:
        raise PageError("the columns changed")
    rows = []
    for t in (line.split() for line in lines if re.match(r"\d\d/\d\d/\d{4} \d\d:\d\d ", line)):
        lead = len(rows)
        if " ".join(t[:2]) != f"{run + dt.timedelta(hours=lead - behind[0]):%m/%d/%Y %H:%M}":
            raise PageError(f"hour {lead} is stamped {' '.join(t[:2])}")
        # ceiling, visibility and the weather word, between the gust and the water, are not kept
        got = t[2:5] + t[5].split("/") + [t[6]] + t[-4:]
        if len(t) < 13 or len(got) != len(ROWS) - 1 or not all(re.fullmatch(NUM, v) for v in got):
            raise PageError(f"hour {lead} reads {' '.join(t)}")
        if any(float(v) < 0 for v in got[2:9]):
            raise PageError(f"hour {lead} has a negative amount")
        rows.append([str(lead)] + got)
    if len(rows) != HOURS + 1:
        raise PageError(f"{len(rows)} hours, not {HOURS + 1}")
    totals = [re.search(rf"^{name}:\s+({NUM})\s*$", text, re.M) for name in ("TOTAL NC PRECIP", "TOTAL CONV PREC", "TOTAL SNOW")]
    if not all(totals):
        raise PageError("no run totals")
    return run, [head[2], head[3], cyc[2]] + [t[1] for t in totals], rows


def fetch(site):
    """(text, Last-Modified in UTC as text or "")."""
    req = urllib.request.Request(URL.format(site), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        when = r.headers.get("Last-Modified")
        body = r.read().decode("utf-8", "replace")
    try:
        when = f"{email.utils.parsedate_to_datetime(when).astimezone(dt.timezone.utc):%Y-%m-%dT%H:%MZ}" if when else ""
    except (TypeError, ValueError):
        when = ""
    return body, when


def to_ask(saved, now):
    """The sites to ask, in order, or [] when no newer run can be up. saved: {(run, site)}. The first one asked changes every hour, so dead or stuck
    pages can't end every check before a live one is reached."""
    if now.date() > LAST:
        return []
    sites = SITES[now.hour % len(SITES):] + SITES[:now.hour % len(SITES)]
    if not saved:
        return sites
    newest = max(run for run, _ in saved)
    age = (now - dt.datetime.strptime(newest, "%Y%m%d%H")).total_seconds() / 3600
    if age >= CYCLE_H + READY_H:
        return sites
    return [s for s in sites if (newest, s) not in saved] if age < RETRY_H else []


def save(out, now, get=fetch, pause=time.sleep):
    """Returns (pages saved, pages asked for, [what went wrong])."""
    folder = pathlib.Path(out) / "caic"
    log = folder / "runs.csv"
    saved = {(r["run_utc"], r["site"]) for r in csv.DictReader(log.open(newline=""))} if log.exists() else set()
    done, asked, wrong = 0, 0, []
    for site in to_ask(saved, now):
        if asked == 2 and not done:
            break                                   # nothing new is up, or the center's server is down
        if asked:
            pause(PAUSE_S)
        asked += 1
        text = None
        try:
            text, posted = get(site)
            run, about, rows = parse(text, site)
        except (OSError, PageError) as e:
            wrong.append(f"{site}: {e}")
            if text is not None:
                (folder / "unread").mkdir(parents=True, exist_ok=True)
                (folder / "unread" / f"{site}.txt").write_text(text)
            continue
        stamp = f"{run:%Y%m%d%H}"
        if (stamp, site) in saved:
            continue                                # this mountain has nothing newer yet
        page = folder / stamp / f"{site}.csv"
        page.parent.mkdir(parents=True, exist_ok=True)
        with page.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([ROWS] + rows)
        new = not log.exists()
        with log.open("a", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            if new:
                w.writerow(RUNS)
            w.writerow([stamp, site, posted, f"{now:%Y-%m-%dT%H:%MZ}"] + about)
        saved.add((stamp, site))
        done += 1
    return done, asked, wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    done, asked, wrong = save(ap.parse_args().out, dt.datetime.now(dt.timezone.utc).replace(tzinfo=None))
    print(f"asked for {asked} pages, saved {done}" if asked else "no newer run can be up yet: nothing asked")
    for w in wrong:
        print(f"::warning::avalanche center model, {w}")


if __name__ == "__main__":
    main()
