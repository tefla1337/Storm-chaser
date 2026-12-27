#!/usr/bin/env python3
"""Regression checks for the snow score (Dec 14 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_snow_scoring.py   (exits 1 on the first failure)

Covers: range hit and miss on resort reports, explicit report mornings, legacy rows never counted,
estimated mornings never scored, a missing morning waits then goes unscorable, corrections append a
revision and nothing else does, an estimated correction invalidates and a valid one restores, history
fills and other accumulation windows shown but never counted, provenance changes at the same value,
per-storm final calls, the water note, NBM snow only while the issued snapshot matches, the real
steamboat-summit mapping, the water score unchanged by the snow columns, and a blind row never
counting as the system's coverage in the "no forecast logged" list. Same-day revisions (Dec 22): a pair, a triple, a
changed window, a blind row, a first row with a missing number, and an unreported window; the row that counts once there is an overnight update (Dec 26). Snow ledger key (Dec 22):
two sets of report mornings on one window, and entries written under the older key. Rows that can't be read (Dec 22)."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

LOAD_REPORTED = sf.load_reported  # one check below replaces it with a crashing stub


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


OLD_HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note\n"
HEAD = OLD_HEAD.strip() + ",snow_lo,snow_hi,snow_from,snow_to\n"
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
PW_HEAD = HEAD.strip() + ",pw_ml,pw_lo,pw_hi\n"
OBS_JSON = json.dumps({"sites": [], "reports": {
    "STORM": [{"slug": "steamboat", "primary": True}, {"slug": "steamboat-mid", "compare": True}],
    "CLN": [{"slug": "alta", "primary": True}, {"slug": "snowbird", "primary": False}]}})
REAL_OBS_JSON = (HERE / "obs.json").read_text()
# Steamboat: water Tue-Wed, snow called for Wednesday morning's report only.
ROW = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
WATER = {"2026-12-15": 0.2, "2026-12-16": 0.1}
T17 = dt.datetime(2026, 12, 17, 18, tzinfo=dt.timezone.utc)


def rep(morning, resort, snow, kind="reported", window="report", note="", swe=""):
    return f"{morning},{resort},{snow},{kind},,,,{morning},{note},{window},{swe}\n"


def snap(site, trip, days):
    return json.dumps({"fetched": "x", "stations": {trip: {"site": site, "daily_water": days, "daily_depth": {}}}})


class FakeNow(dt.datetime):
    at = T17

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow  # the scorer reads the clock once per run


def run(t, when=None):
    FakeNow.at = when or T17
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    with (t / "obs/scores/scored_snow.csv").open() as f:
        return list(csv.DictReader(f))


def ledger(t):
    p = t / "obs/scores/snow_ledger.csv"
    return list(csv.DictReader(p.open())) if p.exists() else []


def card(t):
    return (t / "obs/latest/scorecard.md").read_text()


def more(t, text):
    with (t / "main/live/reported.csv").open("a") as f:
        f.write(text)


def setup(t, rows=ROW, reported="", head=HEAD, obs_json=OBS_JSON):
    write(t / "main/live/forecasts.csv", head + rows)
    write(t / "main/live/reported.csv", "# comment\n" + REP_HEAD + reported)
    write(t / "main/pipeline/obs.json", obs_json)
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", WATER))


with tempfile.TemporaryDirectory() as tmp:  # hit, idempotence, correction
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6) + rep("2026-12-16", "snowbird", 99))
    s = run(t)
    check(len(s) == 1 and s[0]["obs_snow"] == "6.0" and s[0]["hit"] == "True" and s[0]["resort"] == "steamboat" and s[0]["counted"] == "True",
          "a 3-8 call for Wednesday's report hits on Steamboat's 6 (the scored stake, not another slug)")
    check(s[0]["err"] == "-1.0" and s[0]["width"] == "5.0" and s[0]["lead"] == "2", "error, width and lead in report mornings")
    run(t)
    run(t)
    check(len(ledger(t)) == 1, "three identical runs leave one snow ledger row")
    more(t, rep("2026-12-16", "steamboat", 9, note="corrected"))
    s = run(t)
    led = ledger(t)
    check(s[0]["obs_snow"] == "9.0" and s[0]["hit"] == "False" and len(led) == 2 and led[1]["revision"] == "1"
          and led[0]["obs_snow"] == "6.0", "a corrected report (last row wins) appends revision 1 and keeps revision 0")
    check(s[0]["water"] == "water in range", "a snow miss says how the SNOTEL water call did, without naming a cause")
    c = card(t)
    check(c.index("## Snow at the resort") < c.index("## Water at SNOTEL") and "| All |" in c
          and "| Snow: every row | 1 | 0% |" in c and "density" not in c, "the scorecard leads with snow and keeps the water table")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT: a scored report corrected to an estimate
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat-summit", 6), obs_json=REAL_OBS_JSON)
    s = run(t)
    check(s[0]["resort"] == "steamboat-summit" and s[0]["hit"] == "True", "with the real obs.json, STORM is scored on the summit stake")
    more(t, rep("2026-12-16", "steamboat-summit", 6, kind="estimated"))
    late = dt.datetime(2026, 12, 25, 18, tzinfo=dt.timezone.utc)
    s = run(t, late)
    led = ledger(t)
    check(s == [] and len(led) == 2 and led[0]["obs_snow"] == "6.0" and led[0]["revision"] == "0"
          and led[1]["obs_snow"] == "" and led[1]["reason"].startswith("invalidated") and "| Snow: every row" not in card(t),
          "corrected to an estimate, past the grace days: the hit no longer counts, revision 0 stays, an invalidation is appended")
    run(t, late)
    run(t, late)
    check(len(ledger(t)) == 2, "reruns while invalid add nothing")
    more(t, rep("2026-12-16", "steamboat-summit", 7))
    s = run(t, late)
    led = ledger(t)
    check(len(s) == 1 and s[0]["obs_snow"] == "7.0" and len(led) == 3 and led[2]["reason"] == "restored" and led[2]["revision"] == "2",
          "a valid correction restores it once")
    run(t, late)
    check(len(ledger(t)) == 3, "and reruns after the restore add nothing")

with tempfile.TemporaryDirectory() as tmp:  # provenance: history, same value later reported, wrong window
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6, kind="history"))
    s = run(t)
    check(len(s) == 1 and s[0]["hit"] == "True" and s[0]["counted"] == "False" and "No ranged snow forecasts scored yet." in card(t)
          and "history/report: shown, not counted" in card(t), "a history-panel fill is shown beside the call and never counted in a rate")
    more(t, rep("2026-12-16", "steamboat", 6))
    s = run(t)
    led = ledger(t)
    check(s[0]["counted"] == "True" and len(led) == 2 and "reported/report" in led[1]["provenance"] and "history" in led[0]["provenance"],
          "the same value later read as the resort's report: provenance changes, a revision is appended, and it counts")
    more(t, rep("2026-12-16", "steamboat", 11, window="rolling-10am"))
    s = run(t)
    check(s[0]["obs_snow"] == "11.0" and s[0]["counted"] == "False" and "| Snow: every row" not in card(t)
          and "reported/rolling-10am: shown, not counted" in card(t),
          "a rolling 10 am total logged against a 5 am stake is shown and never scored")

with tempfile.TemporaryDirectory() as tmp:  # a stake logged beside the scored one
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6) + rep("2026-12-16", "steamboat-mid", 1))
    s = run(t)
    check(s[0]["obs_snow"] == "6.0" and s[0]["hit"] == "True" and s[0]["other"] == "steamboat-mid 1 (far apart)",
          "the compare stake is shown beside the scored one and flagged when far apart, never scored")
    check(not sf.stakes_apart(6, 4) and not sf.stakes_apart(20, 15) and sf.stakes_apart(11, 5), "far apart = 4 in or more and a third of the larger")

with tempfile.TemporaryDirectory() as tmp:  # water note directions
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 14))
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-15": 0.6, "2026-12-16": 0.5}))
    check(run(t)[0]["water"] == "water also under-forecast", "snow and water both under-called: the note says so")
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-15": 0.0, "2026-12-16": 0.05}))
    check(run(t)[0]["water"] == "water missed the other way", "snow under, water over: the note says they disagree")

with tempfile.TemporaryDirectory() as tmp:  # estimated and missing mornings, never scored in the first place
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6, kind="estimated"))
    check(run(t) == [] and ledger(t) == [], "an OpenSnow-estimated morning is never scored")
    check("Waiting on a resort report" in card(t) and "estimated, not a resort report" in card(t), "it waits, with the reason shown")
    run(t, dt.datetime(2026, 12, 21, 18, tzinfo=dt.timezone.utc))
    check("### Snow unscorable" in card(t) and ledger(t) == [], "after the grace days it is listed unscorable, with no ledger entry")
    write(t / "main/live/reported.csv", REP_HEAD)
    check(run(t) == [], "no report at all: nothing scored, nothing invented")

with tempfile.TemporaryDirectory() as tmp:  # multi-morning sum needs every morning
    t = pathlib.Path(tmp)
    row = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,9,low,system,t,5,14,2026-12-16,2026-12-17\n"
    setup(t, rows=row, reported=rep("2026-12-16", "steamboat", 6))
    check(run(t) == [], "two report mornings, one in: not scored on a partial sum")
    more(t, rep("2026-12-17", "steamboat", 2.5))
    check(run(t)[0]["obs_snow"] == "8.5", "both mornings in: the sum is scored")

with tempfile.TemporaryDirectory() as tmp:  # legacy rows
    t = pathlib.Path(tmp)
    legacy = "2026-12-13,STORM,2026-12-14,2026-12-15,0.30,0.15,0.55,5,medium,system,old\n"
    setup(t, rows=legacy, head=OLD_HEAD, reported=rep("2026-12-15", "steamboat", 1) + rep("2026-12-16", "steamboat", 6))
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-14": 0.1, "2026-12-15": 0.2}))
    s = run(t)
    check(len(s) == 1 and s[0]["ranged"] == "False" and s[0]["hit"] == "" and s[0]["obs_snow"] == "7.0"
          and s[0]["window"] == "derived", "a row without snow columns is shown on the mornings after its water days")
    check("No ranged snow forecasts scored yet." in card(t) and "| legacy |" in card(t), "and never counted in a hit rate")

with tempfile.TemporaryDirectory() as tmp:  # per-storm counting: the final call must precede and cover the storm
    t = pathlib.Path(tmp)
    rows = ("2026-12-12,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,12,low,system,t,9,16,2026-12-16,2026-12-16\n"
            "2026-12-13,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,10,low,system,t,7,14,2026-12-16,2026-12-16\n"
            "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
            "2026-12-14,CLN,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-17,2026-12-17\n")
    setup(t, rows=rows, reported=rep("2026-12-16", "steamboat", 6) + rep("2026-12-17", "alta", 2))
    s = run(t)
    check(len(s) == 4 and "| Snow: storms (final call each) | 2 | 50% |" in card(t) and "| Snow: every row | 4 | 25% |" in card(t),
          "three calls on one Steamboat morning are one storm, scored on the last call before it; Alta is another")

    def r(issued, a, b):
        return {"site": "CLN", "source": "system", "issued": issued, "a": dt.date.fromisoformat(a), "b": dt.date.fromisoformat(b)}
    # ChatGPT's live case: a Dec 13 call for Dec 14-16, then a Dec 14 update for Dec 15-16 only
    xs = [r("2026-12-13", "2026-12-14", "2026-12-16"), r("2026-12-14", "2026-12-15", "2026-12-16")]
    storms, finals = sf.final_calls(xs, "a", "b")
    check(len(storms) == 1 and finals == [xs[0]], "a narrower update issued after the storm began never replaces the call that covered all of it")
    storms, finals = sf.final_calls(xs[1:] + [r("2026-12-14", "2026-12-14", "2026-12-16")], "a", "b")
    check(len(storms) == 1 and finals == [], "a storm with only mid-storm or narrower rows has no final call and leaves the final-call rate")
    groups = sf.storms_of([r("2026-01-01", f"2026-01-0{d1}", f"2026-01-0{d2}") for d1, d2 in ((1, 2), (2, 3), (5, 5))], "a", "b")
    check([len(g) for g in groups] == [2, 1], "overlapping windows merge into one storm; a gap starts a new one")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT: an update must not be promoted when the full call loses its report
    t = pathlib.Path(tmp)
    rows = ("2026-12-13,STORM,2026-12-14,2026-12-16,0.30,0.15,0.55,9,low,system,full,5,14,2026-12-15,2026-12-17\n"
            "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,6,medium,system,update,3,9,2026-12-16,2026-12-17\n")
    setup(t, rows=rows, reported=rep("2026-12-15", "steamboat", 3) + rep("2026-12-16", "steamboat", 4) + rep("2026-12-17", "steamboat", 2))
    late = dt.datetime(2026, 12, 25, 18, tzinfo=dt.timezone.utc)
    s = run(t, late)
    check(len(s) == 2 and "| Snow: storms (final call each) | 1 | 100% |" in card(t) and "| Snow: every row | 2 | 100% |" in card(t),
          "a full call and a narrower update: one storm, its final call is the full Dec 13 call")
    more(t, rep("2026-12-15", "steamboat", 3, kind="estimated"))
    s = run(t, late)
    check(len(s) == 1 and s[0]["note"] == "update" and "| Snow: storms (final call each) | 0 |" in card(t)
          and "| Snow: every row | 1 | 100% |" in card(t) and "1 have a final call" in card(t) and "0 of those are scored and counted" in card(t),
          "Dec 15's report corrected to an estimate: zero finals; the update stays in every-row stats and is not promoted")
    more(t, rep("2026-12-15", "steamboat", 3, kind="history"))
    run(t, late)
    check("| Snow: storms (final call each) | 0 |" in card(t), "the same with a history fill: the full call is shown, not counted, and the update is still not promoted")
    more(t, rep("2026-12-15", "steamboat", 3))
    run(t, late)
    check("| Snow: storms (final call each) | 1 | 100% |" in card(t) and "| Snow: every row | 2 | 100% |" in card(t),
          "restoring the report brings back the original final call")

with tempfile.TemporaryDirectory() as tmp:  # one storm count throughout the water table too
    t = pathlib.Path(tmp)
    rows = ("2026-12-13,STORM,2026-12-14,2026-12-16,0.30,0.15,0.55,5,medium,system,t\n"
            "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t\n")
    setup(t, rows=rows, head=OLD_HEAD)
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-14": 0.1, "2026-12-15": 0.2, "2026-12-16": 0.1}))
    run(t)
    c = card(t)
    check("| All | 2 (1 storms) |" in c and "Storms: 1 " in c and "1 have a final call" in c and "1 of 1 in range" in c,
          "water: two rows on overlapping days are one storm, and its final call is the Dec 13 row that covered it")

with tempfile.TemporaryDirectory() as tmp:  # NBM snow: issued snapshot only, verified on every read
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6))
    rec = t / "main/live/briefs/2026-12-14.inputs.json"
    write(rec, json.dumps({"nbm": {"snapshot": "202612141715"}}))
    days = [{"morning": "2026-12-16", "snow_in": 5.0, "water_in": 0.23}]
    write(t / "flow/runs/nbm/202612141715.json", json.dumps({"sites": {"STORM": {"days": days}}}))
    write(t / "flow/runs/nbm/202612150515.json", json.dumps({"sites": {"STORM": {"days": [{"morning": "2026-12-16", "snow_in": 9.0}]}}}))
    s = run(t)
    check(s[0]["nbm_snow"] == "5.0" and s[0]["nbm_err"] == "-1.0", "NBM snow comes from the snapshot the brief recorded, not a later one")
    check("vs NBM 1.0 (n=1" in card(t) and "(approx.)" in card(t), "it is compared on the same report morning and labelled approximate")
    (t / "flow/runs/nbm/202612141715.json").unlink()
    check(run(t)[0]["nbm_snow"] == "5.0", "the frozen NBM snow survives the raw snapshot being pruned while the issue ID still matches")
    write(rec, json.dumps({"nbm": {"snapshot": "202612150515"}}))
    s = run(t)
    check(s[0]["nbm_snow"] == "" and s[0]["hit"] == "True" and "no NBM pairs" in card(t),
          "ChatGPT: the issue record now names another snapshot: zero NBM pairs, the resort score stays")
    rec.unlink()
    s = run(t)
    check(s[0]["nbm_snow"] == "" and s[0]["hit"] == "True" and "no NBM pairs" in card(t), "the issue record removed: zero NBM pairs, the resort score stays")
    write(rec, json.dumps({"nbm": {"snapshot": "202612141715"}}))
    check(run(t)[0]["nbm_snow"] == "5.0", "the matching ID back: the pair returns")

RB = "jacksonhole-rendezvous-bowl"
JROW = "2026-12-14,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,5,medium,system,t,3,8,2026-12-16,2026-12-16,0.40,0.20,0.60\n"


def jsetup(t, rows=JROW, reported="", head=PW_HEAD):
    setup(t, rows=rows, reported=reported, head=head, obs_json=REAL_OBS_JSON)
    write(t / "obs/daily/2026-12-17.json", snap("JHRV", "689:WY:SNTL", {"2026-12-15": 0.9, "2026-12-16": 0.6}))


with tempfile.TemporaryDirectory() as tmp:  # plot water: the same stake and mornings as the snow
    t = pathlib.Path(tmp)
    jsetup(t, reported=rep("2026-12-16", RB, 9, swe=0.5) + rep("2026-12-16", "jacksonhole-raymer", 11, swe=0.8))
    s = run(t)
    check(s[0]["resort"] == RB and s[0]["hit"] == "False" and s[0]["obs_pw"] == "0.5" and s[0]["pw_hit"] == "True"
          and s[0]["obs_density"] == "5.6" and s[0]["fc_ratio"] == "12.5" and s[0]["obs_ratio"] == "18.0" and s[0]["pw_err"] == "-0.1",
          "Rendezvous Bowl: 9 in on 0.5 in of water against 5 in on 0.40: plot water, density, error and both ratios recorded")
    c = card(t)
    check("### Water at the scored plot" in c and "| Plot water: every row | 1 | 100% |" in c and "12:1 vs 18:1 (n=1)" in c
          and '0.40 (0.20-0.60) → 0.5", error -0.10", in range; called 12.5:1, fell 18:1' in c and "preliminary" in c,
          "the scorecard shows the call, what fell, the signed error, the range result and both ratios")
    check(s[0]["water"] == "water also under-forecast" and "ratio was off" not in c and "names the cause" not in c,
          "the SNOTEL note stays separate and nothing on the card names a cause")
    run(t)
    check(len(ledger(t)) == 1 and ledger(t)[0]["obs_pw"] == "0.5", "idempotent, with the plot water in the ledger")
    more(t, rep("2026-12-16", RB, 9, swe=0.9, note="water corrected"))
    s = run(t)
    led = ledger(t)
    check(len(led) == 2 and led[1]["obs_pw"] == "0.9" and led[0]["obs_pw"] == "0.5" and s[0]["pw_hit"] == "False"
          and 'error -0.50", out of range; called 12.5:1, fell 10:1' in card(t),
          "a corrected plot water appends a revision; water and ratio both off are shown side by side, with no verdict")
    more(t, rep("2026-12-16", RB, 9, kind="history", swe=0.9))
    s = run(t)
    check(s[0]["pw_counted"] == "False" and s[0]["counted"] == "False" and "### Water at the scored plot" not in card(t),
          "plot water follows the same eligibility as snow: a history fill is shown, not counted")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT (PR 8): equal ratios, undefined ratios
    t = pathlib.Path(tmp)
    eq = "2026-12-14,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,3,medium,system,t,2,4,2026-12-16,2026-12-16,0.24,0.15,0.45\n"
    jsetup(t, rows=eq, reported=rep("2026-12-16", RB, 5, swe=0.4))
    s = run(t)
    c = card(t)
    check(s[0]["hit"] == "False" and s[0]["pw_hit"] == "True" and s[0]["fc_ratio"] == "12.5" and s[0]["obs_ratio"] == "12.5"
          and 'error -0.16", in range; called 12.5:1, fell 12.5:1' in c and "ratio was off" not in c,
          "3 in on 0.24 against 5 in on 0.40: the same 12.5:1 both times, a water hit and a snow miss, and no blame on the ratio")
    dry = "2026-12-14,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,0,medium,system,t,0,1,2026-12-16,2026-12-16,0,0,0.10\n"
    jsetup(t, rows=dry, reported=rep("2026-12-16", RB, 0, swe=0))
    (t / "obs/scores/snow_ledger.csv").unlink()
    s = run(t)
    check(s[0]["hit"] == "True" and s[0]["pw_hit"] == "True" and s[0]["obs_pw"] == "0.0" and s[0]["obs_ratio"] == "" and s[0]["fc_ratio"] == ""
          and "called ratio n/a, fell ratio n/a" in card(t) and "| Plot water: every row | 1 | 100% | 0.10 | 0.00 | +0.00 | — |" in card(t),
          "a dry morning: zeros are legitimate, both ratios are undefined and shown as n/a, nothing is diagnosed")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT (PR 8): plot water never counts on a snow row that doesn't
    t = pathlib.Path(tmp)
    base = "2026-12-14,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,9,medium,system,{n},{lo},{hi},2026-12-16,2026-12-16,0.50,0.30,0.70\n"
    for n, lo, hi in (("no lower", "", "12"), ("no upper", "5", ""), ("reversed", "12", "5")):
        jsetup(t, rows=base.format(n=n, lo=lo, hi=hi), reported=rep("2026-12-16", RB, 9, swe=0.5))
        if (t / "obs/scores/snow_ledger.csv").exists():
            (t / "obs/scores/snow_ledger.csv").unlink()
        s = run(t)
        check(s[0]["ranged"] == "False" and s[0]["pw_counted"] == "False" and "### Water at the scored plot" not in card(t),
              f"snow bounds {n}: the snow row doesn't count, so its plot-water hit doesn't either")
    # a later reversed-range row for the same morning must not disturb the storm's final call
    good = base.format(n="good", lo="5", hi="12")
    bad = "2026-12-15,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,9,medium,system,bad,12,5,2026-12-16,2026-12-16,0.50,0.30,0.70\n"
    jsetup(t, rows=good, reported=rep("2026-12-16", RB, 9, swe=0.5))
    (t / "obs/scores/snow_ledger.csv").unlink()
    run(t)
    one = card(t)
    jsetup(t, rows=good + bad, reported=rep("2026-12-16", RB, 9, swe=0.5))
    run(t)
    check("| Snow: storms (final call each) | 1 | 100% |" in one and "| Snow: storms (final call each) | 1 | 100% |" in card(t)
          and "| Plot water: every row | 1 | 100% |" in card(t),
          "a later row with a reversed snow range leaves the final-call count at 1 and the plot-water count at 1")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT (PR 8): invalid amounts, and the opt-in
    t = pathlib.Path(tmp)
    jsetup(t, reported=rep("2026-12-16", RB, 9, swe="nan"))
    s = run(t)
    check(s[0]["obs_snow"] == "9.0" and s[0]["obs_pw"] == "" and s[0]["pw_counted"] == "False" and "nan" not in card(t),
          "a NaN plot water is not an amount: the snow score stands, the plot water is blank")
    jsetup(t, reported=rep("2026-12-16", RB, 9, swe=-0.5))
    (t / "obs/scores/snow_ledger.csv").unlink()
    s = run(t)
    check(s[0]["obs_pw"] == "" and s[0]["obs_density"] == "" and s[0]["pw_counted"] == "False", "a negative plot water is rejected: no negative density, no counted miss")
    jsetup(t, rows=JROW.replace(",0.40,0.20,0.60\n", ",nan,0.20,0.60\n"), reported=rep("2026-12-16", RB, 9, swe=0.5))
    (t / "obs/scores/snow_ledger.csv").unlink()
    s = run(t)
    check(s[0]["pw_counted"] == "False" and s[0]["obs_pw"] == "0.5" and "nan" not in card(t) and "no call → 0.5" in card(t),
          "a NaN plot-water call is no call: nothing enters the averages")
    jsetup(t, reported=rep("2026-12-16", RB, "nan", swe=0.5))
    (t / "obs/scores/snow_ledger.csv").unlink()
    check(run(t) == [], "a NaN snow report is not a report")
    arow = "2026-12-14,CLN,2026-12-15,2026-12-16,0.40,0.20,0.70,5,medium,system,t,3,8,2026-12-16,2026-12-16,0.40,0.20,0.60\n"
    jsetup(t, rows=arow, reported=rep("2026-12-16", "alta", 5, swe=0.4))
    s = run(t)
    check(s[0]["resort"] == "alta" and s[0]["hit"] == "True" and s[0]["obs_pw"] == "" and s[0]["pw_counted"] == "False",
          "Alta is not opted in (obs.json water: false): a logged swe_24h is ignored there, and the snow score is unaffected")
    cfg = json.loads(REAL_OBS_JSON)
    check([r["slug"] for reps in cfg["reports"].values() for r in reps if r.get("water") is True] == [RB],
          "the opt-in is a boolean in obs.json, and only Rendezvous Bowl has it")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT (PR 8, 5cdb1b4): a correction with no valid snow value
    t = pathlib.Path(tmp)
    late = dt.datetime(2026, 12, 25, 18, tzinfo=dt.timezone.utc)
    for bad, kind in (("", "estimated"), ("nan", "estimated"), ("", "reported"), ("-3", "reported")):
        jsetup(t, reported=rep("2026-12-16", RB, 5, swe=0.4))
        if (t / "obs/scores/snow_ledger.csv").exists():
            (t / "obs/scores/snow_ledger.csv").unlink()
        s = run(t, late)
        check(s[0]["hit"] == "True" and s[0]["pw_counted"] == "True", f"[{bad!r}/{kind}] a valid 5 in on 0.40 in scores snow and plot water")
        more(t, rep("2026-12-16", RB, bad, kind=kind, swe=0.4))
        s = run(t, late)
        led = ledger(t)
        check(s == [] and len(led) == 2 and led[1]["obs_snow"] == "" and led[1]["reason"].startswith("invalidated")
              and "| Snow: every row" not in card(t) and "### Water at the scored plot" not in card(t),
              f"[{bad!r}/{kind}] the latest row has no valid snow: both old scores stop counting, one invalidation appended")
        run(t, late)
        check(len(ledger(t)) == 2, f"[{bad!r}/{kind}] reruns while invalid add nothing")
        more(t, rep("2026-12-16", RB, 5, swe=0.4))
        s = run(t, late)
        run(t, late)
        led = ledger(t)
        check(len(s) == 1 and s[0]["pw_counted"] == "True" and len(led) == 3 and led[2]["reason"] == "restored",
              f"[{bad!r}/{kind}] a valid correction restores snow and plot water once; reruns add nothing")

with tempfile.TemporaryDirectory() as tmp:  # plot water missing or uncalled never blocks the snow score
    t = pathlib.Path(tmp)
    row2 = "2026-12-14,JHRV,2026-12-15,2026-12-16,0.40,0.20,0.70,9,low,system,t,5,14,2026-12-16,2026-12-17,0.70,0.40,1.10\n"
    jsetup(t, rows=row2, reported=rep("2026-12-16", RB, 14, swe=0.9) + rep("2026-12-17", RB, 6))
    s = run(t)
    check(s[0]["obs_snow"] == "20.0" and s[0]["obs_pw"] == "" and s[0]["pw_counted"] == "False"
          and s[0]["water"] == "water also under-forecast",
          "one morning without plot water: no partial sum; the snow is still scored")
    jsetup(t, rows=",".join(JROW.strip().split(",")[:15]) + "\n", head=HEAD, reported=rep("2026-12-16", RB, 9, swe=0.5))
    (t / "obs/scores/snow_ledger.csv").unlink()
    s = run(t)
    check(s[0]["obs_pw"] == "0.5" and s[0]["pw_counted"] == "False" and "no call → 0.5" in card(t) and "### Water at the scored plot" not in card(t),
          "a row with no plot-water call still shows what fell, and is not scored on it")

with tempfile.TemporaryDirectory() as tmp:  # a snow ledger written before the plot-water columns
    t = pathlib.Path(tmp)
    setup(t, reported=rep("2026-12-16", "steamboat", 6))
    old_cols = sf.SNOW_LEDGER[:-2]
    old_row = "2026-12-14|STORM|2026-12-15|2026-12-16|system,0,2026-12-16T18:00+00:00,2026-12-14c,2026-12-14,STORM,steamboat,2026-12-16,2026-12-16,explicit,system,5.0,\"{\"\"2026-12-16\"\":5.0}\",\"{\"\"2026-12-16\"\":\"\"reported/report\"\"}\",,,first score\n"
    write(t / "obs/scores/snow_ledger.csv", ",".join(old_cols) + "\n" + old_row)
    s = run(t)
    text = (t / "obs/scores/snow_ledger.csv").read_text().splitlines()
    led = ledger(t)
    check(text[0] == ",".join(sf.SNOW_LEDGER) and text[1] == old_row.strip() and len(led) == 2 and led[1]["revision"] == "1"
          and led[1]["obs_snow"] == "6.0" and s[0]["obs_snow"] == "6.0",
          "an older ledger gains the new columns in its header only; its rows are untouched and new revisions line up")
    crlf = (",".join(old_cols) + "\r\n" + old_row.strip() + "\r\n").encode()
    (t / "obs/scores/snow_ledger.csv").write_bytes(crlf)
    sf.upgrade_header(t / "obs/scores/snow_ledger.csv", sf.SNOW_LEDGER)
    raw = (t / "obs/scores/snow_ledger.csv").read_bytes()
    check(raw == (",".join(sf.SNOW_LEDGER) + "\r\n" + old_row.strip() + "\r\n").encode(),
          "the header upgrade keeps the file's own line endings and every row byte for byte")

with tempfile.TemporaryDirectory() as tmp:  # a blind row is not the system's forecast (PR 10 review, Dec 15)
    t = pathlib.Path(tmp)
    early = "2026-12-01,CLN,2026-12-02,2026-12-02,0.10,0.05,0.20,1,low,system,t,,,,\n"  # logging began Dec 1
    blind = ROW.replace(",system,", ",blind,")
    days = {"2026-12-14": 0.0, "2026-12-15": 0.4, "2026-12-16": 0.3, "2026-12-17": 0.0}
    T18 = dt.datetime(2026, 12, 18, 18, tzinfo=dt.timezone.utc)

    def missed_list(rows):
        setup(t, rows=rows)
        write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", days))
        run(t, T18)
        return card(t).split("### Storms with no forecast logged")[1]

    check("STORM: 2026-12-15..2026-12-16" in missed_list(early + blind),
          "a storm only the blind forecaster called is listed as having no forecast logged")
    check("STORM" not in missed_list(early + ROW) and "- none" in missed_list(early + ROW),
          "the same storm with a system row is covered")
    check("STORM: 2026-12-15..2026-12-16" not in missed_list(blind),
          "blind rows alone don't start the logging clock: nothing is listed before the system's first row")

with tempfile.TemporaryDirectory() as tmp:  # water score unchanged by the snow columns
    a, b = pathlib.Path(tmp) / "a", pathlib.Path(tmp) / "b"
    setup(a, rows=ROW)
    setup(b, rows=",".join(ROW.strip().split(",")[:11]) + "\n", head=OLD_HEAD)
    run(a)
    run(b)
    wa = list(csv.DictReader((a / "obs/scores/scored.csv").open()))
    wb = list(csv.DictReader((b / "obs/scores/scored.csv").open()))
    la = (a / "obs/scores/ledger.csv").read_text()
    check(wa == wb and la == (b / "obs/scores/ledger.csv").read_text() and wa[0]["hit"] == "True",
          "water scores and the water ledger are identical with and without the snow columns")
    sf.load_reported = lambda _: (_ for _ in ()).throw(RuntimeError("boom"))
    (a / "obs/scores/ledger.csv").unlink()
    run(a)
    check((a / "obs/scores/ledger.csv").exists() and "No ranged snow forecasts" in card(a),
          "if the snow pass crashes, the water score is still written")

# ---------------------------------------------------------------- slices (Dec 17 2026; header "Slices")
def srow(key, site, ml, obs, frm, to=None, lead=1, issued="2026-12-17", hit=True, err=0.0, nbm_err=None):
    a = dt.date.fromisoformat(frm)
    return {"key": key, "site": site, "snow_ml": str(ml), "obs_snow": float(obs), "snow_from": a,
            "snow_to": dt.date.fromisoformat(to) if to else a, "lead": lead, "issued": issued, "hit": hit,
            "width": 4.0, "iscore": 4.0, "err": err, "nbm_err": nbm_err}


check(sf.in_amount_slice(srow("a", "STORM", 6, 0, "2026-12-20"), 6), "6\" slice: a most-likely call of exactly 6\" is in")
check(not sf.in_amount_slice(srow("a", "STORM", 5.9, 5.9, "2026-12-20"), 6), "6\" slice: 5.9\" called and 5.9\" reported is out")
check(sf.in_amount_slice(srow("a", "STORM", 2, 6, "2026-12-20"), 6), "6\" slice: reported only (6\" fell on a 2\" call) is in")
check(sf.in_amount_slice(srow("a", "STORM", 6.5, 0, "2026-12-20"), 6), "6\" slice: forecast only (6.5\" called, nothing fell) is in")
x = srow("a", "STORM", 3, 2, "2026-12-20")
x["snow_hi"] = "8"
check(not sf.in_amount_slice(x, 6), "6\" slice is on the most-likely value, not the top of the range")
check(sf.SLICE_WET == 3 and sf.SLICE_HUGE == 12 and sf.SLICE_BIG == 6, "the amount slices are 3\"+, 6\"+ and 12\"+")
check(sf.in_amount_slice(srow("a", "STORM", 3, 0, "2026-12-20"), sf.SLICE_WET) and sf.in_amount_slice(srow("a", "STORM", 0, 3, "2026-12-20"), sf.SLICE_WET)
      and not sf.in_amount_slice(srow("a", "STORM", 2.9, 2.9, "2026-12-20"), sf.SLICE_WET), "3\" slice: exactly 3\" either side is in, 2.9\" both is out")
check(sf.in_amount_slice(srow("a", "STORM", 12, 0, "2026-12-20"), sf.SLICE_HUGE) and sf.in_amount_slice(srow("a", "STORM", 0, 12, "2026-12-20"), sf.SLICE_HUGE)
      and not sf.in_amount_slice(srow("a", "STORM", 11.9, 11.9, "2026-12-20"), sf.SLICE_HUGE), "12\" slice: exactly 12\" either side is in, 11.9\" both is out")
check([sf.lead_slice(n) for n in range(10)] == [None, "lead 1", "lead 2-3", "lead 2-3", "lead 4-7", "lead 4-7", "lead 4-7",
                                                 "lead 4-7", None, None], "lead slices at their edges: 0 none, 1, 2-3, 4-7, 8+ none")
new, old = sf.slice_population([srow("a", "STORM", 6, 6, "2026-12-17", issued="2026-12-16"),
                                srow("b", "STORM", 6, 6, "2026-12-18", issued="2026-12-17")])
check([x["key"] for x in new] == ["b"] and [x["key"] for x in old] == ["a"],
      "rows issued Dec 16 are left out of the slices; Dec 17 is the first sliced issue date")
import backtest_score  # noqa: E402
check(sf.SLICE_REGION == backtest_score.REGION, "the slices' regions mirror backtest_score.REGION")
ids = sf.storm_ids([srow("s1", "STORM", 4, 5, "2026-12-20"), srow("s2", "CO070", 3, 2, "2026-12-21", lead=3),
                    srow("u1", "CLN", 4, 5, "2026-12-20"), srow("s3", "STORM", 2, 3, "2026-12-23"),
                    srow("dry", "CABTP", 0, 0, "2026-12-22"), srow("dust", "SCEC2", 2.9, 2.9, "2026-12-22"),
                    srow("w", "SMASS", 3, 0, "2026-12-24", "2026-12-25")])
check(ids["s1"] == ids["s2"] and ids["u1"] != ids["s1"] and ids["s3"] != ids["s1"] and "dry" not in ids and "dust" not in ids
      and ids["w"] == ids["s3"],
      "storms: consecutive 3\"+ mornings in one region are one storm, another region or a morning with no 3\"+ row (2.9\" both ways) "
      "starts a new one, rows under 3\" have none")


def slice_card(rows):
    return "\n".join(sf.slice_section(rows))


one = slice_card([srow("a", "STORM", 6, 7, "2026-12-20"), srow("b", "STORM", 6, 7, "2026-12-20", lead=3),
                  srow("c", "STORM", 0, 0, "2026-12-21"), srow("d", "CLN", 7, 2, "2026-12-20", hit=False),
                  srow("e", "CLN", 2, 6, "2026-12-26", lead=5), srow("f", "CLN", 3, 3, "2026-12-27", lead=8),
                  srow("g", "STORM", 2, 2, "2026-12-22"),
                  srow("old", "STORM", 9, 9, "2026-12-16", issued="2026-12-15")])
check("| Snow: forecast or reported 6\"+ | 4 | 3 | thin: counts only | — |" in one
      and "| Snow: forecast or reported 3\"+ | 5 | 3 |" in one, "6\"+ and 3\"+ slices count rows and independent storms; thin slices print no statistic")
check("| Snow 3\"+: lead 1 | 2 | 2 |" in one and "| Snow 3\"+: lead 2-3 | 1 | 1 |" in one and "| Snow 3\"+: lead 4-7 | 1 | 1 |" in one
      and "in no lead slice (lead 0 or 8+ days): 1" in one,
      "lead slices sit inside the 3\"+ slice (the dry and 2\" rows are in none), one storm counts once in each lead it was called at")
check("6\"+ slice membership: both 2, forecast only 1, reported only 1" in one, "6\"+ membership: both, forecast only, reported only")
check("1 such rows" in one, "the pre-Dec 17 row is counted as left out and is in no slice")


def slice_line(card_text, title):
    return next((ln for ln in card_text.splitlines() if ln.startswith(f"| {title} |")), "")


huge = slice_card([srow("a", "STORM", 12, 14, "2026-12-20"), srow("b", "STORM", 12, 3, "2026-12-21"),
                   srow("c", "CLN", 8, 12, "2026-12-20"), srow("d", "CLN", 11.9, 11.9, "2026-12-26")])
check(slice_line(huge, "Snow: forecast or reported 12\"+") == "| Snow: forecast or reported 12\"+ | 3 | 2 | description only (never graded) | — | — | — | — | — | — |"
      and "12\"+ slice membership: both 1, forecast only 1, reported only 1" in huge,
      "12\"+ slice: 12\" either side in, 11.9\" both out; rows, storms and membership only, no statistic")
many = [srow(f"r{i}", "STORM", 12, 12, (dt.date(2026, 12, 20) + dt.timedelta(2 * i)).isoformat()) for i in range(30)]
big_card = slice_card(many)
check("| Snow: forecast or reported 6\"+ | 30 | 30 | reading size |" in big_card
      and slice_line(big_card, "Snow: forecast or reported 12\"+") == "| Snow: forecast or reported 12\"+ | 30 | 30 | description only (never graded) | — | — | — | — | — | — |",
      "the 12\"+ slice never shows reading size or a statistic, even at 30 rows in 30 storms")
twenty = slice_card([srow(f"r{i}", "STORM", 6, 6, "2026-12-20") for i in range(20)])
check("| Snow: forecast or reported 6\"+ | 20 | 1 | description | 100% |" in twenty, "from 20 rows a slice prints statistics, marked description")
spread = [srow(f"r{i}", "STORM", 6, 6, (dt.date(2026, 12, 20) + dt.timedelta(2 * i)).isoformat()) for i in range(30)]
check("| Snow: forecast or reported 6\"+ | 30 | 30 | reading size |" in slice_card(spread), "30 rows in 30 storms is reading size")
check("| Snow: forecast or reported 6\"+ | 30 | 1 | description |" in slice_card([srow(f"r{i}", "STORM", 6, 6, "2026-12-20") for i in range(30)]),
      "30 rows in one storm stay a description")
check("No counted rows issued from 2026-12-17 yet." in slice_card([srow("old", "STORM", 9, 9, "2026-12-16", issued="2026-12-15")]),
      "only pre-Dec 17 rows: no slice is drawn")

# PR 51 review (Dec 17): equal absolute errors are a tie, never a row the NBM "won"; the selection note is printed
same = [srow(f"t{i}", "STORM", 6, 8, "2026-12-20", err=-2.0, nbm_err=2.0) for i in range(19)] + [srow("c", "STORM", 6, 7, "2026-12-20", err=-1.0, nbm_err=-2.0)]
check("(n=20, we're closer in 1, tied 19)" in slice_card(same), "us vs NBM: equal absolute errors are counted as tied, not as not-closer")
check("tied" not in slice_card([srow(f"n{i}", "STORM", 6, 7, "2026-12-20", err=-1.0, nbm_err=-2.0) for i in range(20)]),
      "us vs NBM: no tie count is printed when there is none")
check("selection can change its range hit" in twenty and "by construction" not in twenty,
      "the slices note says selection can change range hit, not that it must run under 80%")
doc = sf.__doc__[sf.__doc__.index("First reading (Dec 17 2026"):sf.__doc__.index("RRFS rows (Dec 16 2026")]
check("tested against 80%" not in doc and "Questions 1 to 5 are all DESCRIPTIONS" in doc and "89.6%" in doc
      and "tied and has no vote" in doc and "30+ rows with an NBM pair" in doc,
      "first-reading rule: no vote rate is tested against 80%, NBM ties cast no vote, question 3's minimum is on pairs")
check("FINDING" not in doc and "in our favour" not in doc and "binomial" not in doc and "tilt the vote either way" in doc
      and "scores under 80%" not in doc and "Selection can therefore change a slice's coverage" in doc,
      "first-reading rule: question 3 is a description in both directions, and selection can change coverage (PR 51, second review)")
look = " ".join(doc[doc.index("  Early looks (Dec 26 2026"):doc.index("  Questions, read in this order")].split())
check("Wed Feb 10 and Wed Mar 10 2027" in look and "DESCRIPTION only" in look and "Nothing changes because of a look" in look
      and "nothing changes because of them" in twenty and "30+ rows and 30+ independent storms" in twenty,
      "early looks: two dates, a description, nothing changes on them; the scorecard says so and keeps the first reading's minimum")
# the review's example: 5" falls, two equally skilled forecasts say 6" and 3". Ours at 6" is in the 6"+ slice and closer; ours at 3" is in no 6"+ slice
check(sf.in_amount_slice(srow("a", "STORM", 6, 5, "2026-12-20", err=1.0, nbm_err=-2.0), sf.SLICE_BIG)
      and not sf.in_amount_slice(srow("b", "STORM", 3, 5, "2026-12-20", err=-2.0, nbm_err=1.0), sf.SLICE_BIG),
      "selection can favour us in the NBM vote: the row we win is in the 6\"+ slice, its mirror is not")
check(abs(0.8 ** 3 + 3 * 0.8 ** 2 * 0.2 - 0.896) < 1e-9, "three independent 80% rows give a hit majority 89.6% of the time (the header's figure)")

with tempfile.TemporaryDirectory() as tmp:  # end to end: the scorecard shows the slices on the new population only
    t = pathlib.Path(tmp)
    sf.load_reported = LOAD_REPORTED
    rows = ("2026-12-16,STORM,2026-12-18,2026-12-18,0.30,0.15,0.55,7,medium,system,t,4,10,2026-12-19,2026-12-19\n"
            "2026-12-17,STORM,2026-12-18,2026-12-18,0.30,0.15,0.55,6,medium,system,t,4,9,2026-12-19,2026-12-19\n")
    setup(t, rows=rows, reported=rep("2026-12-19", "steamboat", 5))
    run(t, dt.datetime(2026, 12, 20, 18, tzinfo=dt.timezone.utc))
    c = card(t)
    check("| Snow: every row | 2 |" in c and "| Snow: forecast or reported 6\"+ | 1 | 1 | thin: counts only |" in c
          and "1 such rows" in c and "| Snow 3\"+: lead 1 | 0 | 0 |" in c and "| Snow 3\"+: lead 2-3 | 1 | 1 |" in c
          and "| Snow: forecast or reported 12\"+ | 0 | 0 | description only (never graded) |" in c
          and "Snow: lead 1 morning" not in c,
          "end to end: the Dec 16 row is in the all-rows table, not the slices; the old lead rows are gone")
    check("### Backtest beside the live card" in c and sf.BESIDE_PATH in c and "**live: our forecasts**" in c
          and "**backtest: the Blend (model only, not our call)**" in c
          and c.index("### Backtest beside the live card") > c.index("### Slices"),
          "the scorecard links the backtest beside the live slices, each side labelled by source")


# ---------------------------------------------------------------- same-day revisions (scorer header, Dec 22 2026)
def called(ml, lo, hi, source="system", water="0.30,0.15,0.55", start="2026-12-15", frm="2026-12-16", to="2026-12-16"):
    return f"2026-12-14,STORM,{start},2026-12-16,{water},{ml},medium,{source},t,{lo},{hi},{frm},{to}\n"


FIRST = called(5, 3, 8)
REV = called(9, 7, 12, water="0.80,0.60,1.00")   # both the snow and the water range miss
SIX = rep("2026-12-16", "steamboat", 6) + rep("2026-12-17", "steamboat", 1)


def revised(rows, reported=SIX, head=HEAD):
    with tempfile.TemporaryDirectory() as tmp_:
        t_ = pathlib.Path(tmp_)
        setup(t_, rows=rows, reported=reported, head=head)
        s_ = run(t_)
        with (t_ / "obs/scores/scored.csv").open() as f:
            return s_, card(t_), list(csv.DictReader(f)), ledger(t_)


def pair_cells(c_):
    """The revision table's one line, or None when the card has no such block."""
    if "### Same-day revisions" not in c_:
        return None
    return [x.strip() for x in c_.split("### Same-day revisions")[1].split("|---|\n")[1].split("\n")[0].strip("|").split("|")]


