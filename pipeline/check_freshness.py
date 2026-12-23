#!/usr/bin/env python3
"""Fail loudly when the outside timer or a data job stops (Dec 17 2026).

GitHub fires few scheduled runs on this repo, so flow, plumes and obs are dispatched by cron-job.org
(pipeline/README.md, "External trigger"). Nine checks, any of which makes the run exit 1 (red X and
GitHub's failed-run email):
1. Timer: flow and plumes are each dispatched hourly by cron-job.org; the scan adds only 2-3 a day. Fewer
   than MIN_DISPATCHES in the last 12 h means the timer has stopped (one token and account serve all three
   jobs, so this covers obs's timer too). GitHub's own crons and the scan cannot hide this.
2. Data: each branch's newest commit written by its own job (not by a job that adds to the branch, such as
   aspen-stations on obs) must be younger than its limit. This catches a job that runs but cannot publish.
   With the scan and GitHub's crons alone, gaps of 11 h (flow) and 17 h (obs) were seen Dec 14-17, so the
   data check alone would NOT notice a dead timer; that is what check 1 is for. experts (Dec 17) commits only
   when it saved something new; its limit allows a quiet day. The obs job also commits when the SNOTEL fetch got no
   data (the scorer still runs), so for SNOTEL the `fetched` time inside the newest `daily/<date>.json` snapshot on obs
   is checked too (SNOTEL_LIMIT_H); a snapshot or time that is missing or unreadable fails.
3. Monthly rules run (`pipeline/REVIEW.md`, "Monthly rules run"): the `rules` branch's own newest commit (author
   rules-check) is at most 35 days old, and after the 12th of a month, from 2027-01 on, a pull request of any
   state whose title contains `Monthly rules run YYYY-MM` for that month exists when that month's snapshot,
   `rules/YYYY-MM/candidates.json` on the rules branch, says `action_needed` (written once by the first
   run on or after the 8th, `pipeline/rules_check.py`; the monthly task reads the same file). Likewise a PR titled
   `First reading: scorecard slices` must exist after the 12th when the snapshot says `first_reading: due`, and
   in any case after May 3 2027 (PR 51's Apr 30 fallback, read from the date). A quiet month needs no PR; a
   snapshot that is missing, unreadable or for another month fails. Until 2027-01-09 (the day
   after the first run) a `rules` branch that does not exist yet is reported "not started", not stale.
4. Runs saved (Dec 21 2026): each ensemble model's runs in the season archive (runs-<season>, `runs/<model>/`),
   counted by the UTC day the run started, against CADENCE; fails when a model was short on both of the last two
   finished days. Checks 1 and 2 stayed green while every 18z run was dropped through Dec 20 2026, because other
   runs were still being saved. A lost run cannot be fetched again, so only the last two finished days count: the
   alarm clears after one full day. It cannot tell a run Open-Meteo never posted from one we failed to save.
5. Utah charts (Dec 22 2026): the RRFS plume pictures rrfs_save.py reads (its log, rrfs/<YYYYMMDD>-log.csv on
   runs-<season>). Fails when fewer than half the charts verified in each of the last two runs read, or when no run of
   the last CHART_QUIET_H hours has been read. From Dec 17 to 21 2026 no chart verified while the save job stayed green;
   the pictures are kept 4 days, so after that a misread chart cannot be read again. Off when plumes.json fetches no RRFS.
6. Short-range save (Dec 22 2026): the newest complete NBM run and the newest complete HRRR run in shortrange/ on
   runs-<season> (shortrange_save.py; complete = every hour it keeps, at every site and point) must each have started at
   most SHORTRANGE_LIMIT_H ago. A folder that does not exist yet is "not started" until SHORTRANGE_STARTS and fails after
   it; the save's first run writes it, within about an hour of the merge. Once the save's last run (18z on its last date)
   is SHORTRANGE_LIMIT_H old, ages stop growing: a run that close to the end stays ok, an older one stays STALE. Off after
   the 14th day past that date.
7. Snow by the hour (Dec 22 2026): the newest HRRR run and the newest NBM run held in hours/ on flow (snow_hours.py) must each
   have started at most HOURS_LIMIT_H ago, in that page's months. The flow job publishes even when that step fails, so check
   2 cannot see it. Also fails on hours/page-failed, which that script leaves when it could not build the page. A folder that
   does not exist yet is "not started" until HOURS_STARTS.

8. Evening edition (off while score_forecasts.EVENING_START is None): from EVENING_LATEST (9 pm MT) that day's done marker,
   `## Overall (YYYY-MM-DD, evening)` in live/overview.md on main, must be there; before it, the evening before's. The 04:40
   UTC dispatch is 9:40 pm MST and 10:40 pm MDT, so it sees a missed evening the same night; the 16:40 one repeats it.
9. Summit wind and lift status (Dec 23 2026; summit_wind.py, branch summit-wind): a resort's feed not read for LIFTS_LIMIT_H, or no
   new hour of station wind read for WIND_LIMIT_H (a fill of old hours does not count), or no whole HRRRCast run that started in the last
   CAST_LIMIT_H. A failing feed does not
   turn its own hourly job red; it is named here. A branch or file that does not exist yet is "not started" until SUMMIT_STARTS.

Usage: python3 pipeline/check_freshness.py            (reads GitHub through `gh api`)
       python3 pipeline/check_freshness.py --evening         (an evening write-up asks before it starts: may it write, and as
                                                              which writer? Exits 1 on STOP)
       python3 pipeline/check_freshness.py --evening --push  (and again right before it pushes: is the evening still
                                                              unwritten, and does its issue record let its rows count?)
"""
import base64, csv, io, json, pathlib, re, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import score_forecasts as sf
import shortrange_save as srs
import snow_hours
import summit_wind
from archive_storms import season_branch

