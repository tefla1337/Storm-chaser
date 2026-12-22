#!/usr/bin/env python3
"""Tests for check_freshness.py (run: python3 pipeline/test_check_freshness.py)."""
import json, os, sys
from datetime import timedelta
sys.path.insert(0, os.path.dirname(__file__))
from check_freshness import (check, check_timer, check_rules_pr, check_cadence, check_charts, charts_wanted, parse, LIMITS_H, AUTHORS, MIN_DISPATCHES,
                             NOT_STARTED, CADENCE)

now = parse("2026-12-17T16:00:00Z")
fresh = {b: now - timedelta(hours=1) for b in LIMITS_H}
lines, stale = check(fresh, now)
assert stale == [] and len(lines) == len(LIMITS_H) and all(l.startswith("ok") for l in lines)

# exactly at the limit is still ok; one minute past is stale
edge = dict(fresh, flow=now - timedelta(hours=LIMITS_H["flow"]))
assert check(edge, now)[1] == []
edge["flow"] -= timedelta(minutes=1)
assert check(edge, now)[1] == ["flow"]

# an unreadable branch counts as stale, never as fine
lines, stale = check(dict(fresh, obs=None), now)
assert stale == ["obs"] and any("could not read" in l for l in lines)

# obs's normal overnight gap (22:05 -> 13:05, 15 h) is not flagged
assert check(dict(fresh, obs=now - timedelta(hours=15)), now)[1] == []

# a branch missing from the readings is stale too
assert check({"flow": now}, now)[1] == ["plumes", "obs", "experts", "rules"]

# experts: a quiet day of NWS discussions passes, 30 h without a new save fails; its author is its own job
assert check(dict(fresh, experts=now - timedelta(hours=24)), now)[1] == []
assert check(dict(fresh, experts=now - timedelta(hours=30, minutes=1)), now)[1] == ["experts"]
assert AUTHORS["experts"] == "experts-archiver"

# timer: hourly dispatch passes; the scan's 2 a day alone, or an unreadable count, fails
assert check_timer({"flow.yml": 12, "plumes.yml": 11})[1] == []
assert check_timer({"flow.yml": MIN_DISPATCHES, "plumes.yml": 2})[1] == ["plumes.yml"]
assert check_timer({"flow.yml": None, "plumes.yml": 12})[1] == ["flow.yml"]
# the obs data check reads obs-archiver's commits, not aspen-stations' additions to the same branch
assert AUTHORS["obs"] == "obs-archiver" and set(AUTHORS) == set(LIMITS_H)

assert parse("2026-12-17T03:38:09Z").hour == 3

# rules: 35 days, written by rules-check (the workflow's commit author)
assert LIMITS_H["rules"] == 35 * 24 and AUTHORS["rules"] == "rules-check"
assert check(dict(fresh, rules=now - timedelta(days=35)), now)[1] == []
assert check(dict(fresh, rules=now - timedelta(days=35, minutes=1)), now)[1] == ["rules"]
# a rules branch that does not exist yet: "not started" before 2027-01-09, stale from then on
lines, stale = check(dict(fresh, rules=NOT_STARTED), now)
assert stale == [] and any("rules: not started" in l for l in lines)
assert check({"rules": NOT_STARTED}, parse("2027-01-08T23:59:00Z"), {"rules": LIMITS_H["rules"]})[1] == []
assert check({"rules": NOT_STARTED}, parse("2027-01-09T00:00:00Z"), {"rules": LIMITS_H["rules"]})[1] == ["rules"]
# an unreadable rules branch is still stale, not "not started"
assert check(dict(fresh, rules=None), now)[1] == ["rules"]

