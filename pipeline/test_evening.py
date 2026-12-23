#!/usr/bin/env python3
"""Checks for the evening edition (Dec 23 2026; rule: score_forecasts.py header, "Evening edition"; missed-run check and start
gate: check_freshness.py). No network, no pytest: python3 pipeline/test_evening.py (exits 1 on the first failure).

Covers: nothing moves while the switch is unset; trial, slipped, midday, 5 am, late and already-reported rows kept out; each
edition its own tables, counts and NBM; one final call per storm, never an evening's revision, in one edition; missed evenings
listed; the late forecast apart; the 04:55 row; the alert and the gate on both sides of daylight time; the gate reading main, not the clone."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402
import check_freshness as cf  # noqa: E402
import formula_fit as ff  # noqa: E402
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
TRIAL = [line("2026-12-22", "2026-12-23", 6, "evening-trial"), line("2026-12-22", "2026-12-24", 6, "evening-trial", site=""),
         line("2026-12-22", "2026-12-23", 6, "evening-trial", source="system-day", water=",,")]
# the switch in most tests: Dec 24
PM = [line("2026-12-24", "2026-12-25", 9, "scan"), line("2026-12-24", "2026-12-25", 10, "evening"),
      line("2026-12-24", "2026-12-25", 11, "evening"), line("2026-12-24", "2026-12-26", 4, "evening", site="CLN"),
      line("2026-12-25", "2026-12-26", 4, "evening-late", site="CLN"), line("2026-12-25", "2026-12-27", 4, "evening"),
      line("2026-12-26", "2026-12-27", 2, "chat"), line("2026-12-27", "2026-12-28", 3, "evening"),
      line("2026-12-28", "2026-12-29", 3, "5am"), line("2026-12-25", "2026-12-25", 6, "evening", site="CLN")]
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n" + "".join(
    f"2026-12-{m},{r},6,reported,,,,2026-12-{m},,report,\n" for m in range(20, 31) for r in ("steamboat", "alta"))
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}], "CLN": [{"slug": "alta", "primary": True}]}})
WATER = {f"2026-12-{x}": 0.3 for x in range(18, 30)}
SNAP = json.dumps({"fetched": "x", "stations": {f"{s}1": {"site": s, "daily_water": WATER, "daily_depth": {}} for s in ("STORM", "CLN")}})


def nbm(v):
    return json.dumps({"sites": {s: {"days": [{"morning": f"2026-12-{m}", "snow_in": v, "water_in": .1} for m in range(20, 31)]} for s in ("STORM", "CLN")}})


# issue day -> (record written, NBM snapshot): Dec 24 on time, Dec 25 at 21:59 MT, Dec 27 at 22:00 MT, Dec 26 none
RECORDS = {"2026-12-22": ("2026-12-22T17:30:00Z", "202612221700"), "2026-12-23": ("2026-12-23T17:30:00Z", "202612221700"),
           "2026-12-24": ("2026-12-25T00:50:00Z", "202612230000"), "2026-12-25": ("2026-12-26T04:59:00Z", "202612230000"),
           "2026-12-27": ("2026-12-28T05:00:00Z", "202612230000")}


def at(iso):
    class Fake(REAL):
        @classmethod
        def now(cls, tz=None):
            return REAL.fromisoformat(iso).astimezone(tz)
    return Fake


def score(t, name, rows, start=None, now="2026-12-30T18:00:00+00:00", obs=None, records=RECORDS):
    """{file: text} of everything the scorer wrote."""
    m, o, f = t / name / "main", obs or t / name / "obs", t / name / "flow"
    write(m / "live/forecasts.csv", "# c\n" + "\n".join([HEAD] + rows) + "\n")
    write(m / "live/reported.csv", REP)
    write(m / "pipeline/obs.json", OBS_JSON)
    write(o / "daily/2026-12-30.json", SNAP)
    for k, (when, stem) in records.items():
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
    check("(opus-5.6/evening): an evening row from before the switch." in block, "the slip is named")
    check(block.count("/evening-trial): a trial-week row.") == 3 and "Trial week:" not in block and "|" not in block and not [f for f in mixed if "trial" in f],
          "a trial row that slips into the live log is listed, with no table, score or file of its own")

    # ---- on, from Dec 24
    on = score(t, "on", AM + TRIAL + PM, D(2026, 12, 24))
    card = on["latest/scorecard.md"]
    counted = {(x["issued"], x["site"], x["writer"].split("/")[1], x["snow_ml"]) for x in table(on) if x["counted"] == "True"}
    check(counted == {("2026-12-22", "STORM", "scan", "8"), ("2026-12-22", "CLN", "scan", "6"), ("2026-12-23", "STORM", "scan", "5"),
                      ("2026-12-24", "STORM", "evening", "10"), ("2026-12-24", "CLN", "evening", "4"), ("2026-12-25", "CLN", "evening-late", "4"),
                      ("2026-12-25", "STORM", "evening", "4")},
          "from the switch only the evening's own first rows count; a window repeated the next evening counts again")
    for who, why in (("2026-12-24 STORM 2026-12-25..2026-12-25 (opus-5.6/scan)", "not written by the evening run"),
                     ("2026-12-26 STORM 2026-12-27..2026-12-27 (opus-5.6/chat)", "not written by the evening run"),
                     ("2026-12-25 CLN 2026-12-25..2026-12-25 (opus-5.6/evening)", "its first report morning was already out that evening"),
                     ("2026-12-27 STORM 2026-12-28..2026-12-28 (opus-5.6/evening)", "issue record written 2026-12-27 22:00 MT"),
                     ("2026-12-28 STORM 2026-12-29..2026-12-29 (opus-5.6/5am)", "the 5 am check logs no forecast")):
        check(f"- not counted: {who}: {why}" in card, f"listed, not counted: {why}")
    check("Evenings so far: 6, with a graded write-up 2." in card and "no graded write-up: 2026-12-26 (no readable issue record" in card
          and "no graded write-up: 2026-12-27 (issue record written" in card and "write-up: 2026-12-30" not in card, "missed evenings are counted and listed, tonight's not yet")
    first, second = card.split("## Snow at the resort (primary score): morning edition")
    check("| Snow: every row | 4 |" in first and "| Snow: every row | 3 |" in second and "| Snow: every row | 7 |" not in card,
          "one snow table per edition, never one over both")
    check(first.count("| Snow: forecast or reported 6\"+ | 4 |") == 1 and "| Slice, morning edition | Rows |" in second and "| Slice | Rows | Ind" not in second,
          "slices restart at the switch")
    check([x["rows"] for x in rules_check.parse_slices(card)][0] == 4, "the monthly check reads the evening's slices")
    water = card[card.index("## Water at SNOTEL"):]
    check(water.index("### Water, evening edition") < water.index("### Water, morning edition") and water.count("| All | 4 (") == 1 and water.count("| All | 3 (") == 1 and "| All | 7 (" not in water, "water: one table per edition")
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
    score(t, "lm1", AM + [line("2026-12-24", "2026-12-25", 10, "scan")], obs=obs, records={**RECORDS, "2026-12-24": ("2026-12-24T17:30:00Z", "202612221700")})
    again = score(t, "lm2", AM + PM, D(2026, 12, 24), obs=obs)
    check([x["nbm_snow"] for x in table(again) if x["issued"] == "2026-12-24" and x["site"] == "STORM"] == ["5", "5"], "a value frozen that morning never stands in for the evening's")

    # ---- a late forecast: Dec 26 missed, made up on Dec 27 at 7:40 am; that evening's own (Dec 27, on time here) follows
    MISSED = [line("2026-12-27", "2026-12-28", 9, "evening-missed"), line("2026-12-27", "2026-12-28", 2, "evening-missed"),
              line("2026-12-27", "2026-12-28", 9, "evening-missed", source="system-day", water=",,"),
              line("2026-12-27", "2026-12-27", 9, "evening-missed", site="CLN"), line("2026-12-22", "2026-12-24", 9, "evening-missed", site="CLN"),
              line("2026-12-28", "2026-12-29", 9, "evening-missed"), line("2026-12-27", "", 9, "evening-missed")]
    RECS = {**RECORDS, "2026-12-27": ("2026-12-28T00:40:00Z", "202612230000")}
    LATE = {**RECS, "2026-12-27-missed": ("2026-12-27T14:40:00Z", "202612221700"), "2026-12-28-missed": ("2026-12-29T00:00:00Z", "202612221700")}
    plain = score(t, "plain", AM + PM, D(2026, 12, 24), records=RECS)
    late = score(t, "late", AM + PM[:6] + MISSED + PM[6:], D(2026, 12, 24), records=LATE)
    card = late["latest/scorecard.md"]
    a, b = card.index("### Late forecasts"), card.index("\n### Evening edition")
    was = plain["latest/scorecard.md"]
    drop = lambda s: [x for x in s.splitlines() if x.strip() and not x.startswith(("- not counted:", "- no graded write-up: 2026-12-26"))]   # noqa: E731
    check(drop(card[:a] + card[b:]) == drop(was) and all(late[f] == v for f, v in plain.items() if f != "latest/scorecard.md"),
          "late rows change no evening or morning line, final call, ledger or frozen value")
    check("| Late: every row | 1 | 1 | thin" in card[a:b] and "| Late: single morning | 1 | 1 | thin" in card[a:b] and "same-day revisions, not counted: 1; not scored: 1." in card[a:b],
          "they get their own lines, the first row of a window only")
    mine = table(late, "scores/scored_snow_missed.csv")
    check([(x["snow_ml"], x["nbm_snow"], x["lead"]) for x in mine if x["counted"] == "True"] == [("9", "1", "1"), ("9", "1", "1")],
          "held against the NBM in the late record, not that evening's")
    for who, why in (("2026-12-27 CLN 2026-12-27..2026-12-27", "its first report morning was that day's, already out or nearly all fallen"),
                     ("2026-12-22 CLN 2026-12-24..2026-12-24", "an evening row from before the switch"),
                     ("2026-12-28 STORM 2026-12-29..2026-12-29", "issue record written 2026-12-28 17:00 MT, not that day between 0:00 and 17:00")):
        check(f"- not counted: {who} (opus-5.6/evening-missed): {why}" in card, f"a late row listed, not counted: {why}")
    check("no graded write-up: 2026-12-26 (no readable issue record (live/briefs/2026-12-26.inputs.json)). A late forecast was written 2026-12-27, scored apart." in card,
          "the missed evening stays missed, with a note")
    check("no graded write-up: 2026-12-25" not in card and "written 2026-12-29" not in card, "and only that one")
    # a storm only the late forecast called: not "no forecast logged"
    wet = {**WATER, "2026-12-27": 0.0, "2026-12-29": 0.0}
    snap, SNAP = SNAP, json.dumps({"fetched": "x", "stations": {"STORM1": {"site": "STORM", "daily_water": {**wet, "2026-12-28": 0.6}, "daily_depth": {}}}})
    for rows, listed in (([], True), ([line("2026-12-27", "2026-12-28", 9, "evening-missed")], False)):
        got = score(t, f"cover{len(rows)}", [line("2026-12-22", "2026-12-23", 8, "scan")] + rows, D(2026, 12, 24), records=LATE)["latest/scorecard.md"]
        check(("- STORM: 2026-12-28..2026-12-28, 0.6" in got) is listed, "a storm only a late forecast called is not listed as never called")
    SNAP = snap

    # ---- final calls: one per storm, in one edition, and never an evening's second row
    def finals(name, *rows):
        """Final calls per edition, evening first: how many in snow, in water, and the snow one's error where there is one."""
        files = score(t, name, list(rows), D(2026, 12, 24))
        card = files["latest/scorecard.md"]
        n = [int(x) for x in re.findall(r"Snow: storms \(final call each\) \| (\d+)", card)]
        w = [int(x) for x in re.findall(r"(\d+) have a final call \(the last row", card)]
        err = re.findall(r"Snow: storms \(final call each\) \| 1 \|(?:[^|]*\|){3} ([\d.]+) \|", card)
        return n, w, err
    one = lambda ml, run="evening": line("2026-12-24", "2026-12-25", ml, run)   # noqa: E731
    morning = line("2026-12-22", "2026-12-23", 8, "scan")
    n, w, err = finals("rev", morning, one(10), one(7))
    check((n, w, err[0]) == ([1, 1], [1, 1], "4.0"), "an evening's later row for the same window is not the storm's final call: 10 against 6, not 7")
    n, w, err = finals("rev2", morning, one(10), one(7).replace("2026-12-24,STORM,2026-12-25,", "2026-12-24,STORM,2026-12-24,", 1))
    check((n, err[0]) == ([1, 1], "4.0"), "nor when only its water days differ")
    # 3" with no snow range, or no readable amount, then 10" the same evening: the 10" is a revision of a call that has no score
    bare = one(3).replace(",1.5,6,", ",,,", 1)
    check(bare != one(3), "the first row has no range")
    for name, first in (("norange", bare), ("badml", one(3).replace(",3,medium", ",3in,medium", 1)),
                        ("days", bare.replace("2026-12-24,STORM,2026-12-25,", "2026-12-24,STORM,2026-12-24,", 1))):
        n, w, err = finals(name, morning, first, one(10), line("2026-12-24", "2026-12-26", 4, "evening", site="CLN"))   # Alta's is the only one
        check(n == [1, 1], f"{name}: an evening's second row is no final call when its first can't be one")
    eve = [line("2026-12-24", "2026-12-26", 7, "evening"), line("2026-12-25", "2026-12-26", 3, "evening-late").replace(",1.5,6,", ",,,", 1),
           line("2026-12-25", "2026-12-26", 10, "evening-late")]
    n, w, err = finals("before", morning, *eve)
    check((n, err[0]) == ([1, 1], "1.0"), "the storm keeps the call from the evening before: 7 against 6")
    span = [line("2026-12-22", "2026-12-24", 8, "scan", b="2026-12-26"), line("2026-12-25", "2026-12-26", 4, "evening")]
    n, w, err = finals("span", *span, line("2026-12-25", "2026-12-28", 4, "evening"))
    check((n, w, err) == ([1, 1], [1, 1], ["2.0", "10.0"]), "a storm across the switch: one final call, the morning's, and no mid-storm one for the evening")
    n, w, err = finals("span2", line("2026-12-22", "2026-12-26", 8, "scan"), line("2026-12-24", "2026-12-26", 9, "evening"))
    check((n, w) == ([1, 0], [1, 0]), "called whole on both sides: the evening's last call only")

    # ---- the other readers of the log
    write(t / "copy/live/forecasts.csv", "\n".join([HEAD] + TRIAL[:1]) + "\n")
    check([(c["site"], c["ml"]) for c in bv.calls(bs.read_forecasts(t / "copy"), "2026-12-22")] == [("STORM", 6)],
          "the trial's own copy of the log draws its picture and prints its --issued lines from its rows")
    day = [line("2026-12-27", "2026-12-28", 9, "evening-missed"), line("2026-12-27", "2026-12-29", 5, "evening-missed", site="CLN")]
    for rows, want in ((day, [("STORM", 9), ("CLN", 5)]), (day + [line("2026-12-27", "2026-12-28", 3, "evening")], [("STORM", 3)])):
        write(t / "same/live/forecasts.csv", "\n".join([HEAD] + rows) + "\n")
        check([(c["site"], c["ml"]) for c in bv.calls(bs.read_forecasts(t / "same"), "2026-12-27")] == want,
              "a late forecast draws its own picture; once that evening has written, only the evening's calls show")
    main = t / "on/main"
    check([(c["site"], c["ml"]) for c in bv.calls(bs.read_forecasts(main), "2026-12-24")] == [("STORM", 11), ("CLN", 4)],
          "the brief's picture and check read the evening's rows as the day's own (no --afternoon)")
    sf.EVENING_START = D(2026, 12, 24)
    check((len(bs.load_live(main)), len(bs.load_live(main, True))) == (3, 4), "the band's live grade: one pool per edition")
    check(len(bs.load_live(t / "late/main", True)) == len(bs.load_live(t / "plain/main", True)) == 5, "and never a late forecast's row")
    write(t / "bare/live/forecasts.csv", "\n".join([HEAD, AM[0].replace(",4,16,", ",,,", 1), bare]) + "\n")
    check(ff.live_label() == "live, morning edition only (source system)" and [x[0] for x in ff.live_unranged(t / "bare")] == [1],
          "formula_fit's live pool says it is the morning edition's, and lists no evening row under it")
    sf.EVENING_START = None
    check(ff.live_label() == "live (source system)" and len(ff.live_unranged(t / "bare")) == 2, "and is named as before while the switch is unset")
    sf.EVENING_START = D(2026, 12, 24)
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
        check(f"GO, tier 3 (issued 2026-12-24 17:30, evening edition): headline STORM 6\": right (with in-day snow: 12\": right). 5 am check: {word}. Skied STORM, worth 4" in out
              and "after the cutoff" not in out and "superseded" not in out, f"the evening's call is graded, the 5 am check shown beside it: {word}")
    out = dlog(go, call("2026-12-25", "04:55", "STORM", "SKIP", "chat", "2026-12-25"))
    check("SKIP, tier 3 (issued 2026-12-25 04:55, evening edition)" in out, "a chat's 04:55 row is still judged by its time")
    out = dlog(call("2026-12-25", "04:55", "STORM", "GO", "5am", "2026-12-25"), call("2026-12-22", "17:30", "STORM", "WATCH", "scan", "2026-12-23"))
    check("- a 5 am check, never graded: 2026-12-25: Colorado GO STORM" in out and "after the cutoff" not in out, "a 5 am row with no evening call is named as one")
    check("WATCH, tier 3 (issued 2026-12-22 17:30, morning edition)" in out, "each call prints its edition")
    out = dlog(go, call("2026-12-25", "07:40", "CO070", "GO", "evening-missed", "2026-12-25"), did)
    check("GO, tier 3 (issued 2026-12-24 17:30, evening edition): headline STORM" in out and "### The 5 am pick" not in out
          and "- after the cutoff, not graded for 2026-12-25: Colorado GO CO070, 2026-12-25..2026-12-25, best day 2026-12-25, tier 3, issued 2026-12-25 07:40, late forecast." in out,
          "a late forecast's call after the cutoff is shown, not graded, and is no 5 am pick")
    out = dlog(go, call("2026-12-25", "00:40", "STORM", "SKIP", "evening-missed", "2026-12-25"))
    check("SKIP, tier 3 (issued 2026-12-25 00:40, late forecast)" in out, "one before the cutoff is the call that stood")
    out = dlog(go, call("2026-12-25", "05:10", "CO070", "GO", "5am", "2026-12-25"), call("2026-12-25", "05:40", "CLN", "GO", "chat", "2026-12-25").replace("Colorado", "Utah"),
               call("2026-12-25", "05:40", "SMASS", "GO", "chat", "2026-12-25"))
    check("GO STORM (Dec 24 17:30, evening) → GO CO070 (Dec 25 05:10, 5am)" in out and "→ GO SMASS" not in out, "after the switch only the 5 am check's row is the morning's pick")
    out = dlog(go, call("2026-12-24", "18:00", "STORM", "SKIP", "evening-trial", "2026-12-25"), start=None)
    check("GO, tier 3 (issued 2026-12-24 17:30)" in out and "an evening-trial row is not a call" in out and "5 am check" not in out and " edition)" not in out,
          "a trial call holds no day; off, no line names an edition")

