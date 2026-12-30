#!/usr/bin/env python3
"""The University of Utah's HRRR snow forecasts, saved run by run on runs-<season> under utah-snow/ (Aybars, Dec 29 2026: "we should probably be using these
and collecting data"). Forecast numbers only: nothing here reads a snow report or scores anything, and no forecast, call or page uses them yet.

  utah_snow_save.py --out DIR     DIR is a checkout of runs-<season> that holds utah-snow/runs.csv if the branch has it.
                  --have FILE lists the text files the branch already holds, so that they are not asked for again.

TWO SOURCES, both by Jim Steenburgh's group, both marked experimental by them
  The point tool (weather.utah.edu/hrrrqsfts.html): 48 hours of water, wet-bulb height, snow ratio and snow at the HRRR cell nearest a point, here our
    mountains but Targhee, at flow.json's forecast points. It serves the 00, 06, 12 and 18z runs and keeps them about TWO DAYS (looked up Dec 30 2026, 05:30Z:
    00z Dec 28 was there, Dec 27 was not), so a run missed for longer is lost. The water is plain HRRR; the ratio is the group's own, given for every
    hour, dry ones too. WHICH RATIO: a close relative of the national forest they published (github.com/mdpletcher/utahrfslr, rf_slr_model.pkl), not an
    exact copy. A description, from 355 hours of three runs (Dec 28 to 30 2026) set beside HRRR's own profiles at the same cells: on the 38 hours with
    0.01" of water or more (Alta, Jackson, two at Steamboat; one storm period) the tool read 0.4 higher with a spread of 0.8; their mountain formula
    (app_maps.py) read 3.2 lower than the tool. So that forest on public HRRR looks like a usable stand-in for past
    winters, on one storm; Colorado is unchecked. Scripts and profiles: the build project's shared files, utah-snow/ratio-check/ (not in the repo).
  The Alta text files (home.chpc.utah.edu/~steenburgh/ml/): Little Cottonwood from HRRR (48 h) and from GFS (180 h), with their own ratio, wind and
    temperature. They stay up (back to Jan 1 2026 on Dec 30 2026), so these are only a copy; a late one is asked for until it is TEXT_BACK_H old.

LIGHT USE. The tool draws each page on request on a university server (3 to 41 seconds, 200 KB, nearly all of it a picture). No terms or robots file were
found for either site on Dec 30 2026. So: the 00z and 12z runs only, one page at a time, PAUSE_S apart, at most MOST pages a check, 14 on a normal day; one
question for a run that isn't up yet; two failures in a row end the check. A mountain that can't be read costs a page a check, and there are
about 35 checks a day, so with two or three of them down it can reach about 80 pages a day until that is mended. The text files are 8 small ones a day, asked for by name.

FILES
  utah-snow/runs.csv                  one line a page saved: run_utc, site, fetched_utc, lat, lon (the point we asked for)
  utah-snow/<YYYYMMDDHH>/<SITE>.csv   lead_h (hours after the run, 1 to 48), lpe_in (water), lpe_sum_in, wetbulb_ft (height of the 0.5 C wet bulb above the
                                       ground), slr, snow_in, snow_sum_in, as printed: "T" is a trace, "<SFC" below the ground
  utah-snow/unread/<SITE>.html        the newest page we could not read, without its picture, for repairs
  utah-snow/text/<YYYYMM>/<hrrr|gfs>lcc_<YYYYMMDDHH>.txt.gz    the text file as served
Water and snow are taken as the hour ending at the row's time (the page doesn't say; its first row is hour 1). An slr of 0.0 turns up now and then on an hour
with water, and the tool counts no snow for it (Alta, 00z Dec 30 2026, hour 14: 0.02"), so its totals run a little short there.
A page that could not be fetched or read is a warning on the run, not a red one; check_freshness.py speaks up when a mountain falls behind.
"""
import argparse
import csv
import datetime as dt
import gzip
import html
import http.client
import json
import pathlib
import re
import time
import urllib.error
import urllib.request

import utah_ssl

