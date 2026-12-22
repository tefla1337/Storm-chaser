#!/usr/bin/env python3
"""Checks for the scorecard's "Moved away from NBM" count (Aybars, Dec 22 2026; definition: score_forecasts.py header).
No network, no pytest, fixtures only: python3 pipeline/test_moved_off_nbm.py   (exits 1 on the first failure)

The two-part threshold on both edges, an NBM of 0, closer / farther / tied, up and down, old-point rows apart, leads,
counts only under 20 moved rows and shares from 20, which rows are in, no NBM rows, and every other line of the
scorecard and every score file the same with and without the section."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules_check as rc  # noqa: E402
import score_forecasts as sf  # noqa: E402

TITLE = "### Moved away from NBM"
NO_RATE = "no rate is given yet"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def row(ml, nbm, obs=5.0, lead=1, old=False):
    """A counted row as score_snow leaves it."""
    return {"snow_ml": str(ml), "nbm_snow": nbm, "lead": lead, "nbm_old_point": old, "err": round(ml - obs, 1),
            "nbm_err": None if nbm is None else round(nbm - obs, 1)}


def cells(lines, name):
    """The number cells of the section's table line called `name`, or None."""
    hit = [x for x in lines if x.startswith(f"| {name} |")]
    return [int(c) for c in hit[0].strip("| ").split(" | ")[1:]] if hit else None


# ---------- the two-part threshold ----------
for ml, nbm, want, what in (
        (4.5, 3.6, False, '0.9" and 25%: under 1", stayed'),
        (11.5, 10.0, False, '1.5" and 15%: under 20%, stayed'),
        (6.0, 5.0, True, 'exactly 1.0" and exactly 20%: moved'),
        (4.0, 5.0, True, 'exactly 1.0" and exactly 20%, downward: moved'),
        (4.1, 3.1, True, 'exactly 1.0" where the float difference is not exact: moved'),
        (6.6, 5.5, True, 'exactly 20% where the float product is not exact: moved'),
        (6.0, 5.1, False, '0.9" and under 20%: stayed'),
        (5.95, 5.0, False, '0.95" is not rounded up to 1": stayed'),
        (11.9, 10.0, False, '1.9" and 19% of the NBM: stayed'),
        (8.0, 9.8, False, '1.8" is 22% of ours but 18% of the NBM: stayed, the share is of the NBM'),
        (5.0, 5.0, False, "the same number: stayed"),
        (1.0, 0.0, True, 'NBM 0, ours 1": moved'),
        (0.9, 0.0, False, 'NBM 0, ours 0.9": stayed'),
        (0.0, 0.0, False, "both 0: stayed"),
        (0.0, 1.0, True, 'ours 0, NBM 1": moved')):
    check(sf.moved_off_nbm(row(ml, nbm)) is want, what)

# ---------- closer, farther, tied, up, down, leads, old point ----------
xs = [row(8, 5, obs=8),                 # up, closer
      row(8, 5, obs=5, lead=2),         # up, farther
      row(2, 6, obs=4, lead=3),         # down, tied: 2" off each way
      row(2, 6, obs=1, lead=5),         # down, closer
      row(5, 5.5, obs=9),               # stayed
      row(7, 4, obs=7, lead=0),         # up, closer, in no lead slice
      row(9, 5, obs=5, old=True), row(5, 5, obs=5, old=True),
      row(9, None)]                     # no NBM number: in no line
out = sf.moved_lines(xs)
text = "\n".join(out)
COLS = "| Rows in | With an NBM number | Stayed | Moved | Moved up | Moved down | Closer | Farther | Tied |"
check(COLS in out, "the table's columns")
check(cells(out, "All, current NBM point") == [6, 1, 5, 3, 2, 3, 1, 1], "current-point rows: every count; a row with no NBM number is out")
check(cells(out, "Old NBM point (apart)") == [2, 1, 1, 1, 0, 0, 1, 0], "old-point rows have their own line, in no other")
check([cells(out, f"All, {n}") for n in ("lead 1", "lead 2-3", "lead 4-7")]
      == [[2, 1, 1, 1, 0, 1, 0, 0], [2, 0, 2, 1, 1, 0, 1, 1], [1, 0, 1, 0, 1, 1, 0, 0]], "the scorecard's lead slices, counts")
check(cells(out, "All, lead 0 or 8+") == [1, 0, 1, 1, 0, 1, 0, 0], "a row outside the lead slices has a line, so the leads add up")
check(NO_RATE in text and "%)" not in text, "under 20 moved rows: counts and the no-rate sentence, no share")
check(cells(sf.moved_lines(xs[:5]), "Old NBM point (apart)") is None, "no old-point line without such rows")

# ---------- 19 and 20 moved rows ----------
base = [row(8, 5, obs=8)] * 11 + [row(8, 5, obs=5)] * 6 + [row(2, 6, obs=4)] * 2
stay = [row(5, 5, obs=5)] * 30
old = [row(8, 5, obs=8, old=True)] * 25
t19 = "\n".join(sf.moved_lines(base + stay + old))
check(NO_RATE in t19 and "%)" not in t19, "19 moved rows, however many stayed or were read at the old point: no rate")
t20 = "\n".join(sf.moved_lines(base + [row(8, 5, obs=8)] + stay + old))
check("Of 20 moved rows: closer 12 (60%), farther 6 (30%), tied 2 (10%)." in t20 and NO_RATE not in t20,
      "20 moved rows: shares of the moved rows, ties in the total, old-point rows in none of them")