REPO = "tefla1337/Storm-chaser"
# Data limits, hours since the job's own newest commit on its branch. flow and plumes are checked hourly
# (a run that finds nothing new publishes nothing, so allow for a skipped cycle); obs runs 3 times a day,
# longest planned gap 22:05 -> 13:05 UTC (15 h). experts commits only when something new was saved; the five
# NWS offices issue several discussions a day each, so 30 h without a commit means its fetch has stopped.
LIMITS_H = {"flow": 14, "plumes": 14, "obs": 26, "experts": 30, "rules": 35 * 24}
AUTHORS = {"flow": "flow-table", "plumes": "plume-archiver", "obs": "obs-archiver", "experts": "experts-archiver",
           "rules": "rules-check"}
# Hours since fetch_obs.py last got SNOTEL data. The timer runs it at 13:05, 15:05 and 22:05 UTC, so the longest planned
# gap is 15 h and one missed pass stretches it to at most 22 h (no 22:05: 15:05 -> 13:05 next day). Dec 11-22 2026 the
# longest gap between two successful runs was about 18 h (Dec 11-12, before the timer had its Dec 17 times). 26 h leaves
# 4 h for a late run.
SNOTEL_LIMIT_H = 26
# A branch that does not exist yet is "not started" (not stale) until this time (first rules run: Jan 8 2027).
NOT_STARTED = "not started"
STARTS = {"rules": datetime(2027, 1, 9, tzinfo=timezone.utc)}
RULES_PR_FROM, RULES_PR_AFTER_DAY = (2027, 1), 12
FIRST_READING_PR, FIRST_READING_BY = "First reading: scorecard slices", datetime(2027, 5, 4, tzinfo=timezone.utc)
# Timer: workflow_dispatch runs per workflow in the last 12 h. Hourly timer: ~12; scan alone: 0-2.
TIMER_WORKFLOWS = ("flow.yml", "plumes.yml")
MIN_DISPATCHES, WINDOW_H = 6, 12
# Runs each model should add to the archive per UTC day. flow.json asks for 00/06/12/18z. Evidence: the "latest run"
# lines of all 182 flow jobs Dec 11-21 2026 and the files on runs-2026-27.
#   IFS, AIFS, GEFS: 4. Open-Meteo posted all four cycles on every day the hourly checks can show (Dec 17-20).
#   WeatherNext 2: 2. It runs 00z and 12z only.
#   AIGEFS: 3. Open-Meteo itself skips some of its cycles; no day in those logs shows all four, the best show three.
CADENCE = {"ecmwf_ifs025_ensemble": 4, "ecmwf_aifs025_ensemble": 4, "ncep_gefs05": 4, "ncep_aigefs025": 3,
           "google_weathernext2_ensemble": 2}
