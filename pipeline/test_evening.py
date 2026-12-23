#!/usr/bin/env python3
"""Checks for the evening edition (Dec 23 2026; rule: score_forecasts.py header, "Evening edition"; missed-run check and start
gate: check_freshness.py). No network, no pytest: python3 pipeline/test_evening.py (exits 1 on the first failure).

Covers: nothing moves while the switch is unset; trial, slipped, midday, 5 am, late and second write-ups kept out; each edition
its own tables, counts, NBM and record; missed evenings listed; the 04:55 row; the alert and the gate on both sides of daylight time."""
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
import band_score as bs  # noqa: E402
import check_freshness as cf  # noqa: E402
import issue_record as ir  # noqa: E402
import rules_check  # noqa: E402
import score_forecasts as sf  # noqa: E402

REAL = dt.datetime
D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


HEAD = ",".join(sf.FIELDS + sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"] + sf.VERSION_FIELDS)


def line(issued, a, ml, run, b=None, site="STORM", source="system", water="0.30,0.15,0.55"):
    b = b or a
    return f"{issued},{site},{a},{b},{water},{ml},medium,{source},t,{ml / 2:g},{ml * 2:g},{a},{b},,,,m9,opus-5.6/{run}"


AM = [line("2026-12-22", "2026-12-23", 8, "scan"), line("2026-12-22", "2026-12-23", 7, "afternoon"),
      line("2026-12-22", "2026-12-24", 6, "scan", site="CLN"), line("2026-12-23", "2026-12-24", 5, "scan")]
TRIAL = [line("2026-12-22", "2026-12-23", 6, "evening-trial"), line("2026-12-22", "2026-12-24", 6, "evening-trial", site="CLN"),
         line("2026-12-22", "2026-12-23", 6, "evening-trial", source="system-day", water=",,")]
# the switch in most tests: Dec 24
PM = [line("2026-12-24", "2026-12-25", 9, "scan"), line("2026-12-24", "2026-12-25", 10, "evening"),
      line("2026-12-24", "2026-12-25", 11, "evening"), line("2026-12-24", "2026-12-26", 4, "evening", site="CLN"),
      line("2026-12-25", "2026-12-26", 4, "evening-late", site="CLN"), line("2026-12-25", "2026-12-27", 4, "evening"),
      line("2026-12-26", "2026-12-27", 2, "chat"), line("2026-12-27", "2026-12-28", 3, "evening"),
      line("2026-12-28", "2026-12-29", 3, "5am")]
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n" + "".join(
    f"2026-12-{m},{r},6,reported,,,,2026-12-{m},,report,\n" for m in range(20, 31) for r in ("steamboat", "alta"))
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}], "CLN": [{"slug": "alta", "primary": True}]}})
WATER = {f"2026-12-{x}": 0.3 for x in range(18, 30)}
SNAP = json.dumps({"fetched": "x", "stations": {f"{s}1": {"site": s, "daily_water": WATER, "daily_depth": {}} for s in ("STORM", "CLN")}})


def nbm(v):
    return json.dumps({"sites": {s: {"days": [{"morning": f"2026-12-{m}", "snow_in": v, "water_in": .1} for m in range(20, 31)]} for s in ("STORM", "CLN")}})


# record name -> (written, NBM snapshot): Dec 24 on time, Dec 25 late in daylight's sense (21:59 MT), Dec 27 at 22:00 MT, Dec 26 none
RECORDS = {"2026-12-22": ("2026-12-22T17:30:00Z", "202612221700"), "2026-12-22-evening": ("2026-12-23T01:00:00Z", "202612230000"),
           "2026-12-23": ("2026-12-23T17:30:00Z", "202612221700"), "2026-12-24": ("2026-12-24T17:30:00Z", "202612221700"),
           "2026-12-24-evening": ("2026-12-25T00:50:00Z", "202612230000"), "2026-12-25-evening": ("2026-12-26T04:59:00Z", "202612230000"),
           "2026-12-27-evening": ("2026-12-28T05:00:00Z", "202612230000")}


def at(iso):
    class Fake(REAL):
        @classmethod
        def now(cls, tz=None):
            return REAL.fromisoformat(iso).astimezone(tz)
    return Fake