# ---- the alert and the gate
utc = lambda s: REAL.fromisoformat(s + "+00:00")   # noqa: E731
mark = lambda day: f"# Overview\n\n## Overall ({day}, evening)\nSnow.\n\n## AI and regular European (2026-12-29, run x)\n"   # noqa: E731
late_mark = lambda day: mark(day).replace("evening", "missed")   # noqa: E731
sf.EVENING_START = None
check(cf.check_evening(None, utc("2026-12-30T04:40:00")) == ([], []), "alert: silent while the switch is unset")
sf.EVENING_START = D(2026, 12, 29)
check(cf.check_evening(None, utc("2026-12-29T16:40:00")) == ([], []), "alert: silent before the first evening is due")
for when, day, bad in (("2026-12-30T04:40:00", "2026-12-29", False), ("2026-12-30T04:40:00", "2026-12-28", True),   # 9:40 pm MST
                       ("2026-12-30T16:40:00", "2026-12-29", False), ("2026-12-30T16:40:00", "2026-12-28", True),
                       ("2027-07-02T04:40:00", "2027-07-01", False), ("2027-07-02T04:40:00", "2027-06-30", True),   # 10:40 pm MDT
                       ("2027-03-14T04:40:00", "2027-03-12", True), ("2027-03-15T04:40:00", "2027-03-14", False)):  # the clock change
    check(cf.check_evening(mark(day), utc(when))[1] == (["evening edition"] if bad else []), f"alert at {when}Z, newest {day}: {'fails' if bad else 'ok'}")