s, c, w, led = revised(FIRST + REV)
check("| Snow: every row | 1 | 100% |" in c and "| Snow: STORM (steamboat) | 1 | 100% |" in c
      and "| Snow: confidence medium | 1 |" in c, "a same-day pair counts once in snow, on the first row")
check("| All | 1 (1 storms) | 100% |" in c and "Rows logged: 2, 1 of them same-day revisions, not in the counts that follow; scored: 1;" in c,
      "and once in water")
check([x["counted"] for x in s] == ["True", "False"] and [x["same_day_revision"] for x in s] == ["False", "True"]
      and [x["same_day_revision"] for x in w] == ["False", "True"], "both score files keep the revision and mark it")
check("| Snow: storms (final call each) | 1 | 0% |" in c and "of those are scored: 0 of 1 in range" in c,
      "the storm's final call is still the latest row, snow and water")
check("1 of those are scored and counted (1 a same-day revision, counted in this line only)." in c
      and "counted in this line only" not in revised(FIRST)[1], "and the card says that final call is a revision")
check(s[0]["water"] == "" and s[1]["water"] == "water also over-forecast", "a revision's water note reads its own water call")
check(len(led) == 1, "one ledger row for the pair (the report is the same)")
check(pair_cells(c) == ["1", "1", "thin: counts only"] + ["—"] * 4, "one pair, one storm, counts only under SLICE_THIN")
check(pair_cells(revised(FIRST)[1]) is None and "same-day revisions" not in revised(FIRST)[1], "no revision, no block")

