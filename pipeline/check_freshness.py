#!/usr/bin/env python3
"""Fail loudly when a data branch stops updating (Dec 17 2026).

GitHub fires few scheduled runs on this repo, so flow, plumes and obs are dispatched by cron-job.org
(pipeline/README.md, "External trigger"). If that timer stops (token expired, job disabled, account
lapsed) the jobs go quiet without any red X. This check reads when each data branch was last written
and exits 1 if one is older than its limit, so the run fails and GitHub emails the repo owner.

Usage: python3 pipeline/check_freshness.py            (reads the branches through `gh api`)
Limits are hours since the branch's newest commit; each is roughly twice the longest normal gap.
"""
import json, subprocess, sys
from datetime import datetime, timezone

REPO = "tefla1337/Storm-chaser"
# flow: a new 6-hourly cycle is stored within hours, checked hourly. plumes: Utah plume runs,
# checked hourly. obs: 3 runs a day, longest normal gap 22:05 -> 13:05 UTC (15 h).
LIMITS_H = {"flow": 14, "plumes": 14, "obs": 26}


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


def branch_date(branch):
    try:
        out = subprocess.run(["gh", "api", f"repos/{REPO}/branches/{branch}",
                              "--jq", ".commit.commit.committer.date"],
                             capture_output=True, text=True, timeout=60, check=True).stdout.strip()
        return parse(out)
    except (subprocess.SubprocessError, ValueError):
        return None


def main():
    now = datetime.now(timezone.utc)
    lines, stale = check({b: branch_date(b) for b in LIMITS_H}, now)
    print("\n".join(lines))
    if stale:
        print(f"\n{len(stale)} data branch(es) stopped updating: {', '.join(stale)}. Check the cron-job.org "
              "jobs (history page) and the workflow's recent runs (pipeline/README.md, 'External trigger').")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
