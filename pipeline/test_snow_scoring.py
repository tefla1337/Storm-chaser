#!/usr/bin/env python3
"""Regression checks for the snow score (Dec 14 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_snow_scoring.py   (exits 1 on the first failure)

Covers: range hit and miss on resort reports, explicit report mornings, legacy rows never counted,
estimated mornings never scored, a missing morning waits then goes unscorable, corrections append a
revision and nothing else does, last reported row wins, per-storm counting, miss kind from the water
score, NBM snow only from the issued snapshot, and the water score unchanged by the snow columns."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402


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
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note\n"
OBS_JSON = json.dumps({"sites": [], "reports": {
    "STORM": [{"slug": "steamboat", "primary": True}, {"slug": "steamboat-mid", "compare": True}],
    "CLN": [{"slug": "alta", "primary": True}, {"slug": "snowbird", "primary": False}]}})
# Steamboat: water Tue-Wed, snow called for Wednesday morning's report only.
ROW = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
WATER = {"2026-12-15": 0.2, "2026-12-16": 0.1}


def snap(site, trip, days):
    return json.dumps({"fetched": "x", "stations": {trip: {"site": site, "daily_water": days, "daily_depth": {}}}})


class FakeNow(dt.datetime):
    at = dt.datetime(2026, 12, 17, 18, tzinfo=dt.timezone.utc)

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow  # the scorer reads the clock once per run


def run(t, when=None):
    FakeNow.at = when or dt.datetime(2026, 12, 17, 18, tzinfo=dt.timezone.utc)
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    p = t / "obs/scores/scored_snow.csv"
    with p.open() as f:
        return list(csv.DictReader(f))


def ledger(t):
    p = t / "obs/scores/snow_ledger.csv"
    return list(csv.DictReader(p.open())) if p.exists() else []


def setup(t, rows=ROW, reported="", head=HEAD):
    write(t / "main/live/forecasts.csv", head + rows)
    write(t / "main/live/reported.csv", "# comment\n" + REP_HEAD + reported)
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", WATER))


with tempfile.TemporaryDirectory() as tmp:  # hit, idempotence, correction
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-16,steamboat,6,reported,24,10,5:02am,2026-12-16,\n"
                       "2026-12-16,snowbird,99,reported,,,,2026-12-16,\n")
    s = run(t)
    check(len(s) == 1 and s[0]["obs_snow"] == "6.0" and s[0]["hit"] == "True" and s[0]["resort"] == "steamboat",
          "a 3-8 call for Wednesday's report hits on Steamboat's 6 (the primary resort, not another slug)")
    check(s[0]["err"] == "-1.0" and s[0]["width"] == "5.0" and s[0]["lead"] == "2", "error, width and lead in report mornings")
    run(t)
    run(t)
    check(len(ledger(t)) == 1, "three identical runs leave one snow ledger row")
    with (t / "main/live/reported.csv").open("a") as f:
        f.write("2026-12-16,steamboat,9,reported,24,10,7:40am,2026-12-17,corrected\n")
    s = run(t)
    led = ledger(t)
    check(s[0]["obs_snow"] == "9.0" and s[0]["hit"] == "False" and len(led) == 2 and led[1]["revision"] == "1"
          and led[0]["obs_snow"] == "6.0", "a corrected report (last row wins) appends revision 1 and keeps revision 0")
    check(s[0]["why"] == "density", "snow missed while water (0.30 in 0.15-0.55) hit: the miss is labelled density")
    card = (t / "obs/latest/scorecard.md").read_text()
    check(card.index("## Snow at the resort") < card.index("## Water at SNOTEL") and "| All |" in card
          and "| Snow: every row | 1 | 0% |" in card, "the scorecard leads with snow and keeps the water table")

with tempfile.TemporaryDirectory() as tmp:  # a stake logged beside the scored one
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-16,steamboat,6,reported,,,,2026-12-16,\n2026-12-16,steamboat-mid,1,reported,,,,2026-12-16,\n")
    s = run(t)
    check(s[0]["obs_snow"] == "6.0" and s[0]["hit"] == "True" and s[0]["other"] == "steamboat-mid 1 (far apart)",
          "the compare stake is shown beside the scored one and flagged when far apart, never scored")
    check(not sf.stakes_apart(6, 4) and not sf.stakes_apart(20, 15) and sf.stakes_apart(11, 5), "far apart = 4 in or more and a third of the larger")

with tempfile.TemporaryDirectory() as tmp:  # storm miss: water and snow both too low
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-16,steamboat,14,reported,,,,2026-12-16,\n")
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-15": 0.6, "2026-12-16": 0.5}))
    check(run(t)[0]["why"] == "storm", "snow and water both under-called: the miss is labelled storm")

with tempfile.TemporaryDirectory() as tmp:  # estimated and missing mornings
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-16,steamboat,6,estimated,,,,2026-12-16,\n")
    check(run(t) == [] and ledger(t) == [], "an OpenSnow-estimated morning is never scored")
    card = (t / "obs/latest/scorecard.md").read_text()
    check("Waiting on a resort report" in card and "estimated, not a resort report" in card, "it waits, with the reason shown")
    run(t, dt.datetime(2026, 12, 21, 18, tzinfo=dt.timezone.utc))
    check("### Snow unscorable" in (t / "obs/latest/scorecard.md").read_text(), "after the grace days it is listed unscorable")
    write(t / "main/live/reported.csv", REP_HEAD)
    check(run(t) == [], "no report at all: nothing scored, nothing invented")
    with (t / "main/live/reported.csv").open("a") as f:
        f.write("2026-12-16,steamboat,4,history,,,,2026-12-22,\n")
    s = run(t, dt.datetime(2026, 12, 22, 18, tzinfo=dt.timezone.utc))
    check(len(s) == 1 and s[0]["kinds"] == "history" and s[0]["hit"] == "True", "a late fill from the history panel scores and is marked history")

with tempfile.TemporaryDirectory() as tmp:  # multi-morning sum needs every morning
    t = pathlib.Path(tmp)
    row = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,9,low,system,t,5,14,2026-12-16,2026-12-17\n"
    setup(t, rows=row, reported="2026-12-16,steamboat,6,reported,,,,2026-12-16,\n")
    check(run(t) == [], "two report mornings, one in: not scored on a partial sum")
    with (t / "main/live/reported.csv").open("a") as f:
        f.write("2026-12-17,steamboat,2.5,reported,,,,2026-12-17,\n")
    check(run(t)[0]["obs_snow"] == "8.5", "both mornings in: the sum is scored")

with tempfile.TemporaryDirectory() as tmp:  # legacy rows
    t = pathlib.Path(tmp)
    legacy = "2026-12-13,STORM,2026-12-14,2026-12-15,0.30,0.15,0.55,5,medium,system,old\n"
    setup(t, rows=legacy, head=OLD_HEAD, reported="2026-12-15,steamboat,1,reported,,,,2026-12-15,\n"
                                                  "2026-12-16,steamboat,6,reported,,,,2026-12-16,\n")
    write(t / "obs/daily/2026-12-17.json", snap("STORM", "825:CO:SNTL", {"2026-12-14": 0.1, "2026-12-15": 0.2}))
    s = run(t)
    check(len(s) == 1 and s[0]["ranged"] == "False" and s[0]["hit"] == "" and s[0]["obs_snow"] == "7.0"
          and s[0]["window"] == "derived", "a row without snow columns is shown on the mornings after its water days")
    card = (t / "obs/latest/scorecard.md").read_text()
    check("No ranged snow forecasts scored yet." in card and "| legacy |" in card, "and never counted in a hit rate")

with tempfile.TemporaryDirectory() as tmp:  # per-storm counting
    t = pathlib.Path(tmp)
    rows = ("2026-12-12,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,12,low,system,t,9,16,2026-12-16,2026-12-16\n"
            "2026-12-13,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,10,low,system,t,7,14,2026-12-16,2026-12-16\n"
            "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
            "2026-12-14,CLN,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-17,2026-12-17\n")
    setup(t, rows=rows, reported="2026-12-16,steamboat,6,reported,,,,2026-12-16,\n2026-12-17,alta,2,reported,,,,2026-12-17,\n")
    s = run(t)
    card = (t / "obs/latest/scorecard.md").read_text()
    check(len(s) == 4 and "| Snow: storms (final call each) | 2 | 50% |" in card and "| Snow: every row | 4 | 25% |" in card,
          "three calls on one Steamboat morning are one storm, scored on the last call; Alta is another")
    groups = sf.storms_of([{"site": "A", "source": "system", "a": dt.date(2026, 1, d1), "b": dt.date(2026, 1, d2)}
                           for d1, d2 in ((1, 2), (2, 3), (5, 5))], "a", "b")
    check([len(g) for g in groups] == [2, 1], "overlapping windows merge into one storm; a gap starts a new one")

with tempfile.TemporaryDirectory() as tmp:  # NBM snow: issued snapshot only, every morning
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-16,steamboat,6,reported,,,,2026-12-16,\n")
    write(t / "main/live/briefs/2026-12-14.inputs.json", json.dumps({"nbm": {"snapshot": "202612141715"}}))
    days = [{"morning": "2026-12-16", "snow_in": 5.0, "water_in": 0.23}]
    write(t / "flow/runs/nbm/202612141715.json", json.dumps({"sites": {"STORM": {"days": days}}}))
    write(t / "flow/runs/nbm/202612150515.json", json.dumps({"sites": {"STORM": {"days": [{"morning": "2026-12-16", "snow_in": 9.0}]}}}))
    s = run(t)
    check(s[0]["nbm_snow"] == "5.0" and s[0]["nbm_err"] == "-1.0", "NBM snow comes from the snapshot the brief recorded, not a later one")
    check("vs NBM 1.0 (n=1" in (t / "obs/latest/scorecard.md").read_text(), "and is compared on the same report morning")
    (t / "flow/runs/nbm/202612141715.json").unlink()
    check(run(t)[0]["nbm_snow"] == "5.0", "the frozen NBM snow survives the snapshot being pruned")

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
    check((a / "obs/scores/ledger.csv").exists() and "No ranged snow forecasts" in (a / "obs/latest/scorecard.md").read_text(),
          "if the snow pass crashes, the water score is still written")

print("all checks passed")
