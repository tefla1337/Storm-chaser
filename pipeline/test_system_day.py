#!/usr/bin/env python3
"""Checks for the single-morning calls (source system-day; score_forecasts.py header, "Single-morning calls"). No network,
no pytest: python3 pipeline/test_system_day.py (exits 1 on the first failure).

Covers: adding system-day rows changes no byte of the scorer's other output (scorecard, ledgers, frozen NBM, scored files);
without them nothing new is printed or written; they are scored like a system snow row, first row of the day only; bad rows
are listed with the reason; statistics from 20 rows; band_score's grade, the picture, the nws rows, the formula's live pool
and the same-day pairing never take one, and `band_score.py --issued` prints and marks it."""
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
import formula_fit as ff  # noqa: E402
import nws_rows as nw  # noqa: E402
import score_forecasts as sf  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


HEAD = ",".join(sf.FIELDS + sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"] + sf.VERSION_FIELDS)


def line(source, issued, a, b, ml, lo, hi, site="STORM", water="0.30,0.15,0.55", start=None, writer="opus-5.6/scan"):
    return f"{issued},{site},{start or a},{b},{water},{ml},medium,{source},t,{lo},{hi},{a},{b},,,,m4,{writer}"


def day(issued, morning, ml, lo, hi, **k):
    return line("system-day", issued, morning, morning, ml, lo, hi, water=",,", **k)


OURS = [line("system", "2026-12-22", "2026-12-23", "2026-12-24", 9, 5, 15),
        line("system", "2026-12-22", "2026-12-23", "2026-12-24", 6, 3, 11, site="CLN"),
        line("blind", "2026-12-22", "2026-12-23", "2026-12-24", 8, 4, 12, writer="opus-5.6/blind"),
        line("nws", "2026-12-22", "2026-12-23", "2026-12-24", 7, "", "", water=",,").replace(",t,", ",grid-steps t,"),
        line("nws", "2026-12-22", "2026-12-23", "2026-12-23", 5, "", "", water=",,").replace(",t,", ",grid-steps t,")]   # no pair for it
# The last one falls on a storm day no system row covers: it must not hide it from "no forecast logged".
DAYS = [day("2026-12-22", "2026-12-23", 7, 4, 12), day("2026-12-22", "2026-12-24", 3, 1, 6, site="CLN"),
        day("2026-12-22", "2026-12-23", 2, 1, 3, writer="opus-5.6/afternoon"),
        day("2026-12-25", "2026-12-27", 5, 2, 9)]
MORNINGS = [("2026-12-22", 0), ("2026-12-23", 6), ("2026-12-24", 3), ("2026-12-25", 0), ("2026-12-26", 0), ("2026-12-27", 8)]
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n" + "".join(
    f"{m},{r},{v},reported,,,,{m},,report,\n" for m, v in MORNINGS for r in ("steamboat", "alta"))
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}],
                                                "CLN": [{"slug": "alta", "primary": True}]}})
WATER = {f"2026-12-{x}": (0.6 if x in (23, 26, 27) else 0.0) for x in range(18, 30)}
SNAP = json.dumps({"fetched": "x", "stations": {f"{s}1": {"site": s, "daily_water": WATER, "daily_depth": {}} for s in ("STORM", "CLN")}})


