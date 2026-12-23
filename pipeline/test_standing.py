#!/usr/bin/env python3
"""Checks for the standing forecast (rule: score_forecasts.py header, "Standing forecast"; missed-run alert: check_freshness.py). No network, no
pytest: python3 pipeline/test_standing.py (exits 1 on the first failure).

Walks through, with the start set: a normal two-update day, a missed 10 am, a missed 5:15 pm, one finished at 7:20 pm, a 5 am change. Also: nothing moves
while the start is unset; slips; replaced, moved and overlapping windows; the cutoff's NBM; longer leads; pairs; old rows apart."""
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
import brief_visual as bv  # noqa: E402
import check_freshness as cf  # noqa: E402
import formula_fit as ff  # noqa: E402
import rules_check  # noqa: E402
import score_forecasts as sf  # noqa: E402

REAL, D, START = dt.datetime, dt.date, dt.date(2027, 1, 3)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


HEAD = ",".join(sf.FIELDS + sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"] + sf.VERSION_FIELDS)


def line(issued, run, a, ml, b=None, site="STORM", source="system", water="0.30,0.15,0.55", rng=True):
    """One log row: issued and mornings as days of January 2027 (0 = Dec 31)."""
    day = lambda n: (D(2026, 12, 31) + dt.timedelta(n)).isoformat()   # noqa: E731
    b = b or a
    lohi = f"{ml / 2:g},{ml * 2:g}" if rng else ","
    return f"{day(issued)},{site},{day(a)},{day(b)},{water},{ml},medium,{source},t,{lohi},{day(a)},{day(b)},,,,m9,opus-5.6/{run}"


SITES = ("STORM", "CLN")
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}], "CLN": [{"slug": "alta", "primary": True}]}})
DAYS = [(D(2026, 12, 25) + dt.timedelta(n)).isoformat() for n in range(40)]
SNAP = json.dumps({"fetched": "x", "stations": {f"{s}1": {"site": s, "daily_water": dict.fromkeys(DAYS, 0.3), "daily_depth": {}} for s in SITES}})
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n" + "".join(
    f"{m},{r},6,reported,,,,{m},,report,\n" for m in DAYS for r in ("steamboat", "alta"))
# NBM fetches (UTC, 17 and 50 past every hour is enough): the snow number says which run it was, day * 100 + hour, Jan 2 to 7
FETCHES = [dt.datetime(2027, 1, x, h, 50) for x in range(2, 8) for h in range(24)]


def nbm(t):
    hours = {"t0": f"{t - dt.timedelta(1):%Y-%m-%d}T00:00Z", "in": [0.01] * 288}
    return json.dumps({"sites": {s: {"days": [{"morning": m, "snow_in": t.day * 100 + t.hour, "water_in": .1} for m in DAYS], "hourly_water": hours} for s in SITES}})


def at(iso):
    class Fake(REAL):
        @classmethod
        def now(cls, tz=None):
            return REAL.fromisoformat(iso).astimezone(tz)
    return Fake


def score(t, name, rows, start=START, now="2027-01-20T18:00:00+00:00", obs=None, fetches=FETCHES, records=()):
    m, o, f = t / name / "main", obs or t / name / "obs", t / name / "flow"
    write(m / "live/forecasts.csv", "# c\n" + "\n".join([HEAD] + rows) + "\n")
    write(m / "live/reported.csv", REP)
    write(m / "pipeline/obs.json", OBS_JSON)
    write(o / "daily/2027-01-20.json", SNAP)
    for day, stem in records:
        write(m / f"live/briefs/{day}.inputs.json", json.dumps({"issued_utc": day + "T17:30:00Z", "nbm": {"snapshot": stem}}))
    (f / "runs/nbm").mkdir(parents=True, exist_ok=True)
    for x in fetches:
        write(f / f"runs/nbm/{x:%Y%m%d%H%M}.json", nbm(x))
    argv, sys.argv = sys.argv, ["score_forecasts.py", str(m), str(o), str(f)]
    sf.STANDING_START, sf.dt.datetime = start, at(now)
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            sf.main()
    finally:
        sf.dt.datetime, sf.STANDING_START, sys.argv = REAL, None, argv
    check("failed" not in said.getvalue(), f"{name}: the scorer ran clean {said.getvalue() if 'failed' in said.getvalue() else ''}")
    return {str(p.relative_to(o)): p.read_text(encoding="utf-8") for p in sorted(o.rglob("*")) if p.is_file()}


