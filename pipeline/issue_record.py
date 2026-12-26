#!/usr/bin/env python3
"""Issue-time record for a brief: what the forecast was made from, written when it is issued.

Run by the scan right before it commits the brief (pipeline/SCAN.md, Write). Usage, from the repo root:
  python3 pipeline/issue_record.py [YYYY-MM-DD] [--replace]        (default: today in MT)
Writes live/briefs/<date>.inputs.json and prints the brief's "Inputs as issued" footer line.

Why (audit F-08, F-14, Dec 13 2026): the generated branches are rolling, so after a few days nobody can
tell which model runs a call rested on, and the scorer had to guess which National Blend the forecaster
saw (newest fetch before 18:30 UTC, which can be after the brief). This pins both down at issue time:
the scorer uses `nbm_snapshot` as the baseline and `snotel` as the fixed station set for each row.
So a committed record is never replaced (exit 1, nothing written) without --replace: that day's rows are held against it, and a
later snapshot would change what they are compared with. A run may still redo its own before it commits. --replace is for a
test run in its own copy of the repo. Any other argument is refused with a usage line (exit 2) and --help only prints: neither writes. From two written updates a day on, the day's first one runs this, once (score_forecasts.py header, "Standing forecast").
Read-only on the generated branches: it only fetches them.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_utah_text import STALE_HOURS, run_age_h  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
MT = ZoneInfo("America/Denver")
BRANCHES = ("flow", "plumes", "obs")


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def show(branch, path):
    return git("show", f"refs/remotes/origin/{branch}:{path}")


def alta_stale(page, age_h):
    """Stale if our last fetch failed (notice on the page) or the newest run is too old at issue time, whether
    or not the archive job noticed (the site stopped posting for 34+ h on Dec 13-14 2026 with no flag)."""
    failed = "fetch at" in page[:400] and "failed" in page[:400]
    return failed or (age_h is not None and age_h > STALE_HOURS)


def plumes_record(alta, pm, now, published):
    """The plumes part of the issue record. Staleness compares the raw run age; the stored age is rounded."""
    m = re.search(r"\((\d{8}) (\d{2})z\)", alta.split("\n", 1)[0])
    alta_run = m.group(1) + m.group(2) if m else None
    age = run_age_h(alta_run, now) if alta_run else None
    return {"published": published,
            "ens_run": ((pm.get("products") or {}).get("ens") or {}).get("latest_complete_run"),
            "alta_run": alta_run,
            "alta_age_h": round(age, 1) if age is not None else None,
            "alta_stale": alta_stale(alta, age)}


def short_run(rc):
    return f"{rc[4:6]}/{rc[6:8]} {rc[8:]}z" if rc else "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("date", nargs="?", type=dt.date.fromisoformat, metavar="YYYY-MM-DD", help="default: today in MT")
    ap.add_argument("--replace", action="store_true", help="only for a test run in its own copy of the repo")
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    date = (a.date or now.astimezone(MT).date()).isoformat()
    name = f"live/briefs/{date}.inputs.json"
    if not a.replace and (ROOT / name).exists() and git("cat-file", "-e", f"HEAD:./{name}") is not None:
        sys.exit(f"STOP: {name} is already committed by an earlier run, and that day's rows are held against it. Nothing written. "
                 "A second update that day does not run this; only a test run in its own copy may add --replace.")
    for b in BRANCHES:
        git("fetch", "-q", "--depth", "1", "origin", f"+{b}:refs/remotes/origin/{b}")
    rec = {"date": date, "issued_utc": now.isoformat(timespec="seconds").replace("+00:00", "Z"),
           "main_sha": (git("rev-parse", "HEAD") or "").strip() or None}

    fm = json.loads(show("flow", "manifest.json") or "{}")
    rec["flow"] = {"published": git("log", "-1", "--format=%cI", "refs/remotes/origin/flow") and
                   git("log", "-1", "--format=%cI", "refs/remotes/origin/flow").strip(),
                   "source_sha": fm.get("source_sha"), "runs": fm.get("latest_runs", {}),
                   "status": fm.get("flow_status", {})}
    stems = sorted(pathlib.PurePosixPath(p).stem for p in
                   (git("ls-tree", "--name-only", "refs/remotes/origin/flow", "runs/nbm/") or "").split())
    cutoff = now.strftime("%Y%m%d%H%M")
    seen = [s for s in stems if s <= cutoff]
    nbm = fm.get("nbm") or {}
    rec["nbm"] = {"snapshot": seen[-1] if seen else None, "run": nbm.get("run"), "fetched": nbm.get("fetched"),
                  "status": nbm.get("status")}

    pm = json.loads(show("plumes", "manifest.json") or "{}")
    alta = show("plumes", "latest/alta.md") or ""
    rec["plumes"] = plumes_record(alta, pm, now,
                                  (git("log", "-1", "--format=%cI", "refs/remotes/origin/plumes") or "").strip() or None)

    obs_files = sorted((git("ls-tree", "--name-only", "refs/remotes/origin/obs", "daily/") or "").split())
    snap = json.loads(show("obs", obs_files[-1]) or "{}") if obs_files else {}
    as_of = sorted(s["as_of"] for s in snap.get("stations", {}).values() if s.get("as_of"))
    rec["obs"] = {"fetched": snap.get("fetched"), "as_of_range": [as_of[0], as_of[-1]] if as_of else None}

    cfg = json.loads((ROOT / "pipeline" / "obs.json").read_text())
    rec["snotel"] = {site["code"]: [s["triplet"] for s in site["stations"]] for site in cfg["sites"]}
    log = ROOT / "live" / "forecasts.csv"
    with log.open() as f:
        rows = [r for r in csv.DictReader(line for line in f if not line.startswith("#")) if r.get("issued") == date]
    rec["rows"] = ["|".join(r[k] for k in ("issued", "site", "start", "end", "source")) for r in rows]

    out = ROOT / name
    out.write_text(json.dumps(rec, indent=1) + "\n")

    runs = rec["flow"]["runs"]
    own = (rec["flow"]["status"].get("ecmwf_ifs025_ensemble") or {}).get("own_until")
    own_txt = f" (IFS own data to {dt.datetime.fromisoformat(own).astimezone(MT):%a %H} MT)" if own else ""
    missing = {k: v["sites_missing"] for k, v in rec["flow"]["status"].items() if v.get("sites_missing")}
    nb = rec["nbm"]
    nbm_txt = (f"NBM run {nb['run'][11:13]}z fetched {nb['snapshot'][8:10]}:{nb['snapshot'][10:12]}Z"
               if nb.get("run") and nb.get("snapshot") else f"NBM snapshot {nb.get('snapshot') or 'none'}")
    sites = sorted({k.split("|")[1] for k in rec["rows"]})
    sn = "; ".join(f"{c} {', '.join(rec['snotel'].get(c, []))}" for c in sites) or "no rows today"
    obs_txt = (f"obs as of {dt.datetime.fromisoformat(rec['obs']['as_of_range'][-1]).astimezone(MT):%H:%M} MT"
               if rec["obs"]["as_of_range"] else "obs none")
    line = (f"Inputs as issued: {now:%H:%M}Z · flow IFS {short_run(runs.get('ecmwf_ifs025_ensemble'))}{own_txt}, "
            f"AIFS {short_run(runs.get('ecmwf_aifs025_ensemble'))}, GEFS {short_run(runs.get('ncep_gefs05'))}, "
            f"AIGEFS {short_run(runs.get('ncep_aigefs025'))}, WN2 {short_run(runs.get('google_weathernext2_ensemble'))}"
            f"{' (missing: ' + str(missing) + ')' if missing else ''} · {nbm_txt} · "
            f"Utah ensemble {short_run(rec['plumes']['alta_run'])}"
            f"{' (stale, ' + str(round(rec['plumes']['alta_age_h'])) + ' h old)' if rec['plumes']['alta_stale'] and rec['plumes']['alta_age_h'] else (' (stale)' if rec['plumes']['alta_stale'] else '')} · "
            f"{obs_txt} · SNOTEL: {sn} · main {(rec['main_sha'] or '')[:7]}")
    print(line)
    print(f"wrote {out.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