def score(t, name, rows, start=None, now="2026-12-30T18:00:00+00:00", obs=None):
    """{file: text} of everything the scorer wrote."""
    m, o, f = t / name / "main", obs or t / name / "obs", t / name / "flow"
    write(m / "live/forecasts.csv", "# c\n" + "\n".join([HEAD] + rows) + "\n")
    write(m / "live/reported.csv", REP)
    write(m / "pipeline/obs.json", OBS_JSON)
    write(o / "daily/2026-12-30.json", SNAP)
    for k, (when, stem) in RECORDS.items():
        write(m / f"live/briefs/{k}.inputs.json", json.dumps({"issued_utc": when, "nbm": {"snapshot": stem}}))
    write(f / "runs/nbm/202612221700.json", nbm(1))
    write(f / "runs/nbm/202612230000.json", nbm(5))
    sys.argv = ["score_forecasts.py", str(m), str(o), str(f)]
    sf.EVENING_START, sf.dt.datetime = start, at(now)
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            sf.main()
    finally:
        sf.dt.datetime, sf.EVENING_START = REAL, None
    check("failed" not in said.getvalue(), f"{name}: the scorer ran clean {said.getvalue() if 'failed' in said.getvalue() else ''}")
    return {str(p.relative_to(o)): p.read_text(encoding="utf-8") for p in sorted(o.rglob("*")) if p.is_file()}


def table(files, name="scores/scored_snow.csv"):
    return list(csv.DictReader(io.StringIO(files[name])))