def view(files, series="7 pm"):
    """[(writer's run, first morning's day, our number, NBM's)] of one series."""
    return [(x["writer"].split("/")[1], int(x["snow_from"][-2:]), float(x["snow_ml"]), x["nbm_snow"] and float(x["nbm_snow"]))
            for x in csv.DictReader(io.StringIO(files["scores/scored_standing.csv"])) if x["series"] == series]


OLD = [line(-4, "scan", -2, 8, b=-1), line(-4, "afternoon", -2, 7, b=-1), line(2, "scan", 3, 5), line(2, "scan", 6, 9), line(2, "scan", 5, 3, site="CLN")]
SLIPS = [line(2, "am@10:12", 3, 6), line(2, "pm@17:31", 5, 6), line(2, "5am@05:12", 2, 6, water=",,")]
sf.STANDING_START = None

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    # ---- off
    base, mixed = score(t, "base", OLD, None), score(t, "slips", SLIPS[:1] + OLD + SLIPS[1:], None)
    card = mixed["latest/scorecard.md"]
    a, b = card.index("### Standing forecast"), card.index("\n## Water at SNOTEL")
    check((card[:a] + card[b:]).split() == base["latest/scorecard.md"].split() and all(mixed[f] == v for f, v in base.items() if f != "latest/scorecard.md"),
          "off: a stray am, pm or 5am row changes no other line and no file")
    check(card[a:b].count("- not scored, an update row dated before the start") == 2 and card[a:b].count("- not scored, the 5 am check gives no snow number") == 1 and "Standing forecast" not in base["latest/scorecard.md"], "off: they are listed; with none, no new word")
    check(score(t, "early", OLD, D(2027, 2, 1)) == base, "a start still ahead changes nothing")

    # ---- the walk-through: Steamboat's Jan 5 storm, start Jan 3; reported 6"
    first = line(3, "am@10:12", 5, 4)
    am, pm = line(4, "am@10:15", 5, 5), line(4, "pm@17:34", 5, 7)
    day = {k: score(t, k, OLD + v) for k, v in {
        "normal": [first, am, pm], "no_am": [first, pm], "no_pm": [first, am], "neither": [first],
        "late_pm": [first, am, line(4, "pm@19:20", 5, 7), line(4, "pm@19:20", 7, 3)],
        "five": [first, am, pm, line(5, "5am@05:14", 5, 9, water=",,"), line(5, "5am@05:14", 7, 9, water=",,")]}.items()}
    want = {"normal": ("pm@17:34", 7), "no_am": ("pm@17:34", 7), "no_pm": ("am@10:15", 5), "neither": ("am@10:12", 4), "late_pm": ("am@10:15", 5), "five": ("pm@17:34", 7)}
    for k, (who, ml) in want.items():
        check([x for x in view(day[k]) if x[1] == 5 and x[2] != 3] == [(who, 5, ml, 501)], f"{k}: {who} is graded, beside the NBM fetched last before 7 pm (Jan 5 01:50Z)")
    check([x[:3] for x in view(day["normal"], "11:30 am") if x[1] == 5 and x[2] != 3] == [("am@10:15", 5, 5)]
          and view(day["normal"], "11:30 am")[0][3] == 417, "11:30 am: that morning's number, beside the NBM of its own cutoff")
    check([x[:3] for x in view(day["no_am"], "11:30 am") if x[1] == 5 and x[2] != 3] == [("am@10:12", 5, 4)], "a missed 10 am: the day before's stands at 11:30")
    card = day["no_pm"]["latest/scorecard.md"]
    check("| 2027-01-04 10:15 am, 9 h old | STORM (steamboat)" in card and "2027-01-03 10:12 am, 33 h old" in day["neither"]["latest/scorecard.md"], "the standing row's age is printed")
    check("shown, not graded (after the cutoff): 2027-01-04 19:20:00 STORM reports 2027-01-05..2027-01-05: 7 (3.5-14); 5 stood." in day["late_pm"]["latest/scorecard.md"]
          and ("pm@19:20", 7, 3, 701) in view(day["late_pm"]), "7:20 pm: too late for tomorrow, shown; it stands for a later storm")
    five = day["five"]["latest/scorecard.md"]
    check(day["five"]["scores/scored_standing.csv"] == day["normal"]["scores/scored_standing.csv"] and five.count("- not scored, the 5 am check gives no snow number") == 2
          and "no water score" not in five, "a 5am row in the forecast log is listed, never scored, never what stands, not even for a later storm")
    check("| 11:30 am the day before | " in five and "| 5 am that morning" not in five, "one comparison: 11:30 am with 7 pm")
    card = day["normal"]["latest/scorecard.md"]
    new, old = card.split("## Snow at the resort (primary score): every row issued before 2027-01-03")
    check("| Snow: every storm | 3 |" in new and "final call each" not in new and "| Snow: every row | 4 |" in old and "| Slice | Rows | Ind" not in old, "one table each, never one over both")
    check(new.count("(no time)") == 2, "a row from before the start can stand, read as the end of its day")
    check([x["rows"] for x in rules_check.parse_slices(card)][0] == 3, "the monthly check reads the standing slices")
    check("| Snow: storms (final call each) | 2 |" in old, "two old storms; a storm that begins after the start day has no old final call")
    water = card[card.index("## Water at SNOTEL"):]
    check("| All | 3 (" in water and "| All | 4 (" in water and "| Lead" not in water[:water.index("### Water, every row")]
          and "vs NBM" in water[:water.index("### Water, every row")], "water: the same rows, their own NBM, the old table apart")

    # the baseline is frozen once, and only once its cutoff is an hour past
    obs, one = t / "freeze-obs", [first, am, pm]
    score(t, "f1", one, now="2027-01-05T02:30:00+00:00", obs=obs)
    check(not json.loads((obs / "scores/nbm_standing.json").read_text() or "{}").get("snow|STORM|2027-01-05|2027-01-05|202701050200"), "7:30 pm: not frozen yet")
    score(t, "f2", one, now="2027-01-05T13:05:00+00:00", obs=obs)
    check(view(score(t, "f3", one, obs=obs, fetches=()))[0][3] == 501, "frozen before the report is in, it outlives the flow branch's files")
    check(view(score(t, "f4", one, obs=obs, fetches=[x for x in FETCHES if x < REAL(2027, 1, 5, 1)]))[0][3] == 501, "and no other file on the branch replaces it")
    check(view(score(t, "stale", one, fetches=[x for x in FETCHES if x < REAL(2027, 1, 4, 13)]))[0][3] == "", "an NBM over 12 h old at the cutoff is no baseline")

    # ---- the rule itself
    def pick(rows, series="7 pm", start=START, usable=sf.has_snow):
        sf.STANDING_START = start
        parsed = list(csv.DictReader([HEAD] + rows))
        got = [(int(parsed[i]["snow_from"][-2:]), int(parsed[i]["snow_to"][-2:]), parsed[i]["snow_ml"]) for i in sf.standing(parsed, series, usable)]
        sf.STANDING_START = None
        return got
    check(pick([line(3, "am@10:00", 6, 4, b=8), line(4, "am@10:00", 5, 9, b=7)]) == [(5, 7, "9")], "a later row with a morning in common replaces the older whole")
    check(pick([line(3, "am@10:00", 6, 4), line(4, "am@10:00", 7, 9)]) == [(6, 6, "4"), (7, 7, "9")], "touching windows are two forecasts: a storm that moved needs a row for its old mornings")
    check(pick([line(3, "am@10:00", 5, 4, b=7), line(5, "am@10:00", 6, 9, b=7)]) == [(5, 7, "4")], "a mid-storm row is never graded: the storm has been counted")
    check(pick([line(3, "am@10:00", 5, 4), line(4, "pm@19:00", 5, 5), line(4, "chat@19:01", 5, 6)]) == [(5, 5, "5")], "7:00 pm counts, 7:01 does not, whoever writes")
    check(pick([line(4, "pm@17:30", 5, 5), line(4, "am@10:00", 5, 4)]) == [(5, 5, "5")], "the time decides, not the file order")
    check(pick([line(4, "pm", 5, 5), line(3, "am@25:00", 5, 4)]) == [(5, 5, "4")], "no time, or none that can be read: the end of that day, never earlier")
    check(pick([line(4, "am@10:00", 5, 5), line(4, "pm@17:30", 5, 3, rng=False)]) == [(5, 5, "3")], "a row without a range stands all the same")
    check("| Snow: every storm |" not in score(t, "norange", [line(4, "am@10:00", 5, 5), line(4, "pm@17:30", 5, 3, rng=False)])["latest/scorecard.md"], "and is not counted")
    check(pick([line(4, "am@10:00", 5, 5), line(4, "pm@17:30", 5, 3, water=",,")], usable=sf.has_water) == [(5, 5, "5")], "water: the last usable water number stands")
    check(pick([line(2, "scan", 3, 5), line(2, "scan", 4, 5)]) == [(4, 4, "5")], "the first graded cutoff is the start day's 7 pm")
    check(pick([line(3, "am@10:00", 9, 5), line(4, "am@10:00", 9, 7), line(8, "am@10:00", 9, 2)], "lead 4-7") == [(9, 9, "7")]
          and pick([line(3, "am@10:00", 9, 5), line(4, "am@10:00", 9, 7), line(8, "am@10:00", 9, 2)], "lead 2-3") == [(9, 9, "7")], "longer leads: what stood five and three evenings before")
    summer = [line(182, "pm@19:00", 183, 5)]   # Jul 1 2027: 7 pm MDT
    check(pick(summer) == [(2, 2, "5")] and f"{sf.cutoff(D(2027, 7, 2), '7 pm'):%H}" == "01", "the cutoff is a wall clock, daylight time included")
    far = score(t, "far", [line(3, "am@10:00", 9, 5), line(8, "am@10:00", 9, 1), line(8, "am@10:00", 9, 7, site="CLN")])["latest/scorecard.md"]
    check('| Snow 3"+: lead 1 | 2 | 2 |' in far and '| Snow 3"+: lead 2-3 | 1 | 1 |' in far and '| Snow 3"+: lead 4-7 | 1 | 1 |' in far, "each lead slice is its own series with its own storms")

    # ---- pairs, blind, single-morning, expert rows
    g = [{"site": "STORM", "snow_from": n, "snow_to": n, "snow_ml": "6", "err": 0.0, "counted": True} for n in range(21)]
    x = [{**y, "snow_ml": "8", "err": 2.0} if y["snow_from"] < 3 else y for y in g]
    check(sf.pair_line("x", x[:19], g) == "| x | 19 | 16 | 3 | thin: counts only | — | — | — | — | — | 2 |", "19 pairs: counts only")
    check(sf.pair_line("x", x[:20], g) == "| x | 20 | 17 | 3 | description | 0.3 | 0.0 | 0 | 3 | 0 | 1 |", "20 pairs: a description, closer counted on changed ones")
    extra = [line(4, "am@10:15", 5, 5, source="system-day", water=",,"), line(4, "pm@17:34", 5, 7, source="system-day", water=",,"),
             line(4, "am@10:15", 5, 4, source="opensnow", water=",,"), line(4, "blind@10:00", 5, 3, source="blind")]
    card = score(t, "extra", OLD + [first, am, pm] + extra, records=[("2027-01-04", "202701041650")])["latest/scorecard.md"]
    check("| Single morning: standing at 7 pm the evening before | 1 |" in card and "| Single morning: issued before 2027-01-03 | 0 |" in card, "single mornings: one a day, the standing one")
    check("n=1: 2.0 vs ours 1.0" in card and "n=1: 2.0 vs NBM 410.0" in card, "an expert row pairs with that day's first row, and the issue record's NBM")
    check("| Snow: blind second forecaster | 1 |" in card, "a blind row counts as before")

    # ---- the other readers of the log
    main = t / "normal/main"
    sf.STANDING_START = START
    check((len(bs.load_live(main)), len(bs.load_live(main, True))) == (4, 3), "the band and odds: the older rows and the standing forecasts, two pools")
    check(ff.live_label() == "live, issued before 2027-01-03 (source system)", "formula_fit says which rows it reads")
    sf.STANDING_START = None
    check(bv.is_pm({"writer": "opus-5.6/pm@17:34"}) and not bv.is_pm({"writer": "opus-5.6/am@10:12"}), "the picture knows the 5:15 pm update from the 10 am one")
    lt = lambda w: sf.label_text({"writer": w, "source": "system", "issued": "2027-01-04"}, "writer")   # noqa: E731
    check(lt("opus-5.6/pm@17:34") == "opus-5.6/pm" and "malformed" in lt("opus-5.6/pm@7:34"), "a label's time never splits a group")

    # ---- decision log
    DH = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"

    def call(day, clock, site, word, run, ski):
        return f"call,{day},{clock},Colorado,{site},,{ski},{ski},{ski if word == 'GO' else ''},{word},medium,3,m9,opus-5.6/{run},,,,\n"

    def dlog(*rows, start=START):
        sf.STANDING_START = start
        write(main / "live/decisions.csv", DH + "".join(rows))
        out = "\n".join(sf.decision_section(main, REAL(2027, 1, 12, 18, tzinfo=dt.timezone.utc)))
        sf.STANDING_START = None
        return out
    go = call("2027-01-04", "17:30", "STORM", "GO", "pm", "2027-01-05")
    for row, word in ((call("2027-01-05", "04:55", "STORM", "SKIP", "5am", "2027-01-05"), "cancelled"), (call("2027-01-05", "05:10", "STORM", "GO", "5am", "2027-01-05"), "kept"),
                      (call("2027-01-05", "04:55", "CO070", "GO", "5am", "2027-01-05"), "switched to CO070"),
                      (call("2027-01-05", "04:55", "STORM", "WATCH", "5am", "2027-01-05"), "GO to WATCH"), ("", "none logged")):
        out = dlog(go, row)
        check(f"GO, tier 3 (issued 2027-01-04 17:30): headline STORM 6\": right (with in-day snow: 12\": right). 5 am check: {word}." in out and "after the cutoff" not in out,
              f"the standing call is graded, the 5 am check shown beside it: {word}")
    check("SKIP, tier 3 (issued 2027-01-04 21:00)" in dlog(go, call("2027-01-04", "21:00", "STORM", "SKIP", "chat", "2027-01-05")), "the call's own cutoff is still 5 am, not 7 pm")
    check("- a 5 am check, never graded: 2027-01-05: Colorado GO STORM" in dlog(call("2027-01-05", "04:55", "STORM", "GO", "5am", "2027-01-05")), "a 5 am row with no call before it is named as one")
    out = dlog(call("2027-01-02", "10:00", "STORM", "GO", "scan", "2027-01-03"), call("2027-01-02", "17:30", "STORM", "SKIP", "pm", "2027-01-03"),
               call("2027-01-03", "05:10", "CO070", "GO", "5am", "2027-01-03"))
    check("SKIP, tier 3 (issued 2027-01-02 17:30): headline STORM 6\": wrong (with in-day snow: 12\": wrong). 5 am check: switched to CO070, SKIP to GO." in out,
          "before the start too, the last call before the cutoff is the graded one, whatever its label")

