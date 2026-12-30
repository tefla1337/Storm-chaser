#!/usr/bin/env python3
"""Fail loudly when the outside timer or a data job stops (Dec 17 2026).

GitHub fires few scheduled runs on this repo, so flow, plumes and obs are dispatched by cron-job.org
(pipeline/README.md, "External trigger"). Thirteen checks, any of which makes the run exit 1 (red X and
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
   is checked too (SNOTEL_LIMIT_H), and so is the age of the readings in it (READINGS_LIMIT_H, the middle station), since an answer can hold
   only old ones. A snapshot or time that is missing or unreadable fails. A single dead station is not an alarm.
3. Monthly rules run (`pipeline/REVIEW.md`, "Monthly rules run"): the `rules` branch's own newest commit (author
   rules-check) is at most 35 days old, and after the 12th of a month, from 2027-01 on, a pull request of any
   state whose title contains `Monthly rules run YYYY-MM` for that month exists when that month's snapshot,
   `rules/YYYY-MM/candidates.json` on the rules branch, says `action_needed` (written once by the first
   run on or after the 8th, `pipeline/rules_check.py`; the monthly task reads the same file). Likewise a PR titled
   `First reading: scorecard slices` must exist after the 12th when the snapshot says `first_reading: due`, and
   in any case after May 3 2027 (PR 51's Apr 30 fallback, read from the date). A quiet month needs no PR; a
   snapshot that is missing, unreadable or for another month fails. Until 2027-01-09 (the day
   after the first run) a `rules` branch that does not exist yet is reported "not started", not stale.
4. Runs saved (Dec 21 2026; what Open-Meteo posted, Dec 24): each ensemble model's runs in the season archive (runs-<season>,
   `runs/<model>/`), counted by the UTC day the run started, against CADENCE. A missing run counts against us unless the flow jobs' own
   logs show it was never posted. Each hourly check prints the newest run Open-Meteo had ("latest run", fetch_flow.py; GitHub keeps
   logs 90 days); a run is "not posted" only when no check from POST_FROM_H to POST_TO_H after its start saw it, those checks are at
   most SEEN_GAP_H apart, each could read Open-Meteo's answer, and some model did save a run of that day. So a log we can't read, a
   stopped timer or an Open-Meteo that answers for no model leaves the run counted as missing. Fails when a model has a run missing on both of
   the last two finished days, or on the newest and the one two days before it. A run not posted is a NOTE line and no failure, but a model with no run
   saved for exactly QUIET_DAYS finished days fails for that one day, so that a model dropped or renamed is seen once; after it, the NOTE goes on.
   Checks 1 and 2 stayed green while every 18z run was dropped through Dec 20 2026, because other
   runs were still being saved. A lost run cannot be fetched again, so every rule needs the newest finished day short: the
   alarm clears after one full day. Logs are read only when a run is missing; the output says how many could be and why the others could not, with a
   warning when none could. AIGEFS (SKIPS_RUNS), whose runs Open-Meteo often never posts, fails only when the logs show at least one run posted and not
   saved in those days (Dec 25 2026); without that its missing runs are a NOTE. The other models' count as missing whatever the logs say or don't. A run on show for less than the time between two checks passes as not
   posted: GEFS 18z is the one at risk (seen by two checks only on Dec 24 2026, 03:48 and 04:17Z).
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

8. The three main updates (from rules_check.NO_BRIEF_FROM, Dec 25 2026): the newest update live/overview.md on main names (`## Overall (YYYY-MM-DD)` = the
   overnight one's, `(YYYY-MM-DD, morning)` = the morning's, `(YYYY-MM-DD, afternoon)` = the afternoon's) must be the newest one due: the overnight one from 7 am MT,
   the morning one from 1 pm, the afternoon one from 4 pm (8 pm before PM_EARLY_FROM; score_forecasts.update_due; the web app's own note uses the same hours). The 04:40 UTC dispatch (9:40 pm
   MST) sees a missed afternoon one, the 16:40 UTC dispatch (9:40 am MST) a missed overnight one, before the morning one is saved. A missed morning one
   is seen only by a run between 1 pm and the afternoon update (saved about 2 pm): the 20:10 UTC one (1:10 pm MST). That run needs cron-job.org (TODO.md) or GitHub's own cron,
   which may skip it; then a missed morning update is not emailed. A short update between them (SCAN-SHORT.md) has no hour of its own: one missed is no email, and none
   of them stands in for a main one, since they date only "## Latest look".
9. Summit wind and lift status (Dec 23 2026; summit_wind.py, branch summit-wind): a resort's feed not read for LIFTS_LIMIT_H, or no
   new hour of station wind read for WIND_LIMIT_H (a fill of old hours does not count), or no whole HRRRCast run that started in the last
   CAST_LIMIT_H. A failing feed does not
   turn its own hourly job red; it is named here. A branch or file that does not exist yet is "not started" until SUMMIT_STARTS.
10. Score ledger copies (Dec 24 2026; keep_scores.py): obs/copied.txt on runs-<season> must be at most COPIES_LIMIT_H old. The save skips a day
   on which nothing changed, but Aspen's log on obs gains lines every day. A missing file is "not started" until COPIES_STARTS.
11. The avalanche center's model (Dec 27 2026; caic_save.py): each mountain's newest run in caic/runs.csv on runs-<season> must have started at most
   CAIC_LIMIT_H ago, through the save's last day. A missing file is "not started" until CAIC_STARTS.
12. Utah's snow forecasts (Dec 30 2026; utah_snow_save.py): the same for utah-snow/runs.csv, with UTAH_SNOW_LIMIT_H and UTAH_SNOW_STARTS. Its Alta text files are not
   checked: they stay up at the source.
13. The Weather Service's peak odds (Dec 30 2026; nws_odds_save.py): each place's newest forecast in nws-odds/runs.csv on runs-<season> must have been made at most
   NWS_ODDS_LIMIT_H ago, through the save's last day. A missing file is "not started" until NWS_ODDS_STARTS. The canyon forecast saved with them isn't checked.

Usage: python3 pipeline/check_freshness.py            (reads GitHub through `gh api`)
"""
import base64, csv, io, json, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import caic_save
import nws_odds_save
import score_forecasts as sf
from rules_check import NO_BRIEF_FROM
import shortrange_save as srs
import snow_hours
import summit_wind
import utah_snow_save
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
# Hours since the middle station's newest reading. In all 77 snapshots published Dec 12-24 2026 it was at most 1.4 h older than
# the fetch (no station was over 3.1 h), so 28 h is the limit above plus 2 h.
READINGS_LIMIT_H = 28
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
#   AIGEFS: 4, though Open-Meteo skips some: none posted Dec 17 to 19 12z, nor from Dec 23 18z to at least Dec 24 19z.
CADENCE = {"ecmwf_ifs025_ensemble": 4, "ecmwf_aifs025_ensemble": 4, "ncep_gefs05": 4, "ncep_aigefs025": 4,
           "google_weathernext2_ensemble": 2}
