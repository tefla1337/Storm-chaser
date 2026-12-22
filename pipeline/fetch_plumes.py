#!/usr/bin/env python3
"""Archive University of Utah plume images (Utah Snow Ensemble, optional RRFS) for our sites.

Run by .github/workflows/plumes.yml. Usage: fetch_plumes.py <config.json> <archive_dir>

The archive dir is the checked-out `plumes` branch. Layout:
  ens/<YYYYMMDDHH>/<CODE>.png     Utah Snow Ensemble plumes (82 members, 10 days)
  rrfs/<YYYYMMDDHH>/<CODE>.png    RRFS ensemble plumes, only for sites listed in rrfs_sites
  manifest.json                   latest run per product, per-site status, last check time
  publish-times.csv               when each run first appeared (server Last-Modified, our fetch time);
                                  never pruned, to learn when 12z runs post (or don't). Product "ens" / "rrfs": one
                                  row per run at the first check that saw it: the EARLIEST site's Last-Modified, the
                                  clock at that check's START, the number of sites it got (the same when a lost row is
                                  rebuilt from the manifest: sites fetched at a later check are left out). Product "ens-<CODE>" (Dec 22
                                  2026): one row per run and site: that picture's Last-Modified and the clock once it had
                                  arrived (blank if fetched before these rows began). Read by score_forecasts.py ("Posting check")

Runs show up at uneven times (on Dec 11 2026 only 00z ensemble runs existed, posted ~11 UTC),
so each check tries the newest few candidate runs and keeps whatever exists. Runs older than
keep_days are pruned so the branch stays small (~0.8 MB per image).
"""
import datetime as dt
import email.utils
import json
import pathlib
import shutil
import sys
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

import utah_ssl

BASE = "https://weather.utah.edu"
PRODUCTS = {
    # product: (url folder, file prefix, forecast-hour suffix, run hours to try)
    "ens": ("ensgefsds", "ENSGEFSDSPL", "F240", (0, 12)),
    "rrfs": ("rrfsqsf", "RRFSPL", "F060", (0, 6, 12, 18)),
}
# Don't ask for a run before it can have posted (publish-times.csv: ens 00z ~11 h after the run,
# 12z 11-16 h; rrfs ~5 h). Saves a 404 per site on every hourly check.
EARLIEST_H = {"ens": 10, "rrfs": 4}
MISSES_TO_SKIP_RUN = 2  # this many sites missing (and none archived) = run not posted yet...
# ...but only while the run is young. Past this age a run has posted, so two dead sites can't hide it
# from the rest (ChatGPT review, Dec 14: CLN + JHRV failing left Colorado 12 h behind).
LATE_H = {"ens": 18, "rrfs": 8}
MT = ZoneInfo("America/Denver")
UA = "storm-chaser plume archiver (github.com/tefla1337/Storm-chaser); once per site per run"


def candidate_runs(now, hours, days_back=2):
    runs = []
    for d in range(days_back + 1):
        day = (now - dt.timedelta(days=d)).date()
        for h in sorted(hours, reverse=True):
            run = dt.datetime(day.year, day.month, day.day, h, tzinfo=dt.timezone.utc)
            if run <= now:
                runs.append(run)
    return sorted(runs, reverse=True)


def image_url(product, run, code):
    folder, prefix, fhr, _ = PRODUCTS[product]
    rc = run.strftime("%Y%m%d%H")
    return f"{BASE}/{run:%Y%m%d}/images/models/{folder}/{prefix}_{code}{rc}{fhr}.png"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60, context=utah_ssl.context()) as r:
            body = r.read()
            if r.status == 200 and r.headers.get("Content-Type", "").startswith("image/png"):
                return body, r.headers.get("Last-Modified")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            print(f"  HTTP {e.code} {url}")
    except Exception as e:  # network hiccup: try again next check; SSL/connection errors fail the job after publish
        print(f"  error {e} {url}")
        utah_ssl.note_failure(e, url)
    return None, None


