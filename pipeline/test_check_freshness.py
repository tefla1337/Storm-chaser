#!/usr/bin/env python3
"""Tests for check_freshness.py (run: python3 pipeline/test_check_freshness.py)."""
import base64, contextlib, io, json, os, sys, tempfile
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(__file__))
import check_freshness as cf
from check_freshness import (check, check_timer, check_rules_pr, check_cadence, check_charts, charts_wanted, check_shortrange,
                             shortrange_wanted, parse, LIMITS_H, AUTHORS, MIN_DISPATCHES,
                             NOT_STARTED, CADENCE)

# the written updates: silent through 6:59 am MT on Dec 25 2026, whatever is missing; then the overnight one is due at 7 am, the morning one at 1 pm, the afternoon one at 8 pm (4 pm from Dec 28), grading start or not
for start in (None, datetime(2027, 1, 4).date()):
    cf.sf.STANDING_START = start
    for clock, text, bad in (("25T13:59", None, 0), ("25T16:40", None, 1), ("25T16:40", "## Overall (2026-12-24, afternoon)\n", 1), ("25T16:40", "## Overall (2026-12-25)\n", 0),
                             ("25T20:10", "## Overall (2026-12-25)\n", 1), ("25T20:10", "## Overall (2026-12-25, morning)\n", 0), ("26T04:40", "## Overall (2026-12-25, morning)\n", 1), ("26T04:40", "## Overall (2026-12-25, afternoon)\n", 0),
                             ("27T23:10", "## Overall (2026-12-27, morning)\n", 0), ("28T22:50", "## Overall (2026-12-28, morning)\n", 0), ("28T23:10", "## Overall (2026-12-28, morning)\n", 1),
                             ("28T23:50", "## Overall (2026-12-28, morning)\n\n## Latest look (2026-12-28, 4:41 pm)\nx.\n", 1), ("30T04:40", "## Overall (2026-12-29, afternoon)\n", 0)):
        assert len(cf.check_updates(text, parse(f"2026-12-{clock}:00Z"))[1]) == bad, (start, clock, text)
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


def short(saved, now, *checks):
    return check_cadence(saved, parse(now), *checks)[1]


full, late = range(10, 20), "2026-12-20T12:00:00Z"       # late: the first moment Dec 19 counts
assert short(archive(full), late) == []
# the Dec 2026 fault: 18z dropped every day while 00/06/12z were saved; one short day alone is not an alarm
assert short(archive(full, **{IFS: {18: ["18"], 19: ["18"]}}), late) == [IFS]
assert short(archive(full, **{IFS: {19: ["00", "06", "12", "18"]}}), late) == []
# a run lost on alternate days: an alarm on the day after a loss, none on the day after a full one, none for losses three days apart
alternate = archive(full, **{IFS: {15: ["18"], 17: ["18"], 19: ["18"]}})
assert short(alternate, late) == [IFS] and short(alternate, "2026-12-19T12:00:00Z") == []
assert short(archive(full, **{IFS: {16: ["18"], 19: ["18"]}}), late) == []
assert short(archive(range(17, 20), **{IFS: {17: ["18"], 19: ["18"]}}), late) == []      # the archive's first day is a part day


# --- what Open-Meteo posted, read from the flow jobs' logs: a run it never had is a NOTE, not a failure ---
def shown(posts, start="2026-12-10T00:17:00Z", end="2027-01-10T00:00:00Z", drop=lambda t: False):
    """checks() for hourly flow jobs: each model shows its newest run in posts from 9 h after the run started."""
    def checks(since):
        out, t = {}, parse(start)
        while t < parse(end):
            for m, runs in posts.items():
                if t >= since and not drop(t):
                    out.setdefault(m, []).append((t, max((r for r in runs if parse(f"{r[:4]}-{r[4:6]}-{r[6:8]}T{r[8:]}:00:00Z") + timedelta(hours=9) <= t), default=None)))
            t += timedelta(hours=1)
        return out
    return checks