# A UTC day is counted once it has been over for this long, 18 h after its 18z run started. By the files'
# `fetched` times through Dec 21 2026, every run was saved within 12.3 h of its start except four: one the Dec 21 fix
# picked up late (18.3 h, a 12z run: 24 h by this rule) and three 00z runs of Dec 11-12, the archive's first two days
# (WeatherNext 2 17.6 and 15.6 h, AIGEFS 15.6 h; a 00z run has 36 h by this rule).
SETTLE_H = 12

# A chart is read once NOAA's numbers for its run are in, at the latest 48 h after the run starts
# (rrfs_save.FINAL_AGE_H), by a job that runs every hour or so.
CHART_QUIET_H = 54
CHART_LOG_DAYS = 5   # further back than CHART_QUIET_H, so a run held up by NOAA is still compared with the one before

# Hours since the start of the newest complete run. The save keeps the 06, 12 and 18z runs, so the longest planned gap is
# 18z -> 06z: that 06z run is asked for from 3 h after it starts, by a job that runs about hourly, so a healthy save's
# newest run is up to 16 h old. 24 h leaves 8 h for NOAA being late, and lets any one run go missing (06z lost: 22 h).
SHORTRANGE_LIMIT_H = 24
SHORTRANGE_STARTS = datetime(2026, 12, 25, tzinfo=timezone.utc)   # until then a missing folder is "not started"
SHORTRANGE_FILES = 3   # newest day files read: today's and yesterday's hold every run within the limit

# Hours since the start of the newest run held. The longest healthy wait is 18z -> 00z, about 8.3 h (snow_hours.py header);
# a lost 00z stretches it to about 14 h (06z).
HOURS_LIMIT_H = 16
HOURS_STARTS = datetime(2026, 12, 25, tzinfo=timezone.utc)

# Lift feeds are read about hourly after flow runs, so the same 14 h as flow. Wind is read about once a day (summit_wind.MIN_AGE_H);
# 60 h lets two daily saves be missed. NOAA keeps its files, so a late wind save loses nothing; the lift feeds keep no past.
# HRRRCast's age is counted from the start of the newest whole run: up to 33 h when healthy, 57 h with one run lost. Its bucket keeps a
# run about 48 h, so 60 h speaks up while the newest run can still be had.
LIFTS_LIMIT_H, WIND_LIMIT_H, CAST_LIMIT_H = 14, 60, 60
SUMMIT_STARTS = datetime(2026, 12, 30, tzinfo=timezone.utc)

# MT hours at which an evening write-up may start: on time, late (writer .../evening-late), then words only until midnight.
# Reasons: score_forecasts.py header, "Evening edition".
EVENING_OPENS, EVENING_ON_TIME, EVENING_LATEST = 17, 18, 21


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


def check_snotel(fetched, now, limit=SNOTEL_LIMIT_H):
    """fetched: datetime of the newest SNOTEL snapshot, or None if missing or unreadable. Returns (lines, failing)."""
    if fetched is None:
        return ["STALE snotel: could not read a `fetched` time from the newest snapshot on obs"], ["snotel"]
    age = (now - fetched).total_seconds() / 3600
    ok = age <= limit
    line = (f"{'ok   ' if ok else 'STALE'} snotel: last data fetched {fetched:%Y-%m-%d %H:%M} UTC, "
            f"{age:.1f} h ago (limit {limit} h)")
    return [line], ([] if ok else ["snotel"])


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


def check_cadence(saved, now, cadence=CADENCE):
    """saved: {model: [run stamps YYYYMMDDHH]}, or None if the archive is unreadable. A model missing from it saved
    nothing. Days up to the archive's first run (a part day) are not counted. Returns (lines, short models)."""
    if saved is None:
        return ["STOP  runs saved: could not read the season archive"], ["runs saved"]
    lines, short = [], []
    first = min((s[:8] for m in cadence for s in saved.get(m, [])), default=None)
    last = (now - timedelta(hours=SETTLE_H)).date() - timedelta(days=1)
    days = [d for d in (last - timedelta(days=1), last) if first and f"{d:%Y%m%d}" > first]
    if len(days) < 2:
        return ["ok    runs saved: fewer than two finished days in the season archive yet"], []
    for m, want in cadence.items():
        hours = {d: sorted(s[8:] for s in set(saved.get(m, [])) if s[:8] == f"{d:%Y%m%d}") for d in days}
        bad = all(len(h) < want for h in hours.values())
        lines.append(f"{'SHORT' if bad else 'ok   '} runs saved {m}: " + ", ".join(
            f"{d:%b %d} {len(h)} of {want} ({' '.join(x + 'z' for x in h) or 'none'})" for d, h in hours.items()))
        if bad:
            short.append(m)
    return lines, short