# rules PR: after the 12th, from 2027-01, a PR of that month's run must exist when that month's snapshot
# (rules/YYYY-MM/candidates.json, written once on/after the 8th) says action_needed. The snapshot's
# transitions against later runs are tested in test_rules_check.py (monthly_snapshot_*).
title = "[SC review] ChatGPT: Monthly rules run 2027-01"
act = {"action_needed": True, "snapshot": "2027-01"}
quiet = {"action_needed": False, "snapshot": "2027-01"}
assert check_rules_pr([], parse("2026-12-20T12:00:00Z"), None)[1] == []          # before the first month
assert check_rules_pr([], parse("2027-01-12T23:00:00Z"), act)[1] == []           # the 12th itself: not yet
assert check_rules_pr([], parse("2027-01-13T00:00:00Z"), act)[1] == ["rules PR"]  # action month without PR
assert check_rules_pr([title], parse("2027-01-13T00:00:00Z"), act)[1] == []       # action month with PR
lines, bad = check_rules_pr([], parse("2027-01-20T00:00:00Z"), quiet)            # quiet month: no alarm
assert bad == [] and "quiet month, no PR needed" in lines[0]
assert check_rules_pr([title], parse("2027-02-13T00:00:00Z"),
                      dict(act, snapshot="2027-02"))[1] == ["rules PR"]     # last month's PR doesn't count
assert check_rules_pr([title], parse("2027-02-13T00:00:00Z"), act)[1] == ["rules PR"]  # no decision this month
assert check_rules_pr([title], parse("2027-01-20T00:00:00Z"), None)[1] == ["rules PR"]  # file missing/unreadable
assert check_rules_pr(None, parse("2027-01-20T00:00:00Z"), act)[1] == ["rules PR"]      # PRs unreadable fails
assert check_rules_pr(None, parse("2027-01-20T00:00:00Z"), quiet)[1] == []              # quiet: PRs not needed
# first reading: its own PR when the snapshot says due; after May 3 2027 from the date alone
fr = "[SC review] ChatGPT: First reading: scorecard slices"
due = dict(quiet, first_reading="due")
assert check_rules_pr([], parse("2027-01-13T00:00:00Z"), due)[1] == ["rules PR"]
assert check_rules_pr([fr], parse("2027-01-13T00:00:00Z"), due)[1] == []
assert check_rules_pr([title], parse("2027-01-13T00:00:00Z"), dict(act, first_reading="due"))[1] == ["rules PR"]
assert check_rules_pr([title, fr], parse("2027-01-13T00:00:00Z"), dict(act, first_reading="due"))[1] == []
may = dict(quiet, snapshot="2027-05")
assert check_rules_pr([], parse("2027-05-03T23:00:00Z"), None)[1] == []          # before May 4: not yet
assert check_rules_pr([], parse("2027-05-04T00:00:00Z"), None)[1] == ["rules PR"]  # from May 4, any day
assert check_rules_pr([fr], parse("2027-05-04T00:00:00Z"), None)[1] == []
assert check_rules_pr([], parse("2027-05-13T00:00:00Z"), may)[1] == ["rules PR"]
assert check_rules_pr([fr], parse("2027-05-13T00:00:00Z"), may)[1] == []

# runs saved per model per day: the cadence covers exactly the fetcher's models and never asks for more cycles than it does
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow.json")))
assert set(CADENCE) == {m["id"] for m in cfg["models"]} and max(CADENCE.values()) == len(cfg["run_hours_utc"])
IFS, AIG, WN2 = "ecmwf_ifs025_ensemble", "ncep_aigefs025", "google_weathernext2_ensemble"


def archive(days, **lost):
    """Every cycle of every model on these December days, except lost={model: {day: [hours]}}."""
    return {m: [f"202612{d:02d}{h}" for d in days for h in (("00", "12") if m == WN2 else ("00", "06", "12", "18"))
                if h not in lost.get(m, {}).get(d, [])] for m in CADENCE}


def short(saved, now):
    return check_cadence(saved, parse(now))[1]