everything = archive(range(9, 20))
two = archive(full, **{IFS: {18: ["18"], 19: ["18"]}})
assert short(two, late, shown(everything)) == [IFS]                                         # posted, not saved
assert "Dec 19 3 of 4 (18z posted, not saved)" in "".join(check_cadence(two, parse(late), shown(everything))[0])
lines, bad = check_cadence(two, parse(late), shown(two))                                    # the same runs never posted
assert bad == [] and [l for l in lines if l.startswith("NOTE ") and IFS in l and "18z not posted by Open-Meteo" in l] and len(lines) == len(CADENCE)
# each way of not knowing leaves the run counted as missing: no logs, no answer from Open-Meteo, checks 3 h apart while it would have been on show, no run of any model that day
at19 = parse("2026-12-20T05:17:00Z")
unread = lambda checks: lambda since: {m: [(t, None) for t, _ in v] for m, v in checks(since).items()}   # noqa: E731
assert short(two, late, lambda since: {}) == short(two, late, unread(shown(two))) == [IFS]
assert short(two, late, shown(two, drop=lambda t: at19 <= t < at19 + timedelta(hours=1))) == []           # one check missed: still proof
assert short(two, late, shown(two, drop=lambda t: at19 <= t < at19 + timedelta(hours=2))) == []           # Dec 18's is proven, so Dec 19 stands alone
gone = archive(full, **{IFS: {18: ["18"], 19: ["00", "18"]}})
blind = shown(gone, drop=lambda t: t.hour in (2, 3))
assert short(gone, late, blind) == [IFS] and "18z missing, not known whether posted" in "".join(check_cadence(gone, parse(late), blind)[0])
dark = archive(full, **{m: {d: ["00", "06", "12", "18"] for d in (18, 19)} for m in CADENCE})
assert short(dark, late, shown(dark)) == [m for m in CADENCE if m != AIG]         # AIGEFS skips runs: unknown is a NOTE for it (below)
# the logs are read only when a run is missing
assert short(archive(full), late, lambda since: 1 / 0) == []

# AIGEFS, Dec 12-17 2026: the real checks ("DDHHMM:run" from the flow logs). Our fetch dropped the 18z runs of the 12th and 15th; the checks were hours apart.
SEEN = """121142:1200 121546:1200 121617:1200 121815:1200 121941:1200 122135:1200 122323:1212 130749:1218 131135:1300 131715:1306 132318:1312
132331:1312 132343:1312 132351:1312 132357:1312 140018:1312 141105:1400 141135:1400 141715:1406 142157:1406 142331:1406 150017:1406 150902:1406
151135:1406 151715:1406 152335:1512 160018:1512 160437:1518 161136:1600 161541:1606 161711:1606 162249:1612 162335:1612 170203:1612 170302:1612
170338:1612 170521:1612 170621:1612 170721:1612 170821:1612 170919:1612 171021:1612 171040:1612 171121:1612"""
REAL = {12: "00 12", 13: "00 06 12", 14: "00 06", 15: "12", 16: "00 06 12", 20: "06 12", 21: "00 06 12 18", 22: "00 06 12 18", 23: "12"}
real = archive(range(11, 24)) | {AIG: [f"202612{d}{h}" for d, hs in REAL.items() for h in hs.split()]}
logs = lambda since: {AIG: [(parse(f"2026-12-{x[:2]}T{x[2:4]}:{x[4:6]}:00Z"), "202612" + x[7:]) for x in SEEN.split()]}   # noqa: E731
fired = [d for d in range(13, 17) if short(real, f"2026-12-{d + 1}T12:00:00Z", logs)]
assert fired == [13, 14, 15], fired
said = {d: "".join(l for l in check_cadence(real, parse(f"2026-12-{d + 1}T12:00:00Z"), logs)[0] if AIG in l) for d in (13, 15, 16)}
assert "Dec 12 2 of 4 (18z posted, not saved" in said[13] and "Dec 15 1 of 4 (18z posted, not saved" in said[15]
assert "Dec 16 3 of 4 (18z not posted by Open-Meteo)" in said[16]
# the other three lost their 18z runs with it, every day: still an alarm with logs that show them posted
fault = archive(range(11, 21), **{m: {d: ["18"] for d in range(12, 20)} for m in CADENCE if m not in (AIG, WN2)})
assert short(fault, late, shown(everything)) == [m for m in CADENCE if m not in (AIG, WN2)]

# the outage that began Dec 23 18z, if it lasts: a NOTE every day, one day of red once 7 finished days have no run, then a NOTE again
out = archive(range(11, 41)) | {AIG: real[AIG]}
out = {m: [r if int(r[6:8]) < 32 else f"202701{int(r[6:8]) - 31:02d}{r[8:]}" for r in runs] for m, runs in out.items()}
days = [parse("2026-12-22T12:00:00Z") + timedelta(days=i) for i in range(17)]
result = {f"{d:%m%d}": check_cadence({m: [r for r in v if r < f"{d:%Y%m%d%H}"] for m, v in out.items()}, d, shown(out)) for d in days}
assert [d for d, (_, bad) in result.items() if bad] == ["1231"] and result["1231"][1] == [AIG], [(d, b) for d, (_, b) in result.items() if b]
assert all(any(l.startswith("NOTE ") and AIG in l for l in result[d][0]) for d in ("1224", "1225", "1226", "1230", "0101", "0107"))
assert "no run saved for 7 finished days, newest 2026122312" in "".join(result["1231"][0])
# and it never hides a loss: the same outage with one posted run dropped on each of two days
lossy = shown(out | {AIG: out[AIG] + ["2026122606", "2026122706"]})
assert short({m: [r for r in v if r < "2026122812"] for m, v in out.items()}, "2026-12-28T12:00:00Z", lossy) == [AIG]