sf.EVENING_START = None   # whatever the repo has: each check sets its own

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    # ---- off
    base = score(t, "base", AM)
    check("vening" not in base["latest/scorecard.md"].replace("same-day", "") and not [f for f in base if "trial" in f], "off, no evening rows: no new word, no new file")
    mixed = score(t, "trial", TRIAL[:1] + AM + TRIAL[1:] + [line("2026-12-23", "2026-12-24", 9, "evening")])
    card = mixed["latest/scorecard.md"]
    a, b = card.index("### Evening edition"), card.index("\n## Water at SNOTEL")
    check((card[:a] + card[b:]).split() == base["latest/scorecard.md"].split() and all(mixed[f] == v for f, v in base.items() if f != "latest/scorecard.md"),
          "trial rows and an evening row from before the switch change no other line and no other file")
    block = card[a:b]
    check("(opus-5.6/evening): an evening row from before the switch." in block and "Rows logged: 3, usable 2; with a morning row for the same "
          "mornings 2, most likely changed in 1." in block, "the slip is named, and the trial's own counts are shown")
    check("| 2 | 2 | thin: counts only | — | — | — | — |" in block, "trial pairs: the first morning row, counts only under 20")
    got = {(x["site"], x["writer"]): x for x in table(mixed, "scores/scored_snow_trial.csv")}
    check(got["STORM", "opus-5.6/evening-trial"]["nbm_snow"] == "5" and {x["nbm_snow"] for x in table(mixed)} == {"1"},
          "same day, same window: the trial row has the evening's NBM and the morning row keeps its own")
    keep, sf.SLICE_THIN = sf.SLICE_THIN, 2
    many = score(t, "trialthick", AM + TRIAL)["latest/scorecard.md"]
    sf.SLICE_THIN = keep
    check("| 2 | 2 | description | 1 | 0 | 1 | -1.0 |" in many, "at the thin line: 8 against 6 for a 6\" report, the evening closer by 2; the other pair tied")
    late = dict(RECORDS)
    RECORDS["2026-12-22-evening"] = ("2026-12-23T05:30:00Z", "202612230000")
    check("usable 0" in score(t, "triallate", AM + TRIAL)["latest/scorecard.md"], "a trial written after 10 pm isn't compared")
    RECORDS.update(late)

    # ---- on, from Dec 24
    on = score(t, "on", AM + TRIAL + PM, D(2026, 12, 24))
    card = on["latest/scorecard.md"]
    counted = {(x["issued"], x["site"], x["writer"].split("/")[1], x["snow_ml"]) for x in table(on) if x["counted"] == "True"}
    check(counted == {("2026-12-22", "STORM", "scan", "8"), ("2026-12-22", "CLN", "scan", "6"), ("2026-12-23", "STORM", "scan", "5"),
                      ("2026-12-24", "STORM", "evening", "10"), ("2026-12-24", "CLN", "evening", "4"), ("2026-12-25", "CLN", "evening-late", "4")},
          "from the switch only the evening's first rows count; a window repeated the next evening counts again")
    for who, why in (("2026-12-24 STORM 2026-12-25..2026-12-25 (opus-5.6/scan)", "not written by the evening run"),
                     ("2026-12-26 STORM 2026-12-27..2026-12-27 (opus-5.6/chat)", "not written by the evening run"),
                     ("2026-12-25 STORM 2026-12-27..2026-12-27 (opus-5.6/evening)", "a second write-up that evening"),
                     ("2026-12-27 STORM 2026-12-28..2026-12-28 (opus-5.6/evening)", "issue record written 2026-12-27 22:00 MT"),
                     ("2026-12-28 STORM 2026-12-29..2026-12-29 (opus-5.6/5am)", "the 5 am check logs no forecast")):
        check(f"- not counted: {who}: {why}" in card, f"listed, not counted: {why}")
    check("Evenings so far: 6, with a graded write-up 2." in card and "no graded write-up: 2026-12-26 (no readable evening issue record" in card
          and "no graded write-up: 2026-12-27 (issue record written" in card and "write-up: 2026-12-30" not in card, "missed evenings are counted and listed, tonight's not yet")
    first, second = card.split("## Snow at the resort (primary score): morning edition")
    check("| Snow: every row | 3 |" in first and "| Snow: every row | 3 |" in second and "| Snow: every row | 6 |" not in card,
          "one snow table per edition, never one over both")
    check(first.count("| Snow: forecast or reported 6\"+ | 3 |") == 1 and "| Slice, morning edition | Rows |" in second and "| Slice | Rows | Ind" not in second,
          "slices restart at the switch")
    check([x["rows"] for x in rules_check.parse_slices(card)][0] == 3, "the monthly check reads the evening's slices")
    water = card[card.index("## Water at SNOTEL"):]
    check(water.index("### Water, evening edition") < water.index("### Water, morning edition") and water.count("| All | 3 (") == 2 and "| All | 6 (" not in water, "water: one table per edition")
    check("First closer" in second and "2 revised row" not in card and card.count("1 revised row(s) logged on 1 call(s)") == 2, "revisions: each edition's own")
    ev = [x for x in table(on) if x["issued"] >= "2026-12-24"]
    check({x["nbm_snow"] for x in ev} == {"5"} and all("|evening|" in k for k in json.loads(on["scores/nbm_snow_frozen.json"]) if k >= "2026-12-24"),
          "evening rows are held against that evening's NBM, under their own keys")
    early = score(t, "early", AM, D(2026, 12, 31))
    check(all(early[f] == v for f, v in base.items()), "merged ahead of its day, the switch changes nothing yet")
    empty = score(t, "empty", AM, D(2026, 12, 29))["latest/scorecard.md"]
    check(rules_check.parse_slices(empty) is None and "| Slice, morning edition |" in empty, "no evening row yet: the monthly check isn't handed the morning's slices")

    # the switch day's morning row was scored and frozen before the constant was merged: the evening's still gets its own NBM
    obs = t / "late-merge-obs"
    score(t, "lm1", AM + [line("2026-12-24", "2026-12-25", 10, "scan")], obs=obs)
    again = score(t, "lm2", AM + PM, D(2026, 12, 24), obs=obs)
    check([x["nbm_snow"] for x in table(again) if x["issued"] == "2026-12-24" and x["site"] == "STORM"] == ["5", "5"], "a value frozen that morning never stands in for the evening's")

    # ---- the other readers of the log
    main = t / "on/main"
    check(not [r for r in bs.read_forecasts(main) if sf.is_trial(r)], "no page, picture or --issued line sees a trial row")
    sf.EVENING_START = D(2026, 12, 24)
    check((len(bs.load_live(main)), len(bs.load_live(main, True))) == (3, 3), "the band's live grade: one pool per edition")
    calls = sf.system_day_calls([{**r, "source": "system"} for r in bs.read_forecasts(main) if sf.evening_era(r["issued"])])
    check(("STORM", "2026-12-24", "night-before") not in calls, "the same-day pairing can be handed one edition")

    # ---- decision log
    DH = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"

    def call(day, clock, site, word, run, ski, to=None):
        return f"call,{day},{clock},Colorado,{site},,{ski},{to or ski},{ski if word == 'GO' else ''},{word},medium,3,m9,opus-5.6/{run},,,,\n"

    def dlog(*rows, start=D(2026, 12, 24)):
        sf.EVENING_START = start
        write(main / "live/decisions.csv", DH + "".join(rows))
        card = sf.decision_section(main, REAL(2026, 12, 30, 18, tzinfo=dt.timezone.utc))
        return "\n".join(card)

    go = call("2026-12-24", "17:30", "STORM", "GO", "evening", "2026-12-25")
    did = "did,2026-12-26,10:00,Colorado,,,2026-12-25,2026-12-25,,,,,m9,opus-5.6/chat,skied,STORM,4,\n"
    for row, word in ((call("2026-12-25", "04:55", "STORM", "SKIP", "5am", "2026-12-25"), "cancelled"),
                      (call("2026-12-25", "05:10", "STORM", "GO", "5am", "2026-12-25"), "kept"),
                      (call("2026-12-25", "04:55", "CO070", "GO", "5am", "2026-12-25"), "switched to CO070"),
                      (call("2026-12-25", "04:55", "STORM", "WATCH", "5am", "2026-12-25"), "GO to WATCH"), ("", "none logged")):
        out = dlog(go, row, did)
        check(f"GO, tier 3 (issued 2026-12-24 17:30): headline STORM 6\": right (with in-day snow: 12\": right). 5 am check: {word}. Skied STORM, worth 4" in out
              and "after the cutoff" not in out and "superseded" not in out, f"the evening's call is graded, the 5 am check shown beside it: {word}")
    out = dlog(go, call("2026-12-25", "04:55", "STORM", "SKIP", "chat", "2026-12-25"))
    check("SKIP, tier 3 (issued 2026-12-25 04:55)" in out, "a chat's 04:55 row is still judged by its time")
    out = dlog(go, call("2026-12-24", "18:00", "STORM", "SKIP", "evening-trial", "2026-12-25"), start=None)
    check("GO, tier 3 (issued 2026-12-24 17:30)" in out and "an evening-trial row is not a call" in out and "5 am check" not in out, "a trial call holds no day")