HERE = pathlib.Path(__file__).resolve().parent
POINT = "https://weather.utah.edu/scripts/hrrrqsfts.cgi?inittime={run}&plon={lon}&plat={lat}"
TEXT = "https://home.chpc.utah.edu/~steenburgh/ml/{name}forecast_{run}.txt"
UA = "snow-forecast-save/1.0 (personal, a few pages a model run)"
SITES = {s["code"]: s.get("fcst_point") or s for s in json.loads((HERE / "flow.json").read_text(encoding="utf-8"))["sites"] if s["code"] != "GTFM"}
LAST = dt.date(2027, 4, 30)      # the last day a run is looked for, as for the avalanche center's model
RUN_HOURS, READY_H, KEPT_H = (0, 12), 3, 54      # the tool's 05:30Z look above: the oldest run kept was 53.5 h old
FIRST = dt.datetime(2026, 12, 30)      # the first day saved: hours are counted from it to pick the mountain a check starts with
MOST, PAUSE_S, HOURS = 21, 5, 48
TEXT_HOURS, TEXT_READY_H, TEXT_BACK_H = {"hrrrlcc": (0, 6, 12, 18), "gfslcc": (0, 6, 12, 18)}, {"hrrrlcc": 3, "gfslcc": 6}, 72
TEXT_HEAD = "BASED ON {:%HZ %d-%b-%Y}"      # both name their run so, in different cases
TEXT_LAST = {"hrrrlcc": 48, "gfslcc": 180}      # the last hour, in every one of the 2,704 files of 2026
RUNS = ["run_utc", "site", "fetched_utc", "lat", "lon"]
ROWS = ["lead_h", "lpe_in", "lpe_sum_in", "wetbulb_ft", "slr", "snow_in", "snow_sum_in"]
COLUMNS = ["Hourly LPE (in)", "Accumulated LPE (in)", "Wet Bulb 0.5C Height (ft AGL)", "SLR", "Hourly Snow (in)", "Accumulated Snow (in)"]
ZONES = {"MST": 7, "MDT": 6}
AMOUNT = r"T|\d+(?:\.\d+)?"
CELLS = [AMOUNT, AMOUNT, r"<SFC|\d+(?:\.\d+)?", r"\d+(?:\.\d+)?", AMOUNT, AMOUNT]


class PageError(Exception):
    """The page is not the one we know."""


class NotUp(Exception):
    """The server answered that it has no such run."""


def words(cell):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", cell)).split())