# Models with runs that Open-Meteo never posts (AIGEFS, above): a run missing here is no sign of a loss unless a log shows it was posted.
SKIPS_RUNS = {"ncep_aigefs025"}
# When a posted run is on show, hours after its start. In the 270 flow logs of Dec 11-24 2026 no run was first seen before 6.9 h, and
# only GEFS's 00z runs, which Open-Meteo shows again a day later, were first seen after 18 h. The timer checks hourly: 2.5 h lets one check go missing.
POST_FROM_H, POST_TO_H, SEEN_GAP_H = 6, 24, 2.5
# The longest gap so far left AIGEFS without a saved run on three finished days (Dec 17-19 2026). 7 is over twice that, and the age at which its last
# run also leaves `flow` (flow.json keep_days).
QUIET_DAYS = 7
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

# The score ledgers' copy is tried after every flow run (about hourly) until the day's is made (keep_scores.py).
COPIES_LIMIT_H = 72
COPIES_STARTS = datetime(2026, 12, 27, tzinfo=timezone.utc)

# The center's runs start every 6 h and were up 8.4 h after the start the one time it was looked up (caic_save.py header), so a healthy newest run
# is up to about 16 h old. 36 h leaves room for a slow day at a small office. The page keeps only the newest run: runs missed are lost.
CAIC_LIMIT_H = 36
CAIC_STARTS = datetime(2026, 12, 30, tzinfo=timezone.utc)
# Two runs a day, asked for from 3 h after the start by a job that runs about hourly, so a healthy newest run is up to about 17 h old. 30 h means the
# newest run is missing (an older gap is not seen); the source keeps a run about 53 h, so there is about a day left to mend it.
UTAH_SNOW_LIMIT_H = 30
UTAH_SNOW_STARTS = datetime(2027, 1, 1, tzinfo=timezone.utc)
# How often the offices make new ones isn't known yet: on the first evening (Dec 30 2026, 07:30Z) Jackson's was 1 h old, Colorado's and Utah's 11 h. 48 h is
# a guess that should hold for anything made daily (TODO.md, Jan 2). The files keep the newest forecast only: what is made while the save is down is lost.
NWS_ODDS_LIMIT_H = 48
NWS_ODDS_STARTS = datetime(2027, 1, 1, tzinfo=timezone.utc)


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