def check_charts(log, now):
    """log: rows (dicts run_utc, site, part, status, detail) of the last days' rrfs logs, or None if unreadable.
    Returns (lines, failing). A run counts once any chart of it was read (verified, unverified or refused)."""
    if log is None:
        return ["STOP  Utah charts: could not read the RRFS save's log"], ["Utah charts"]
    runs = {}
    for r in log:
        if r["part"] == "B" and r["status"] in ("verified", "unverified", "refused"):
            runs.setdefault(r["run_utc"], []).append(r)
    last = sorted(runs)[-2:]
    if not last or last[-1] < f"{now - timedelta(hours=CHART_QUIET_H):%Y%m%d%H}":
        return [f"STOP  Utah charts: none read from any run of the last {CHART_QUIET_H} h"], ["Utah charts"]
    good = {run: sum(r["status"] == "verified" for r in runs[run]) for run in last}
    bad = len(last) == 2 and all(2 * good[run] < len(runs[run]) for run in last)
    line = f"{'STOP ' if bad else 'ok   '} Utah charts: " + ", ".join(
        f"{run} {good[run]} of {len(runs[run])} verified" for run in last)
    if bad:
        why = next(r for r in runs[last[-1]] if r["status"] != "verified")
        line += f" (e.g. {why['site']} {why['status']}: {why['detail']})"
    return [line], (["Utah charts"] if bad else [])


def check_shortrange(rows, now, limit=SHORTRANGE_LIMIT_H):
    """rows: dicts of the newest shortrange/ day files, NOT_STARTED if the folder does not exist, None if unreadable.
    Returns (lines, failing models). A run that misses any hour, site or point the save keeps does not count.
    Ages are measured no later than `limit` after the start of the save's last run (srs.LAST 18z)."""
    if rows is None:
        return ["STOP  short-range save: could not read shortrange/ on the season archive"], ["short-range save"]
    if rows == NOT_STARTED:
        if now < SHORTRANGE_STARTS:
            return [f"ok    short-range save: not started (no shortrange/ folder yet; checked from {SHORTRANGE_STARTS:%Y-%m-%d})"], []
        return ["STOP  short-range save: no shortrange/ folder on the season archive"], ["short-range save"]
    held = {}
    for r in rows:
        held.setdefault((r["model"], r["run_utc"]), set()).add(
            (r["site"], r["point"], int(r["lead_start_h"]), int(r["lead_end_h"])))
    last_run = datetime(srs.LAST.year, srs.LAST.month, srs.LAST.day, 18, tzinfo=timezone.utc)
    at = min(now, last_run + timedelta(hours=limit))
    lines, bad = [], []
    for model in ("nbm", "hrrr"):
        done = [run for (m, run), have in held.items() if m == model and have >= {
            (s, pt, a, b) for s in srs.SITES for pt in ("resort", "chart") for a, b in srs.periods(m, int(run[8:]))}]
        if not done:
            lines.append(f"STALE short-range save {model}: no complete run in the newest {SHORTRANGE_FILES} day files")
            bad.append(model)
            continue
        when = datetime.strptime(max(done), "%Y%m%d%H").replace(tzinfo=timezone.utc)
        age = (at - when).total_seconds() / 3600
        ok = age <= limit
        lines.append(f"{'ok   ' if ok else 'STALE'} short-range save {model}: newest complete run {max(done)}, "
                     f"started {age:.1f} h ago (limit {limit} h)")
        if not ok:
            bad.append(model)
    return lines, bad


def shortrange_wanted(now):
    """True through 14 days after the save's last run date, when look 2 can last wait for a missing hour (a save that
    stopped short of the end keeps showing until then); False after."""
    return now.date() <= srs.LAST + timedelta(days=14)