for when, day, bad in (("2026-12-30T16:40:00", "2026-12-30", False), ("2026-12-31T04:40:00", "2026-12-30", True), ("2026-12-31T16:40:00", "2026-12-30", True)):
    check(cf.check_evening(late_mark(day), utc(when))[1] == (["evening edition"] if bad else []), f"alert at {when}Z, late forecast {day}: {'fails' if bad else 'ok'}")
for text in (None, "# Overview\n\n## Overall (2026-12-29)\n", "## Overall (2026-12-29, afternoon)\n"):
    check(cf.check_evening(text, utc("2026-12-30T04:40:00"))[1] == ["evening edition"], "alert: an unreadable page or a morning heading is no evening")
for when, text, ok, word in (("2026-12-30T00:15:00", mark("2026-12-28"), True, "writer <model>/evening."),
                             ("2026-12-30T01:37:00", mark("2026-12-28"), True, "writer <model>/evening-late."),
                             ("2026-12-30T01:37:00", mark("2026-12-29"), False, "already written"),
                             ("2026-12-30T03:59:00", mark("2026-12-28"), True, "evening-late"),
                             ("2026-12-30T04:00:00", mark("2026-12-28"), True, "WORDS ONLY"),
                             ("2026-12-30T07:00:00", mark("2026-12-28"), True, "WRITE LATE: the evening of 2026-12-29 was missed. A full late forecast dated 2026-12-30, writer <model>/evening-missed, first report morning 2026-12-31"),   # midnight
                             ("2026-12-30T15:00:00", mark("2026-12-28"), True, "WRITE LATE"),                         # the PC woke at 8 am
                             ("2026-12-30T22:59:00", mark("2026-12-28"), True, "WRITE LATE"),                         # 3:59 pm
                             ("2026-12-30T23:00:00", mark("2026-12-28"), False, "tonight's is due at 17:00"),         # 4 pm
                             ("2026-12-30T15:00:00", mark("2026-12-29"), False, "no evening before it was missed"),
                             ("2026-12-29T15:00:00", mark("2026-12-27"), False, "no evening before it was missed"),   # the switch day's own morning
                             ("2026-12-30T17:07:00", late_mark("2026-12-30"), False, "late forecast for the evening of 2026-12-29 is already written"),
                             ("2026-12-31T00:15:00", late_mark("2026-12-30"), True, "writer <model>/evening."),       # that evening's own run
                             ("2026-12-31T15:00:00", late_mark("2026-12-30"), True, "WRITE LATE"),                    # missed again
                             ("2027-07-01T23:15:00", mark("2027-06-30"), True, "writer <model>/evening."),            # 17:15 MDT
                             ("2027-07-02T03:00:00", mark("2027-06-30"), True, "WORDS ONLY"),                         # 21:00 MDT
                             ("2026-12-30T00:15:00", None, False, "STOP: can't reach GitHub"),
                             ("2026-12-29T00:15:00", mark("2026-12-27"), False, "not switched on")):
    got = cf.evening_gate(text, utc(when))
    check(got[0] is ok and word in got[1], f"gate at {when}Z: {got[1][:60]}")
