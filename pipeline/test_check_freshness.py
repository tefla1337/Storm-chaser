#!/usr/bin/env python3
"""Tests for check_freshness.py (run: python3 pipeline/test_check_freshness.py)."""
import os, sys
from datetime import timedelta
sys.path.insert(0, os.path.dirname(__file__))
from check_freshness import check, check_timer, check_rules_pr, parse, LIMITS_H, AUTHORS, MIN_DISPATCHES, NOT_STARTED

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

# rules PR: after the 12th, from 2027-01, a PR of that month's run must exist when that month's
# candidates.json says monthly_action_needed (set on/after the 8th, carried over by later push runs)
title = "[SC review] ChatGPT: Monthly rules run 2027-01"
act = {"action_needed": True, "monthly_month": "2027-01", "monthly_action_needed": True}
quiet = {"action_needed": True, "monthly_month": "2027-01", "monthly_action_needed": False}  # a later push flipped it
assert check_rules_pr([], parse("2026-12-20T12:00:00Z"), None)[1] == []          # before the first month
assert check_rules_pr([], parse("2027-01-12T23:00:00Z"), act)[1] == []           # the 12th itself: not yet
assert check_rules_pr([], parse("2027-01-13T00:00:00Z"), act)[1] == ["rules PR"]  # action month without PR
assert check_rules_pr([title], parse("2027-01-13T00:00:00Z"), act)[1] == []       # action month with PR
lines, bad = check_rules_pr([], parse("2027-01-20T00:00:00Z"), quiet)            # quiet month: no alarm
assert bad == [] and "quiet month, no PR needed" in lines[0]
assert check_rules_pr([title], parse("2027-02-13T00:00:00Z"),
                      dict(act, monthly_month="2027-02"))[1] == ["rules PR"]     # last month's PR doesn't count
assert check_rules_pr([title], parse("2027-02-13T00:00:00Z"), act)[1] == ["rules PR"]  # no decision this month
assert check_rules_pr([title], parse("2027-01-20T00:00:00Z"), None)[1] == ["rules PR"]  # file missing/unreadable
assert check_rules_pr(None, parse("2027-01-20T00:00:00Z"), act)[1] == ["rules PR"]      # PRs unreadable fails
assert check_rules_pr(None, parse("2027-01-20T00:00:00Z"), quiet)[1] == []              # quiet: PRs not needed
print("check_freshness: all tests passed")