# ---- the alert and the gate
utc = lambda s: REAL.fromisoformat(s + "+00:00")   # noqa: E731
mark = lambda day: f"# Overview\n\n## Overall ({day}, evening)\nSnow.\n\n## AI and regular European (2026-12-29, run x)\n"   # noqa: E731
sf.EVENING_START = None
check(cf.check_evening(None, utc("2026-12-30T04:40:00")) == ([], []), "alert: silent while the switch is unset")
sf.EVENING_START = D(2026, 12, 29)
check(cf.check_evening(None, utc("2026-12-29T16:40:00")) == ([], []), "alert: silent before the first evening is due")
for when, day, bad in (("2026-12-30T04:40:00", "2026-12-29", False), ("2026-12-30T04:40:00", "2026-12-28", True),   # 9:40 pm MST
                       ("2026-12-30T16:40:00", "2026-12-29", False), ("2026-12-30T16:40:00", "2026-12-28", True),
                       ("2027-07-02T04:40:00", "2027-07-01", False), ("2027-07-02T04:40:00", "2027-06-30", True),   # 10:40 pm MDT
                       ("2027-03-14T04:40:00", "2027-03-12", True), ("2027-03-15T04:40:00", "2027-03-14", False)):  # the clock change
    check(cf.check_evening(mark(day), utc(when))[1] == (["evening edition"] if bad else []), f"alert at {when}Z, newest {day}: {'fails' if bad else 'ok'}")
for text in (None, "# Overview\n\n## Overall (2026-12-29)\n", "## Overall (2026-12-29, afternoon)\n"):
    check(cf.check_evening(text, utc("2026-12-30T04:40:00"))[1] == ["evening edition"], "alert: an unreadable page or a morning heading is no evening")
for when, text, ok, word in (("2026-12-30T00:15:00", mark("2026-12-28"), True, "writer <model>/evening."),
                             ("2026-12-30T01:37:00", mark("2026-12-28"), True, "writer <model>/evening-late."),
                             ("2026-12-30T01:37:00", mark("2026-12-29"), False, "already written"),
                             ("2026-12-30T03:59:00", mark("2026-12-28"), True, "evening-late"),
                             ("2026-12-30T04:00:00", mark("2026-12-28"), True, "WORDS ONLY"),
                             ("2026-12-30T07:00:00", mark("2026-12-28"), False, "never written up the next day"),     # midnight
                             ("2026-12-30T15:00:00", mark("2026-12-28"), False, "never written up the next day"),     # the PC woke at 8 am
                             ("2027-07-01T23:15:00", mark("2027-06-30"), True, "writer <model>/evening."),            # 17:15 MDT
                             ("2027-07-02T03:00:00", mark("2027-06-30"), True, "WORDS ONLY"),                         # 21:00 MDT
                             ("2026-12-30T00:15:00", None, False, "could not read"),
                             ("2026-12-29T00:15:00", mark("2026-12-27"), False, "not switched on")):
    got = cf.evening_gate(text, utc(when))
    check(got[0] is ok and word in got[1], f"gate at {when}Z: {got[1][:60]}")
sf.EVENING_START = None

# ---- the evening's issue record is a file of its own, and the morning's is untouched
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    write(t / "pipeline/obs.json", json.dumps({"sites": []}))
    write(t / "live/forecasts.csv", HEAD + "\n" + AM[0] + "\n")
    write(t / "live/briefs/2026-12-22.inputs.json", "the morning's")
    ir.ROOT, ir.git, sys.argv = t, lambda *a: "", ["issue_record.py", "--evening", "2026-12-22"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        ir.main()
    new = json.loads((t / "live/briefs/2026-12-22-evening.inputs.json").read_text())
    check(new["date"] == "2026-12-22" and len(new["rows"]) == 1 and (t / "live/briefs/2026-12-22.inputs.json").read_text() == "the morning's",
          "issue_record.py --evening writes its own file and leaves the morning's alone")
print("all evening edition checks passed")