thin, sf.SLICE_THIN = sf.SLICE_THIN, 1
c = revised(FIRST + REV + called(6, 4, 9))[1]
check("| Snow: every row | 1 | 100% |" in c and pair_cells(c) == ["1", "1", "description", "1", "0", "0", "-1.0"]
      and "2 revised row(s) logged on 1 call(s)" in c, "a triple is one pair: the first row against the last revision")
check(pair_cells(revised(FIRST + REV)[1])[3:] == ["0", "1", "0", "+2.0"], "the first row closer: change above 0")
check(pair_cells(revised(FIRST + called(7, 4, 9))[1])[3:] == ["0", "0", "1", "+0.0"], "equal errors are a tie")
sf.SLICE_THIN = thin

c = revised(FIRST + called(9, 7, 12, start="2026-12-16"))[1]
check("| Snow: every row | 2 |" in c and "| All | 2 (1 storms) |" in c and pair_cells(c) is None,
      "a changed window is a separate, counted row")
check("| Snow: storms (final call each) | 1 | 0% |" in c and "counted in this line only" not in c,
      "whose storm's snow final call is the later line of the same day (9, not 5), end to end")
c = revised(FIRST + called(9, 5, 12, to="2026-12-17"))[1]
check("| Snow: every row | 2 |" in c and pair_cells(c) is None, "so are changed report mornings on the same window")
c = revised(FIRST + called(9, 7, 12, source="blind") + called(6, 4, 9, source="blind"))[1]
check("| Snow: every row | 1 | 100% |" in c and "| Snow: blind second forecaster | 1 | 0% |" in c
      and "| Blind second forecaster | 1 (" in c and pair_cells(c) is None,
      "sources never pair with each other; a blind revision is not counted either and gets no table")