def check_hours(names, now, limit=HOURS_LIMIT_H):
    """names: file names in hours/ on flow, NOT_STARTED if the folder does not exist, None if unreadable. Returns (lines,
    failing models)."""
    if any(t.astimezone(ZoneInfo("America/Denver")).month not in snow_hours.SEASON for t in (now, now - timedelta(hours=limit))):
        return ["ok    snow by the hour: off season"], []
    if names == NOT_STARTED and now < HOURS_STARTS:
        return [f"ok    snow by the hour: not started (no hours/ folder yet; checked from {HOURS_STARTS:%Y-%m-%d})"], []
    if names is None or names == NOT_STARTED:
        return ["STOP  snow by the hour: could not read hours/ on flow"], ["snow by the hour"]
    lines, bad = [], []
    for model in snow_hours.MODELS:
        runs = [m[1] for m in (re.fullmatch(rf"{model}-(\d{{10}})\.json", n) for n in names) if m]
        age = (now - datetime.strptime(max(runs), "%Y%m%d%H").replace(tzinfo=timezone.utc)).total_seconds() / 3600 if runs else None
        ok = runs and age <= limit
        lines.append(f"{'ok   ' if ok else 'STALE'} snow by the hour {model}: "
                     + (f"newest run {max(runs)}, started {age:.1f} h ago (limit {limit} h)" if runs else "no run held"))
        if not ok:
            bad.append(model)
    if "page-failed" in names:
        lines.append("STOP  snow by the hour: the last check could not build latest/hours.md")
        bad.append("page")
    return lines, bad


def check_summit(saved, now):
    """saved: {"lifts": rows of lifts/log.csv, "wind": rows of wind/hours.csv, "cast": rows of cast/runs.csv} on summit-wind, each
    NOT_STARTED if it does not exist and None if unreadable. Returns (lines, failing)."""
    lines, bad = [], []
    for part, limit in (("lifts", LIFTS_LIMIT_H), ("wind", WIND_LIMIT_H), ("cast", CAST_LIMIT_H)):
        rows, name = saved[part], f"summit {part}"
        if rows == NOT_STARTED and now < SUMMIT_STARTS:
            lines.append(f"ok    {name}: not started (checked from {SUMMIT_STARTS:%Y-%m-%d})")
            continue
        if rows is None or rows == NOT_STARTED:
            lines.append(f"STOP  {name}: could not read it on the summit-wind branch")
            bad.append(name)
            continue
        if part == "lifts":   # every resort past the limit is named; the one read longest ago gives the age
            never = datetime.min.replace(tzinfo=timezone.utc)
            good = {k: never for k in summit_wind.SOURCES} | {r["resort"]: summit_wind.when(r["fetched_utc"]) for r in rows if r["status"] == "ok"}
            late = [k for k in summit_wind.SOURCES if (now - good[k]).total_seconds() / 3600 > limit]
            last = min(good[k] for k in summit_wind.SOURCES)
            last, name = None if last == never else last, name + (f" ({', '.join(late)})" if late else "")
        else:
            last = (summit_wind.last_recent if part == "wind" else summit_wind.last_cast)(rows)
        age = (now - last).total_seconds() / 3600 if last else None
        ok = last is not None and age <= limit
        lines.append(f"{'ok   ' if ok else 'STALE'} {name}: "
                     + (f"last good save {age:.1f} h ago (limit {limit} h)" if last else "no good save yet"))
        if not ok:
            bad.append(name)
    return lines, bad


def check_evening(text, now):
    """text: live/overview.md on main, or None if unreadable. Returns (lines, failing)."""
    t = now.astimezone(ZoneInfo("America/Denver"))
    due = t.date() - timedelta(days=t.hour < EVENING_LATEST)
    if sf.EVENING_START is None or due < sf.EVENING_START:
        return [], []
    done = sf.evening_written(text)
    if done and done >= due.isoformat():
        return [f"ok    evening edition: written {done}"], []
    return [f"STOP  evening edition: none for {due}; " + ("could not read live/overview.md" if text is None else
                                                          f"the newest is {done or 'none yet'}")], ["evening edition"]