def check_snotel(fetched, readings, now, limit=SNOTEL_LIMIT_H):
    """fetched: datetime of the newest SNOTEL snapshot, or None if missing or unreadable; readings: the time of each
    station's newest reading in it, None for a station without one. Returns (lines, failing)."""
    if fetched is None:
        return ["STALE snotel: could not read a `fetched` time from the newest snapshot on obs"], ["snotel"]
    age = (now - fetched).total_seconds() / 3600
    ok = age <= limit
    line = (f"{'ok   ' if ok else 'STALE'} snotel: last data fetched {fetched:%Y-%m-%d %H:%M} UTC, "
            f"{age:.1f} h ago (limit {limit} h)")
    never = datetime.min.replace(tzinfo=timezone.utc)
    middle = sorted((t or never for t in readings), reverse=True)[len(readings) // 2] if readings else never
    old = (now - middle).total_seconds() / 3600
    good = old <= READINGS_LIMIT_H
    read = (f"{'ok   ' if good else 'STALE'} snotel readings: " + (f"newest at the middle station {middle:%Y-%m-%d %H:%M} UTC, {old:.1f} h ago "
            f"(limit {READINGS_LIMIT_H} h)" if middle != never else "none at half the stations or more"))
    return [line, read], ([] if ok and good else ["snotel"])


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


def not_posted(run, seen, now):
    """True only when the flow checks prove Open-Meteo never had this run (header, check 4). seen: [(time, newest run posted or None)]."""
    start = datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=timezone.utc)
    a, b = start + timedelta(hours=POST_FROM_H), min(now, start + timedelta(hours=POST_TO_H))
    at = [a] + sorted(t for t, r in seen if r and a < t < b) + [b]
    return all(r != run for _, r in seen) and all(y - x <= timedelta(hours=SEEN_GAP_H) for x, y in zip(at, at[1:]))


