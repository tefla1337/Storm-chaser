#!/usr/bin/env python3
"""Tests for check_freshness.py (run: python3 pipeline/test_check_freshness.py)."""
import os, sys
from datetime import timedelta
sys.path.insert(0, os.path.dirname(__file__))
from check_freshness import check, check_timer, parse, LIMITS_H, AUTHORS, MIN_DISPATCHES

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
assert check({"flow": now}, now)[1] == ["plumes", "obs", "experts"]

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
print("check_freshness: all tests passed")