# ---- the alert
utc = lambda s: REAL.fromisoformat(s + "+00:00")   # noqa: E731
mark = lambda day, more="": f"# Overview\n\n## Overall ({day}{more})\nSnow.\n\n## AI and regular European (2027-01-09, run x)\n"   # noqa: E731
PMARK = ", afternoon"
check(cf.check_updates(None, utc("2027-01-05T04:40:00")) == ([], []), "alert: silent while the start is unset")
sf.STANDING_START = START
check(cf.check_updates(None, utc("2027-01-03T16:40:00")) == ([], []), "alert: silent before the first update is due")
for when, text, bad in (("2027-01-03T20:10:00", mark("2027-01-02", PMARK), True), ("2027-01-03T20:10:00", mark("2027-01-03"), False),           # 1:10 pm MST: the 10 am one
                        ("2027-01-04T04:40:00", mark("2027-01-03"), True), ("2027-01-04T04:40:00", mark("2027-01-03", PMARK), False),           # 9:40 pm: the 5:15 pm one
                        ("2027-01-04T16:40:00", mark("2027-01-03"), True), ("2027-01-04T16:40:00", mark("2027-01-03", PMARK), False),           # 9:40 am the next day
                        ("2027-07-02T04:40:00", mark("2027-07-01"), True), ("2027-07-02T04:40:00", mark("2027-07-01", PMARK), False),           # 10:40 pm MDT
                        ("2027-01-04T04:40:00", None, True), ("2027-01-04T04:40:00", "# Overview\n", True)):
    check(cf.check_updates(text, utc(when))[1] == (["written update"] if bad else []), f"alert at {when}Z: {'fails' if bad else 'ok'}")
check("none for 2027-01-03 5:15 pm; the newest is 2027-01-03 10 am" in cf.check_updates(mark("2027-01-03"), utc("2027-01-04T04:40:00"))[0][0], "it names the missing update")
sf.STANDING_START = None
print("standing forecast: all checks passed")