def evening_gate(text, now, problem=False):
    """(may it go on, what it may write) for an evening write-up at `now`; text as check_evening. problem: before a push,
    score_forecasts.evening_problem() of today's issue record (None = its rows count); False = the check before a start."""
    t = now.astimezone(ZoneInfo("America/Denver"))
    words = "no live/forecasts.csv row and no issue record."
    if text is None:
        return False, "STOP: can't reach GitHub, so another run's write-up can't be ruled out."
    if sf.EVENING_START is None or t.date() < sf.EVENING_START:
        return False, "STOP: the evening edition is not switched on."
    if (sf.evening_written(text) or "") >= t.date().isoformat():
        return False, f"STOP: the evening of {t.date()} is already written. Push nothing."
    if t.hour < EVENING_OPENS:
        return False, "STOP: too early for tonight's, and a missed evening is never written up the next day."
    if problem is not False:
        return True, f"PUSH THE WORDS ONLY ({problem}): {words}" if problem else "PUSH, all of it."
    if t.hour < EVENING_LATEST:
        return True, f"WRITE, all of it, writer <model>/{'evening' if t.hour < EVENING_ON_TIME else 'evening-late'}."
    return True, f"WORDS ONLY: the write-up, and a `call` row if a call changes; {words}"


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


def snotel_fetched():
    """The `fetched` time of the newest daily/<date>.json on obs, or None if missing or unreadable. An unreadable
    newest snapshot does not fall back to an older one."""
    names = gh(f"repos/{REPO}/contents/daily?ref=obs", ".[].name")
    days = re.findall(r"^\d{4}-\d\d-\d\d\.json$", names or "", re.M)
    if not days:
        return None
    out = gh(f"repos/{REPO}/contents/daily/{max(days)}?ref=obs", ".content")
    try:
        when = datetime.fromisoformat(json.loads(base64.b64decode(out or ""))["fetched"])
    except (ValueError, KeyError, TypeError):
        return None
    return when.astimezone(timezone.utc) if when.tzinfo else None


