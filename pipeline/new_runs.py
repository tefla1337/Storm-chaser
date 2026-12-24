#!/usr/bin/env python3
"""Watches for new model runs and starts the job that puts each one on the web app, within minutes of its being posted.

Usage: python3 pipeline/new_runs.py [--once]       (standard library only; needs GH_TOKEN and GITHUB_REPOSITORY; --once: one look, starts nothing)
Run by .github/workflows/new_runs.yml, which starts it after every hourly `flow` run. It looks every EVERY minutes until just before the next
one is due, so the page no longer waits for the hour. It reads and starts jobs, and writes nothing.

Each look compares what a source has posted with what the published page shows (branch `site`) or a data branch holds:
  job     source                                                    page or branch
  app     ECMWF's high-resolution run (app_maps.newest_single)      track.json; its upper air: total.json, and track.json's "full"
          ECMWF ensemble maps, NBM snowfall map (app_maps)          flow.json; runs.json
          Utah charts saved since the page was made (commits on runs-<season>)     app.json runs.rrfs, runs.utah
  flow    Open-Meteo's five ensembles (their meta.json)             app.json runs.ens
          HRRR to hour 48 (NOAA)                                    app.json runs.light
  plumes  Utah's ensemble and RRFS pictures (Jackson's, the last)   plumes manifest.json
  keep_runs   the ensemble pictures on `plumes`, not yet read       runs-<season> utah/jhrv-fam/
`app` follows every `flow` run by itself, and rrfs_save.yml every `plumes` run. A look that fails is named and skipped: the hourly jobs still run.
A run is asked for at most TRIES times, AGAIN minutes apart, so a source that is broken doesn't start a job at every look.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import fetch_flow as ff  # noqa: E402
import fetch_plumes as fp  # noqa: E402
import utah_ssl  # noqa: E402
from archive_storms import season_branch  # noqa: E402

UTC = dt.timezone.utc
EVERY, UNTIL = 4, 14            # minutes between looks; the minute of the hour it stops at (flow is dispatched at :17)
TRIES, AGAIN = 2, 30
ENSEMBLES = {"ecmwf_ifs025_ensemble": "European", "ecmwf_aifs025_ensemble": "European AI", "ncep_gefs05": "American",
             "ncep_aigefs025": "American AI", "google_weathernext2_ensemble": "Google AI"}
LAST = "JHRV"                   # Utah posts Jackson's pictures about five minutes after Colorado's and Alta's


def api(path, data=None, raw=False):
    req = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}", data=data and json.dumps(data).encode(),
                                 headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": f"application/vnd.github{'.raw' if raw else ''}+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return json.loads(b) if b else None


def stored(branch, path):
    return api(f"contents/{path}?ref={branch}", raw=True)


def utah_posted(product, run):
    """Is Utah's picture for Jackson there?"""
    req = urllib.request.Request(fp.image_url(product, run, LAST), method="HEAD", headers={"User-Agent": fp.UA})
    try:
        with urllib.request.urlopen(req, timeout=20, context=utah_ssl.context()):
            return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def utah_newest(product, now, have):
    """The newest run posted that is newer than `have`, or have."""
    for r in fp.candidate_runs(now, fp.PRODUCTS[product][3]):
        if am.iso(r) <= have:
            break
        if now - r >= dt.timedelta(hours=fp.EARLIEST_H[product]) and utah_posted(product, r):
            return am.iso(r)
    return have


def stamp(run):
    """2026122400 -> 2026-12-24T00:00Z"""
    return am.iso(dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=UTC))


def holds():
    """What the page and the data branches hold: {name: run, or None}."""
    app, runs = stored("site", "data/app.json"), stored("site", "data/runs.json")
    track = stored("site", "data/track.json")
    first = lambda k: (runs.get(k) or [None])[0]
    plumes = {k: v["latest_by_site"].get(LAST) for k, v in stored("plumes", "manifest.json")["products"].items()}
    season = season_branch(dt.date.today()).replace("storms-", "runs-", 1)
    read = [x["name"][:10] for x in api(f"contents/utah/{LAST.lower()}-fam?ref={season}") if x["name"][:10].isdigit()]
    kept = {}
    for c in api(f"commits?sha={season}&per_page=30"):
        for k, start in (("rrfs", "RRFS save"), ("ens", "Runs kept")):
            if c["commit"]["message"].startswith(start):
                kept.setdefault(k, c["commit"]["committer"]["date"])
    r = app["runs"]
    return {"made": app["made"], "track": track["run"], "full": track["run"] if track.get("full", True) else None, "total": first("total"),
            "flow": first("flow"), "snow": first("snow"), "light": r.get("light"), "ens": r.get("ens") or {},
            "page rrfs": (r.get("rrfs") or {}).get(LAST), "page ens": (r.get("utah") or {}).get(LAST),
            "rrfs": plumes.get("rrfs") and stamp(plumes["rrfs"]), "utah": plumes.get("ens") and stamp(plumes["ens"]),
            "read": stamp(max(read)) if read else None, "kept": kept}


