#!/usr/bin/env python3
"""Wait until the model runs an update is written from are in and read, so it starts on new numbers and not at a clock time.

  python3 pipeline/wait_runs.py --until HH:MM [--for NAME] [--minutes 8]       (standard library and git; no token; starts no job, writes nothing)
Run near the start of a scheduled update (SCAN.md, "Wait for the runs"), which starts a little before its run is due (planned: about 4:05 am and 4:05 pm MT). new_runs.py is what
starts the jobs that fetch and read the runs, within minutes of their posting; this only looks for what they saved.

Exit codes. 3: not all in yet, run the same command again. ANY OTHER CODE MEANS GO ON WITH THE UPDATE:
  0  everything waited for is in
  4  the cutoff (the first --until after the run's start, Mountain time) is reached: go on with what's there; the last line is a data gap to paste
  1, 2  this script broke or was called wrong: go on; a broken wait must not cost the update
One call waits at most --minutes, because a Claude session stops a command after 10; the same command again picks up where it was. Called after
the cutoff, also past midnight, it takes one look and never waits.

WHAT --for WAITS FOR, and the cutoff that fits (the updates of Dec 26 2026). Landed: when it could be read here, Mountain time, Dec 17 to 26 2026 where not said; until Dec 24 jobs ran hourly, so older times are up to an hour late.
  NAME       update    waits for                                                        landed                                                        cutoff
  overnight  4:35 am   00z European ensemble (Open-Meteo's); Utah's 00z charts          4:06 to 4:22, once 5:22; charts about 4:32 since Dec 25       05:15
  noon       12:20 pm  12z European single run's storm track; 12z American ensemble     track 11:39 and 11:34 (Dec 25, 26); American 11:47 to 12:22   12:25
  euro       1:25 pm   12z European ensemble in trend.md: our own early read to         1:18 to 1:32: worked out, not yet seen (below)                13:35
                       day 10, or Open-Meteo's                                          Open-Meteo's 3:58 to 4:22
  utah       4:35 pm   Utah's 12z charts                                                4:32 (Dec 25) to 5:24; Dec 20's at 10:19 pm; none on 5 days   16:40
  evening    6:20 pm   18z European single run, whole; 18z American ensemble            5:34 (Dec 25); American 6:04 to 7:22, 8:49 Dec 23, none Dec 20  18:25
  night      11:30 pm  00z European single run's storm track                            11:35 and 11:36 (Dec 24, 25)                                  23:50
`euro`, worked out Dec 26: day 10's files were whole on Google 1:14 to 1:21 (ten 12z runs), the read should be saved a minute or two later (3 seconds a step on our own machine, untimed on GitHub), and a `flow` job has to bring it in. The hourly one at 1:17 does when
the read is there by then; else the watcher starts one after it. A `flow` job took 45 seconds (the middle one of 104, Dec 24 to 26),
or about 5 minutes when it also had other new ensembles to fetch (a quarter of them; one took 7). With quick jobs that makes 1:18 to 1:28, with slow ones 1:22 to 1:32; a longer hold-up passes the cutoff, then it is exit 4 as for any late run.
The single run's storm track comes over an hour before its total snow map (12:44, am and pm): noon and night don't wait for the map, so its inches there are still the run before's. Without --for: overnight's two parts, for the newest 00z or 12z that
started at least AGE_H hours ago, so the 00z at 4:05 am and the 12z at 4:05 pm, summer and winter. With a name: its hour's newest run at least YOUNG_H hours old, whatever the update's clock time.

WHERE IT LOOKS
  The European ensemble  manifest.json, latest_runs, on branch `flow`: this run or a newer one (06z, 18z). For `euro` also its `early`: our own read (early_ens.py), named there only once
                         trend.md has it, in the same commit. On branch `early` it is there sooner, where the update doesn't read it
  The American ensemble  the same file on `flow`
  The single run         data/runs.json on branch `site`, the app's own list of what it shows: `track`, and for 18z `short`, which has both its maps
  Utah's charts          utah/<name>-fam/<run>.json on the season's branch, for every site fam_total.py reads: our numbers start from them.
                         keep_runs.yml saves all seven in one commit (all 12 runs from Dec 18 12z to Dec 26 2026), so all are waited for and a missing one is
                         named. A chart the reader refused has its file too and counts as in: waiting doesn't bring it.
Some 12z runs of Utah's never come (none was saved for Dec 19, 21, 23 and 24 2026): that afternoon's wait goes to the cutoff.

A look costs about 60 KB and 2 seconds (`site` too: only the one file): each branch's newest commit without its files, into an empty temporary repository, then the one file
needed. So the clone this runs in keeps its FETCH_HEAD, its shallow history and its settings. A look that fails is said and tried again; it never
counts as in, and never undoes what an earlier look of the same call saw.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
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
YOUNG_H = 4         # so that an update late in the evening means the run just out, not the one 12 hours back


def target(now, hour=None):
    """The newest 00z or 12z run at least AGE_H old, as 2026122612; or the newest one of this hour at least YOUNG_H old."""
    if hour is None:
        t = now.astimezone(UTC) - dt.timedelta(hours=AGE_H)
        return f"{t:%Y%m%d}{t.hour // 12 * 12:02d}"
    t = now.astimezone(UTC) - dt.timedelta(hours=YOUNG_H)
    return f"{t - dt.timedelta(days=t.hour < hour):%Y%m%d}{hour:02d}"


def cutoff_of(run, until):
    """The first time the clock in the mountains says `until` after the run's start: its own update's cutoff, also when the call comes a day late."""
    began = dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=UTC)
    day = began.astimezone(MT).date()
    return next(t for n in (0, 1) if (t := dt.datetime.combine(day + dt.timedelta(days=n), until, MT).astimezone(UTC)) > began)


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


def held(have, run):
    """"" if the newest run there, `have`, is this one or a newer one, else what is there instead."""
    return "" if have and have >= run else f"the newest there is {run_name(have)}" if have else "none there"


def european(url, run, model=MODEL):
    return held(json.loads(from_branch(url, "flow", "show", "FETCH_HEAD:manifest.json"))["latest_runs"].get(model), run)


def american(url, run):
    return european(url, run, "ncep_gefs05")


def in_trend(url, run):
    """european(), or our own early read of the run once trend.md is written from it (header)."""
    m = json.loads(from_branch(url, "flow", "show", "FETCH_HEAD:manifest.json"))
    return held(max(m["latest_runs"].get(MODEL) or "", m.get("early") or ""), run)


def single(url, run, short=False):
    """The storm track of the European single run on the app's page; short: an 06z or 18z run, both its maps."""
    j = json.loads(from_branch(url, "site", "show", "FETCH_HEAD:data/runs.json"))
    have = [j["short"]["track"], j["short"]["total"]] if short else [j["track"]]
    return held(min(re.sub(r"\D", "", (x or [""])[0])[:10] for x in have), run)


