#!/usr/bin/env python3
"""Fail loudly when the outside timer or a data job stops (Dec 17 2026).

GitHub fires few scheduled runs on this repo, so flow, plumes and obs are dispatched by cron-job.org
(pipeline/README.md, "External trigger"). Two checks, either of which makes the run exit 1 (red X and
GitHub's failed-run email):
1. Timer: flow and plumes are each dispatched hourly by cron-job.org; the scan adds only 2-3 a day. Fewer
   than MIN_DISPATCHES in the last 12 h means the timer has stopped (one token and account serve all three
   jobs, so this covers obs's timer too). GitHub's own crons and the scan cannot hide this.
2. Data: each branch's newest commit written by its own job (not by a job that adds to the branch, such as
   aspen-stations on obs) must be younger than its limit. This catches a job that runs but cannot publish.
   With the scan and GitHub's crons alone, gaps of 11 h (flow) and 17 h (obs) were seen Dec 14-17, so the
   data check alone would NOT notice a dead timer; that is what check 1 is for. experts (Dec 17) commits only
   when it saved something new; its limit allows a quiet day.

Usage: python3 pipeline/check_freshness.py            (reads GitHub through `gh api`)
"""
import subprocess, sys, time
from datetime import datetime, timedelta, timezone

REPO = "tefla1337/Storm-chaser"
# Data limits, hours since the job's own newest commit on its branch. flow and plumes are checked hourly
# (a run that finds nothing new publishes nothing, so allow for a skipped cycle); obs runs 3 times a day,
# longest planned gap 22:05 -> 13:05 UTC (15 h). experts commits only when something new was saved; the five
# NWS offices issue several discussions a day each, so 30 h without a commit means its fetch has stopped.
LIMITS_H = {"flow": 14, "plumes": 14, "obs": 26, "experts": 30}
AUTHORS = {"flow": "flow-table", "plumes": "plume-archiver", "obs": "obs-archiver", "experts": "experts-archiver"}
# Timer: workflow_dispatch runs per workflow in the last 12 h. Hourly timer: ~12; scan alone: 0-2.
TIMER_WORKFLOWS = ("flow.yml", "plumes.yml")
MIN_DISPATCHES, WINDOW_H = 6, 12


def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def check(last_written, now, limits=LIMITS_H):
    """last_written: {branch: datetime or None}. Returns (lines, stale branch names)."""
    lines, stale = [], []
    for branch, limit in limits.items():
        when = last_written.get(branch)
        if when is None:
            lines.append(f"STALE {branch}: could not read the branch")
            stale.append(branch)
            continue
        age = (now - when).total_seconds() / 3600
        ok = age <= limit
        lines.append(f"{'ok   ' if ok else 'STALE'} {branch}: last written {when:%Y-%m-%d %H:%M} UTC, "
                     f"{age:.1f} h ago (limit {limit} h)")
        if not ok:
            stale.append(branch)
    return lines, stale


def check_timer(counts, minimum=MIN_DISPATCHES):
    """counts: {workflow: dispatches in the window, or None if unreadable}. Returns (lines, failing)."""
    lines, bad = [], []
    for wf, n in counts.items():
        ok = n is not None and n >= minimum
        lines.append(f"{'ok   ' if ok else 'STOP '} timer {wf}: "
                     f"{'unreadable' if n is None else n} dispatches in {WINDOW_H} h (need {minimum})")
        if not ok:
            bad.append(wf)
    return lines, bad


def gh(path, jq, tries=3):
    for i in range(tries):
        try:
            return subprocess.run(["gh", "api", path, "--jq", jq], capture_output=True, text=True,
                                  timeout=60, check=True).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            if i < tries - 1:
                time.sleep(20)
    return None


def own_commit_date(branch):
    """Newest commit on the branch written by the branch's own job."""
    out = gh(f"repos/{REPO}/commits?sha={branch}&per_page=20",
             f'[.[] | select(.commit.author.name == "{AUTHORS[branch]}")][0].commit.committer.date')
    try:
        return parse(out) if out else None
    except ValueError:
        return None


def dispatches(wf, now):
    since = (now - timedelta(hours=WINDOW_H)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = gh(f"repos/{REPO}/actions/workflows/{wf}/runs?event=workflow_dispatch&per_page=100&created=>={since}",
             ".total_count")
    return int(out) if out and out.isdigit() else None


def main():
    now = datetime.now(timezone.utc)
    t_lines, t_bad = check_timer({wf: dispatches(wf, now) for wf in TIMER_WORKFLOWS})
    d_lines, stale = check({b: own_commit_date(b) for b in LIMITS_H}, now)
    print("\n".join(t_lines + d_lines))
    if t_bad:
        print("\nThe outside timer seems to have stopped: check the cron-job.org jobs (enabled? History page "
              "answers 204?) and the token's expiry (pipeline/README.md, 'External trigger').")
    if stale:
        print(f"\nData stopped updating: {', '.join(stale)}. Open that workflow's recent runs for the error.")
    return 1 if (t_bad or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
