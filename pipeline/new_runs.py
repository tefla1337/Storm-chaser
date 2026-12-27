#!/usr/bin/env python3
"""Watches for new model runs and starts the job that puts each one on the web app, within minutes of its being posted.

Usage: python3 pipeline/new_runs.py [--once]       (standard library only; needs GH_TOKEN and GITHUB_REPOSITORY; --once: one look, starts nothing)
Run by .github/workflows/new_runs.yml, which starts it after every hourly `flow` run. It looks every EVERY minutes until just before the next
one is due, so the page no longer waits for the hour. It reads and starts jobs, and writes nothing.

Each look compares what a source has posted, what the data branches hold and what the published page (branch `site`) shows. For each new run it
starts the first job that has its input and hasn't brought it on:
  European high-resolution run, its upper air, its 06z and 18z runs (once whole), ensemble maps, NBM snowfall map (app_maps.py)     app
  Open-Meteo's five ensembles (their meta.json), HRRR to hour 48 (NOAA)                          flow, then app
  The European ensemble on ECMWF's own files, three hours sooner (early_ens.py: its hour 120)       early_ens, then flow, then app
  Utah's RRFS pictures (Jackson's, the last to post)                                             plumes, then rrfs_save, then app
  Utah's ensemble pictures (the same)                                                            plumes, then keep_runs, then app
It starts the later jobs itself, because GitHub doesn't let a job started with a workflow's own token set off the ones that follow it. A look
that finds a part missing goes without that part: the hourly jobs still run.
A run is asked for at most TRIES times, AGAIN minutes apart, so a source that is broken doesn't start a job at every look. That count starts again with each hour's watch, so early_ens, 1.35 GB a time, is held to TRIES a run by GitHub's own list of its runs.
A job that can't be started (a disabled workflow answers 422) is said, and the others are started.
A job that is already waiting or going is not started again: the next look sees what it brought.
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
import early_ens as ee  # noqa: E402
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


def minute(t):
    return am.iso(dt.datetime.fromisoformat(t).astimezone(UTC))


def holds():
    """What the page and the data branches hold: {name: run, "" for none yet}. A file that can't be read leaves its names out."""
    season = season_branch(dt.date.today()).replace("storms-", "runs-", 1)

    def page():
        j = stored("site", "data/app.json")
        r = j["runs"]
        return {"kept": j.get("kept") or j["made"], "page light": r.get("light") or "", "page rrfs": (r.get("rrfs") or {}).get(LAST, ""),
                "page utah": (r.get("utah") or {}).get(LAST, ""), "page early": r.get("early") or ""} | {f"page {n}": (r.get("ens") or {}).get(n) or "" for n in ENSEMBLES.values()}

    def maps():
        j = stored("site", "data/runs.json")
        short = j.get("short", {})
        return {k: (j.get(k) or [""])[0] for k in ("total", "flow", "snow")} | {"short": min((short.get(k) or [""])[0] for k in am.SINGLE)}

    def track():
        j = stored("site", "data/track.json")
        return {"track": j["run"], "full": j.get("full", True)}

    def flow():
        m = stored("flow", "manifest.json")
        j = m["latest_runs"]
        return {n: stamp(j[k]) if j.get(k) else "" for k, n in ENSEMBLES.items()} | {"flow early": stamp(m["early"]) if m.get("early") else ""}

    def early():
        """Our own early read of the European ensemble: its newest run, and its newest one to day 15."""
        try:
            j = stored("early", "manifest.json")
        except urllib.error.HTTPError as e:
            if e.code != 404:           # no branch before the first run
                raise
            return {"early": "", "early whole": ""}
        return {"early": stamp(j["run"]), "early whole": stamp(j["run"]) if j["hours"] >= ee.ar.END else ""}

    def hours():
        got = [x["name"][5:15] for x in api("contents/hours?ref=flow") if x["name"].startswith("hrrr-")]
        return {"light": max((stamp(x) for x in got if int(x[8:]) % 6 == 0), default="")}

    def plumes():
        out = {}
        for name, k in (("rrfs", "rrfs"), ("utah", "ens")):
            j = stored("plumes", "manifest.json")["products"][k]
            run = j["latest_by_site"].get(LAST)
            out |= {name: stamp(run) if run else "", f"{name} fetched": minute(j["runs"][run][LAST]["fetched"]) if run else ""}
        return out

    def read():
        try:
            got = [x["name"][:10] for x in api(f"contents/utah/{LAST.lower()}-fam?ref={season}")]
        except urllib.error.HTTPError as e:
            if e.code != 404:           # a new season's branch has none yet
                raise
            got = []
        return {"read": max((stamp(x) for x in got if x.isdigit()), default="")}

    def saved():
        out = {"rrfs saved": "", "utah saved": ""}
        for c in api(f"commits?sha={season}&per_page=30"):      # newest first
            for k, start in (("rrfs saved", "RRFS save"), ("utah saved", "Runs kept")):
                if c["commit"]["message"].startswith(start):
                    out[k] = out[k] or minute(c["commit"]["committer"]["date"])
        return out
    return together({f.__name__: f for f in (page, maps, track, flow, early, hours, plumes, read, saved)}, lambda k, v: v)


def together(looks, name):
    """Every look's answer in one dict; one that fails is said and left out."""
    out = {}
    for k, look in looks.items():
        try:
            out |= name(k, look())
        except Exception as e:  # noqa: BLE001  one source down must not hide the others
            print(f"::warning::{k}: {type(e).__name__}: {e}", flush=True)
    return out