c = revised(called("", 3, 8) + REV)[1]
check("No ranged snow forecasts scored yet." in c and pair_cells(c)[0] == "0" and "| All | 1 (1 storms) |" in c,
      "a first row with no snow number is not replaced by its revision")
c = revised(called(5, "", 8) + REV)[1]
check("No ranged snow forecasts scored yet." in c and pair_cells(c)[0] == "0", "nor one with half a range")
start0, sf.EXPERT_START = sf.EXPERT_START, dt.date(2026, 12, 1)
c = revised(FIRST + REV + called(5, "", "", source="linden", water=",,", start="2026-12-16"))[1]
SETH = called(8, "", "", source="linden", water=",,", start="2026-12-16")
check("n=1: 1.0 vs ours 1.0" in c and "(several: the last the morning update logged, else the first)" in c and "| Snow: every row | 1 | 100% |" in c,
      "an expert row pairs with our first row for the day, not the revision (5 - 6, not 9 - 6)")
check("n=1: 2.0 vs ours 1.0" in revised(FIRST + REV + called(6, 4, 9) + SETH)[1]
      and "n=1: 2.0 vs ours 1.0" in revised(FIRST + SETH + REV)[1],
      "with two revisions too, and wherever the expert row sits in the file")
check("n=1: 2.0 vs ours 1.0" in revised(FIRST + called(9, 7, 12, start="2026-12-16") + SETH)[1],
      "a second row with other start..end days but the same mornings: still the first")
