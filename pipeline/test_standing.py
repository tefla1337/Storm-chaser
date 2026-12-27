#!/usr/bin/env python3
"""Checks for the standing forecast (rule: score_forecasts.py header, "Standing forecast"; missed-run alert: check_freshness.py). No network, no
pytest: python3 pipeline/test_standing.py (exits 1 on the first failure).

Walks through, with the start set: a day of two updates and one of three, a missed overnight one, a missed afternoon, one finished at 7:20 pm, a 5 am change. Also: nothing moves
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
import app_data as ad  # noqa: E402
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


def score(t, name, rows, start=START, now="2027-01-20T18:00:00+00:00", obs=None, fetches=FETCHES, records=(), saved=()):
    m, o, f = t / name / "main", obs or t / name / "obs", t / name / "flow"
    write(m / "live/forecasts.csv", "# c\n" + "\n".join([HEAD] + rows) + "\n")
    write(m / "live/reported.csv", REP)
    write(m / "pipeline/obs.json", OBS_JSON)
    write(o / "daily/2027-01-20.json", SNAP)
    for day, stem in records:
        write(m / f"live/briefs/{day}.inputs.json", json.dumps({"issued_utc": day + "T17:30:00Z", "nbm": {"snapshot": stem}}))
    for stem, words, calls in saved:   # save_update.py's file: its name, the day of its words, {site: [(first, last, ml)]}
        write(m / f"live/updates/{stem}.json", json.dumps({"written": words, "issued": words, "calls": {
            k: [{"first": f"2027-01-{a:02d}", "last": f"2027-01-{b:02d}", "ml": float(ml)} for a, b, ml in v] for k, v in calls.items()}}))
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
SLIPS = [line(2, "am@05:12", 3, 6), line(2, "pm@17:31", 5, 6), line(2, "5am@05:12", 2, 6, water=",,")]
sf.STANDING_START = None

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    # ---- off
    base, mixed = score(t, "base", OLD, None), score(t, "slips", SLIPS[:1] + OLD + SLIPS[1:], None)
    card = mixed["latest/scorecard.md"]
    a, b = card.index("### Standing forecast"), card.index("\n## Water at SNOTEL")
    check((card[:a] + card[b:]).split() == base["latest/scorecard.md"].split() and all(mixed[f] == v for f, v in base.items() if f != "latest/scorecard.md"),
          "off: a stray am, pm or 5am row changes no other line and no file")
    check(card[a:b].count("- not scored, an update row dated before the start") == 2 and card[a:b].count("- not scored, the early check gives no snow number") == 1 and "Standing forecast" not in base["latest/scorecard.md"], "off: they are listed; with none, no new word")
    check(score(t, "early", OLD, D(2027, 2, 1)) == base, "a start still ahead changes nothing")

    # ---- short updates before the start (header, "Short updates")
    short = [line(2, "short@12:21", 3, 9), line(2, "short@16:41", 6, 2, b=7), line(2, "short@23:31", 3, 1)]     # the same window; another that shares a morning; at night, for tomorrow
    got = score(t, "short", OLD + short, None)
    kept = lambda f: [(x["site"], x["snow_from"], x["snow_ml"]) for x in csv.DictReader(io.StringIO(f["scores/scored_snow.csv"])) if x["counted"] == "True"]   # noqa: E731
    check(kept(got) == kept(base) and kept(base), "off: short rows change no counted row")
    check("a short update after 9 pm: that report was already falling" in got["latest/scorecard.md"], "off: the one of 11:31 pm for tomorrow is listed")
    rows = [dict(zip(HEAD.split(","), x.split(","))) for x in (short[0], line(2, "scan", 3, 5), line(2, "short@18:22", 9, 4))]
    check(sf.not_counted(rows) == {0} and sf.counted_rows(rows, sf.call_key)[sf.call_key(rows[0])] == 1, "a short row gives way to the overnight one, wherever it stands in the file; alone, it counts")

    # ---- the walk-through: Steamboat's Jan 5 storm, start Jan 3; reported 6"
    first = line(3, "am@05:12", 5, 4)
    am, pm = line(4, "am@05:15", 5, 5), line(4, "pm@17:34", 5, 7)
    day = {k: score(t, k, OLD + v) for k, v in {
        "normal": [first, am, pm], "no_am": [first, pm], "no_pm": [first, am], "neither": [first],
        "late_pm": [first, am, line(4, "pm@19:20", 5, 7), line(4, "pm@19:20", 7, 3)],
        "five": [first, am, pm, line(5, "5am@05:14", 5, 9, water=",,"), line(5, "5am@05:14", 7, 9, water=",,")]}.items()}
    want = {"normal": ("pm@17:34", 7), "no_am": ("pm@17:34", 7), "no_pm": ("am@05:15", 5), "neither": ("am@05:12", 4), "late_pm": ("am@05:15", 5), "five": ("pm@17:34", 7)}
    for k, (who, ml) in want.items():
        check([x for x in view(day[k]) if x[1] == 5 and x[2] != 3] == [(who, 5, ml, 501)], f"{k}: {who} is graded, beside the NBM fetched last before 7 pm (Jan 5 01:50Z)")
    check([x[:3] for x in view(day["normal"], "7 am") if x[1] == 5 and x[2] != 3] == [("am@05:15", 5, 5)]
          and view(day["normal"], "7 am")[0][3] == 413, "7 am: that morning's number, beside the NBM of its own cutoff")
    check([x[:3] for x in view(day["no_am"], "7 am") if x[1] == 5 and x[2] != 3] == [("am@05:12", 5, 4)], "a missed morning: the day before's stands at 7 am")
    card = day["no_pm"]["latest/scorecard.md"]
    check("| 2027-01-04 05:15 am, 14 h old | STORM (steamboat)" in card and "2027-01-03 05:12 am, 38 h old" in day["neither"]["latest/scorecard.md"], "the standing row's age is printed")
    check("- not graded: 2027-01-04 19:20:00 STORM 2027-01-05..2027-01-05: 7 (3.5-14): logged after the cutoff." in day["late_pm"]["latest/scorecard.md"]
          and ("pm@19:20", 7, 3, 701) in view(day["late_pm"]), "7:20 pm: too late for tomorrow, shown; it stands for a later storm")
    five = day["five"]["latest/scorecard.md"]
    check(day["five"]["scores/scored_standing.csv"] == day["normal"]["scores/scored_standing.csv"] and five.count("- not scored, the early check gives no snow number") == 2
          and "no water score" not in five, "a 5am row in the forecast log is listed, never scored, never what stands, not even for a later storm")
    check("| Pairs | Same number |" in five and "| 5 am that morning" not in five, "one comparison: the morning with 7 pm")
    card = day["normal"]["latest/scorecard.md"]
    new, old = card.split("## Snow at the resort (primary score): every row issued before 2027-01-03")
    check("| Snow: every storm | 3 |" in new and "final call each" not in new and "| Snow: every row | 4 |" in old and "| Slice | Rows | Ind" not in old, "one table each, never one over both")
    check(new.count("(no time)") == 2, "a row from before the start can stand, read as the end of its day")
    check([x["rows"] for x in rules_check.parse_slices(card)][0] == 3, "the monthly check reads the standing slices")
    check("| Snow: storms (final call each) | 2 |" in old, "two old storms; a storm that begins after the start day has no old final call")
    water = card[card.index("## Water at SNOTEL"):]
    check("| All | 3 (" in water and "| All | 4 (" in water and "| Lead" not in water[:water.index("### Water, every row")]
          and "vs NBM" in water[:water.index("### Water, every row")], "water: the same rows, their own NBM, the old table apart")

    # the morning update, between the two: a standing number like any other
    mid = line(4, "mid@10:05", 5, 6)
    three = {k: score(t, k, OLD + [first, am, mid] + v) for k, v in {"three": [pm], "three_no_pm": []}.items()}
    check([[x[:3] for x in view(three[k]) if x[1] == 5 and x[2] != 3] for k in three] == [[("pm@17:34", 5, 7)], [("mid@10:05", 5, 6)]]
          and "mid@" not in three["three"]["scores/scored_standing.csv"], "three updates: the afternoon's row over the morning's, and the morning's over the overnight one")
    stray = score(t, "stray_mid", [line(2, "mid@10:05", 3, 6)] + OLD, None)["latest/scorecard.md"]
    check(stray.count("- not scored, an update row dated before the start") == 1, "off: a stray mid row is a slip too")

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

    # ---- moved, resized, late: nothing drops without a line
    TABLE = lambda f: {(x["issued"][-2:] + " " + x["writer"].split("@")[1], int(x["snow_from"][-2:]), int(x["snow_to"][-2:])): x["what"]   # noqa: E731
                       for x in csv.DictReader(io.StringIO(f["scores/standing_rows.csv"])) if x["kind"] == "row"}
    late = [line(4, "pm@17:34", 6, 5, b=7), line(4, "pm@19:20", 5, 12, b=7)]
    check(pick(late) == [(6, 7, "5")], "a row late for its own first morning never takes an on-time row out")
    f = score(t, "latewide", late)
    check(TABLE(f) == {("04 17:34", 6, 7): "graded", ("04 19:20", 5, 7): "logged after the cutoff"}
          and "- STORM report 2027-01-05: no grade, though we gave a number; the newest was 2027-01-04 19:20:00" in f["latest/scorecard.md"], "and both are accounted for, with the morning that has no grade")
    moved = [line(4, "pm@17:34", 6, 9, b=7), line(5, "pm@17:34", 7, 9, b=8)]
    check(pick(moved) == [(6, 7, "9")], "a storm that moves with no row for the morning it left: the old number is graded")
    f = score(t, "moved", moved)
    check(TABLE(f)["05 17:34", 7, 8] == "shares a morning with a graded row, 2027-01-06..2027-01-07: 9 (4.5-18)" and "STORM report 2027-01-08: no grade, though we gave a number; the newest was 2027-01-05" in f["latest/scorecard.md"],
          "the new row is listed, and the morning only it covers")
    check(pick(moved + [line(5, "pm@17:34", 6, 0)]) == [(6, 6, "0"), (7, 8, "9")], 'with a 0" row for it, both are graded')
    check(pick([line(4, "pm@17:34", 6, 9, b=8), line(5, "pm@17:34", 7, 9, b=8)]) == [(6, 8, "9")], "shrunk from the front: the same")
    f = score(t, "shrunk", [line(4, "pm@17:34", 6, 9, b=8), line(5, "pm@17:34", 6, 4, b=7)])
    check(TABLE(f)["04 17:34", 6, 8] == "replaced by a newer row" and "STORM report 2027-01-08: no grade, though we gave a number; the newest was 2027-01-04" in f["latest/scorecard.md"], "shrunk from the end: the dropped morning is listed")
    grown = [line(5, "am@10:00", 6, 4, b=7), line(5, "pm@19:30", 6, 15, b=10)]
    check(pick(grown) == [(6, 7, "4")] and pick(grown + [line(5, "pm@19:30", 8, 9, b=10)]) == [(6, 7, "4"), (8, 10, "9")], "a storm that grows after its first cutoff: the added mornings are graded on their own row")
    check("STORM report 2027-01-10: no grade, though we gave a number; the newest was 2027-01-05" in score(t, "grown", grown)["latest/scorecard.md"], "and listed without one")
    f = score(t, "early6", [line(5, "am@10:00", 6, 4), line(5, "am@10:00", 9, 4)], now="2027-01-06T18:00:00+00:00")
    check(TABLE(f) == {("05 10:00", 6, 6): "graded", ("05 10:00", 9, 9): "waiting: its cutoff has not passed"} and "though we gave" not in f["latest/scorecard.md"], "a row ahead of its cutoff is waiting")

    f = score(t, "ahead", [line(4, "pm@19:20", 5, 4, b=9)], now="2027-01-05T18:00:00+00:00")["latest/scorecard.md"]
    check(f.count("though we gave a number") == 1 and "STORM report 2027-01-05:" in f, "a morning still ahead of its cutoff is not listed yet")

    # ---- short updates from the start on
    noon, dusk, night = line(4, "short@12:21", 5, 8), line(4, "short@16:41", 5, 9), line(4, "short@23:31", 5, 1)
    graded = lambda *rows: [x[:3] for x in view(score(t, "s", [am, *rows])) if x[2] != 3]   # noqa: E731
    check(graded(noon) == [("short@12:21", 5, 8)] and graded(pm, noon, dusk) == [("pm@17:34", 5, 7)] and graded(line(4, "pm@14:04", 5, 7), dusk) == [("short@16:41", 5, 9)],
          "a short update's number stands like any other: the newest by 7 pm")
    check(graded(night) == [("am@05:15", 5, 5)] and graded(line(4, "short@23:31", 6, 4)) == [("am@05:15", 5, 5), ("short@23:31", 6, 4)], "at 11:31 pm: never tomorrow's, but a later storm's")

    # ---- the second update, missed updates, typed times
    A, P = "2027-01-04-0515", "2027-01-04-1734"
    up = lambda stem, ml, words="2027-01-04", b=5: (stem, words, {"STORM": [(5, b, ml)]} if ml else {})   # noqa: E731

    def helped(name, rows, *saved):
        """(pairs, same number, first late, second late, no fair pair) of the scorecard's line for the Jan 5 storm."""
        card = score(t, name, rows, saved=saved)["latest/scorecard.md"]
        c = [x.strip() for x in card.split("| Pairs | Same number |")[1].split("\n")[2].split("|")[1:-1]]
        return tuple(map(int, (c[0], c[1], *c[-3:])))
    on, LATER = line(4, "pm@14:04", 5, 7), "2027-01-04-1405"             # the afternoon update on time
    check(helped("h1", [am, on]) == (1, 0, 0, 0, 0), "both on time, a new number: a pair")
    check(helped("h2", [am], up(A, 5), up(LATER, 5)) == (1, 1, 0, 0, 0), "the second ran and moved nothing: a pair with one number")
    check(helped("h13", [am], up(A, 5), up("2027-01-04-1316", 5)) == (1, 1, 0, 0, 0), "saved at 1:16 on, it is the second all the same")
    check(helped("h3", [am], up(A, 5)) == (0, 0, 0, 1, 0), "the second did not run: apart")
    check(helped("h4", [am, line(4, "pm@19:20", 5, 7)]) == (0, 0, 0, 1, 0), "the second ran late: apart")
    check(helped("h5", [first, line(4, "am@08:10", 5, 9), line(4, "pm@14:04", 5, 9)]) == (0, 0, 1, 0, 0), "the first at 8:10: apart, not credited to the second")
    check(helped("h6", [first, on]) == (0, 0, 1, 0, 0), "the first missing: apart")
    check(helped("h7", [am, line(4, "pm@14:04", 5, 7, b=6)]) == (0, 0, 0, 0, 1), "resized by the second: no fair pair")
    check(helped("h8", [line(4, "am@05:15", 5, 5, b=6), line(4, "pm@14:04", 6, 7)]) == (0, 0, 0, 0, 1), "moved by the second, the old number graded: no fair pair")
    check(helped("h9", [am, line(4, "pm@14:04", 5, 5), line(4, "chat@18:30", 5, 8)]) == (0, 0, 0, 0, 1), "changed by a chat: no fair pair")
    check(helped("h12", [am, line(4, "chat@06:10", 5, 8), on]) == (0, 0, 0, 0, 1), "a chat's number at 7 am is not the first update's: no fair pair")
    check(helped("h10", [line(4, "am@05:15", 9, 1, site="CLN"), on]) == (0, 0, 1, 0, 1), "new in the second: no fair pair (and Alta's Jan 9 storm, whose own day had no update)")
    check(helped("h11", [am], up(A, 5), up(LATER, 5, words="2027-01-03")) == (0, 0, 0, 1, 0), "an update saved with older words is not the second one")
    check(helped("h14", [am, line(4, "mid@10:05", 5, 6), on]) == (1, 0, 0, 0, 0), "the morning's row between them: still the overnight number against the afternoon's")
    check(helped("h15", [am, line(4, "mid@10:05", 5, 6)], up(LATER, 6)) == (0, 0, 0, 0, 1), "the morning's row graded: no fair pair")
    check(helped("h16", [line(4, "mid@10:05", 5, 5), on]) == (0, 0, 1, 0, 0), "a missed overnight one: the morning's row doesn't stand in for it")
    check(helped("h17", [line(4, "mid@10:05", 5, 5), on], up("2027-01-04-0405", 7, "2027-01-03")) == (0, 0, 1, 0, 0), "the early check's file, saved at 4:05 with the evening's words, is not the overnight update")
    check(helped("h18", [on], up("2027-01-04-0405", 7)) == (0, 0, 0, 0, 1), "with that day's words it is")
    card = score(t, "missed", [first, line(3, "pm@19:20", 5, 4), am], start=D(2027, 1, 4), now="2027-01-05T21:00:00+00:00", saved=[up("2027-01-05-1240", 5, "2027-01-05")])["latest/scorecard.md"]
    check("Updates missed or late: 4. Newest first: 2027-01-05 morning (late, 12:40); 2027-01-05 overnight (missed); 2027-01-04 afternoon (missed); 2027-01-04 morning (missed)." in card, "missed and late updates are listed, none from before the start or not yet due")
    G, bad = "- flagged, still graded: 2027-01-04 opus-5.6/pm@17:34 STORM", [am, pm]
    check(G not in score(t, "w1", bad, saved=[up(A, 5), up(P, 7)])["latest/scorecard.md"], "a graded number the update saved after it shows: no flag")
    check("7 (3.5-14): check the typed time: the update saved then shows 5." in score(t, "w2", bad, saved=[up(A, 5), up(P, 5)])["latest/scorecard.md"], "a row typed in later with an earlier time is flagged")
    check("the update saved then shows no such number." in score(t, "w3", bad, saved=[up(P, 0)])["latest/scorecard.md"]
          and "no update was saved within an hour of it." in score(t, "w4", bad, saved=[up("2027-01-04-1840", 7)])["latest/scorecard.md"], "so is one no update shows")

    # ---- a storm the app no longer shows; the list of everything
    def day_after_day(name, *updates, after=(), now="2027-01-20T18:00:00+00:00"):
        """The scorer's files after some updates, each (day, HH:MM, rows), saved a minute after its rows as save_update.py does: with what the app shows of
        the log then."""
        log, saved = [], []
        for n, clock, new in updates:
            log += new
            write(t / name / "app/live/forecasts.csv", "\n".join([HEAD] + log) + "\n")
            day = D(2026, 12, 31) + dt.timedelta(n)
            saved.append((f"{day}-{clock[:2]}{int(clock[3:]) + 1:02d}", day.isoformat(), ad.our_calls(t / name / "app", day)[1]))
        for stem, words, calls in saved:
            write(t / name / f"main/live/updates/{stem}.json", json.dumps({"written": words, "issued": words, "calls": calls}))
        f = score(t, name, log + list(after), start=D(2027, 1, 4), now=now)
        return f, {(int(x["snow_from"][-2:]), int(x["snow_to"][-2:]), x["snow_ml"]): x["flag"] for x in csv.DictReader(io.StringIO(f["scores/standing_rows.csv"]))
                   if x["what"] == "graded" and x["site"] == "STORM"}, saved[-1][2].get("STORM", [])
    other = lambda n, run: line(n, run, 12, 1, site="CLN")   # noqa: E731   the update ran and logged something else
    gone = 'graded on 9", no longer shown at 7 pm: the update saved 2027-01-05 17:35 has '
    zero = "A newer row starting 2027-01-06, logged by 7 pm on 2027-01-05, would have been graded instead, a 0\" one too"
    jan4 = (4, "17:34", [line(4, "pm@17:34", 6, 9, b=7)])
    f, flags, _ = day_after_day("gone", jan4, (5, "05:15", [other(5, "am@05:15")]), (5, "17:34", [other(5, "pm@17:34")]))
    check(flags == {(6, 7, "9"): gone + "nothing for these mornings. " + zero} and "- flagged, still graded: 2027-01-04 opus-5.6/pm@17:34 STORM 2027-01-06..2027-01-07: 9 (4.5-18): " + gone in f["latest/scorecard.md"],
          "a storm left out of the next day's updates: graded on its old number, flagged in the file and on the scorecard")
    _, flags, _ = day_after_day("kept", jan4, (5, "05:15", [line(5, "am@05:15", 6, 9, b=7)]), (5, "17:34", [other(5, "pm@17:34")]))
    check(flags == {(6, 7, "9"): ""}, "logged by the day's first update and left alone by the second: still shown, no flag")
    _, flags, _ = day_after_day("late_drop", jan4, (5, "05:15", [line(5, "am@05:15", 6, 9, b=7)]), (5, "19:20", [line(5, "pm@19:20", 7, 9, b=8)]))
    check(flags == {(6, 7, "9"): ""}, "dropped by an update after 7 pm: it was shown at 7, no flag")
    _, flags, _ = day_after_day("later", jan4, (5, "05:15", [line(5, "am@05:15", 6, 9, b=7)]), (5, "17:34", [line(5, "pm@17:34", 7, 9, b=8)]))
    check(flags == {(6, 7, "9"): gone + '2027-01-07..2027-01-08: 9". ' + zero}, "moved a day later with no row for the morning it left: flagged, with what is shown instead")
    _, flags, _ = day_after_day("later0", jan4, (5, "05:15", [line(5, "am@05:15", 6, 9, b=7)]), (5, "17:34", [line(5, "pm@17:34", 7, 9, b=8), line(5, "pm@17:34", 6, 0)]))
    check(flags == {(6, 6, "0"): "", (7, 8, "9"): ""}, 'the same with a 0" row: both graded, neither flagged')
    _, flags, _ = day_after_day("earlier", jan4, (4, "19:20", [line(4, "pm@19:20", 5, 12, b=6)]), (5, "17:34", [line(5, "pm@17:34", 5, 12, b=6)]))
    check(flags == {(6, 7, "9"): gone + '2027-01-05..2027-01-06: 12". ' + zero}, "moved earlier, too late for its new first morning: the old number, flagged")
    _, flags, _ = day_after_day("merged", (5, "17:34", [line(5, "pm@17:34", 6, 4, b=7), line(5, "pm@17:34", 9, 5, b=10)]), (6, "05:15", [line(6, "am@05:15", 6, 12, b=10)]),
                                (8, "17:34", [line(8, "pm@17:34", 6, 12, b=10)]))
    check(flags == {(6, 7, "4"): "", (9, 10, "5"): 'graded on 5", no longer shown at 7 pm: the update saved 2027-01-08 17:35 has 2027-01-06..2027-01-10: 12". '
                    'A newer row starting 2027-01-09, logged by 7 pm on 2027-01-08, would have been graded instead, a 0" one too'}, "merged into the storm before it: flagged")
    # the number shown is the number graded
    for who in ("pm@17:34", "chat@17:34"):
        _, flags, cards = day_after_day("grew-" + who[:2], (5, "05:15", [line(5, "am@05:15", 6, 9, b=7)]), (5, "17:34", [line(5, who, 6, 14, b=8)]))
        check([(c["last"], c["ml"]) for c in cards] == [("2027-01-08", 14)] and flags == {(6, 8, "14"): ""}, f"a storm that grew the same day ({who[:4]}): the app shows the new number, the graded one")
    f, flags, cards = day_after_day("added", (5, "17:34", [line(5, "pm@17:34", 6, 4, b=7)]), (6, "05:15", [line(6, "am@05:15", 6, 15, b=10), line(6, "am@05:15", 8, 9, b=10)]))
    check([(c["first"][-2:], c["last"][-2:], c["ml"], [(x["first"][-2:], x["last"][-2:], x["lo"], x["ml"], x["hi"]) for x in c.get("added", [])]) for c in cards] == [("06", "10", 15, [("08", "10", 4.5, 9, 18)])]
          and flags == {(6, 7, "4"): "", (8, 10, "9"): ""}, "added mornings: beside their storm in the app, graded on their own row, no flag")
    _, flags, cards = day_after_day("added-late", (5, "05:15", [line(5, "am@05:15", 6, 4, b=7)]), (5, "19:20", [line(5, "pm@19:20", 6, 15, b=10), line(5, "pm@19:20", 8, 9, b=10)]))
    check([len(c.get("added", [])) for c in cards] == [1] and flags == {(6, 7, "4"): "", (8, 10, "9"): ""}, "the same from an update after 7 pm the evening before")
    # what is left of a falling storm, logged by every update while it falls (header, "What is left of a storm")
    falls = [(5, "17:34", [line(5, "pm@17:34", 6, 10, b=9)]), (6, "10:15", [line(6, "mid@10:15", 7, 9, b=9)]), (6, "17:34", [line(6, "pm@17:34", 7, 8, b=9)]), (7, "10:15", [line(7, "mid@10:15", 8, 5, b=9)]),
             (7, "17:34", [line(7, "pm@17:34", 8, 6, b=9)]), (8, "10:15", [line(8, "mid@10:15", 9, 2)])]
    f, flags, cards = day_after_day("falls", *falls)
    check(flags == {(6, 9, "10"): ""} and view(f)[0][:3] == ("pm@17:34", 6, 10.0) and len(view(f)) == 1, "a storm's call stays graded, alone and unflagged, through five updates on what was left")
    what = TABLE(f)
    check(len(what) == 6 and all(v.startswith("shares a morning with a graded row") for k, v in what.items() if k[1] > 6) and "though we gave" not in f["latest/scorecard.md"], "each of the five is listed as that")
    check([(c["ml"], c["rest"]["first"][-2:], c["rest"]["last"][-2:], c["rest"]["ml"]) for c in cards] == [(10, "09", "09", 2)], "and the app shows the newest one on the storm's card")
    _, flags, cards = day_after_day("falls-grew", falls[0], (6, "10:15", [line(6, "mid@10:15", 7, 12, b=10), line(6, "mid@10:15", 10, 3)]))
    check(flags == {(6, 9, "10"): "", (10, 10, "3"): ""} and [len(c["added"]) for c in cards] == [1], "one that grew: the added morning on its own row is graded, and still shown")
    old = [line(1, "scan", 3, 10, b=5), line(2, "scan", 3, 11, b=5), line(3, "scan", 4, 6, b=5), line(3, "afternoon", 4, 7, b=5), line(4, "scan", 5, 3)]
    f = score(t, "falls-old", old, None)
    check("Storms: 1 (every issued row" in f["latest/scorecard.md"] and " 1 have a final call:" in f["latest/scorecard.md"] and "| Snow: storms (final call each) | 1 |" in f["latest/scorecard.md"]
          and "| Snow: every row | 4 |" in f["latest/scorecard.md"], "before the start: one storm, one final call; the later rows count under every row only, a same-day revision nowhere")
    _, _, cards = day_after_day("widened", (4, "05:15", [line(4, "am@05:15", 7, 9, b=8)]), (4, "17:34", [line(4, "pm@17:34", 6, 14, b=8)]))
    check([(c["ml"], "added" in c) for c in cards] == [(14, False)], "a number replaced before it was fixed is no added part")
    _, _, cards = day_after_day("widened-old", (3, "17:34", [line(3, "scan", 6, 9, b=7), line(3, "afternoon", 4, 14, b=7)]))
    check([(c["ml"], "added" in c) for c in cards] == [(14, False)], "nor before the start, when rows have no time")
    _, _, cards = day_after_day("tie", (4, "17:34", [line(4, "pm@17:34", 6, 9), line(4, "chat@17:34", 6, 5, b=7)]))
    check([c["ml"] for c in cards] == [5], "the same minute: file order, as in the grading")
    old = lambda name, *rows: day_after_day(name, (3, "18:10", list(rows)))[2]   # noqa: E731   rows with no time
    cards = old("evening-chat", line(3, "scan", 6, 9), line(3, "afternoon", 6, 12), line(3, "chat", 6, 5))
    check([c["ml"] for c in cards] == [5], "a chat's number with no time, logged below the afternoon row: the app shows it, the graded one")
    cards = old("evening-chat-wider", line(3, "scan", 6, 9), line(3, "afternoon", 6, 12), line(3, "chat", 6, 5, b=7))
    check([(c["last"][-2:], c["ml"]) for c in cards] == [("07", 5)], "the same when the chat added a morning")
    cards = old("evening-chat-other", line(3, "afternoon", 6, 12, site="CLN"), line(3, "scan", 6, 9, b=7), line(3, "chat", 7, 5))
    check([c["ml"] for c in cards] == [9], "an afternoon row of another resort says nothing about this one's chat")
    _, _, cards = day_after_day("backdated", (4, "17:34", [line(4, "pm@17:34", 6, 9), line(4, "am@05:15", 6, 5)]))
    check([c["ml"] for c in cards] == [9], "two rows for the same mornings: the later time, whatever the file order, as in the grading")
    _, flags, _ = day_after_day("chat-last", (5, "17:34", [line(5, "pm@17:34", 6, 9)]), after=[line(5, "chat@18:40", 6, 5)])
    check(flags == {(6, 6, "5"): "check the typed time: no update was saved within an hour of it"}, "a number logged after the last update before 7 pm was not dropped by it")
    _, flags, _ = day_after_day("before", (3, "17:34", [line(3, "afternoon", 5, 9)]), (4, "17:34", [other(4, "pm@17:34")]))
    check(list(flags) == [(5, 5, "9")] and 'graded on 9", no longer shown' in flags[5, 5, "9"], "a graded row from before the start is in the file too, with its flag")
    _, _, cards = day_after_day("trend", (4, "05:15", [line(4, "am@05:15", 6, 9)]), (4, "17:34", [line(4, "pm@17:34", 6, 14, b=7)]), (5, "05:15", [line(5, "am@05:15", 6, 4)]))
    check(cards[0]["change"] == {"by": -5, "since": ""} and len(cards[0]["trend"]) == 2, "a number given in the morning stays in the storm's trend, whatever replaced it that evening")
    # no list hides one
    many = [line(4 + n // 4, "am@19:30", 5 + n // 4, 5, site=("STORM", "CLN")[n % 2], b=5 + n // 4) for n in range(0, 44)]
    f = score(t, "many", many, start=D(2027, 1, 4))
    table = list(csv.DictReader(io.StringIO(f["scores/standing_rows.csv"])))
    left = [(x["site"], x["snow_from"]) for x in table if x["kind"] == "morning"]
    card = f["latest/scorecard.md"]
    check(len(set(left)) == len(left) == 22 and all(x["what"].startswith("no grade, though we gave a number; the newest was 2027-01-") for x in table if x["kind"] == "morning")
          and card.count("though we gave a number") == 20 and "- and 2 more like these, 22 in all: `scores/standing_rows.csv`." in card, "22 mornings with no grade: all in the file, 20 and the count on the scorecard")
    check(card.index("report 2027-01-15: no grade") < card.index("report 2027-01-07: no grade") and "report 2027-01-05: no grade" not in card, "the newest first, whatever the site")
    f = score(t, "manyflags", [line(4, "am@05:15", 5 + n, 5) for n in range(13)] + [line(4, "am@05:15", 5 + n, 5, site="CLN") for n in range(13)], start=D(2027, 1, 4))
    check(sum(1 for x in csv.DictReader(io.StringIO(f["scores/standing_rows.csv"])) if x["flag"]) == 26 and "- and 6 more like these, 26 in all" in f["latest/scorecard.md"], "26 flags: the same")

    # ---- moved away from NBM: the number the first update was written beside, whatever is graded
    MOVED = lambda f: [int(c) for c in f["latest/scorecard.md"].split("### Moved away from NBM")[1].split("| All, current NBM point |")[1].split("\n")[0].split("|")[:-1]]   # noqa: E731
    rec = [("2027-01-04", "202701041650")]                      # says 416"
    f = score(t, "nbm", [line(4, "am@05:15", 5, 416), line(4, "pm@17:34", 5, 7), line(4, "pm@17:34", 8, 7)], records=rec)
    check(MOVED(f)[:3] == [1, 1, 0] and f["latest/scorecard.md"].count("### Moved away from NBM") == 1, "moved away from NBM: the first update's row, beside the issue record's NBM; one table")
    check(MOVED(score(t, "nbm2", OLD + [am], records=rec + [("2027-01-02", "202701021650")]))[0] == 4, "it runs on over every issue date, before the start and after")

    # ---- pairs, blind, single-morning, expert rows
    g = [{"site": "STORM", "snow_ml": "6", "err": 0.0} for n in range(21)]
    x = [({**y, "snow_ml": "8", "err": 2.0} if n < 3 else y, y) for n, y in enumerate(g)]
    apart = dict(zip(sf.PAIR_GROUPS, (2, 1, 0)))
    check(sf.pair_line(x[:19], apart) == "| 19 | 16 | 3 | thin: counts only | — | — | — | — | — | 2 | 1 | 0 |", "19 pairs: counts only")
    check(sf.pair_line(x[:20], apart) == "| 20 | 17 | 3 | description | 0.3 | 0.0 | 0 | 3 | 0 | 2 | 1 | 0 |", "20 pairs: a description, closer counted on changed ones")
    extra = [line(4, "am@05:15", 5, 5, source="system-day", water=",,"), line(4, "pm@17:34", 5, 7, source="system-day", water=",,"),
             line(4, "am@05:15", 5, 4, source="opensnow", water=",,"), line(4, "blind@10:00", 5, 3, source="blind")]
    card = score(t, "extra", OLD + [first, am, pm] + extra, records=[("2027-01-04", "202701041650")])["latest/scorecard.md"]
    check("| Single morning: standing at 7 pm the evening before | 1 |" in card and "| Single morning: issued before 2027-01-03 | 0 |" in card, "single mornings: one a day, the standing one")
    check("n=1: 2.0 vs ours 1.0" in card and "n=1: 2.0 vs NBM 410.0" in card, "an expert row pairs with that day's first row, and the issue record's NBM")
    card = score(t, "extra_mid", OLD + [first, am, line(4, "mid@10:05", 5, 9), pm] + extra, records=[("2027-01-04", "202701041650")])["latest/scorecard.md"]
    check("n=1: 2.0 vs ours 1.0" in card, "from the start a /mid row is no /morning row: the day's first row still pairs")
    check("| Snow: blind second forecaster | 1 |" in card, "a blind row counts as before")

    # ---- the other readers of the log
    main = t / "normal/main"
    sf.STANDING_START = START
    check((len(bs.load_live(main)), len(bs.load_live(main, True))) == (4, 3), "the band and odds: the older rows and the standing forecasts, two pools")
    check(ff.live_label() == "live, issued before 2027-01-03 (source system)", "formula_fit says which rows it reads")
    sf.STANDING_START = None
    at = lambda clock, day="2027-01-04": sf.slot({"writer": f"opus-5.6/short@{clock}", "issued": day})   # noqa: E731
    check([at(x) for x in ("00:10", "12:21", "16:41", "23:31")] == ["+00:10", "mid+12:21", "pm+16:41", "pm+23:31"] and at("13:21", "2027-07-01") == "mid+13:21"
          and sorted(["pm", at("16:41"), "am", at("12:21"), "mid", at("18:22")]) == ["am", "mid", "mid+12:21", "pm", "pm+16:41", "pm+18:22"], "a short update's place: after the main one before it, an hour later in summer")
    check([sf.slot({"writer": f"opus-5.6/{w}"}) for w in ("scan", "morning", "afternoon", "am@05:12", "mid@10:05", "pm@17:34", "chat@18:00", "5am@04:10")]
          == ["am", "mid", "pm", "am", "mid", "pm", "am", "am"] and list(sf.SLOTS) == sorted(sf.SLOTS), "a row's update, before the start and from it; their order is their order as text")
    lt = lambda w: sf.label_text({"writer": w, "source": "system", "issued": "2027-01-04"}, "writer")   # noqa: E731
    check(lt("opus-5.6/short@16:41") == "opus-5.6/short", "a short update's label is known")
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
        check(f"GO, tier 3 (issued 2027-01-04 17:30): headline STORM 6\": right (with in-day snow: 12\": right). Early check: {word}." in out and "after the cutoff" not in out,
              f"the standing call is graded, the early check shown beside it: {word}")
    check("SKIP, tier 3 (issued 2027-01-04 21:00)" in dlog(go, call("2027-01-04", "21:00", "STORM", "SKIP", "chat", "2027-01-05")), "the call's own cutoff is still 5 am, not 7 pm")
    check("- an early check, never graded: 2027-01-05: Colorado GO STORM" in dlog(call("2027-01-05", "04:55", "STORM", "GO", "5am", "2027-01-05")), "a /5am row with no call before it is named as one")
    # a chat after the 4 am check becomes the graded call: the line says what the check did to the call before it
    chat = call("2027-01-05", "04:20", "CO070", "GO", "chat", "2027-01-05")
    for rows, word in (((go, call("2027-01-05", "03:50", "STORM", "GO", "5am", "2027-01-05"), chat), "kept"),
                       ((go, call("2027-01-05", "03:50", "CO070", "GO", "5am", "2027-01-05"), chat), "switched to CO070"),
                       ((call("2027-01-05", "03:50", "STORM", "GO", "5am", "2027-01-05"), chat), "GO STORM, no call stood")):
        check(f" Early check, before this call: {word}." in next(x for x in dlog(*rows).split("\n") if "(issued 2027-01-05 04:20)" in x), f"a chat after the check is graded, the check's own word stays true: {word}")
    check(" Early check: kept." in dlog(go, call("2027-01-05", "05:05", "CO070", "GO", "chat", "2027-01-05"), call("2027-01-05", "05:10", "STORM", "GO", "5am", "2027-01-05")),
          "a chat past the cutoff changes neither the graded call nor the check's word")
    out = dlog(call("2027-01-02", "10:00", "STORM", "GO", "scan", "2027-01-03"), call("2027-01-02", "17:30", "STORM", "SKIP", "pm", "2027-01-03"),
               call("2027-01-03", "05:10", "CO070", "GO", "5am", "2027-01-03"))
    check("SKIP, tier 3 (issued 2027-01-02 17:30): headline STORM 6\": wrong (with in-day snow: 12\": wrong). Early check: switched to CO070, SKIP to GO." in out,
          "before the start too, the last call before the cutoff is the graded one, whatever its label")

# ---- the alert
utc = lambda s: REAL.fromisoformat(s + "+00:00")   # noqa: E731
mark = lambda day, more="": f"# Overview\n\n## Overall ({day}{more})\nSnow.\n\n## AI and regular European (2027-01-09, run x)\n"   # noqa: E731
MMARK, PMARK = ", morning", ", afternoon"
check(sf.STANDING_START is None and cf.check_updates(None, utc("2026-12-25T13:59:00")) == ([], []), "alert: silent before the first update is due; it does not wait for the start")
for when, text, bad in (("2027-01-03T16:40:00", mark("2027-01-02", PMARK), True), ("2027-01-03T16:40:00", mark("2027-01-03"), False),           # 9:40 am MST: the overnight one
                        ("2027-01-03T20:10:00", mark("2027-01-03"), True), ("2027-01-03T20:10:00", mark("2027-01-03", MMARK), False),           # 1:10 pm: the morning one
                        ("2027-01-04T04:40:00", mark("2027-01-03", MMARK), True), ("2027-01-04T04:40:00", mark("2027-01-03", PMARK), False),    # 9:40 pm: the afternoon one
                        ("2027-01-04T13:59:00", mark("2027-01-03", MMARK), True), ("2027-01-04T13:59:00", mark("2027-01-03", PMARK), False),    # 6:59 am the next day
                        ("2027-07-02T04:40:00", mark("2027-07-01", MMARK), True), ("2027-07-02T04:40:00", mark("2027-07-01", PMARK), False),    # 10:40 pm MDT
                        ("2027-01-04T04:40:00", None, True), ("2027-01-04T04:40:00", "# Overview\n", True)):
    check(cf.check_updates(text, utc(when))[1] == (["written update"] if bad else []), f"alert at {when}Z: {'fails' if bad else 'ok'}")
for when, text, says in (("2027-01-04T04:40:00", mark("2027-01-03", MMARK), "none for 2027-01-03 afternoon; the newest is 2027-01-03 morning"),
                         ("2027-01-03T16:40:00", mark("2027-01-02", PMARK), "none for 2027-01-03 overnight; the newest is 2027-01-02 afternoon")):
    check(says in cf.check_updates(text, utc(when))[0][0], f"it names the missing update: {says}")
print("standing forecast: all checks passed")