def posted(now, have):
    """What the sources have: {name: run}. One that can't be asked is left out."""
    def ensemble(k):
        t = ff.model_run(k)
        if t is None:
            raise OSError("no answer")
        return am.iso(t)
    looks = {"track": lambda: am.iso(am.newest_single(now)), "upper": lambda: am.iso(am.newest_single(now, upper=True)),
             "short": lambda: am.iso(am.newest_single(now, upper=True, short=True)), "flow": lambda: am.iso(am.newest_flow(now)[0]), "snow": lambda: am.iso(am.newest_snow(now, have.get("snow"))),
             "light": lambda: am.iso(al.newest(now)), "early": lambda: am.iso(run) if (run := ee.newest(now)) else "", "rrfs": lambda: utah_newest("rrfs", now, have["rrfs"]),
             "utah": lambda: utah_newest("ens", now, have["utah"])}
    return together(looks | {n: lambda k=k: ensemble(k) for k, n in ENSEMBLES.items()}, lambda k, v: {k: v})


def due(have, new):
    """[(job, what, run)] for everything posted that the page doesn't show yet. What couldn't be read counts as nothing to do."""
    out = []

    def later(run, held):
        """Is `run` there and newer than what's held? No if either is unknown."""
        return bool(run) and held is not None and run > held

    def check(job, what, run, held):
        if later(run, held):
            out.append((job, what, run))
        return later(run, held)
    check("app", "track", new.get("track"), have.get("track"))
    if have.get("full") is False and new.get("upper") == have["track"]:
        out.append(("app", "track's upper air", new["upper"]))
    check("app", "total", new.get("upper"), have.get("total"))
    check("app", "short", new.get("short"), have.get("short"))
    check("app", "flow", new.get("flow"), have.get("flow"))
    check("app", "snow", new.get("snow"), have.get("snow"))
    for n in ("light", *ENSEMBLES.values()):
        check("flow", n, new.get(n), have.get(n)) or check("app", n, have.get(n), have.get(f"page {n}"))
    copy = have.get("European")
    if copy is not None and have.get("early whole") is not None:
        check("early_ens", "early European", new.get("early"), max(copy, have["early whole"]))
    if copy is not None and later(have.get("early"), copy):                   # once Open-Meteo has the run its copy goes in everywhere
        check("flow", "early European", have["early"], have.get("flow early"))
        # the 15-day chart shows a run once all its ensembles have it: when the others come later, theirs is the build that brings this one
        if all(have.get(f"page {n}", "") >= have["early"] for n in ("European AI", "American")):
            check("app", "early European", have["early whole"], have.get("page early"))
    if not check("plumes", "rrfs", new.get("rrfs"), have.get("rrfs")) and later(have.get("rrfs"), have.get("page rrfs")):
        # the save's commit says when it ran; whether it could read the pictures only the page tells
        check("rrfs_save", "rrfs", have["rrfs"], "" if later(have["rrfs fetched"], have.get("rrfs saved")) else None)
        check("app", "rrfs", have["rrfs"], "" if later(have.get("rrfs saved"), max(have["rrfs fetched"], have["kept"])) else None)
    if not check("plumes", "utah", new.get("utah"), have.get("utah")) and not check("keep_runs", "utah", have.get("utah"), have.get("read")):
        if later(have.get("utah saved"), have.get("kept")):
            check("app", "utah", have.get("read"), have["page utah"])
    return out


def under_way(job, now):
    """Is a run of this job waiting or going? It may bring what is wanted, so the next look decides: flow's own followers start as this does. early_ens also counts as going once it had its TRIES for this run (header)."""
    runs = api(f"actions/workflows/{job}.yml/runs?per_page=10")["workflow_runs"]
    since = am.iso(now - dt.timedelta(hours=ee.GIVE_UP_H - ee.LOOK_AFTER_H))         # as long as a run can be started for, so none here is the run before's
    return any(r["status"] != "completed" and r["event"] != "pull_request" for r in runs) or job == "early_ens" and sum(r["created_at"] >= since for r in runs) >= TRIES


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
            busy = {job for job in {w[0] for w in wants} if under_way(job, now)}
            wants = [w for w in wants if w[0] not in busy]
            for job, why in ({w[0]: [f"{x[1]} {x[2]}" for x in wants if x[0] == w[0]] for w in wants} if a.once else pick(wants, asked, now)).items():
                print(f"{now:%H:%M}Z {'would start' if a.once else 'starting'} {job}: {', '.join(why)}", flush=True)
                if not a.once:
                    try:
                        api(f"actions/workflows/{job}.yml/dispatches", {"ref": "main"})
                    except Exception as e:  # noqa: BLE001  one job that can't be started must not cost the others their start
                        print(f"::warning::{job} couldn't be started: {type(e).__name__}: {e}", flush=True)
        except Exception as e:  # noqa: BLE001  GitHub not answering once is no reason to stop looking
            print(f"::warning::look at {now:%H:%M}Z failed: {type(e).__name__}: {e}", flush=True)
        if a.once or dt.datetime.now(UTC) + dt.timedelta(minutes=EVERY) >= end:
            return 0
        time.sleep(EVERY * 60)


if __name__ == "__main__":
    sys.exit(main())