c = revised(called("", 3, 8) + REV + SETH)[1]
check("no pairs" in c and "vs ours" not in c.split("(`linden`)")[1], "a first row with no snow number leaves the expert row unpaired")
c = revised(called("", 3, 8) + called(9, 7, 12, start="2026-12-16") + SETH)[1]
check("| Snow: every row | 1 |" in c and "vs ours" not in c.split("(`linden`)")[1],
      "also when the later row is a counted call of its own: no row stands in for the first")

# which row counts (Dec 26 2026): the last a /morning update logged, else the first; the overnight one is made before the posts and reports
BY = HEAD.strip() + ",method,writer\n"
by = lambda line, run_: f"{line.strip()},m1,opus-5.6/{run_}\n"   # noqa: E731
NIGHT, MORNING, EVENING = by(called(2, 1, 4, water="0.10,0.05,0.20"), "scan"), by(FIRST, "morning"), by(REV, "afternoon")   # 6" fell, 0.3" of water
SETH, GRID = by(SETH, "scan"), by(called(4, "", "", source="nws", water=",,", start="2026-12-16").replace(",t,", f",{sf.GRID_STEPS},"), "scan")
marks = lambda rows: [x["same_day_revision"] for x in rows]   # noqa: E731
said = lambda *rows: revised("".join(rows), head=BY)   # noqa: E731
s, c, w, led = said(NIGHT, GRID, MORNING, SETH, EVENING, by(called(1, 0, 3), "chat"))
ours = [x for x in s if x["source"] == "system"]
check(marks(ours) == marks(w) == ["True", "False", "True", "True"] and [x["counted"] for x in ours] == ["False", "True", "False", "False"]
      and "| Snow: every row | 1 | 100% |" in c and "| All | 1 (1 storms) | 100% |" in c, "overnight, morning, afternoon, chat: the morning row counts, in snow and in water")