def posted(now, have):
    """What the sources have: {name: run}. One that can't be asked is left out."""
    def ensemble(k):
        t = ff.model_run(k)
        if t is None:
            raise OSError("no answer")
        return am.iso(t)
    looks = {"track": lambda: am.iso(am.newest_single(now)), "upper": lambda: am.iso(am.newest_single(now, upper=True)),
             "flow": lambda: am.iso(am.newest_flow(now)[0]), "snow": lambda: am.iso(am.newest_snow(now, have["snow"])),
             "light": lambda: am.iso(al.newest(now)), "rrfs": lambda: utah_newest("rrfs", now, have["rrfs"] or ""),
             "utah": lambda: utah_newest("ens", now, have["utah"] or "")}
    out = {}
    for k, look in (looks | {f"ens {n}": lambda k=k: ensemble(k) for k, n in ENSEMBLES.items()}).items():
        try:
            out[k] = look()
        except Exception as e:  # noqa: BLE001  one source down must not hide the others
            print(f"::warning::{k}: {type(e).__name__}: {e}")
    return out


def due(have, new):
    """[(job, what, run)] for everything posted that the page doesn't show yet."""
    out = []

    def check(job, what, run, held):
        if run and run > (held or ""):
            out.append((job, what, run))
    check("app", "track", new.get("track"), have["track"])
    check("app", "total", new.get("upper"), have["total"])
    check("app", "full", new.get("upper"), have["full"])
    check("app", "flow", new.get("flow"), have["flow"])
    check("app", "snow", new.get("snow"), have["snow"])
    check("flow", "light", new.get("light"), have["light"])
    for n in ENSEMBLES.values():
        check("flow", f"ens {n}", new.get(f"ens {n}"), have["ens"].get(n))
    check("plumes", "rrfs", new.get("rrfs"), have["rrfs"])
    check("plumes", "utah", new.get("utah"), have["utah"])
    check("keep_runs", "utah", have["utah"], have["read"])
    # on a data branch since the page was made
    if have["kept"].get("rrfs", "") > have["made"]:
        check("app", "rrfs", have["rrfs"], have["page rrfs"])
    if have["read"] and have["kept"].get("ens", "") > have["made"]:
        check("app", "utah", have["read"], have["page ens"])
    return out


def pick(wants, asked, now):
    """The jobs to start, {job: [what run]}, and a note of it in asked, {(job, what, run): [times]}."""
    out = {}
    for w in wants:
        times = asked.setdefault(w, [])
        if len(times) < TRIES and (not times or now - times[-1] >= dt.timedelta(minutes=AGAIN)):
            times.append(now)
            out.setdefault(w[0], []).append(f"{w[1]} {w[2]}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args(argv)
    now, asked = dt.datetime.now(UTC), {}
    end = now.replace(minute=UNTIL, second=0, microsecond=0)
    end += dt.timedelta(hours=now >= end)
    while True:
        now = dt.datetime.now(UTC)
        try:
            have = holds()
            wants = due(have, posted(now, have))
            for job, why in ({w[0]: [f"{x[1]} {x[2]}" for x in wants if x[0] == w[0]] for w in wants} if a.once else pick(wants, asked, now)).items():
                print(f"{now:%H:%M}Z {'would start' if a.once else 'starting'} {job}: {', '.join(why)}", flush=True)
                if not a.once:
                    api(f"actions/workflows/{job}.yml/dispatches", {"ref": "main"})
        except Exception as e:  # noqa: BLE001  GitHub not answering once is no reason to stop looking
            print(f"::warning::look at {now:%H:%M}Z failed: {type(e).__name__}: {e}", flush=True)
        if a.once or dt.datetime.now(UTC) + dt.timedelta(minutes=EVERY) >= end:
            return 0
        time.sleep(EVERY * 60)


if __name__ == "__main__":
    sys.exit(main())