class FakeNow(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return dt.datetime(2026, 12, 30, 18, tzinfo=dt.timezone.utc)


def score(t, name, rows):
    """{file: text} of everything the scorer wrote."""
    m, o = t / name / "main", t / name / "obs"
    write(m / "live/forecasts.csv", "# c\n" + "\n".join([HEAD] + rows) + "\n")
    write(m / "live/reported.csv", REP)
    write(m / "pipeline/obs.json", OBS_JSON)
    write(o / "daily/2026-12-30.json", SNAP)
    sys.argv = ["score_forecasts.py", str(m), str(o), ""]
    real, sf.dt.datetime = sf.dt.datetime, FakeNow
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            sf.main()
    finally:
        sf.dt.datetime = real
    check("failed" not in said.getvalue(), f"{name}: the scorer ran clean")
    return {str(p.relative_to(o)): p.read_text(encoding="utf-8") for p in sorted(o.rglob("*")) if p.is_file()}


def cut(card):
    a = card.index("### Single-morning calls")
    b = card.index("\n## Water at SNOTEL")
    return card[:a] + card[b + 1:], card[a:b]


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    # interleaved, so a leak would also shift row numbers and first-row picks
    base, both = score(t, "ours", OURS), score(t, "both", DAYS[:2] + OURS + DAYS[2:])
    check("Single-morning" not in base["latest/scorecard.md"] and not [f for f in base if "_day_" in f or f.endswith("snow_day.csv")],
          "no system-day row: no block and no new file")
    check("STORM: 2026-12-26..2026-12-27" in base["latest/scorecard.md"], "the fixture has a storm our rows missed")
    card, block = cut(both["latest/scorecard.md"])
    check(card.split() == base["latest/scorecard.md"].split(), "every other line of the scorecard is the same with system-day rows")
    check(all(both[f] == v for f, v in base.items() if f != "latest/scorecard.md") and len(both) == len(base) + 3,
          "every other output file is byte for byte the same; the calls have three files of their own")
    check("| Single morning: every row | 3 | 3 | thin: counts only | — |" in block and "same-day revisions, not counted: 1" in block,
          "the block counts the first row of a day, its storms, and prints counts only under 20")
    got = {(x["site"], x["snow_from"], x["snow_ml"]): x for x in csv.DictReader(io.StringIO(both["scores/scored_snow_day.csv"]))}
    x = got[("STORM", "2026-12-23", "7")]
    check((x["obs_snow"], x["hit"], x["err"], x["width"], x["counted"]) == ("6.0", "True", "1.0", "8.0", "True")
          and got[("STORM", "2026-12-23", "2")]["counted"] == "False", "scored on its one morning's report, like a system row")
    same = score(t, "assystem", [r.replace("system-day", "system").replace(",,,,", ",0,0,1,", 1) for r in DAYS])
    a, b = (sorted((x["site"], x["snow_from"], x["obs_snow"], x["hit"], x["err"], x["width"], x["iscore"], x["counted"])
                   for x in csv.DictReader(io.StringIO(s))) for s in (both["scores/scored_snow_day.csv"], same["scores/scored_snow.csv"]))
    check(a == b, "the same rows logged as system get the same scores")

    log = [day("2026-12-22", "2026-12-23", ml, 1, 15, writer=f"opus-5.6/{run}") for ml, run in ((3, "scan"), (7, "morning"), (9, "afternoon"))]
    got = [(x["snow_ml"], x["counted"]) for x in csv.DictReader(io.StringIO(score(t, "three", log)["scores/scored_snow_day.csv"]))]
    check(got == [("3", "False"), ("7", "True"), ("9", "False")], "three updates: the morning's single-morning row counts, as for our snow rows")

    bad = [line("system-day", "2026-12-22", "2026-12-23", "2026-12-24", 7, 4, 12, water=",,"),
           day("2026-12-22", "2026-12-26", 7, 4, 12), day("2026-12-23", "2026-12-23", 7, 4, 12), day("2026-12-22", "2026-12-23", 7, "", ""),
           day("2026-12-22", "2026-12-24", 7, 4, 12, start="2026-12-23")]
    _, block = cut(score(t, "bad", OURS + bad)["latest/scorecard.md"])
    check("| 0 | 0 | thin" in block and "not scored: 5." in block and block.count("one report morning") == 2
          and block.count("1 to 3 days") == 2 and block.count("needs snow_lo") == 1, "malformed rows are listed with the reason, never scored")
    many = [day(f"2026-12-{x}", f"2026-12-{x + n}", 3 + k, 1, 9, site=s) for n in (1, 2, 3) for k, x in enumerate((21, 22, 23, 24))
            for s in ("STORM", "CLN") if x + n <= 27]
    _, block = cut(score(t, "many", OURS + many)["latest/scorecard.md"])
    check(len(many) >= 20 and f"every row | {len(many)} | " in block and "| description |" in block and "| — |" not in block,
          "from 20 rows the statistics print, as a description")

    main = t / "both" / "main"
    rows = bs.read_forecasts(main)
    live = bs.load_live(main)
    check(len(live) == 2 and all(r["mornings"] == 2 for r in live), "band_score's live grade never takes a system-day row")
    check({(c["site"], c["last"].isoformat()) for c in bv.calls(rows, "2026-12-22", True)} == {("STORM", "2026-12-24"), ("CLN", "2026-12-24")},
          "the picture draws the same calls")
    check(ff.live_unranged(t / "bad" / "main") == [], "formula_fit's live rows leave them out")
    check(sf.system_day_calls([{**r, "water_ml": "0.3"} for r in rows]) == {}, "the night-before water pairing leaves them out")
    add, refused = nw.rows(rows, [], dt.datetime(2026, 12, 22, 18, tzinfo=dt.timezone.utc))
    check(add == [] and len(refused) == 1 and "CLN 2026-12-23..2026-12-24" in refused[0], "no nws row is asked for one")
    out = bs.issued_lines(rows, "2026-12-22", {"STORM": "steamboat-summit"})
    check([x for x in out if "single morning" in x] == [
        'STORM (steamboat-summit), single morning, Wed (reports 2026-12-23..2026-12-23): 4–12", most likely 7", likely 5–9". Odds (est.): '
        '6"+ 65%, 12"+ 10%, 18"+ 5%. [replaced later today: don\'t use]',
        'CLN, single morning, Thu (reports 2026-12-24..2026-12-24): 1–6", most likely 3", likely 2–4". Odds (est.): 6"+ 10%.',
        'STORM (steamboat-summit), single morning, Wed (reports 2026-12-23..2026-12-23): 1–3", most likely 2", likely 1–2". Odds (est.): '
        'no line in reach. [current number: revised today, replaces the earlier line for this window]'] and len(out) == 5,
        "--issued prints them, marked, beside the system lines")
print("all single-morning checks passed")