check("n=1: 2.0 vs ours 1.0" in c.split("(`linden`)")[1] and "n=1: 2.0 vs ours 1.0" in c.split("(`nws`)")[1], "an expert row, and an nws row made overnight, pair with the morning row")
check(pair_cells(c)[0] == "1" and "2 revised row(s) logged on 1 call(s)" in c, "the pair is the morning row and the last one after it; the overnight row is no revision of it")
check(led and led[0]["writer"] == "opus-5.6/morning", "the ledger's labels are the counted row's, though the overnight row comes first")
s, c, _, _ = said(NIGHT, MORNING)
check(marks(s) == ["True", "False"] and pair_cells(c) is None, "overnight and morning only: nothing after the counted row, so no pair")
check(marks(said(NIGHT, by(REV, "morning"), MORNING)[0]) == ["True", "True", "False"], "two morning rows: the last")
s, c, _, _ = said(NIGHT, SETH, EVENING)
check(marks([x for x in s if x["source"] == "system"]) == ["False", "True"] and "n=1: 2.0 vs ours 4.0" in c, "a morning update that moved nothing logs no row: the overnight one counts and pairs")
check(marks(said(EVENING, by(FIRST, "chat"))[0]) == ["False", "True"], "no morning row: the first in the file, whoever wrote it")
s, c, _, _ = said(NIGHT, by(called(5, 3, 8, start="2026-12-16"), "morning"), SETH)
check("n=1: 2.0 vs ours 1.0" in c, "a morning row with other start..end days, the same mornings: still the one an expert row pairs with")
s, c, _, _ = said(NIGHT, by(called("", 3, 8), "morning"), SETH)
check("No ranged snow forecasts scored yet." in c and "vs ours" not in c.split("(`linden`)")[1], "a morning row with no snow number: no other row stands in for it")
check("| Snow: blind second forecaster | 1 | 100% |" in said(FIRST.strip() + ",m1,opus-5.6/scan\n", *(x.replace(",system,", ",blind,") for x in (NIGHT, MORNING)))[1], "blind rows: the same rule")
sf.EXPERT_START = start0
tie = [{"site": "X", "source": "system", "issued": "2026-12-14", "a": dt.date(2026, 12, 16), "b": dt.date(2026, 12, 16), "_i": i} for i in (4, 7)]
check(sf.final_calls(tie, "a", "b")[1][0]["_i"] == 7, "two rows issued the same day: the later line is the final call")