def posted_at(entry):
    """A picture's Last-Modified as UTC; None if there is none or it is no date (the log must not cost us a check)."""
    try:
        return email.utils.parsedate_to_datetime(entry.get("last_modified")).astimezone(dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    now = dt.datetime.now(dt.timezone.utc)
    mpath = root / "manifest.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {"products": {}}
    new_files = 0

    for product, sites in (("ens", cfg["ensemble_sites"]), ("rrfs", cfg.get("rrfs_sites", []))):
        codes = [s["code"] if isinstance(s, dict) else s for s in sites]
        pman = manifest["products"].setdefault(product, {"runs": {}})
        until = cfg.get(f"{product}_until")  # optional last Denver date to fetch; none set (RRFS indefinite, Dec 15)
        if until and now.astimezone(MT).date() > dt.date.fromisoformat(until):  # local date: covers the last 17:17 look
            if codes:
                print(f"  {product}: past {product}_until {until}; not fetching (archive still pruned)")
            codes_to_fetch = []
        else:
            # sites that worked recently go first, so a dead site never decides whether a run has posted
            prev = pman.get("latest_by_site", {})
            codes_to_fetch = sorted(codes, key=lambda c: prev.get(c) is None)
        due = [r for r in candidate_runs(now, PRODUCTS[product][3])
               if now - r >= dt.timedelta(hours=EARLIEST_H[product])] if codes_to_fetch else []
        # Per site, newest due run first: stop at the first run already archived for that site, or after
        # two misses for that site (bounded fallback). A run is skipped for everyone only when the first
        # MISSES_TO_SKIP_RUN sites tried all miss and nothing is archived for it, so one failing site
        # can't hide the others (review of #4, Dec 14).
        done_sites, site_misses = set(), {c: 0 for c in codes_to_fetch}
        for run in due:
            rc = run.strftime("%Y%m%d%H")
            rdir = root / product / rc
            entry = pman["runs"].setdefault(rc, {})
            misses = 0
            for code in codes_to_fetch:
                if code in done_sites:
                    continue
                if code in entry or (rdir / f"{code}.png").exists():
                    done_sites.add(code)  # newest archived run for this site reached
                    continue
                body, lastmod = fetch(image_url(product, run, code))
                if body:
                    rdir.mkdir(parents=True, exist_ok=True)
                    (rdir / f"{code}.png").write_bytes(body)
                    entry[code] = {"fetched": now.isoformat(timespec="minutes"),
                                   "last_modified": lastmod, "bytes": len(body),
                                   "arrived": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")}
                    new_files += 1
                    done_sites.add(code)
                    print(f"  + {product} {rc} {code}")
                else:
                    misses += 1
                    site_misses[code] += 1
                    if site_misses[code] >= 2:
                        done_sites.add(code)  # give up on this site for this check
                    young = now - run < dt.timedelta(hours=LATE_H[product])
                    if young and not entry and misses >= MISSES_TO_SKIP_RUN:
                        break  # run not posted yet; try the next older run
            if not entry:
                del pman["runs"][rc]
            if len(done_sites) == len(codes_to_fetch):
                break
        # prune old runs
        # per-product window (e.g. rrfs_keep_days) falls back to keep_days: RRFS adds 4 runs a day
        cutoff = now - dt.timedelta(days=cfg.get(f"{product}_keep_days", cfg.get("keep_days", 7)))
        for rc in list(pman["runs"]):
            if dt.datetime.strptime(rc, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc) < cutoff:
                shutil.rmtree(root / product / rc, ignore_errors=True)
                del pman["runs"][rc]
        complete = [rc for rc, e in pman["runs"].items() if all(c in e for c in codes)] if codes else []
        pman["latest_complete_run"] = max(complete) if complete else None
        # newest archived run per site: read this, not latest_complete_run, when one site lags
        pman["latest_by_site"] = {c: max((rc for rc, e in pman["runs"].items() if c in e), default=None)
                                  for c in codes}
        pman["sites"] = codes

    # Publish-time log (never pruned): when each run first appeared on weather.utah.edu.
    log = root / "publish-times.csv"
    seen = set(l.split(",")[0] + "," + l.split(",")[1] for l in log.read_text().splitlines()[1:]) if log.exists() else set()
    rows = []
    for product, pman in manifest["products"].items():
        for rc, entry in pman["runs"].items():
            if entry and f"{product},{rc}" not in seen:
                start = min(e["fetched"] for e in entry.values())
                first_check = [e for e in entry.values() if e["fetched"] == start]   # a rebuilt row: not the later sites
                lm = sorted(t for t in map(posted_at, first_check) if t)
                first = lm[0].strftime("%Y-%m-%dT%H:%MZ") if lm else ""
                rows.append(f"{product},{rc},{first},{start},{len(first_check)}")
            for code, e in sorted(entry.items()) if product == "ens" else []:   # each site's own times (header)
                if f"ens-{code},{rc}" not in seen:
                    t = posted_at(e)
                    rows.append(f"ens-{code},{rc},{t:%Y-%m-%dT%H:%MZ},{e.get('arrived', '')},1" if t else
                                f"ens-{code},{rc},,{e.get('arrived', '')},1")
    if rows:
        header = "" if log.exists() else "product,run,first_last_modified,first_fetched,sites_at_first_seen\n"
        with log.open("a") as f:
            f.write(header + "\n".join(sorted(rows)) + "\n")

    manifest["last_check"] = now.isoformat(timespec="minutes")
    manifest["new_files_last_check"] = new_files
    mpath.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print(f"done: {new_files} new image(s); latest complete ens run "
          f"{manifest['products']['ens'].get('latest_complete_run')}")


if __name__ == "__main__":
    main()
