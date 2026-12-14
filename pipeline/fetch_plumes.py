#!/usr/bin/env python3
"""Archive University of Utah plume images (Utah Snow Ensemble, optional RRFS) for our sites.

Run by .github/workflows/plumes.yml. Usage: fetch_plumes.py <config.json> <archive_dir>

The archive dir is the checked-out `plumes` branch. Layout:
  ens/<YYYYMMDDHH>/<CODE>.png     Utah Snow Ensemble plumes (82 members, 10 days)
  rrfs/<YYYYMMDDHH>/<CODE>.png    RRFS ensemble plumes, only for sites listed in rrfs_sites
  manifest.json                   latest run per product, per-site status, last check time
  publish-times.csv               when each run first appeared (server Last-Modified, our fetch time);
                                  never pruned, to learn when 12z runs post (or don't)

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

BASE = "https://weather.utah.edu"
PRODUCTS = {
    # product: (url folder, file prefix, forecast-hour suffix, run hours to try)
    "ens": ("ensgefsds", "ENSGEFSDSPL", "F240", (0, 12)),
    "rrfs": ("rrfsqsf", "RRFSPL", "F060", (0, 6, 12, 18)),
}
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
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            if r.status == 200 and r.headers.get("Content-Type", "").startswith("image/png"):
                return body, r.headers.get("Last-Modified")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            print(f"  HTTP {e.code} {url}")
    except Exception as e:  # network hiccup: try again next check
        print(f"  error {e} {url}")
    return None, None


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
        for run in candidate_runs(now, PRODUCTS[product][3]) if codes else []:
            rc = run.strftime("%Y%m%d%H")
            rdir = root / product / rc
            entry = pman["runs"].setdefault(rc, {})
            if codes and all(c in entry for c in codes):
                break  # newest complete run reached; older runs are already archived
            for i, code in enumerate(codes):
                if (rdir / f"{code}.png").exists():
                    continue
                body, lastmod = fetch(image_url(product, run, code))
                if not body and i == 0 and not entry:
                    break  # first site missing and nothing archived: run not posted yet
                if body:
                    rdir.mkdir(parents=True, exist_ok=True)
                    (rdir / f"{code}.png").write_bytes(body)
                    entry[code] = {"fetched": now.isoformat(timespec="minutes"),
                                   "last_modified": lastmod, "bytes": len(body)}
                    new_files += 1
                    print(f"  + {product} {rc} {code}")
            if not entry:
                del pman["runs"][rc]
        # prune old runs
        # per-product window (e.g. rrfs_keep_days) falls back to keep_days: RRFS adds 4 runs a day
        cutoff = now - dt.timedelta(days=cfg.get(f"{product}_keep_days", cfg.get("keep_days", 7)))
        for rc in list(pman["runs"]):
            if dt.datetime.strptime(rc, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc) < cutoff:
                shutil.rmtree(root / product / rc, ignore_errors=True)
                del pman["runs"][rc]
        complete = [rc for rc, e in pman["runs"].items() if all(c in e for c in codes)] if codes else []
        pman["latest_complete_run"] = max(complete) if complete else None
        pman["sites"] = codes

    # Publish-time log (never pruned): when each run first appeared on weather.utah.edu.
    log = root / "publish-times.csv"
    seen = set(l.split(",")[0] + "," + l.split(",")[1] for l in log.read_text().splitlines()[1:]) if log.exists() else set()
    rows = []
    for product, pman in manifest["products"].items():
        for rc, entry in pman["runs"].items():
            if entry and f"{product},{rc}" not in seen:
                lm = sorted(email.utils.parsedate_to_datetime(e["last_modified"]).astimezone(dt.timezone.utc)
                            for e in entry.values() if e.get("last_modified"))
                first = lm[0].strftime("%Y-%m-%dT%H:%MZ") if lm else ""
                rows.append(f"{product},{rc},{first},{min(e['fetched'] for e in entry.values())},{len(entry)}")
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