def evening(url, run):
    return single(url, run, True)


def utah(url, run):
    """"" if every site's reading of the run is in, else which are missing."""
    branch = season_branch(dt.datetime.strptime(run, "%Y%m%d%H")).replace("storms-", "runs-", 1)
    paths = {code: f"utah/{name}-fam/{run}.json" for code, name in uf.SITES.items()}
    have = from_branch(url, branch, "ls-tree", "--name-only", "FETCH_HEAD", *paths.values()).split()
    names = {s["code"]: s["for"] for s in json.loads((HERE / "plumes.json").read_text())["ensemble_sites"]}
    out = [names.get(code, code) for code, p in paths.items() if p not in have]
    return "" if not out else "no site yet" if len(out) == len(paths) else f"missing: {', '.join(out)}"


PARTS = {"the European ensemble": european, "Utah's charts": utah}
NAMES = {"overnight": (0, PARTS), "noon": (12, {"the European single run": single, "the American ensemble": american}), "euro": (12, {"the European ensemble": in_trend}), "utah": (12, {"Utah's charts": utah}),
         "evening": (18, {"the European single run": evening, "the American ensemble": american}), "night": (0, {"the European single run": single})}     # name: the run's hour, its parts (header)


def look(url, run, state, parts=None):
    """Bring state up to date, {part: "" for in, else what is missing}; a part never seen isn't in it. Returns what to say."""
    said = []
    for part, find in (parts or PARTS).items():
        if state.get(part) != "":
            try:
                state[part] = find(url, run)
            except Exception as e:  # noqa: BLE001  any failure is only a look that didn't work
                why = (getattr(e, "stderr", None) or "").strip() if isinstance(e, subprocess.CalledProcessError) else ""
                said.append(f"{part}: couldn't look ({why.splitlines()[-1] if why else type(e).__name__})")
                continue
        said.append(f"{part}: {'in' if state[part] == '' else f'not in yet ({state[part]})'}")
    return "; ".join(said)


def gap(run, state, at, parts=None):
    """The sentence for the update's data gaps."""
    late = [f"{part} ({state[part]})" for part in parts or PARTS if state.get(part)]
    unseen = [part for part in parts or PARTS if part not in state]
    said = [f"was not in yet for {' or '.join(late)}"] * bool(late) + [f"couldn't be looked for in {' or '.join(unseen)}"] * bool(unseen)
    return f"At {clock(at)} MT the {run_name(run)} run {' and '.join(said)}, so this update goes on with what was there."


def main(argv=None, clock_now=lambda: dt.datetime.now(UTC), sleep=time.sleep):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--until", required=True, metavar="HH:MM", type=lambda s: dt.datetime.strptime(s, "%H:%M").time(), help="cutoff, Mountain time: the first one after the run's start")
    ap.add_argument("--for", dest="name", choices=NAMES, help="what to wait for (the table above); without it, as overnight, for the newest 00z or 12z")
    ap.add_argument("--minutes", type=float, default=8, help="longest wait of this call")
    a = ap.parse_args(argv)
    now = clock_now()
    hour, parts = NAMES[a.name] if a.name else (None, PARTS)
    run, state = target(now, hour), {}
    cutoff = cutoff_of(run, a.until)
    end = min(cutoff, now + dt.timedelta(minutes=a.minutes))
    url = git(HERE, "remote", "get-url", "origin").strip()
    print(f"Waiting for the {run_name(run)} run, until {clock(cutoff)} MT at the latest.", flush=True)
    while True:
        now = clock_now()
        print(f"{clock(now)}  {look(url, run, state, parts)}", flush=True)
        now = clock_now()                                   # a slow look is waiting too
        if all(state.get(part) == "" for part in parts):
            print(f"{'Both are' if len(parts) == 2 else 'It is'} in. Start the update, on the {run_name(run)} run.")
            return 0
        if now >= cutoff:
            print(f"The cutoff, {clock(cutoff)} MT, is reached. Go on with what's there. Data gap to paste:\n{gap(run, state, now, parts)}")
            return 4
        if now >= end:
            print("Not all in yet. Run the same command again.")
            return 3
        sleep(min(EVERY, (end - now).total_seconds()))


if __name__ == "__main__":
    sys.exit(main())