def dispatches(wf, now):
    since = (now - timedelta(hours=WINDOW_H)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = gh(f"repos/{REPO}/actions/workflows/{wf}/runs?event=workflow_dispatch&per_page=100&created=>={since}",
             ".total_count")
    return int(out) if out and out.isdigit() else None


def saved_runs(now):
    """{model: [run stamps]} from this season's archive branch, or None if any part is unreadable. Read as git
    trees: the contents API stops at 1,000 files, which a model with four runs a day passes in a season."""
    branch = season_branch(now.astimezone(ZoneInfo("America/Denver")).date()).replace("storms-", "runs-", 1)
    names = 'if .truncated then error("truncated") else .tree[].path end'
    models = gh(f"repos/{REPO}/git/trees/{branch}:runs", names)
    if models is None:
        return None
    out = {}
    for m in set(CADENCE) & set(models.splitlines()):
        files = gh(f"repos/{REPO}/git/trees/{branch}:runs/{m}", names)
        if files is None:
            return None
        out[m] = re.findall(r"^(\d{10})\.json$", files, re.M)
    return out


def chart_log(now):
    """The rrfs log rows of the last CHART_LOG_DAYS days from this season's archive branch, or None if unreadable."""
    branch = season_branch(now.astimezone(ZoneInfo("America/Denver")).date()).replace("storms-", "runs-", 1)
    names = gh(f"repos/{REPO}/git/trees/{branch}:rrfs", ".tree[].path")
    if names is None:
        return None
    rows, first = [], now.date() - timedelta(days=CHART_LOG_DAYS)
    for d in (first + timedelta(days=i) for i in range((now.date() - first).days + 1)):
        name = f"{d:%Y%m%d}-log.csv"
        if name not in names.splitlines():
            continue
        out = gh(f"repos/{REPO}/contents/rrfs/{name}?ref={branch}", ".content")
        if not out:
            return None
        rows += csv.DictReader(io.StringIO(base64.b64decode(out).decode()))
    return rows


def shortrange_rows(now):
    """Rows of the newest SHORTRANGE_FILES day files of shortrange/ on this season's archive branch; NOT_STARTED if the
    branch is readable but has no such folder; None if anything is unreadable."""
    branch = season_branch(now.astimezone(ZoneInfo("America/Denver")).date()).replace("storms-", "runs-", 1)
    top = gh(f"repos/{REPO}/git/trees/{branch}", ".tree[].path")
    if not top:
        return None
    if "shortrange" not in top.splitlines():
        return NOT_STARTED
    names = gh(f"repos/{REPO}/git/trees/{branch}:shortrange", ".tree[].path")
    if names is None:
        return None
    rows = []
    for name in sorted(re.findall(r"^\d{8}\.csv$", names, re.M))[-SHORTRANGE_FILES:]:
        out = gh(f"repos/{REPO}/contents/shortrange/{name}?ref={branch}", ".content")
        if not out:
            return None
        rows += csv.DictReader(io.StringIO(base64.b64decode(out).decode()))
    return rows


def hours_names():
    """File names in hours/ on flow; NOT_STARTED if flow is readable but has no such folder; None if unreadable."""
    top = gh(f"repos/{REPO}/git/trees/flow", ".tree[].path")
    if not top:
        return None
    if "hours" not in top.splitlines():
        return NOT_STARTED
    names = gh(f"repos/{REPO}/git/trees/flow:hours", ".tree[].path")
    return None if names is None else names.splitlines()


def summit_saved():
    """What check_summit reads. Files are read as git blobs: the contents API returns nothing over 1 MB, which log.csv passes in a season."""
    paths = {"lifts": "lifts/log.csv", "wind": "wind/hours.csv", "cast": "cast/runs.csv"}
    tree = gh(f"repos/{REPO}/git/trees/{summit_wind.BRANCH}?recursive=1", '.tree[] | .path + " " + .sha')
    if not tree:
        return dict.fromkeys(paths, NOT_STARTED if branch_missing(summit_wind.BRANCH) else None)
    shas = dict(line.rsplit(" ", 1) for line in tree.splitlines())
    out = {}
    for part, path in paths.items():
        blob = gh(f"repos/{REPO}/git/blobs/{shas[path]}", ".content") if path in shas else None
        out[part] = (NOT_STARTED if path not in shas else
                     list(csv.DictReader(io.StringIO(base64.b64decode(blob).decode()))) if blob else None)
    return out


def charts_wanted(cfg, now):
    """False when plumes.json fetches no RRFS pictures (no sites, or past rrfs_until)."""
    until = cfg.get("rrfs_until")
    today = now.astimezone(ZoneInfo("America/Denver")).date().isoformat()
    return bool(cfg.get("rrfs_sites")) and not (until and today > until)


def overview_text():
    out = gh(f"repos/{REPO}/contents/live/overview.md?ref=main", ".content")
    return base64.b64decode(out).decode() if out else None


def evening_cmd(push=False, now=None, root=pathlib.Path(__file__).resolve().parent.parent):
    """--evening: origin/main as it is now, read with git, since the runs that ask have a clone but maybe no gh. The switch and
    the hours come from there too: a clone that is behind must not answer from its own."""
    git = ["git", "-C", str(root)]
    now = now or datetime.now(timezone.utc)
    try:
        subprocess.run([*git, "fetch", "-q", "origin", "main"], check=True, timeout=120)
        text, scorer, me = (subprocess.run([*git, "show", f"FETCH_HEAD:{f}"], check=True, capture_output=True, timeout=60).stdout.decode()
                            for f in ("live/overview.md", "pipeline/score_forecasts.py", "pipeline/check_freshness.py"))
        sf.EVENING_START = None   # off, if main's line can't be found
        for src, names in ((scorer, vars(sf)), (me, globals())):
            exec("\n".join(re.findall(r"^EVENING_[A-Z_]+(?:, EVENING_[A-Z_]+)* = .*", src, re.M)), names)
        ok, line = evening_gate(text, now, sf.evening_problem(root, now.astimezone(ZoneInfo("America/Denver")).date().isoformat()) if push else False)
    except (OSError, subprocess.SubprocessError):
        ok, line = evening_gate(None, now)
    except Exception as e:   # a run acts on STOP, not on a traceback
        ok, line = False, f"STOP: main's EVENING_ lines can't be used ({type(e).__name__}: {e})."
    print(line)
    return 0 if ok else 1


def main(now=None):
    now = now or datetime.now(timezone.utc)
    t_lines, t_bad = check_timer({wf: dispatches(wf, now) for wf in TIMER_WORKFLOWS})
    d_lines, stale = check({b: own_commit_date(b) for b in LIMITS_H}, now)
    s_lines, s_bad = check_snotel(snotel_fetched(), now)
    p_lines, p_bad = check_rules_pr(pr_titles() if rules_pr_due(now) or now >= FIRST_READING_BY else [], now,
                                    rules_candidates(now) if rules_pr_due(now) else None)
    c_lines, short = check_cadence(saved_runs(now), now)
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "plumes.json").read_text())
    u_lines, u_bad = (check_charts(chart_log(now), now) if charts_wanted(cfg, now)
                      else (["ok    Utah charts: RRFS pictures are not fetched (plumes.json)"], []))
    r_lines, r_bad = (check_shortrange(shortrange_rows(now), now) if shortrange_wanted(now)
                      else ([f"ok    short-range save: over for the season (last run date {srs.LAST})"], []))
    h_lines, h_bad = check_hours(hours_names(), now)
    w_lines, w_bad = check_summit(summit_saved(), now)
    e_lines, e_bad = check_evening(overview_text() if sf.EVENING_START else None, now)
    print("\n".join(t_lines + d_lines + s_lines + p_lines + c_lines + u_lines + r_lines + h_lines + w_lines + e_lines))
    if t_bad:
        print("\nThe outside timer seems to have stopped: check the cron-job.org jobs (enabled? History page "
              "answers 204?) and the token's expiry (pipeline/README.md, 'External trigger').")
    if stale:
        print(f"\nData stopped updating: {', '.join(stale)}. Open that workflow's recent runs for the error.")
    if s_bad:
        print("\nNo recent SNOTEL data: the obs job can run and publish without it. Look for a \"fetch_obs\" warning "
              "in the obs workflow's recent logs.")
    if p_bad:
        print("\nNo monthly rules run PR this month though the run needed action, or no readable decision: check the scheduled Claude Code task on the 10th "
              "(pipeline/REVIEW.md, \"Monthly rules run\") and the rules branch.")
    if short:
        print(f"\nRuns missing from the season archive two days running: {', '.join(short)}. In the flow workflow's logs, "
              "compare each model's \"latest run\" with what was stored: \"dropped\" means our fetch lost it; a cycle "
              "that never shows as latest was not posted by Open-Meteo.")
    if u_bad:
        print("\nThe Utah RRFS charts are not being read. The reasons are in rrfs/<date>-log.csv on the runs-<season> branch. "
              "The pictures stay on `plumes` for 4 days only: copy them first, fix the reader (pipeline/rrfs_save.py), "
              "then dispatch rrfs_save.yml with reread_unverified.")
    if r_bad:
        print(f"\nThe NBM and HRRR save for the Utah RRFS test has stopped or is incomplete ({', '.join(r_bad)}). Open the "
              "shortrange_save workflow's recent runs: a warning names the run and what was missing. NOAA keeps the files and "
              "each check fetches everything missing, so once it is fixed, one run (or a dispatch) catches up.")
    if h_bad:
        print(f"\nThe snow-by-the-hour page is not being refreshed ({', '.join(h_bad)}): look for a \"snow_hours\" warning in the "
              "flow workflow's recent logs. NOAA keeps the files; the next good check catches up.")
    if w_bad:
        print(f"\nThe save for the storm maps has stopped ({', '.join(w_bad)}): open the summit_wind workflow's recent runs; a resort named here may have changed its feed (its reason is in"
              " lifts/log.csv). NOAA keeps the "
              "wind files and the next good run catches up; lift status, resort sensors "
              "and HRRRCast runs (kept about 48 h) missed now are lost.")
    if e_bad:
        print("\nNo evening write-up. Is the PC on, the Claude app open, and the task's run finished (History; a run can stop on a "
              "permission prompt)? Until 9 pm MT a late run still counts; after that it writes words only (pipeline/README.md, "
              "\"Evening edition: a missed run\").")
    return 1 if (t_bad or stale or s_bad or p_bad or short or u_bad or r_bad or h_bad or w_bad or e_bad) else 0


if __name__ == "__main__":
    sys.exit(evening_cmd("--push" in sys.argv) if "--evening" in sys.argv else main())