check("description, not a finding" in t20, "the shares are labelled a description")

# ---------- nothing to compare ----------
for ys, what in (([], "no counted rows"), ([row(5, None)], "no row with an NBM number")):
    out = sf.moved_lines(ys)
    check(out[1].startswith(TITLE) and "No counted row with an NBM snow number yet." in out
          and not any(x.startswith("|") for x in out), what)

# ---------- end to end ----------
HEAD = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to\n")
NOW = dt.datetime(2026, 12, 26, 18, tzinfo=dt.timezone.utc)
STEM = "202612231500"


class FakeNow(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


sf.dt.datetime = FakeNow
REAL = sf.moved_lines


def call(site, ml, day="24", source="system", conf="medium"):
    m = f"2026-12-{day}"
    return f"2026-12-23,{site},2026-12-23,{m},0.3,0.1,0.6,{ml},{conf},{source},t,0,20,{m},{m}\n"


# Alta at the plume site; Copper stored with no point = the old one. Alta: counted, revised the same day, then a
# legacy row (no range), a blind row, an nws row, and a row whose morning has an estimate only.
LOG = (HEAD + call("CLN", 8) + call("CLN", 5) + call("CLN", 9, source="blind") + call("CLN", 9, source="nws")
       + call("CO070", 6) + call("CLN", 9, day="25")
       + "2026-12-23,CLN,2026-12-24,2026-12-24,0.3,0.1,0.6,9,low,system,t,,,,\n")


def scored(log, nbm=True):
    """(card, {file: bytes}) of one run of the whole scorer on the fixtures."""
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        files = {"main/live/forecasts.csv": log,
                 "main/live/reported.csv": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
                                           "2026-12-24,alta,8,reported,,,,2026-12-24,,report,\n"
                                           "2026-12-25,alta,8,estimated,,,,2026-12-25,,report,\n"
                                           "2026-12-24,copper,2,reported,,,,2026-12-24,,report,\n",
                 "main/pipeline/obs.json": json.dumps({"sites": [], "reports": {
                     "CLN": [{"slug": "alta", "primary": True}], "CO070": [{"slug": "copper", "primary": True}]}}),
                 "main/pipeline/flow.json": (HERE / "flow.json").read_text(),
                 "main/live/briefs/2026-12-23.inputs.json": json.dumps({"nbm": {"snapshot": STEM}}),
                 "obs/daily/2026-12-26.json": json.dumps({"stations": {"766:UT:SNTL": {
                     "site": "CLN", "daily_water": {f"2026-12-{n}": 0.2 for n in range(20, 26)}, "daily_depth": {}}}})}
        if nbm:
            files[f"flow/runs/nbm/{STEM}.json"] = json.dumps({"sites": {c: {"days": [
                {"morning": f"2026-12-{n}", "snow_in": 5.0, "water_in": 0.3} for n in (24, 25)]} for c in ("CLN", "CO070")}})
        for name, body in files.items():
            (t / name).parent.mkdir(parents=True, exist_ok=True)
            (t / name).write_text(body)
        sys.argv = ["x", str(t / "main"), str(t / "obs"), str(t / "flow")]
        with contextlib.redirect_stdout(io.StringIO()) as said:
            sf.main()
        check("failed" not in said.getvalue(), "the scorer ran whole")
        return (t / "obs/latest/scorecard.md").read_text(), {p.name: p.read_bytes() for p in (t / "obs/scores").iterdir()}


card, files = scored(LOG)
lines = card.splitlines()
check(cells(lines, "All, current NBM point") == [1, 0, 1, 1, 0, 1, 0, 0],
      "one Alta row: the call's first same-day row; not its revision, a blind, expert, legacy or unverified row")
check(cells(lines, "Old NBM point (apart)") == [1, 0, 1, 1, 0, 0, 1, 0], "Copper's old-point value stays apart")
check("n=1, we're closer in 1); at the old NBM point: " in card, "the same rows as the snow table's NBM column")
check(card.index("## Snow at the resort") < card.index(TITLE) < card.index("## Water at SNOTEL"), "inside the snow section")

start = card.index("\n" + TITLE)
end = card.index("\n### ", start + 5)   # the section runs from the blank line before its heading to the next one
sf.moved_lines = lambda xs: []
bare, bare_files = scored(LOG)
sf.moved_lines = REAL
check(card[:start] + card[end:] == bare, "every other scorecard line is the same without the section")
check(files == bare_files and "snow_ledger.csv" in files, "every score file and ledger is byte for byte the same")
check(rc.parse_slices(card) == rc.parse_slices(bare) and rc.parse_slices(card), "the rules check still reads our Slices table")
none = scored(LOG, nbm=False)[0]
check(TITLE in none and "No counted row with an NBM snow number yet." in none, "a scorecard with no NBM snow says so")
print("all moved-off-NBM checks passed")