full, late = range(10, 20), "2026-12-20T12:00:00Z"       # late: the first moment Dec 19 counts
assert short(archive(full), late) == []
# the Dec 2026 fault: 18z dropped every day while 00/06/12z were saved; one short day alone is not an alarm
assert short(archive(full, **{IFS: {18: ["18"], 19: ["18"]}}), late) == [IFS]
assert short(archive(full, **{IFS: {19: ["00", "06", "12", "18"]}}), late) == []
assert short(archive(full, **{IFS: {17: ["18"], 19: ["18"]}}), late) == []
# a day is not counted until 18 h after its 18z: runs not yet due are never missing
assert short(archive(full, **{IFS: {18: ["18"], 19: ["18"]}}), "2026-12-20T11:59:00Z") == []
assert short(archive(range(10, 21)) | {IFS: archive(full)[IFS]}, "2026-12-21T11:59:00Z") == []
# old gaps clear after one full day
gap = {IFS: {d: ["18"] for d in range(10, 19)}}
assert short(archive(full, **gap), "2026-12-19T12:00:00Z") == [IFS] and short(archive(full, **gap), late) == []
# AIGEFS may miss one cycle a day (Open-Meteo skips some), not two
assert short(archive(full, **{AIG: {18: ["00"], 19: ["18"]}}), late) == []
assert short(archive(full, **{AIG: {18: ["00", "18"], 19: ["12", "18"]}}), late) == [AIG]
assert short(archive(full, **{WN2: {18: ["12"], 19: ["00"]}}), late) == [WN2]
# before the archive began, and on its part first day, nothing is missing
assert short(archive([18, 19]), late) == [] and short({}, late) == []
assert short(archive([17, 18, 19], **{IFS: {17: ["00"]}}), late) == []
# a model the archive has never held is short once others have two full days; an unreadable archive fails
none = {m: s for m, s in archive([17, 18, 19]).items() if m != AIG}
lines, bad = check_cadence(none, parse(late))
assert bad == [AIG] and any("Dec 19 0 of 3 (none)" in l for l in lines)
assert check_cadence(None, parse(late))[1] == ["runs saved"]

# Utah charts: fewer than half verified in both of the last two runs read is an alarm; one bad run is not
SITES7 = ["CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS"]


def charts(**runs):     # r<run>=(verified, unverified, refused)
    return [{"run_utc": k[1:], "site": s, "part": "B", "status": st, "detail": "time axis: 0 readable tick labels"}
            for k, n in runs.items() for s, st in zip(SITES7, ["verified"] * n[0] + ["unverified"] * n[1] + ["refused"] * n[2])]


at = parse("2026-12-21T16:40:00Z")
assert check_charts(charts(r2026122100=(7, 0, 0), r2026122106=(6, 1, 0)), at)[1] == []
lines, bad = check_charts(charts(r2026122018=(7, 0, 0), r2026122100=(0, 0, 7), r2026122106=(0, 7, 0)), at)
assert bad == ["Utah charts"] and lines[0].startswith("STOP") and "0 of 7" in lines[0] and "readable tick" in lines[0]
assert check_charts(charts(r2026122100=(0, 0, 7), r2026122106=(4, 0, 3)), at)[1] == []
assert check_charts(charts(r2026122100=(3, 4, 0), r2026122106=(3, 0, 4)), at)[1] == ["Utah charts"]
assert check_charts(charts(r2026122106=(0, 0, 7)), at)[1] == []                       # one run alone
assert check_charts(charts(r2026121900=(7, 0, 0)), at)[1] == ["Utah charts"]          # nothing read for 54 h
absent = [dict(r, status="absent") for r in charts(r2026122106=(7, 0, 0))]
assert check_charts(absent, at)[1] == ["Utah charts"] and check_charts(None, at)[1] == ["Utah charts"]
pcfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plumes.json")))
assert charts_wanted(pcfg, at) and not charts_wanted({"rrfs_sites": []}, at)
assert not charts_wanted(dict(pcfg, rrfs_until="2026-12-20"), at) and charts_wanted(dict(pcfg, rrfs_until="2026-12-21"), at)
print("check_freshness: all tests passed")