# ---------------------------------------------------------------- the water final call needs water (Dec 22 2026)
def water_finals(rows):
    """'N have a final call; K of those are scored: H of K in range' from the water section, as (N, K, H)."""
    c_ = revised(rows)[1]
    m_ = re.search(r"(\d+) have a final call \(the last row issued before the storm's first day that covers all of it and has "
                   r"all three water numbers\); (\d+) of those are scored: (\d+) of (\d+) in range", c_)
    assert m_ and m_.group(2) == m_.group(4), c_
    return tuple(int(x) for x in m_.groups()[:3]), c_


EARLY = FIRST.replace("2026-12-14,STORM", "2026-12-13,STORM")
got, c = water_finals(FIRST + called(9, 7, 12, water=",,"))
check(got == (1, 1, 1) and "| Snow: storms (final call each) | 1 | 0% |" in c,
      "a snow-only same-day revision: the storm keeps its water final call (1 of 1), and the revision is its snow final call")
check(water_finals(EARLY + called(9, 7, 12, water=",,"))[0] == (1, 1, 1), "so does a snow-only row on a later day")
for junk in ("0.80,x,1.00", "0.80,-1,1.00", "0.80,0.60,", "nan,0.60,1.00"):
    check(water_finals(EARLY + called(9, 7, 12, water=junk))[0] == (1, 1, 1), f"a later row with water {junk} is not the water final call")
check(water_finals(EARLY + REV)[0] == (1, 1, 0) and water_finals(FIRST + REV)[0] == (1, 1, 0),
      "a later row with all three numbers still is, though it misses")
check(water_finals(EARLY + REV + called(9, 7, 12, water=",,"))[0] == (1, 1, 0), "with a third, snow-only row: the last water number, not the first")
got, c = water_finals(called(5, 3, 8, water=",,") + called(9, 7, 12, water="x,0.60,1.00") + called(5, 3, 8, start="2026-12-16"))
check(got == (0, 0, 0) and "Storms: 1 " in c, "no usable row that covers the storm: no water final call, and a narrower water row doesn't step in")
check(water_finals(FIRST + called(9, 7, 12, water=",,").replace("2026-12-15,2026-12-16,", "2026-12-15,2026-12-17,"))[0] == (0, 0, 0),
      "a snow-only row with a longer window makes the storm longer, so the shorter water row no longer covers it (header)")
