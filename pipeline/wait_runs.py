#!/usr/bin/env python3
"""Wait until the model runs an update is written from are in and read, so it starts on new numbers and not at a clock time.

  python3 pipeline/wait_runs.py --until HH:MM [--minutes 8]       (standard library and git; no token; starts no job, writes nothing)
Run near the start of a scheduled update (SCAN.md, "Wait for the runs"), which starts a little before its run is due (planned: about 4:05 am and 4:05 pm MT). new_runs.py is what
starts the jobs that fetch and read the runs, within minutes of their posting; this only looks for what they saved.

Exit codes. 3: not all in yet, run the same command again. ANY OTHER CODE MEANS GO ON WITH THE UPDATE:
  0  both parts are in
  4  the cutoff (--until, today, Mountain time) is reached: go on with what's there; the last line is a data gap to paste
  1, 2  this script broke or was called wrong: go on; a broken wait must not cost the update
One call waits at most --minutes, because a Claude session stops a command after 10; the same command again picks up where it was. Called after
the cutoff, it takes one look and never waits.

The run waited for: the newest 00z or 12z that started at least AGE_H hours ago, so the 00z at 4:05 am and the 12z at 4:05 pm, summer and winter.
  The European ensemble  manifest.json, latest_runs, on branch `flow`: this run or a newer one (06z, 18z)
  Utah's charts          utah/<name>-fam/<run>.json on the season's branch, for every site fam_total.py reads: our numbers start from them.
                         keep_runs.yml saves all seven in one commit (all 12 runs from Dec 18 12z to Dec 26 2026), so all are waited for and a missing one is
                         named. A chart the reader refused has its file too and counts as in: waiting doesn't bring it.
Some 12z runs of Utah's never come (none was saved for Dec 19, 21, 23 and 24 2026): that afternoon's wait goes to the cutoff.

A look costs about 60 KB and 2 seconds: each branch's newest commit without its files, into an empty temporary repository, then the one file
needed. So the clone this runs in keeps its FETCH_HEAD, its shallow history and its settings. A look that fails is said and tried again; it never
counts as in, and never undoes what an earlier look of the same call saw.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import utah_fam_read as uf  # noqa: E402
from archive_storms import season_branch  # noqa: E402

UTC, MT = dt.timezone.utc, ZoneInfo("America/Denver")
AGE_H = 9
EVERY = 60          # seconds between looks
GIT_S = 12          # a git command's limit
GITS = 6            # git commands in a look: --minutes 8 and a last look that hangs all through still end inside 10 minutes
MODEL = "ecmwf_ifs025_ensemble"


def target(now):
    """The newest 00z or 12z run at least AGE_H old, as 2026122612."""
    t = now.astimezone(UTC) - dt.timedelta(hours=AGE_H)
    return f"{t:%Y%m%d}{t.hour // 12 * 12:02d}"


def run_name(run):
    return f"{run[8:]}z {int(run[4:6])}/{int(run[6:8])}"


def clock(t):
    return f"{t.astimezone(MT):%-I:%M %p}".replace("AM", "am").replace("PM", "pm")


def git(where, *args):
    return subprocess.run(["git", "-C", str(where), *args], check=True, capture_output=True, text=True, timeout=GIT_S,
                          env=os.environ | {"GIT_TERMINAL_PROMPT": "0"}).stdout


def from_branch(url, branch, *args):
    """What a git command says about the branch's newest commit (its FETCH_HEAD), fetched without files into a repository of its own."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        git(d, "init", "-q", "--bare")
        git(d, "fetch", "-q", "--depth", "1", "--filter=blob:none", url, branch)
        return git(d, *args)


def european(url, run):
    """"" if the run or a newer one is in, else what is there instead."""
    have = json.loads(from_branch(url, "flow", "show", "FETCH_HEAD:manifest.json"))["latest_runs"].get(MODEL)
    return "" if have and have >= run else f"the newest there is {run_name(have)}" if have else "none there"


def utah(url, run):
    """"" if every site's reading of the run is in, else which are missing."""
    branch = season_branch(dt.datetime.strptime(run, "%Y%m%d%H")).replace("storms-", "runs-", 1)
    paths = {code: f"utah/{name}-fam/{run}.json" for code, name in uf.SITES.items()}
    have = from_branch(url, branch, "ls-tree", "--name-only", "FETCH_HEAD", *paths.values()).split()
    names = {s["code"]: s["for"] for s in json.loads((HERE / "plumes.json").read_text())["ensemble_sites"]}
    out = [names.get(code, code) for code, p in paths.items() if p not in have]
    return "" if not out else "no site yet" if len(out) == len(paths) else f"missing: {', '.join(out)}"


PARTS = {"the European ensemble": european, "Utah's charts": utah}


def look(url, run, state):
    """Bring state up to date, {part: "" for in, else what is missing}; a part never seen isn't in it. Returns what to say."""
    said = []
    for part, find in PARTS.items():
        if state.get(part) != "":
            try:
                state[part] = find(url, run)
            except Exception as e:  # noqa: BLE001  any failure is only a look that didn't work
                why = (getattr(e, "stderr", None) or "").strip() if isinstance(e, subprocess.CalledProcessError) else ""
                said.append(f"{part}: couldn't look ({why.splitlines()[-1] if why else type(e).__name__})")
                continue
        said.append(f"{part}: {'in' if state[part] == '' else f'not in yet ({state[part]})'}")
    return "; ".join(said)


def gap(run, state, at):
    """The sentence for the update's data gaps."""
    late = [f"{part} ({state[part]})" for part in PARTS if state.get(part)]
    unseen = [part for part in PARTS if part not in state]
    said = [f"was not in yet for {' or '.join(late)}"] * bool(late) + [f"couldn't be looked for in {' or '.join(unseen)}"] * bool(unseen)
    return f"At {clock(at)} MT the {run_name(run)} run {' and '.join(said)}, so this update goes on with what was there."


def main(argv=None, clock_now=lambda: dt.datetime.now(UTC), sleep=time.sleep):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--until", required=True, metavar="HH:MM", type=lambda s: dt.datetime.strptime(s, "%H:%M").time(), help="cutoff today, Mountain time")
    ap.add_argument("--minutes", type=float, default=8, help="longest wait of this call")
    a = ap.parse_args(argv)
    now = clock_now()
    cutoff = dt.datetime.combine(now.astimezone(MT).date(), a.until, MT).astimezone(UTC)
    end = min(cutoff, now + dt.timedelta(minutes=a.minutes))
    run, state = target(now), {}
    url = git(HERE, "remote", "get-url", "origin").strip()
    print(f"Waiting for the {run_name(run)} run, until {clock(cutoff)} MT at the latest.", flush=True)
    while True:
        now = clock_now()
        print(f"{clock(now)}  {look(url, run, state)}", flush=True)
        now = clock_now()                                   # a slow look is waiting too
        if all(state.get(part) == "" for part in PARTS):
            print(f"Both are in. Start the update, on the {run_name(run)} run.")
            return 0
        if now >= cutoff:
            print(f"The cutoff, {clock(cutoff)} MT, is reached. Go on with what's there. Data gap to paste:\n{gap(run, state, now)}")
            return 4
        if now >= end:
            print("Not all in yet. Run the same command again.")
            return 3
        sleep(min(EVERY, (end - now).total_seconds()))


if __name__ == "__main__":
    sys.exit(main())