# the log line is the one fetch_flow.py prints, for every model, with a run and without
import fetch_flow as ff
with tempfile.TemporaryDirectory() as tmp:
    ff.model_meta = lambda mid: (None, None) if mid == cfg["models"][0].get("meta", cfg["models"][0]["id"]) else (datetime(2026, 12, 1, 3), datetime(2026, 12, 16))
    argv, sys.argv = sys.argv, ["fetch_flow.py", os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow.json"), tmp]
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        ff.main()        # 03z is no cycle we keep, so nothing is fetched
    sys.argv = argv
log = "\ufeff" + "\n".join("2026-12-24T19:21:32.5816933Z " + l for l in printed.getvalue().splitlines())
assert cf.posted_in(log) == [(m["id"], parse("2026-12-24T19:21:32Z"), None if i == 0 else "2026120103") for i, m in enumerate(cfg["models"])], log
# reading the logs: every page of jobs, a log that can't be read is left out, and nothing at all when the list can't be read
was = cf.gh


def fake_logs(path, jq, tries=3, why=None):
    if "/workflows/flow.yml/runs?" in path:
        assert "created=>=2026-12-17T00:00:00Z" in path
        return "\n".join(map(str, range(100))) if "&page=1&" in path else "100\n101"
    n = int(path.split("/")[-2])
    if path.endswith("/jobs"):
        return str(n)
    return why.append("gh exit 1: gone (HTTP 410)") if n == 100 else log


cf.gh = fake_logs
with contextlib.redirect_stdout(io.StringIO()) as told:
    got = cf.flow_checks(parse("2026-12-17T00:00:00Z"))
assert "read 101 of 102 logs" in told.getvalue() and "mostly: gh exit 1: gone (HTTP 410)" in told.getvalue()
assert set(got) == set(CADENCE) and {len(v) for v in got.values()} == {101}
refuse = lambda path, jq, tries=3, why=None: why.append("gh exit 1: refused")   # noqa: E731
for answer, told_as in ((refuse, "read 0 of 0 logs"), (lambda path, *a, **k: (refuse if path.endswith("/logs") else fake_logs)(path, *a, **k), "read 0 of 102 logs")):
    cf.gh = answer
    with contextlib.redirect_stdout(io.StringIO()) as told:
        assert cf.flow_checks(parse("2026-12-17T00:00:00Z")) == {}
    assert told_as in told.getvalue() and "mostly: gh exit 1: refused" in told.getvalue()
cf.gh = was
# the real gh() against stand-in `gh` commands: a log that is not valid UTF-8 is still read, by the gh that prints colour codes only when told to
# (2.107: the runner read 0 of 124 logs on Dec 25 2026) and by an older one that does not know the flag; a failure gives its reason, no signed address
with tempfile.TemporaryDirectory() as tmp:
    with open(os.path.join(tmp, "log"), "wb") as f:
        f.write(b"\xff\xfe bad \x1b[36;1m\n" + log[1:].encode())
    path, os.environ["PATH"] = os.environ["PATH"], tmp + os.pathsep + os.environ["PATH"]
    for script, works in ((f"""case "$*" in *--allow-escape-sequences*) cat '{tmp}/log';; *) echo 'the response contains terminal escape sequences' >&2; exit 1;; esac""", True),
                          (f"""case "$*" in *--allow-escape-sequences*) echo 'unknown flag: --allow-escape-sequences' >&2; exit 1;; *) cat '{tmp}/log';; esac""", True),
                          ("echo 'gh: Forbidden (HTTP 403) https://x.example/log.txt?sig=SECRET' >&2; exit 1", False)):
        with open(os.path.join(tmp, "gh"), "w") as f:
            f.write(f"#!/bin/sh\n{script}\n")
        os.chmod(os.path.join(tmp, "gh"), 0o755)
        why = []
        got = cf.gh("x", None, tries=1, why=why)
        assert (cf.posted_in(got) == cf.posted_in(log) != [] and why == []) if works else (got is None and "HTTP 403" in why[0] and "SECRET" not in why[0]), (script, why)
    os.environ["PATH"] = path

# a day is not counted until 18 h after its 18z: runs not yet due are never missing
assert short(archive(full, **{IFS: {18: ["18"], 19: ["18"]}}), "2026-12-20T11:59:00Z") == []
assert short(archive(range(10, 21)) | {IFS: archive(full)[IFS]}, "2026-12-21T11:59:00Z") == []
# old gaps clear after one full day
gap = {IFS: {d: ["18"] for d in range(10, 19)}}
assert short(archive(full, **gap), "2026-12-19T12:00:00Z") == [IFS] and short(archive(full, **gap), late) == []
# AIGEFS skips runs, so only a log that shows one of its missing runs posted makes it a failure; a run of unknown status is a NOTE. The others stay strict
one = archive(full, **{AIG: {18: ["18"], 19: ["18"]}})
some = lambda since: {IFS: [(parse("2026-12-19T04:17:00Z"), "2026121818")]}   # noqa: E731
caught = lambda since: {AIG: [(parse("2026-12-19T04:17:00Z"), "2026121818")]}   # noqa: E731
few = archive(full, **{AIG: {18: ["00", "06", "18"], 19: ["00", "06", "12"]}})      # the red runs of Dec 25 2026
for saved in (one, few):
    for logs_read in ((), (some,)):                                                   # no log at all; some, none of which shows an AIGEFS run
        lines, bad = check_cadence(saved, parse(late), *logs_read)
        assert bad == [] and any(l.startswith("NOTE ") and AIG in l and "missing, not known whether posted" in l for l in lines), lines
    assert short(saved, late, caught) == [AIG]
both_short = archive(full, **{AIG: {18: ["18"], 19: ["18"]}, IFS: {18: ["18"], 19: ["18"]}})
assert short(both_short, late) == [IFS] == short(both_short, late, lambda since: {WN2: [(parse("2026-12-19T04:17:00Z"), "2026121812")]})
warned = lambda *a: [l for l in check_cadence(one, parse(late), *a)[0] if l.startswith("::warning::") and "NO FLOW LOG COULD BE READ" in l]   # noqa: E731
assert len(warned()) == 1 and not warned(some)
assert short(archive(full, **{WN2: {18: ["12"], 19: ["00"]}}), late) == [WN2]
# before the archive began, and on its part first day, nothing is missing
assert short(archive([18, 19]), late) == [] and short({}, late) == []
assert short(archive([17, 18, 19], **{IFS: {17: ["00"]}}), late) == []
# a model the archive has never held is short once others have two full days; an unreadable archive fails
none = {m: s for m, s in archive([17, 18, 19]).items() if m != IFS}
lines, bad = check_cadence(none, parse(late))
assert bad == [IFS] and any("Dec 19 0 of 4 (00z 06z 12z 18z missing, not known whether posted)" in l for l in lines)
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
assert check_charts(charts(r2026121812=(0, 7, 0), r2026122106=(0, 0, 7)), at)[1] == ["Utah charts"]   # runs held up between
assert check_charts(charts(r2026121900=(7, 0, 0)), at)[1] == ["Utah charts"]          # nothing read for 54 h
absent = [dict(r, status="absent") for r in charts(r2026122106=(7, 0, 0))]
assert check_charts(absent, at)[1] == ["Utah charts"] and check_charts(None, at)[1] == ["Utah charts"]
pcfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plumes.json")))
assert charts_wanted(pcfg, at) and not charts_wanted({"rrfs_sites": []}, at)
assert not charts_wanted(dict(pcfg, rrfs_until="2026-12-20"), at) and charts_wanted(dict(pcfg, rrfs_until="2026-12-21"), at)

# short-range save: the newest complete run of NBM and of HRRR, each at most 24 h old (06, 12 and 18z only)
from shortrange_save import SITES, periods


def sr(runs, models=("nbm", "hrrr")):
    return [{"run_utc": run, "model": m, "site": s, "point": pt, "lead_start_h": str(a), "lead_end_h": str(b), "inches": "0"}
            for run in runs for m in models for a, b in periods(m, int(run[8:])) for s in SITES for pt in ("resort", "chart")]


def srbad(rows, when):
    return check_shortrange(rows, parse(when))[1]


day = ["2026122106", "2026122112", "2026122118"]
lines, bad = check_shortrange(sr(day), parse("2026-12-22T04:40:00Z"))
assert bad == [] and len(lines) == 2 and all(l.startswith("ok") and "2026122118" in l for l in lines)
assert srbad(sr(day), "2026-12-22T10:00:00Z") == []             # the longest healthy wait: 18z until the next 06z lands
assert srbad(sr(day), "2026-12-22T16:40:00Z") == []             # the next 06z lost or late
assert srbad(sr(day), "2026-12-22T18:00:00Z") == []             # exactly at the limit
lines, bad = check_shortrange(sr(day), parse("2026-12-22T18:01:00Z"))
assert bad == ["nbm", "hrrr"] and all(l.startswith("STALE") for l in lines)
# one model stopping is not hidden by the other
assert srbad(sr(day[:1]) + sr(day[1:], ["nbm"]), "2026-12-22T16:40:00Z") == ["hrrr"]
assert srbad(sr(day[:1]) + sr(day[1:], ["hrrr"]), "2026-12-22T16:40:00Z") == ["nbm"]
assert srbad(sr(day, ["nbm"]), "2026-12-22T04:40:00Z") == ["hrrr"]
# an incomplete run does not count: one hour, or one site at one point, short
part = sr(day[:1]) + [r for r in sr(day[2:]) if not (r["model"] == "nbm" and r["lead_end_h"] == "18")]
assert srbad(part, "2026-12-22T10:00:00Z") == ["nbm"] and srbad(part, "2026-12-22T04:40:00Z") == []
part = sr(day[:1]) + [r for r in sr(day[2:]) if not (r["model"] == "hrrr" and (r["site"], r["point"]) == ("CLN", "chart"))]
assert srbad(part, "2026-12-22T10:00:00Z") == ["hrrr"]
# no folder: "not started" before Dec 25 2026, an alarm from then on; an empty folder or a failed read always alarms
lines, bad = check_shortrange(NOT_STARTED, parse("2026-12-24T23:59:00Z"))
assert bad == [] and "not started" in lines[0]
assert srbad(NOT_STARTED, "2026-12-25T00:00:00Z") == ["short-range save"]
assert srbad([], "2026-12-22T04:40:00Z") == ["nbm", "hrrr"] and srbad(None, "2026-12-22T04:40:00Z") == ["short-range save"]
# the save's last run is Apr 30 2027 18z: ages stop growing 24 h after it, so a complete one stays ok and an older one
# stays STALE; checked through May 14, off after
for when in ("2027-05-01T18:01:00Z", "2027-05-01T23:50:00Z", "2027-05-10T12:00:00Z"):
    assert srbad(sr(["2027043018"]), when) == [], when
for when in ("2027-05-01T18:01:00Z", "2027-05-10T12:00:00Z"):
    assert srbad(sr(["2027043012"]), when) == ["nbm", "hrrr"], when
assert shortrange_wanted(parse("2027-05-14T23:59:00Z")) and not shortrange_wanted(parse("2027-05-15T00:00:00Z"))
# reading the branch: folder missing is told from branch unreadable, and only the newest day files are read
real_gh, asked = cf.gh, []


def branch(top, names, content):
    def fake(path, jq, tries=3):
        asked.append(path)
        return content if "/contents/" in path else names if path.endswith(":shortrange") else top
    cf.gh = fake
    return cf.shortrange_rows(parse("2026-12-22T04:40:00Z"))


day_file = base64.encodebytes(b"run_utc,model\n2026122118,nbm\n").decode()
assert branch("README.md\nrrfs\nruns", None, None) == NOT_STARTED
assert branch(None, "20261221.csv", day_file) is None and branch("runs\nshortrange", None, day_file) is None
assert branch("runs\nshortrange", "20261221.csv", None) is None
asked.clear()
got = branch("runs\nshortrange", "20261218.csv\n20261221.csv\n20261219.csv\n20261220.csv\nnotes.txt", day_file)
assert got == [{"run_utc": "2026122118", "model": "nbm"}] * 3
assert [p.split("/")[-1] for p in asked[2:]] == [f"202612{d}.csv?ref=runs-2026-27" for d in (19, 20, 21)]
cf.gh = real_gh

# snow by the hour: the newest run held of each model, at most 16 h old, whatever the flow job's own commits say
def hrs(run, models=("hrrr", "nbm")):
    return ["cells.json"] + [f"{m}-{run}.json" for m in models]


def hbad(names, when):
    return cf.check_hours(names, parse(when))[1]


assert hbad(hrs("2026122118"), "2026-12-22T10:00:00Z") == [] and hbad(hrs("2026122118"), "2026-12-22T10:01:00Z") == ["hrrr", "nbm"]
assert hbad(hrs("2026122118") + hrs("2026122200", ["nbm"]), "2026-12-22T16:00:00Z") == ["hrrr"]
assert hbad(["cells.json"], "2026-12-22T10:00:00Z") == ["hrrr", "nbm"] and hbad(None, "2026-12-22T10:00:00Z") == ["snow by the hour"]
assert hbad(NOT_STARTED, "2026-12-24T23:00:00Z") == [] and hbad(NOT_STARTED, "2026-12-25T00:00:00Z") == ["snow by the hour"]
assert hbad(NOT_STARTED, "2027-07-01T12:00:00Z") == [] and hbad(["cells.json"], "2027-11-01T10:00:00Z") == []   # off season; first hours of Nov 1
assert hbad(hrs("2027053118"), "2027-06-01T21:00:00Z") == [] and hbad(hrs("2027053100"), "2027-06-01T05:59:00Z") == ["hrrr", "nbm"]   # off from Jun 1 MT
assert hbad(hrs("2026122118") + ["page-failed"], "2026-12-22T10:00:00Z") == ["page"]   # runs held, but the page could not be built
for top, sub, want in ((None, None, None), ("latest\nruns", None, NOT_STARTED), ("hours\nruns", None, None), ("hours", "a\nb", ["a", "b"])):
    cf.gh = lambda path, jq, tries=3: sub if path.endswith("flow:hours") else top
    assert cf.hours_names() == want
cf.gh = real_gh

# summit wind and lifts: limits, a fill of old hours, a failed look, and nothing red before the first run
def summit(lifts_ago=1, wind_ago=20, lift="ok", wind="ok", lag=50, cast_ago=33, cast="ok"):
    read = now - timedelta(hours=wind_ago)
    return {"lifts": [{"fetched_utc": f"{now - timedelta(hours=lifts_ago if k == 'Alta' else 1):%Y-%m-%dT%H:%MZ}", "resort": k,
                       "status": lift if k == "Alta" else "ok"} for k in cf.summit_wind.SOURCES],
            "wind": [{"hour": f"{read - timedelta(hours=lag):%Y-%m-%dT%H:%MZ}", "status": wind, "rows": "60",
                      "read_utc": f"{read:%Y-%m-%dT%H:%MZ}"}],
            "cast": [{"run": f"{now - timedelta(hours=cast_ago):%Y-%m-%dT%H:%MZ}", "status": cast, "rows": "616", "read_utc": f"{now:%Y-%m-%dT%H:%MZ}"}]}


wbad = lambda saved, when=now: cf.check_summit(saved, when)[1]
assert wbad(summit(14, 60)) == [] and wbad(summit(15, 60)) == ["summit lifts (Alta)"] and wbad(summit(14, 61)) == ["summit wind"]
assert wbad(summit(lift="failed")) == ["summit lifts (Alta)"] and wbad(summit(wind="missing")) == ["summit wind"]
assert wbad(summit(lag=24 * 30)) == ["summit wind"]                               # a fill of old hours does not hide a stopped save
assert wbad(summit(cast_ago=60)) == [] and wbad(summit(cast_ago=61)) == ["summit cast"]    # by the run's start, not when it was read
assert wbad(summit(cast="partial")) == ["summit cast"]
two = summit()
two["lifts"] = [r for r in two["lifts"] if r["resort"] not in ("Alta", "Copper")]
assert wbad(two) == ["summit lifts (Copper, Alta)"]                              # every dead feed is named
both, day = ["summit lifts", "summit wind", "summit cast"], timedelta(days=1)
none = dict.fromkeys(("lifts", "wind", "cast"), NOT_STARTED)
assert wbad(none, cf.SUMMIT_STARTS - day) == [] and wbad(none, cf.SUMMIT_STARTS) == both
assert wbad(dict.fromkeys(none), cf.SUMMIT_STARTS - day) == both                  # unreadable is never "not started"
real_missing = cf.branch_missing
log = base64.encodebytes(b"fetched_utc,resort,status,detail\n2026-12-17T15:00Z,Alta,ok,x\n").decode()
for tree, gone, want in ((None, True, none), (None, False, dict.fromkeys(none)), ("README.md a", False, none)):
    cf.gh, cf.branch_missing = lambda path, jq, tries=3: tree, lambda b: gone
    assert cf.summit_saved() == want
cf.gh = lambda path, jq, tries=3: "lifts/log.csv s1\nwind/hours.csv s2" if "trees" in path else log if path.endswith("s1") else None
got = cf.summit_saved()
assert got["lifts"][0]["resort"] == "Alta" and got["wind"] is None and got["cast"] == NOT_STARTED
cf.gh, cf.branch_missing = real_gh, real_missing

# the score ledgers' daily copy: "not started" until Dec 27 2026, then missing fails; unreadable always fails
assert cf.check_copies(NOT_STARTED, cf.COPIES_STARTS - day)[1] == [] and cf.check_copies(NOT_STARTED, cf.COPIES_STARTS)[1] == ["score copies"]
assert cf.check_copies(None, now)[1] == cf.check_copies("", now)[1] == cf.check_copies("yesterday", now)[1] == ["score copies"]
stamp = base64.encodebytes(b"2026-12-17T01:20Z\n").decode()
for top, content, want in ((None, stamp, None), ("runs\nrrfs", None, NOT_STARTED), ("runs\nobs", None, None), ("runs\nobs", stamp, "2026-12-17T01:20Z\n")):
    cf.gh = lambda path, jq, tries=3: content if "/contents/obs/copied.txt?ref=runs-2026-27" in path else top
    assert cf.copies_stamp(now) == want, (top, want)
cf.gh = real_gh

# The avalanche center's model: every mountain's own newest run counts
def caic(late, newest="2026122918"):
    """caic/runs.csv with an older run, then the newest one; late: {site: its newest run, or None for no run at all}."""
    got = [(late.get(s, newest), s) for s in cf.caic_save.SITES]
    return "run_utc,site\n" + "".join(f"{r},{s}\n" for r, s in got if r) + "2026122700,FWAB\n"


def pages(folder, caic="2026122918", utah="2026122912", odds="202612170041"):
    """runs.csv of one of the saves, every mountain on one run."""
    job, newest = {"caic": (cf.caic_save, caic), "utah-snow": (cf.utah_snow_save, utah), "nws-odds": (cf.nws_odds_save, odds)}[folder]
    return "run_utc,site\n" + "".join(f"{newest},{s}\n" for s in job.SITES)


at = parse("2026-12-31T06:00:00Z")                                               # 36 h after the 18z run of Dec 29
assert cf.check_caic(caic({}), at)[1] == [] and cf.check_caic(caic({}), at + timedelta(hours=1))[1] == cf.caic_save.SITES
assert cf.check_caic(caic({"COPPERMTN": "2026122912"}), at)[1] == ["COPPERMTN"] and cf.check_caic(caic({"FWAB": None}), at)[1] == ["FWAB"]
for text, bad in ((NOT_STARTED, []), (None, ["all"]), ("", cf.caic_save.SITES)):
    assert cf.check_caic(text, parse("2026-12-29T23:59:00Z"))[1] == bad, text
assert cf.check_caic(NOT_STARTED, parse("2026-12-30T00:00:00Z"))[1] == ["all"]
assert cf.check_caic(caic({}), parse("2027-04-30T23:59:00Z"))[1] and not cf.check_caic(None, parse("2027-05-01T00:00:00Z"))[1]
# Utah's snow forecasts, by the same rule with their own limit
late = parse("2027-01-02T06:00:00Z")                                              # 30 h after the 00z run of Jan 1
assert cf.check_utah_snow(pages("utah-snow", utah="2027010100"), late)[1] == []
assert cf.check_utah_snow(pages("utah-snow", utah="2027010100"), late + timedelta(hours=1))[1] == list(cf.utah_snow_save.SITES)
assert cf.check_utah_snow(pages("utah-snow", utah="2027010100").replace("2027010100,CLN", "2026123112,CLN"), late)[1] == ["CLN"]
assert not cf.check_utah_snow(NOT_STARTED, parse("2026-12-31T23:59:00Z"))[1] and cf.check_utah_snow(NOT_STARTED, parse("2027-01-01T00:00:00Z"))[1] == ["all"]
# The Weather Service's peak odds, named by the minute they were made
made = "202701010641"
late = parse("2027-01-01T06:41:00Z") + timedelta(hours=cf.NWS_ODDS_LIMIT_H)
assert cf.check_nws_odds(pages("nws-odds", odds=made), late)[1] == []
assert cf.check_nws_odds(pages("nws-odds", odds=made), late + timedelta(hours=1))[1] == list(cf.nws_odds_save.SITES)
assert cf.check_nws_odds(pages("nws-odds", odds=made).replace(f"{made},ALTA", "202612292135,ALTA"), late)[1] == ["ALTA"]
assert not cf.check_nws_odds(NOT_STARTED, parse("2026-12-31T23:59:00Z"))[1] and cf.check_nws_odds(NOT_STARTED, parse("2027-01-01T00:00:00Z"))[1] == ["all"]
cf.gh = lambda path, jq, tries=3: {"runs-2026-27": "obs\ncaic", "runs-2026-27:caic": "abc", "abc": base64.b64encode(b"run_utc").decode()}[path.split("/")[-1]]
assert cf.page_runs(at, "caic") == "run_utc" and cf.page_runs(at, "utah-snow") == NOT_STARTED
cf.gh = lambda path, jq, tries=3: "obs"
assert cf.page_runs(at, "caic") == NOT_STARTED
cf.gh = lambda path, jq, tries=3: None
assert cf.page_runs(at, "caic") is None
cf.gh = real_gh

# SNOTEL: the obs job commits even when the fetch got no data, so main() also reads the newest snapshot's `fetched`.
# Run whole, with every other check green and `gh` faked for the two reads of the obs branch.
for name in ("own_commit_date", "dispatches", "saved_runs", "pr_titles", "rules_candidates", "chart_log", "shortrange_rows", "hours_names", "summit_saved", "copies_stamp", "page_runs"):
    assert hasattr(cf, name)
cf.own_commit_date = lambda branch: now - timedelta(hours=1)
cf.dispatches = lambda wf, when: 12
cf.saved_runs = lambda when: {}
cf.pr_titles = lambda: []
cf.chart_log = lambda when: charts(r2026121700=(7, 0, 0), r2026121706=(7, 0, 0))
cf.rules_candidates = lambda when: None
cf.shortrange_rows = lambda when: sr(["2026121706"])
cf.hours_names = lambda: hrs("2026121712")
cf.summit_saved = summit
cf.copies_stamp = lambda when: f"{when - timedelta(hours=20):%Y-%m-%dT%H:%MZ}\n"
cf.page_runs = lambda when, folder: pages(folder)


def snap(fetched, readings=None):
    """A snapshot of three stations; their newest readings are an hour older than the fetch unless given."""
    if readings is None:
        try:
            readings = [(datetime.fromisoformat(fetched) - timedelta(hours=1)).isoformat()] * 3
        except (TypeError, ValueError):
            readings = []
    return base64.encodebytes(json.dumps({"fetched": fetched, "stations": {str(i): {"as_of": t} for i, t in enumerate(readings)}}).encode()).decode().strip()


def ago(**kw):
    return (now - timedelta(**kw)).isoformat(timespec="minutes")


def run(content, names="2026-12-16.json\n2026-12-17.json"):
    def fake(path, jq, tries=3):
        if path.endswith("contents/daily?ref=obs"):
            return names
        assert path.endswith("contents/daily/2026-12-17.json?ref=obs"), path     # the newest, and only it
        return content
    cf.gh = fake
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cf.main(now)
    return code, [l for l in out.getvalue().splitlines() if " snotel:" in l]


code, line = run(snap(ago(hours=1)))
assert code == 0 and line[0].startswith("ok")
assert run(snap(ago(hours=22)))[0] == 0                                          # one missed pass
assert run(snap(ago(hours=cf.SNOTEL_LIMIT_H)))[0] == 0
code, line = run(snap(ago(hours=cf.SNOTEL_LIMIT_H, minutes=1)))
assert code == 1 and line[0].startswith("STALE")
# an answer just fetched that holds only old readings: judged on the middle station, so one dead gauge is no alarm
fine, old = ago(hours=2), ago(hours=cf.READINGS_LIMIT_H, minutes=1)
assert run(snap(ago(hours=1), [fine, fine, old]))[0] == 0 and run(snap(ago(hours=1), [fine, None, fine]))[0] == 0
assert run(snap(ago(hours=1), [ago(hours=cf.READINGS_LIMIT_H)] * 3))[0] == 0
for readings in ([fine, old, old], [old] * 3, [None] * 3, []):
    assert run(snap(ago(hours=1), readings))[0] == 1, readings
assert cf.check_snotel(now, [parse(ago(hours=40)[:16] + ":00Z")] * 3, now)[0][1].startswith("STALE snotel readings")
# missing: no listing, no snapshot files, a failed read, no `fetched` key
for code, line in (run(None, names=None), run(None, names=""), run(None), run(base64.b64encode(b"{}").decode())):
    assert code == 1 and "could not read" in line[0]
# unreadable: not JSON, not an object, not a time, not a string, a time with no offset
for content in (base64.b64encode(b"{oops").decode(), base64.b64encode(b"[1]").decode(), "@@@", snap("yesterday"),
                snap(None), snap("2026-12-17T15:00")):
    code, line = run(content)
    assert code == 1 and "could not read" in line[0], content
cf.chart_log = lambda when: charts(r2026121700=(0, 0, 7), r2026121706=(0, 0, 7))
assert run(snap(ago(hours=1)))[0] == 1                                           # unread charts alone fail the run
cf.chart_log = lambda when: charts(r2026121700=(7, 0, 0), r2026121706=(7, 0, 0))
assert run(snap(ago(hours=1)))[0] == 0
cf.shortrange_rows = lambda when: sr(["2026121606"])
assert run(snap(ago(hours=1)))[0] == 1                                           # so does a stopped short-range save
cf.shortrange_rows = lambda when: sr(["2026121706"])
cf.hours_names = lambda: hrs("2026121618")
assert run(snap(ago(hours=1)))[0] == 1                                           # and a stopped snow-by-the-hour page
cf.hours_names = lambda: hrs("2026121706")
cf.page_runs = lambda when, folder: pages(folder, caic="2026120100")
assert run(snap(ago(hours=1)))[0] == 1                                           # and a stopped save of the avalanche center's model
cf.page_runs = lambda when, folder: pages(folder, utah="2026120100")
assert run(snap(ago(hours=1)))[0] == 1                                           # or of Utah's snow forecasts
cf.page_runs = lambda when, folder: pages(folder, odds="202612010641")
assert run(snap(ago(hours=1)))[0] == 1                                           # or of the Weather Service's peak odds
cf.page_runs = lambda when, folder: pages(folder)
cf.summit_saved = lambda: summit(15)
assert run(snap(ago(hours=1)))[0] == 1                                           # and a stopped lift save
cf.summit_saved = summit
cf.copies_stamp = lambda when: "2026-12-14T15:00Z\n"
assert run(snap(ago(hours=1)))[0] == 1                                           # and a score ledger copy over three days old
cf.copies_stamp = lambda when: "2026-12-14T16:00Z\n"
assert run(snap(ago(hours=1)))[0] == 0
cf.overview_text, cf.NO_BRIEF_FROM = lambda: "## Overall (2026-12-15)\n", "2026-12-15"
assert run(snap(ago(hours=1)))[0] == 1                                           # and, once it is on, a missing written update
cf.overview_text = lambda: "## Overall (2026-12-17, afternoon)\n"
assert run(snap(ago(hours=1)))[0] == 0
print("check_freshness: all tests passed")