for when, problem, word in (("2026-12-30T04:20:00", None, "PUSH, all of it."), ("2026-12-30T05:30:00", None, "PUSH, all of it."),   # 9:20 and 10:30 pm
                            ("2026-12-30T04:20:00", "no readable issue record", "PUSH THE WORDS ONLY (no readable issue record)"),
                            ("2026-12-30T15:20:00", None, "PUSH, all of it."), ("2026-12-30T23:20:00", None, "PUSH, all of it."),   # a late forecast, 8:20 am and 4:20 pm
                            ("2026-12-30T15:20:00", "no readable issue record", "PUSH THE WORDS ONLY")):
    check(word in cf.evening_gate(mark("2026-12-28"), utc(when), problem)[1], f"push gate at {when}Z: {word}")
check("already written" in cf.evening_gate(mark("2026-12-29"), utc("2026-12-30T04:20:00"), None)[1], "push gate: another run's marker still stops it")

# ---- the gate as run: a clone that is behind answers from main, and one that can't reach it says STOP
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)   # noqa: E731
    git("init", "-q", "-b", "main", str(t / "hub"))
    for f in ("score_forecasts.py", "check_freshness.py"):
        write(t / "hub/pipeline" / f, re.sub(r"(?m)^EVENING_START = .*", "EVENING_START = None", (HERE / f).read_text(encoding="utf-8")))
    write(t / "hub/live/overview.md", mark("2026-12-28"))
    git("-C", str(t / "hub"), "add", "."), git("-C", str(t / "hub"), "commit", "-qm", "a")
    git("clone", "-q", str(t / "hub"), str(t / "pc"))
    keep = {k: getattr(cf, k) for k in ("EVENING_OPENS", "EVENING_ON_TIME", "EVENING_LATEST")}

    def gate(push=False, now="2026-12-30T00:15:00"):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = cf.evening_cmd(push, utc(now), t / "pc")
        return code, said.getvalue()
    sf.EVENING_START = D(2026, 12, 1)
    check(gate()[0] == 1 and "not switched on" in gate()[1], "the clone's own switch is not believed")
    for f, a, b in (("score_forecasts.py", "\nEVENING_START = None", "\nEVENING_START = dt.date(2026, 12, 29)"), ("check_freshness.py", "= 17, 18, 21", "= 17, 18, 20")):
        src = (t / "hub/pipeline" / f).read_text(encoding="utf-8")
        check(src.count(a) == 1, f"{f} has its evening line")
        write(t / "hub/pipeline" / f, src.replace(a, b))
    git("-C", str(t / "hub"), "commit", "-qam", "switch")
    sf.EVENING_START = None
    check(gate() == (0, "WRITE, all of it, writer <model>/evening.\n"), "a clone that hasn't pulled the switch still writes")
    check("WORDS ONLY" in gate(now="2026-12-30T03:30:00")[1], "and takes the hours from main")
    check("PUSH THE WORDS ONLY (no readable issue record" in gate(True, "2026-12-30T04:20:00")[1], "a push with no issue record: words only")
    write(t / "pc/live/briefs/2026-12-29.inputs.json", json.dumps({"issued_utc": "2026-12-30T04:15:00Z"}))
    check(gate(True, "2026-12-30T04:20:00") == (0, "PUSH, all of it.\n"), "started in time, finished after 9 pm: all of it, by the record")
    check("PUSH THE WORDS ONLY (no readable issue record (live/briefs/2026-12-30-missed.inputs.json))" in gate(True, "2026-12-30T15:20:00")[1], "a late push asks for the late record")
    write(t / "pc/live/briefs/2026-12-30-missed.inputs.json", json.dumps({"issued_utc": "2026-12-30T15:15:00Z"}))
    check(gate(True, "2026-12-30T15:20:00") == (0, "PUSH, all of it.\n"), "and finds it")
    write(t / "hub/pipeline/score_forecasts.py", "# no switch line\n")
    git("-C", str(t / "hub"), "commit", "-qam", "gone")
    check(gate()[0] == 1 and "not switched on" in gate()[1], "no switch line on main: off, not the clone's own")
    for bad in ('EVENING_START = date(2026, 12, 29)', 'EVENING_START = "2026-12-29"', "EVENING_START = dt.date(2026, 12,"):
        write(t / "hub/pipeline/score_forecasts.py", bad + "\n")
        git("-C", str(t / "hub"), "commit", "-qam", "bad")
        code, said = gate()
        check(code == 1 and said.startswith("STOP: main's EVENING_ lines can't be used (") and said.count("\n") == 1, f"a bad line on main is a STOP line, not a traceback: {bad}")
    (t / "hub").rename(t / "gone")
    check(gate()[0] == 1 and gate()[1].startswith("STOP: can't reach GitHub"), "no GitHub: STOP, though an older copy was fetched before")
    vars(cf).update(keep)
    sf.EVENING_START = None

