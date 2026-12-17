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
3. Monthly rules run (`pipeline/REVIEW.md`, "Monthly rules run"): the `rules` branch's own newest commit (author
   rules-check) is at most 35 days old, and after the 12th of a month, from 2027-01 on, a pull request of any
   state whose title contains `Monthly rules run YYYY-MM` for that month exists when that month's snapshot,
   `rules/YYYY-MM/candidates.json` on the rules branch, says `action_needed` (written once by the first
   run on or after the 8th, `pipeline/rules_check.py`; the monthly task reads the same file). Likewise a PR titled
   `First reading: scorecard slices` must exist after the 12th when the snapshot says `first_reading: due`, and
   in any case after May 3 2027 (PR 51's Apr 30 fallback, read from the date). A quiet month needs no PR; a
   snapshot that is missing, unreadable or for another month fails. Until 2027-01-09 (the day
   after the first run) a `rules` branch that does not exist yet is reported "not started", not stale.

Usage: python3 pipeline/check_freshness.py            (reads GitHub through `gh api`)
"""
import base64, json, subprocess, sys, time
from datetime import datetime, timedelta, timezone

REPO = "tefla1337/Storm-chaser"
# Data limits, hours since the job's own newest commit on its branch. flow and plumes are checked hourly
# (a run that finds nothing new publishes nothing, so allow for a skipped cycle); obs runs 3 times a day,
# longest planned gap 22:05 -> 13:05 UTC (15 h). experts commits only when something new was saved; the five
# NWS offices issue several discussions a day each, so 30 h without a commit means its fetch has stopped.
LIMITS_H = {"flow": 14, "plumes": 14, "obs": 26, "experts": 30, "rules": 35 * 24}
AUTHORS = {"flow": "flow-table", "plumes": "plume-archiver", "obs": "obs-archiver", "experts": "experts-archiver",
           "rules": "rules-check"}
# A branch that does not exist yet is "not started" (not stale) until this time (first rules run: Jan 8 2027).
NOT_STARTED = "not started"
STARTS = {"rules": datetime(2027, 1, 9, tzinfo=timezone.utc)}
RULES_PR_FROM, RULES_PR_AFTER_DAY = (2027, 1), 12
FIRST_READING_PR, FIRST_READING_BY = "First reading: scorecard slices", datetime(2027, 5, 4, tzinfo=timezone.utc)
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
        if when == NOT_STARTED:
            start = STARTS.get(branch)
            if start is not None and now < start:
                lines.append(f"ok    {branch}: not started (branch not created yet; checked from {start:%Y-%m-%d})")
            else:
                lines.append(f"STALE {branch}: branch does not exist")
                stale.append(branch)
            continue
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


def rules_pr_due(now):
    return (now.year, now.month) >= RULES_PR_FROM and now.day > RULES_PR_AFTER_DAY


def check_rules_pr(titles, now, candidates):
    """titles: PR titles (any state), or None if unreadable; candidates: this month's snapshot
    rules/YYYY-MM/candidates.json (dict), or None if missing/unreadable. Returns (lines, failing)."""
    month = f"{now:%Y-%m}"
    lines, want = [], []
    needed = candidates.get("action_needed") if isinstance(candidates, dict) else None
    if not rules_pr_due(now):
        lines.append(f"ok    rules PR: monthly snapshot not checked before the {RULES_PR_AFTER_DAY + 1}th "
                     f"(from {RULES_PR_FROM[0]}-{RULES_PR_FROM[1]:02d})")
    elif not isinstance(candidates, dict):
        lines.append(f"STOP  rules PR: could not read rules/{month}/candidates.json on the rules branch "
                     f"(no rules run on or after the 8th?)")
    elif candidates.get("snapshot") != month or not isinstance(needed, bool):
        lines.append(f"STOP  rules PR: the {month} snapshot holds no decision for {month} "
                     f"(snapshot {candidates.get('snapshot')})")
    else:
        if needed:
            want.append(f"Monthly rules run {month}")
        else:
            lines.append(f"ok    rules PR: {month} quiet month, no PR needed (snapshot action_needed false)")
        if candidates.get("first_reading") == "due":
            want.append(FIRST_READING_PR)
    if now >= FIRST_READING_BY and FIRST_READING_PR not in want:
        want.append(FIRST_READING_PR)       # PR 51's Apr 30 2027 fallback, from the date
    for w in want:
        if titles is None:
            lines.append(f"STOP  rules PR: could not read the pull requests (looking for \"{w}\")")
        elif any(w in t for t in titles):
            lines.append(f"ok    rules PR: \"{w}\" exists")
        else:
            lines.append(f"STOP  rules PR: no pull request titled \"… {w}\" after the {RULES_PR_AFTER_DAY}th")
    return lines, (["rules PR"] if any(l.startswith("STOP") for l in lines) else [])


def gh(path, jq, tries=3):
    for i in range(tries):
        try:
            return subprocess.run(["gh", "api", path, "--jq", jq], capture_output=True, text=True,
                                  timeout=60, check=True).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            if i < tries - 1:
                time.sleep(20)
    return None


def branch_missing(branch):
    """True only when GitHub answers that the branch does not exist (404)."""
    try:
        p = subprocess.run(["gh", "api", f"repos/{REPO}/branches/{branch}", "--jq", ".name"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return p.returncode != 0 and "HTTP 404" in p.stderr


def pr_titles():
    out = gh(f"repos/{REPO}/pulls?state=all&per_page=100", ".[].title")
    return None if out is None else out.splitlines()


def rules_candidates(now):
    """This month's snapshot rules/YYYY-MM/candidates.json as a dict, or None if missing or unreadable."""
    out = gh(f"repos/{REPO}/contents/rules/{now:%Y-%m}/candidates.json?ref=rules", ".content", tries=2)
    try:
        d = json.loads(base64.b64decode(out or "")) if out else None
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def own_commit_date(branch):
    """Newest commit on the branch written by the branch's own job; NOT_STARTED if a STARTS branch is absent."""
    if branch in STARTS and branch_missing(branch):
        return NOT_STARTED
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
    p_lines, p_bad = check_rules_pr(pr_titles() if rules_pr_due(now) or now >= FIRST_READING_BY else [], now,
                                    rules_candidates(now) if rules_pr_due(now) else None)
    print("\n".join(t_lines + d_lines + p_lines))
    if t_bad:
        print("\nThe outside timer seems to have stopped: check the cron-job.org jobs (enabled? History page "
              "answers 204?) and the token's expiry (pipeline/README.md, 'External trigger').")
    if stale:
        print(f"\nData stopped updating: {', '.join(stale)}. Open that workflow's recent runs for the error.")
    if p_bad:
        print("\nNo monthly rules run PR this month though the run needed action, or no readable decision: check the scheduled Claude Code task on the 10th "
              "(pipeline/REVIEW.md, \"Monthly rules run\") and the rules branch.")
    return 1 if (t_bad or stale or p_bad) else 0


if __name__ == "__main__":
    sys.exit(main())