got, c = water_finals(FIRST + called("", "", "", water="0.80,0.60,1.00"))
check(got == (1, 1, 0) and "| Snow: storms (final call each) | 1 | 100% |" in c,
      "the mirror: a water-only later row is the water final call and leaves the snow final call alone")

c = revised(FIRST + REV, reported="")[1]
check(c.count("- 2026-12-14 STORM 2026-12-16..2026-12-16: no steamboat report") == 1, "a pair waits once")

# ---------------------------------------------------------------- the snow key has the report mornings (Dec 22 2026)
SNAP = "202612141200"


def frozen_file(t_):
    return t_ / "obs/scores/nbm_snow_frozen.json"


def with_nbm(t_, days):
    write(t_ / "main/live/briefs/2026-12-14.inputs.json", json.dumps({"nbm": {"snapshot": SNAP}}))
    write(t_ / f"flow/runs/nbm/{SNAP}.json", json.dumps({"sites": {"STORM": {
        "days": [{"morning": m, "snow_in": v} for m, v in days.items()]}}}))


SHIFTED = called(7, 5, 9, to="2026-12-17")   # the same window as FIRST, one more report morning
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, rows=FIRST + SHIFTED, reported=SIX)
    with_nbm(t, {"2026-12-16": 4.0, "2026-12-17": 2.0})
    sizes = []
    for _ in range(3):
        s = run(t)
        sizes.append(len(ledger(t)))
    check(sizes == [2, 2, 2], f"one window, two sets of report mornings: two ledger entries, and a rerun adds none ({sizes})")
    check([(e["key"], e["revision"], e["obs_snow"]) for e in ledger(t)]
          == [("2026-12-14|STORM|2026-12-15|2026-12-16|system|2026-12-16|2026-12-16", "0", "6.0"),
              ("2026-12-14|STORM|2026-12-15|2026-12-16|system|2026-12-16|2026-12-17", "0", "7.0")],
          "each is a first score under its own mornings")
    check([x["nbm_snow"] for x in s] == ["4.0", "6.0"] and len(json.loads(frozen_file(t).read_text())) == 2,
          "and each keeps its own frozen NBM snow")

with tempfile.TemporaryDirectory() as tmp:   # state written before the change: the key without the mornings
    t = pathlib.Path(tmp)
    setup(t, rows=FIRST, reported=SIX)
    with_nbm(t, {"2026-12-16": 4.0, "2026-12-17": 2.0})
    want = run(t)
    p, tail = t / "obs/scores/snow_ledger.csv", "|2026-12-16|2026-12-16"
    old_led = p.read_text().replace("|system" + tail, "|system")
    old_nbm = frozen_file(t).read_text().replace("|system" + tail, "|system")
    check(tail not in old_led + old_nbm, "the fixture is in the older form")
    p.write_text(old_led)
    frozen_file(t).write_text(old_nbm)
    (t / f"flow/runs/nbm/{SNAP}.json").unlink()   # gone after 7 days: the pair can only come from the stored value
    s = run(t)
    check(p.read_text() == old_led and frozen_file(t).read_text() == old_nbm and s == want,
          "older entries still match: ledger and frozen NBM unchanged byte for byte, the same score and NBM pair")
    more(t, rep("2026-12-16", "steamboat", 9, note="corrected"))
    run(t)
    led = ledger(t)
    check(p.read_text().startswith(old_led) and [(e["revision"], e["obs_snow"], e["nbm_snow"]) for e in led]
          == [("0", "6.0", "4.0"), ("1", "9.0", "4.0")], "a later correction continues the old entry's revisions")
    with_nbm(t, {"2026-12-16": 5.0, "2026-12-17": 2.0})
    write(t / "main/live/forecasts.csv", HEAD + FIRST + SHIFTED)
    s = run(t)
    fz = json.loads(frozen_file(t).read_text())
    check([x["nbm_snow"] for x in s] == ["4.0", "7.0"] and len(fz) == 2 and len(ledger(t)) == 3,
          "a second set of mornings beside an older entry freezes its own NBM and leaves the older value alone")


# ---------------------------------------------------------------- rows that can't be read (scorer header, Dec 22 2026)
GOOD = "2026-12-14,CLN,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
ALTA = SIX + rep("2026-12-16", "alta", 6)


def beside_good(row):
    """(snow rows, card, water rows) with one odd row ahead of a sound Alta row."""
    s_, c_, w_, _ = revised(row + GOOD, reported=ALTA)
    check(any(x["site"] == "CLN" and x["counted"] == "True" for x in s_), f"the sound row still scores beside {row.strip()[:60]}")
    return s_, c_, w_


s, c, w = beside_good(called(5, 3, 8, water=",,"))
check([x["site"] for x in s] == ["STORM", "CLN"] and s[0]["hit"] == "True" and s[0]["counted"] == "True" and not w,
      "blank water, whole snow call: no water score, snow scored and counted")
check("- 2026-12-14 STORM 2026-12-15..2026-12-16: no water score: water_ml blank, water_lo blank, water_hi blank" in c,
      "and it is listed unscorable with the reason")
for water, what in ((",0.15,0.55", "water_ml blank"), ("0.30,,0.55", "water_lo blank"), ("0.30,0.15,", "water_hi blank"),
                    ("abc,0.15,0.55", "water_ml 'abc' not an amount"), ("nan,0.15,0.55", "water_ml 'nan' not an amount"),
                    ("0.30,-1,0.55", "water_lo '-1' not an amount")):
    for source in ("system", "blind"):
        s, c, w = beside_good(called(5, 3, 8, water=water, source=source))
        check(f"no water score: {what}\n" in c and len(s) == 2 and "unscorable: 2." in c, f"{source}, {what}: listed, snow scored")
s, c, w, _ = revised(FIRST + called(9, 7, 12, water=",,"))
check([x["water_ml"] for x in w] == ["0.30"] and len(s) == 2 and "scored: 1; pending: 0; unscorable: 0." in c
      and "same-day revision, not counted: no water score: water_ml blank" in c,
      "a snow-only revision is named but stays out of the unscorable count")

for lo, hi, ml, what in (("abc", 8, 5, "snow_lo 'abc' not an amount"), (3, "", 5, "half a snow range"),
                         ("", 8, 5, "half a snow range"), (8, 3, 5, "snow_lo above snow_hi")):
    s, c, w = beside_good(called(ml, lo, hi))
    check("**Log check: 1 row(s)" in c and what in c and s[0]["counted"] == "False", f"{what}: shown, not counted, named at the top")
s, c, w = beside_good(called(5, 3, 8, frm="2026-13-16"))
check("snow_from..snow_to not two dates in order" in c and s[0]["counted"] == "False", "so is a report morning that isn't a date")
for ml, what in (("", "snow_ml blank"), ("abc", "snow_ml 'abc' not an amount")):
    s, c, w = beside_good(called(ml, 3, 8))
    check(f"no snow score: {what}\n" in c.split("### Snow unscorable")[1] and len(s) == 1, f"{what} with a range: listed under snow")
s, c, w = beside_good(called("", "", ""))
check("### Snow unscorable" not in c and "Log check" not in c, "a water-only row is not a fault")
check("Log check" not in revised(FIRST + GOOD, reported=ALTA)[1], "nor is a whole row")

for row, what in ((called(5, 3, 8, start="2026-12-55"), "start '2026-12-55' is not a date"),
                  (called(5, 3, 8, start="2026-12-17"), "start is after end"),
                  (called(5, 3, 8, start=""), "start '' is not a date"),
                  (FIRST.replace("2026-12-14,", "x,", 1), "issued 'x' is not a date"),
                  (FIRST.replace("STORM", ""), "site is blank"),
                  (called(5, 3, 8, source="nws", start="soon"), "start 'soon' is not a date"),
                  ("2026-12-14,STORM,2026-12-15\n", "end '' is not a date")):
    s, c, w = beside_good(row)
    check(what in c and len(s) == 1, f"{what}: named, nothing scored")

print("all checks passed")