def parse(text, run, point):
    """48 rows as ROWS from one page of the point tool. Raises PageError on anything unexpected."""
    said = {words(k).rstrip(":"): words(v) for k, v in re.findall(r"<div><strong>(.*?)</strong>(.*?)</div>", text, re.S)}
    if said.get("Initialization (UTC)") != f"{run:%H:%M %a %d %b %Y}":
        raise PageError(f"names the run {said.get('Initialization (UTC)')}")
    place = re.fullmatch(r"(-?[\d.]+) W, (-?[\d.]+) N", said.get("Location", ""))
    if not place or abs(float(place[1]) - point["lon"]) > .001 or abs(float(place[2]) - point["lat"]) > .001:
        raise PageError(f"names the place {said.get('Location')}")
    heads = [words(h) for h in re.findall(r"<th\b[^>]*>(.*?)</th>", text, re.S)]
    zone = re.fullmatch(r"Time \((\w+)\)", heads[0]) if heads else None
    if not zone or zone[1] not in ZONES or heads[1:] != COLUMNS:
        raise PageError(f"the columns changed: {heads}")
    rows = []
    for line in re.findall(r"<tr>(.*?)</tr>", text, re.S):
        got = [words(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", line, re.S)]
        if not got:
            continue
        lead = len(rows) + 1
        if got[0] != f"{run + dt.timedelta(hours=lead - ZONES[zone[1]]):%H:%M %a %d %b %Y}":
            raise PageError(f"hour {lead} is stamped {got[0]}")
        if len(got) != len(ROWS) or not all(re.fullmatch(p, v) for p, v in zip(CELLS, got[1:])):
            raise PageError(f"hour {lead} reads {got}")
        rows.append([str(lead)] + got[1:])
    if len(rows) != HOURS:
        raise PageError(f"{len(rows)} hours, not {HOURS}")
    return rows


def fetch(url):
    """The body of url as bytes. NotUp on a 404."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=90, context=utah_ssl.context() if "//weather.utah.edu/" in url else None) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise NotUp(url)
        raise
    except http.client.HTTPException as e:              # cut off part way: no OSError
        raise OSError(f"cut off: {e!r}")


def due(now, hours, ready_h, back_h):
    """The runs that can be up and may still be there, newest first."""
    if now.date() > LAST:
        return []
    top = now.replace(minute=0, second=0, microsecond=0)
    runs = (top - dt.timedelta(hours=h) for h in range(ready_h, back_h + 1))
    return [r for r in runs if r.hour in hours]


def save_points(root, now, get=fetch, pause=time.sleep):
    """Mountain by mountain, each one's oldest run first, since the tool drops that one next. The first mountain changes every hour and one that fails is left alone
    for the rest of the check, so pages that stay unreadable can't keep the others from being saved. Returns (pages saved, pages asked for, [what went wrong])."""
    folder = pathlib.Path(root) / "utah-snow"
    log = folder / "runs.csv"
    saved = {(r["run_utc"], r["site"]) for r in csv.DictReader(log.open(newline=""))} if log.exists() else set()
    runs, codes = due(now, RUN_HOURS, READY_H, KEPT_H)[::-1], list(SITES)
    done, asked, failed, wrong, gone = 0, 0, 0, [], set()
    start = (now - FIRST) // dt.timedelta(hours=1) % len(codes)      # not the hour of day: two checks a day would then start with the same two
    for site in codes[start:] + codes[:start]:
        point = SITES[site]
        for run in runs:
            stamp = f"{run:%Y%m%d%H}"
            if (stamp, site) in saved or run in gone:
                continue
            if asked == MOST or failed == 2:
                return done, asked, wrong
            if asked:
                pause(PAUSE_S)
            asked += 1
            text = None
            try:
                text = get(POINT.format(run=stamp, lon=point["lon"], lat=point["lat"])).decode("utf-8", "replace")
                rows = parse(text, run, point)
            except NotUp:
                gone.add(run)                           # not up yet, or already dropped: the same for every mountain
                continue
            except (OSError, PageError) as e:
                wrong.append(f"{stamp} {site}: {e}")
                failed += 1
                if text is not None:
                    (folder / "unread").mkdir(parents=True, exist_ok=True)
                    (folder / "unread" / f"{site}.html").write_text(re.sub(r"data:image[^\"']*", "", text))
                break
            failed = 0
            page = folder / stamp / f"{site}.csv"
            page.parent.mkdir(parents=True, exist_ok=True)
            with page.open("w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([ROWS] + rows)
            new = not log.exists()
            with log.open("a", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                if new:
                    w.writerow(RUNS)
                w.writerow([stamp, site, f"{now:%Y-%m-%dT%H:%MZ}", point["lat"], point["lon"]])
            done += 1
    return done, asked, wrong


def text_file(root, name, run):
    return pathlib.Path(root) / "utah-snow" / "text" / f"{run:%Y%m}" / f"{name}_{run:%Y%m%d%H}.txt.gz"


def save_texts(root, now, have=frozenset(), get=fetch, pause=time.sleep):
    """have: the names already on the branch. Returns (files saved, files asked for, [what went wrong])."""
    done, asked, failed, wrong = 0, 0, 0, []
    for name, hours in TEXT_HOURS.items():
        for run in due(now, hours, TEXT_READY_H[name], TEXT_BACK_H):
            path = text_file(root, name, run)
            if path.name in have or path.exists():
                continue
            if failed == 2:
                return done, asked, wrong
            if asked:
                pause(1)
            asked += 1
            try:
                body = get(TEXT.format(name=name, run=f"{run:%Y%m%d%H}"))
                text = body.decode("utf-8", "replace")
                if TEXT_HEAD.format(run).upper() not in text.upper():
                    raise PageError("doesn't name its run")
                if not re.search(rf"^ *{TEXT_LAST[name]} +\d\d [AP]M ", text, re.M):
                    raise PageError("stops before its last hour")
            except NotUp:
                continue
            except (OSError, PageError) as e:
                wrong.append(f"{path.name}: {e}")
                failed += 1
                continue
            failed = 0
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(gzip.compress(body, mtime=0))
            done += 1
    return done, asked, wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--have", help="a file that lists what utah-snow/text/ holds on the branch, one path a line")
    args = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    have = {line.strip().rsplit("/", 1)[-1] for line in open(args.have)} if args.have else frozenset()
    for what, (done, asked, wrong) in (("point tool pages", save_points(args.out, now)), ("Alta text files", save_texts(args.out, now, have))):
        print(f"{what}: asked for {asked}, saved {done}")
        for w in wrong:
            print(f"::warning::Utah snow, {w}")


if __name__ == "__main__":
    main()