def check_cadence(saved, now, checks=lambda since: {}, cadence=CADENCE):
    """saved: {model: [run stamps YYYYMMDDHH]}, or None if the archive is unreadable. A model missing from it saved
    nothing. Days up to the archive's first run (a part day) are not counted. checks(since): {model: [(time, newest run posted or None)]} from
    the flow jobs' logs, called only when a run is missing; empty when no log could be read. Returns (lines, failing models)."""
    if saved is None:
        return ["STOP  runs saved: could not read the season archive"], ["runs saved"]
    lines, bad, seen = [], [], None
    first = min((s[:8] for m in cadence for s in saved.get(m, [])), default=None)
    last = (now - timedelta(hours=SETTLE_H)).date() - timedelta(days=1)
    days = [f"{d:%Y%m%d}" for d in (last - timedelta(days=i) for i in (2, 1, 0)) if first and f"{d:%Y%m%d}" > first]
    if len(days) < 2:
        return ["ok    runs saved: fewer than two finished days in the season archive yet"], []
    alive = {s[:8] for m in cadence for s in saved.get(m, [])}   # days on which some model's run was saved
    for m, want in cadence.items():
        have, parts, lost, noted, proven = set(saved.get(m, [])), [], [], False, False
        for d in days:
            gone = [d + f"{h:02d}" for h in range(0, 24, 24 // want) if d + f"{h:02d}" not in have]
            if gone and seen is None:
                seen = checks(parse(f"{days[0][:4]}-{days[0][4:6]}-{days[0][6:]}T00:00:00Z"))
            never = [r for r in gone if d in alive and not_posted(r, seen.get(m, []), now)]
            posted = [r for r in gone if any(r == x for _, x in seen.get(m, []))]
            says = [f"{' '.join(r[8:] + 'z' for r in rs)} {what}" for rs, what in (
                (posted, "posted, not saved"), ([r for r in gone if r not in never + posted], "missing, not known whether posted"),
                (never, "not posted by Open-Meteo")) if rs]
            parts.append(f"{datetime.strptime(d, '%Y%m%d'):%b %d} {want - len(gone)} of {want}" + (f" ({'; '.join(says)})" if says else ""))
            lost.append(len(gone) > len(never))
            noted |= bool(never or m in SKIPS_RUNS and gone)
            proven |= bool(posted)
        newest = max(have, default=first)
        quiet = (last - datetime.strptime(newest[:8], "%Y%m%d").date()).days
        short = lost[-1] and any(lost[:-1]) and (proven or m not in SKIPS_RUNS)
        lines.append(f"{'SHORT' if short or quiet == QUIET_DAYS else 'NOTE ' if noted else 'ok   '} runs saved {m}: " + ", ".join(parts)
                     + (f"; no run saved for {quiet} finished day{'s' * (quiet > 1)}, newest {newest if have else 'none'}" if quiet > 0 else ""))
        if short or quiet == QUIET_DAYS:
            bad.append(m)
    if seen == {}:
        lines.insert(0, "::warning::RUNS SAVED: NO FLOW LOG COULD BE READ, so what Open-Meteo posted is not known. Every missing run counts as lost, except "
                     + ", ".join(sorted(SKIPS_RUNS)) + "'s, which are only noted. The line \"runs saved: read 0 of\" says why.")
    return lines, bad


def check_copies(text, now):
    """text: obs/copied.txt on the season archive, NOT_STARTED if it does not exist, None if unreadable. Returns (lines, failing)."""
    if text == NOT_STARTED and now < COPIES_STARTS:
        return [f"ok    score ledger copies: not started (checked from {COPIES_STARTS:%Y-%m-%d})"], []
    try:
        when = datetime.strptime(text.strip(), "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    except (AttributeError, ValueError):
        return ["STOP  score ledger copies: " + ("none on the season archive" if text == NOT_STARTED else "could not read obs/copied.txt")], ["score copies"]
    age = (now - when).total_seconds() / 3600
    ok = age <= COPIES_LIMIT_H
    return [f"{'ok   ' if ok else 'STALE'} score ledger copies: last made {age:.1f} h ago (limit {COPIES_LIMIT_H} h)"], [] if ok else ["score copies"]


def check_pages(text, now, name, job, folder, limit_h, starts):
    """One save's runs.csv: does every mountain in job.SITES have a run that started at most limit_h ago? text: the file on the season archive,
    NOT_STARTED if it does not exist, None if unreadable. Returns (lines, failing mountains)."""
    if now.date() > job.LAST:
        return [f"ok    {name}: over for the season (last day {job.LAST})"], []
    if text == NOT_STARTED and now < starts:
        return [f"ok    {name}: not started (checked from {starts:%Y-%m-%d})"], []
    if text is None or text == NOT_STARTED:
        return [f"STOP  {name}: " + (f"could not read {folder}/runs.csv" if text is None else "nothing saved on the season archive")], ["all"]
    newest = {}
    for r in csv.DictReader(io.StringIO(text)):
        newest[r["site"]] = max(newest.get(r["site"], ""), r["run_utc"])
    bad = [s for s in job.SITES if newest.get(s, "") < f"{now - timedelta(hours=limit_h):%Y%m%d%H}"]
    return [f"{'STALE' if bad else 'ok   '} {name}: newest run " + ", ".join(f"{s} {newest.get(s, 'none')}" for s in job.SITES)
            + f" (limit {limit_h} h)"], bad


def check_caic(text, now):
    return check_pages(text, now, "avalanche center model", caic_save, "caic", CAIC_LIMIT_H, CAIC_STARTS)


def check_utah_snow(text, now):
    return check_pages(text, now, "Utah snow forecasts", utah_snow_save, "utah-snow", UTAH_SNOW_LIMIT_H, UTAH_SNOW_STARTS)


def check_nws_odds(text, now):
    return check_pages(text, now, "Weather Service peak odds", nws_odds_save, "nws-odds", NWS_ODDS_LIMIT_H, NWS_ODDS_STARTS)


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


def check_updates(text, now):
    """text: live/overview.md on main, or None if unreadable. Returns (lines, failing)."""
    due = sf.update_due(now)
    if due[0] < NO_BRIEF_FROM:
        return [], []
    name = lambda u: f"{u[0]} {sf.SLOTS[u[1]]}"   # noqa: E731
    done = sf.update_written(text)
    if done and done >= due:
        return [f"ok    written update: {name(done)}"], []
    return [f"STOP  written update: none for {name(due)}; " + ("could not read live/overview.md" if text is None else
                                                               f"the newest is {name(done) if done else 'none yet'}")], ["written update"]


def gh(path, jq, tries=3, why=None):
    """jq None: the answer as it is (a log is not JSON). Bytes that are not UTF-8 are replaced, not an error. why: a list that gets the reason of
    a final failure. A log holds colour codes, which gh 2.107 (GitHub's runner, Dec 2026) refuses to print without a flag older versions don't know."""
    extra, reason = ["--jq", jq] if jq else ["--allow-escape-sequences"], ""
    for i in range(tries):
        try:
            p = subprocess.run(["gh", "api", path] + extra, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            if p.returncode and "unknown flag: --allow-escape-sequences" in p.stderr:
                p = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            if p.returncode == 0:
                return p.stdout.strip()
            reason = f"gh exit {p.returncode}: " + " ".join(re.sub(r"\?\S+", "", p.stderr).split())[:160]   # no query strings: a log's address is signed
        except (OSError, subprocess.SubprocessError) as e:
            reason = type(e).__name__
        if i < tries - 1:
            time.sleep(20)
    if why is not None:
        why.append(reason)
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


def snotel_newest():
    """(the `fetched` time, [each station's newest reading time or None]) of the newest daily/<date>.json on obs; (None, []) if
    missing or unreadable. An unreadable newest snapshot does not fall back to an older one."""
    names = gh(f"repos/{REPO}/contents/daily?ref=obs", ".[].name")
    days = re.findall(r"^\d{4}-\d\d-\d\d\.json$", names or "", re.M)
    if not days:
        return None, []
    out = gh(f"repos/{REPO}/contents/daily/{max(days)}?ref=obs", ".content")
    try:
        snap = json.loads(base64.b64decode(out or ""))
        times = [datetime.fromisoformat(t) if t else None for t in
                 (snap["fetched"], *(s["as_of"] for s in snap["stations"].values()))]
    except (ValueError, KeyError, TypeError, AttributeError):
        return None, []
    if times[0] is None or any(t and not t.tzinfo for t in times):
        return None, []
    return times[0].astimezone(timezone.utc), [t and t.astimezone(timezone.utc) for t in times[1:]]


def copies_stamp(now):
    """obs/copied.txt on this season's archive branch; NOT_STARTED if the branch is readable but has no obs/; None if unreadable."""
    branch = season_branch(now.astimezone(ZoneInfo("America/Denver")).date()).replace("storms-", "runs-", 1)
    top = gh(f"repos/{REPO}/git/trees/{branch}", ".tree[].path")
    if not top:
        return None
    if "obs" not in top.splitlines():
        return NOT_STARTED
    out = gh(f"repos/{REPO}/contents/obs/copied.txt?ref={branch}", ".content")
    return base64.b64decode(out).decode() if out else None


def page_runs(now, folder):
    """<folder>/runs.csv on this season's archive branch, read as a blob; NOT_STARTED if the branch is readable but has no such file; None if unreadable."""
    branch = season_branch(now.astimezone(ZoneInfo("America/Denver")).date()).replace("storms-", "runs-", 1)
    top = gh(f"repos/{REPO}/git/trees/{branch}", ".tree[].path")
    if not top:
        return None
    if folder not in top.splitlines():
        return NOT_STARTED
    sha = gh(f"repos/{REPO}/git/trees/{branch}:{folder}", '.tree[] | select(.path == "runs.csv") | .sha')
    out = gh(f"repos/{REPO}/git/blobs/{sha}", ".content") if sha else None
    return base64.b64decode(out).decode() if out else None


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


def flow_labels():
    """{the name fetch_flow.py prints: model id}."""
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "flow.json").read_text())
    return {m["label"]: m["id"] for m in cfg["models"]}


def posted_in(log):
    """[(model, time, newest run Open-Meteo had, or None if its answer could not be read)] from one flow job's log."""
    ids = flow_labels()
    return [(ids[name], parse(t + "Z"), None if run == "None" else run) for t, name, run in
            re.findall(r"^\ufeff?(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\S* (\w+): latest run (\d{10}|None);", log, re.M) if name in ids]


def flow_checks(since):
    """{model: [(time, newest run posted)]} from the logs of the flow jobs started after `since`. A log that can't be read is left out: one try
    each, since a check that goes missing here can only keep a run counted as missing. Prints how many gave a "latest run" line, and the
    commonest reason of the others (one flow job still running has no log yet)."""
    ids, page, whys = [], 1, []
    while page == 1 or len(ids) == 100 * (page - 1):
        out = gh(f"repos/{REPO}/actions/workflows/flow.yml/runs?per_page=100&page={page}&created=>={since:%Y-%m-%dT%H:%M:%SZ}",
                 ".workflow_runs[].id", why=whys)
        ids, page = ids + (out or "").split(), page + 1

    def log(run):
        job = gh(f"repos/{REPO}/actions/runs/{run}/jobs", ".jobs[0].id", tries=1, why=whys)
        return gh(f"repos/{REPO}/actions/jobs/{job}/logs", None, tries=1, why=whys) if job else job
    seen, read = {}, 0
    with ThreadPoolExecutor(8) as pool:
        for text in pool.map(log, ids):
            found = posted_in(text or "")
            read += bool(found)
            if text is not None and not found:
                whys.append('no "latest run" line in the log')
            for m, t, run in found:
                seen.setdefault(m, []).append((t, run))
    print(f"runs saved: read {read} of {len(ids)} logs of the flow checks since {since:%b %d}"
          + (f"; not read, mostly: {max(whys, key=whys.count)}" if whys else ""))
    return seen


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


def main(now=None):
    now = now or datetime.now(timezone.utc)
    t_lines, t_bad = check_timer({wf: dispatches(wf, now) for wf in TIMER_WORKFLOWS})
    d_lines, stale = check({b: own_commit_date(b) for b in LIMITS_H}, now)
    s_lines, s_bad = check_snotel(*snotel_newest(), now)
    p_lines, p_bad = check_rules_pr(pr_titles() if rules_pr_due(now) or now >= FIRST_READING_BY else [], now,
                                    rules_candidates(now) if rules_pr_due(now) else None)
    c_lines, short = check_cadence(saved_runs(now), now, flow_checks)
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "plumes.json").read_text())
    u_lines, u_bad = (check_charts(chart_log(now), now) if charts_wanted(cfg, now)
                      else (["ok    Utah charts: RRFS pictures are not fetched (plumes.json)"], []))
    r_lines, r_bad = (check_shortrange(shortrange_rows(now), now) if shortrange_wanted(now)
                      else ([f"ok    short-range save: over for the season (last run date {srs.LAST})"], []))
    h_lines, h_bad = check_hours(hours_names(), now)
    w_lines, w_bad = check_summit(summit_saved(), now)
    k_lines, k_bad = check_copies(copies_stamp(now), now)
    a_lines, a_bad = check_caic(page_runs(now, "caic"), now)
    n_lines, n_bad = check_utah_snow(page_runs(now, "utah-snow"), now)
    o_lines, o_bad = check_nws_odds(page_runs(now, "nws-odds"), now)
    e_lines, e_bad = check_updates(overview_text() if sf.update_due(now)[0] >= NO_BRIEF_FROM else None, now)
    print("\n".join(t_lines + d_lines + s_lines + p_lines + c_lines + u_lines + r_lines + h_lines + w_lines + k_lines + a_lines + n_lines + o_lines + e_lines))
    if t_bad:
        print("\nThe outside timer seems to have stopped: check the cron-job.org jobs (enabled? History page "
              "answers 204?) and the token's expiry (pipeline/README.md, 'External trigger').")
    if stale:
        print(f"\nData stopped updating: {', '.join(stale)}. Open that workflow's recent runs for the error.")
    if s_bad:
        print("\nNo recent SNOTEL data: the obs job can run and publish without it. Look for a \"fetch_obs\" warning "
              "in the obs workflow's recent logs; if the fetch is fine and only the readings are old, the gauges' own feed (NRCS) has stopped.")
    if p_bad:
        print("\nNo monthly rules run PR this month though the run needed action, or no readable decision: check the scheduled Claude Code task on the 10th "
              "(pipeline/REVIEW.md, \"Monthly rules run\") and the rules branch.")
    if short:
        print(f"\nRuns saved: {', '.join(short)}. \"posted, not saved\": our fetch lost it (look for \"dropped\" in the flow workflow's logs). \"not known\": "
              f"the flow checks were too far apart, or their logs or Open-Meteo's answer could not be read. No run for {QUIET_DAYS} days: see whether Open-Meteo "
              "dropped or renamed the model (flow.json); this one is said once.")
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
    if k_bad:
        print("\nThe score ledgers on `obs` are not being copied, and obs keeps no history of its own: look for a \"score ledgers\" warning in "
              "the keep_runs workflow's recent logs. The next good run copies them as they are then.")
    if a_bad:
        print(f"\nThe avalanche center's model is not being saved ({', '.join(a_bad)}): open the caic_save workflow's recent runs, and the page itself "
              "(address: pipeline/caic_save.py). If the center's page is the one that stopped, wait; don't ask it faster. Runs missed are lost, and no forecast uses them.")
    if n_bad:
        print(f"\nUtah's snow forecasts are not being saved ({', '.join(n_bad)}): open the utah_snow_save workflow's recent runs; a warning names the page and what was wrong. "
              "The source keeps a run about two days, so mend it today and the next check catches up. If their site is down, wait; don't ask it faster. No forecast uses these.")
    if o_bad:
        print(f"\nThe Weather Service's peak odds are not being saved ({', '.join(o_bad)}): open the nws_odds_save workflow's recent runs; a warning names the file and what was "
              "wrong. Then look at weather.gov/<slc|bou|riw>/AvalancheWeather: if an office has stopped making its own, take its places out of SITES. No forecast uses these.")
    if e_bad:
        print("\nA written update is missing. Is the PC on, the Claude app open, and the task's run finished (History; a run can stop on a permission "
              "prompt)? Run it late if it still helps: until it comes, the older forecast stands and the app says how old it is.")
    return 1 if (t_bad or stale or s_bad or p_bad or short or u_bad or r_bad or h_bad or w_bad or k_bad or a_bad or n_bad or o_bad or e_bad) else 0


if __name__ == "__main__":
    sys.exit(main())