# ---- the issue record: one a day, never replaced once committed
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    git = lambda *a: subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)   # noqa: E731
    git("init", "-q", "-b", "main")
    write(t / "pipeline/obs.json", OBS_JSON)
    write(t / "live/forecasts.csv", HEAD + "\n")
    rec, root = t / "live/briefs/2026-12-29.inputs.json", ir.ROOT

    def record(*flags):
        sys.argv = ["issue_record.py", "2026-12-29", *flags]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                ir.main()
            except SystemExit as e:
                return str(e.code)
    ir.ROOT = t
    write(rec, "{}")
    git("add", "pipeline", "live/forecasts.csv"), git("commit", "-qm", "a")
    check(record() is None and "issued_utc" in rec.read_text(), "a run may redo its own record before it commits")
    write(rec, "{}")
    git("add", "."), git("commit", "-qm", "Brief")
    write(rec, "{ }")   # changed on disk since: still the committed run's
    check((record() or "").startswith("STOP: live/briefs/2026-12-29.inputs.json is already committed") and rec.read_text() == "{ }",
          "a committed record is not replaced, by a trial run or any other")
    late = t / "live/briefs/2026-12-29-missed.inputs.json"
    check(record("--missed") is None and "issued_utc" in late.read_text() and rec.read_text() == "{ }", "a late forecast's record is its own file and leaves the day's alone")
    check(record("--replace") is None and "issued_utc" in rec.read_text(), "--replace is the way to do it on purpose")
    ir.ROOT = root
print("all evening edition checks passed")
