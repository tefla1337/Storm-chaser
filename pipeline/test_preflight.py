#!/usr/bin/env python3
"""Tests for preflight.py, and for the rule it stands on: a code test never reads a file the daily runs rewrite.
Run: python3 pipeline/test_preflight.py   (no network, no pytest)

The sample, pipeline/fixtures/day/, is live/ and TODO.md as committed on Dec 23 2026 (6669a28), whose radar holds the "Chrome check"
bullet that turned every pull request red that day. Cut down: the last 40 expert rows, five briefs, three storm logs (front matter; of
the scored one also its score), two rule cards and the chase rules' line of inches. The other tests read it too. Never "refresh" it
from today's files: add a line that broke something as a case here instead."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight as pf  # noqa: E402
import save_update as su  # noqa: E402

DAY = HERE / "fixtures" / "day"
NOW = dt.datetime(2026, 12, 23, 18, tzinfo=dt.timezone.utc)
BRIEF, F, D, T, R, X, O = ("live/briefs/2026-12-23.md", "live/forecasts.csv", "live/decisions.csv", "live/timing.csv", "live/reported.csv",
                           "live/experts.csv", "live/overview.md")
KEPT = "live/updates/2026-12-23-1034.json"
ODD = next(x for x in (DAY / BRIEF).read_text(encoding="utf-8").splitlines() if x.startswith("- **Chrome check:**"))


def sample(t):
    """A copy of the sample to change, with one kept update."""
    main = pathlib.Path(t) / "main"
    shutil.copytree(DAY, main)
    pf.brief_pointer.write(main)
    (main / KEPT).parent.mkdir()
    (main / KEPT).write_text(json.dumps({k: {} for k in su.PARTS} | {"at": "2026-12-23T17:34Z"}), encoding="utf-8")
    return main


def run(*edits, now=NOW):
    """problems() on the sample with the odd bullet out, after (file, old, new) edits; old None appends."""
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        for f, old, new in ((BRIEF, ODD + "\n", ""), *edits):
            s = (main / f).read_text(encoding="utf-8")
            assert old is None or old in s, (f, old)
            (main / f).write_text(s + new if old is None else s.replace(old, new, 1), encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            return pf.problems(main, now)


def last(f):
    """(number, text) of a sample file's last line."""
    xs = (DAY / f).read_text(encoding="utf-8").splitlines()
    return len(xs), xs[-1]


def one(words, *edits, f=None, n=None):
    """Some problem names this file (and line) and says these words."""
    out = run(*edits)
    f = f or edits[0][0]
    want = f + (f" line {n}:" if n else "")
    assert any(want in x and words in x for x in out), (want, words, out)
    return out


def test_a_stake_reading_is_a_range_or_says_why_not():
    row = "2026-12-24,copper,03:38,{},about 4:30 am Dec 23,early/5am,{}\n"
    f = "live/stakes.csv"
    for good in (row.format("5,6", ""), row.format(",", "dark")):
        assert run((f, None, good)) == [], run((f, None, good))
    for bad in (row.format("6,5", ""), row.format("5,", ""), row.format(",", "")):
        one("low first", (f, None, bad))
    one("not a number", (f, None, row.format("5-6,7", "")))
    one("whole inches", (f, None, row.format("5.5,7", "")))
    one("resort", (f, None, row.format("5,6", "").replace("copper", "coper")))


def test_a_good_day_passes_and_an_odd_bullet_is_named():
    with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network")):
        assert run() == [], run()
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        assert pf.problems(main, NOW) == [], "written before this check, and that brief is not edited"
        new = (main / BRIEF).rename(main / BRIEF.replace("23.md", "24.md"))
        out = pf.problems(main, NOW)
    assert len(out) == 1 and new.name in out[0] and "Chrome check" in out[0] and "write it `- **" in out[0] and "Data gaps" in out[0], out


def test_any_later_day_reads_the_same():
    for now in ("2027-02-10T18:00Z", "2027-07-15T18:00Z"):
        assert run(now=pf.ad.when(now)) == [], now


def test_radar():
    at = "- **Sat 12/26 · Steamboat (Tier 3): possible soft refresh**"
    whole = (DAY / BRIEF).read_text(encoding="utf-8").replace(ODD + "\n", "").split("## On the radar\n")[1].split("\n## ")[0].split("\n---")[0]
    assert run((BRIEF, whole, "- Nothing ahead.\n")) == [], "a quiet day, as the assembled brief writes it"
    one("Dec 24: dry", (BRIEF, at, "- **Dec 24: dry.** Ridge.\n" + at))
    one("words before the first bullet", (BRIEF, at, "A note.\n" + at), (BRIEF, "## On the radar\n", "## On the radar\nTwo things.\n"))
    one("a paragraph after the bullet", (BRIEF, at, "- **Fri 12/25 · Utah:** dry.\n\nAnd a thought.\n\n" + at))
    one("missing or empty", (BRIEF, "## On the radar", "## Radar"))
    real = pf.ad.radar
    with mock.patch.object(pf.ad, "radar", lambda t: [{**r, "text": ""} for r in real(t)]):       # a reader that drops words
        assert any("the app would lose" in x for x in run())


STATES = """## Colorado (2026-12-23)
### Next ski day (Thu 12/24)
Copper.
### Ahead
- **Sat 12/26 · Steamboat (Tier 3): WATCH.** A refresh.
### Why
A ridge.
## Utah (2026-12-23)
### Why
Dry.
## Wyoming (2026-12-23)
### Ahead
- **Fri 12/25 to Sun 12/27 · Jackson (Tier 2): SKIP.** Small.
## Notes (2026-12-23)
Every feed read.
"""


def with_states(text, *edits, now=NOW):
    """run(), with this text in live/states.md."""
    real = pf.problems

    def put(main, now):
        (main / "live" / "states.md").write_text(text, encoding="utf-8")
        return real(main, now)
    with mock.patch.object(pf, "problems", put):
        return run(*edits, now=now)


def test_states():
    assert with_states(STATES) == [], with_states(STATES)
    assert with_states(STATES.replace("(2026-12-23)", "(2026-12-23, afternoon)")) == [] == with_states(STATES.replace("(2026-12-23)", "(2026-12-23, morning)"))
    for words in ("**The case for:** Cold. **The case against:** Windy. **In your shoes:** wait. Decide Friday.", "**In your shoes: I'd wait.** Decide Friday."):
        assert with_states(STATES.replace("A refresh.", words)) == [], "the labels are drawn as headings, not lost"
    trip = "A refresh. Decide Friday.\n\n  I'd go. Cold.\n\n  Windy at home. Look again Sunday."
    assert with_states(STATES.replace("A refresh.", trip)) == [], "paragraphs indented under a bullet are the bullet's"
    out = with_states(STATES.replace("A refresh.", trip.replace("  Windy", "Windy")))
    assert len(out) == 1 and "indent it two spaces" in out[0], out
    bad = lambda old, new: [x for x in with_states(STATES.replace(old, new, 1)) if x.startswith("live/states.md")]  # noqa: E731
    for old, new, words in (("- **Sat 12/26 · Steamboat (Tier 3): WATCH.**", "- **Chrome check:**", "Colorado, \"Ahead\": the bullet"),
                            ("- **Fri 12/25 to", "**Fri 12/25 to", "Wyoming, \"Ahead\": words before the first bullet"),
                            ("## Utah (2026-12-23)", "## Utah (12/23)", "can't place 'Utah (12/23)'"),
                            ("## Utah (2026-12-23)", "## Utah (2026-12-23, pm)", "can't place 'Utah (2026-12-23, pm)'"),
                            ("## Utah (2026-12-23)\n### Why\nDry.\n", "", "its sections are Colorado, Wyoming, Notes"),
                            ("## Notes (2026-12-23)\nEvery feed read.\n", "", "its sections are Colorado, Utah, Wyoming;")):
        out = bad(old, new)
        assert len(out) == 1 and words in out[0], (words, out)
    notes = "## Notes (2026-12-23)\nEvery feed read.\n"
    out = [x for x in with_states(notes + STATES.replace(notes, "")) if "in that order" in x]
    assert len(out) == 1 and "Notes, Colorado" in out[0], out
    assert not any("live/overview.md" in x for x in with_states(STATES.replace("## Utah (2026-12-23)", "## Utah (12/23)"))), "named once, in its own file"


def test_kept_updates():
    one("can't be read", (KEPT, "{", ""))
    one("can't be read", (KEPT, '"calls"', '"cals"'))
    old = KEPT.replace("12-23-1034", "12-01-1000")              # further back than the app looks
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        for n in range(8):
            shutil.copy(main / KEPT, main / KEPT.replace("1034", f"110{n}"))
        (main / old).write_text("<<<<<<< HEAD", encoding="utf-8")
        assert [x.split(":")[0] for x in pf.problems(main, NOW)] == [old]
        shutil.rmtree(main / "live" / "updates")
        assert [x.split(":")[0] for x in pf.problems(main, NOW)] == ["live/updates"]


def test_the_brief_is_checked_until_it_stops():
    lead, odd = (BRIEF, "**", ""), (BRIEF, "## On the radar\n", "## On the radar\nA note.\n")
    same, later = with_states(STATES, lead, odd), with_states(STATES.replace("2026-12-23", "2026-12-24"), lead, odd, now=NOW + dt.timedelta(days=1))
    assert len([x for x in same if x.startswith(BRIEF)]) == 2, same
    assert later == [], later
    # an update that dated only the overview: the states are named, and no brief, least of all one of today that nobody wrote
    half = with_states(STATES, lead, odd, (O, "## Overall (2026-12-23)", "## Overall (2026-12-24)"), now=NOW + dt.timedelta(days=1))
    assert any(x.startswith("live/states.md") for x in half) and not any("live/briefs/" in x for x in half), half


def test_a_standing_note_that_was_written_in_or_is_gone_is_named():
    note = "live/briefs/2026-12-29.md"
    out = one("words were written in the standing note", (note, None, "\n## Afternoon update\n**GO.** Copper.\n"))
    assert len(out) == 1, out
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        (main / note).unlink()
        out = pf.problems(main, NOW)
    assert len(out) == 1 and "1 standing note(s) missing, the first 2026-12-29.md" in out[0], out


def test_forecasts():
    n, row = last(F)
    cells = row.split(",")
    put = lambda i, v: (F, None, ",".join(cells[:i] + [v] + cells[i + 1:]) + "\n")  # noqa: E731
    assert run(put(0, cells[0])) == [], "the row itself is good"
    for i, bad, words in ((0, "12/23/26", "issued '12/23/26'"), (1, "WINTERPARK", "unknown site"), (9, "sytem", "unknown source"), (4, "0.3in", "water_ml"),
                          (7, '9 in', "snow_ml '9 in' is not a number"), (18, "9", "method"), (19, "opus", "writer"), (13, "2027-02-30", "snow_from")):
        one(words, put(i, bad), n=n + 1)
    one("no water_ml on one of our rows", (F, None, "2026-12-23,CLN,2026-12-24,2026-12-24,,0.1,0.2,3,low,system,x,1,5,2026-12-24,2026-12-24,,,,m9,opus-5.5/scan\n"), n=n + 1)
    one("fields, want 20", (F, None, row + ",x\n"), n=n + 1)
    one("fields, want 20", (F, None, ",".join(cells[:15] + cells[18:]) + "\n"), n=n + 1)     # the three empty pw fields left out
    one("the header must be exactly", (F, ",method,writer", ",writer,method"))
    one("no longer matches its own note", (F, "; steps ", "; steps 9.9 "))
    one("no longer pair up", (F, "; rebuilt ", "; re-built "))


def test_a_label_the_scorer_refuses_is_named_the_day_it_is_written():
    n, row = last(F)
    put = lambda run: (F, None, row.rpartition("/")[0] + f"/{run}\n") if "/" in row.rpartition(",")[2] else (F, None, row.rpartition(",")[0] + f",opus-5.6/{run}\n")  # noqa: E731

    def says(run_, start=None, now=NOW):
        with mock.patch.object(pf.sf, "STANDING_START", start):
            return [x for x in run(put(run_), now=now) if "never grade" in x]
    day = dt.date(2026, 12, 23)
    assert row.startswith("2026-12-23,")
    for label, end in (("am@10:02", "end it /scan "), ("mid@10:05", "end it /morning "), ("pm@17:21", "end it /afternoon "), ("am", "end it /scan ")):
        out = says(label)
        assert len(out) == 1 and f"{F} line {n + 1}:" in out[0] and end in out[0] and f"ends /{label} and STANDING_START" in out[0] and "is not set" in out[0], out
        assert "is 2026-12-24" in says(label, day + dt.timedelta(1))[0], "dated before the start"
        assert says(label, day) == [], "graded from the start on"
    late = lambda end, first: [x for x in run((F, None, put(end)[2].replace("2026-12-25,2026-12-26,,,", f"{first},2026-12-26,,,"))) if "short update after 9 pm" in x]  # noqa: E731
    assert [len(late(*x)) for x in (("short@23:31", "2026-12-24"), ("short@20:59", "2026-12-24"), ("short@23:31", "2026-12-25"))] == [1, 0, 0]
    for good in ("scan", "morning", "afternoon", "chat@12:00", "short@16:41"):
        assert says(good) == [], good
    for start in (None, day):
        assert "take the row out" in says("5am@03:50", start)[0], "no amount from the early check is ever graded"
    # still this update after midnight; from the next day on it is the scorecard's to list, and no later run turns red over it
    assert says("pm@17:21", now=pf.ad.when("2026-12-24T09:30Z")) and says("pm@17:21", now=pf.ad.when("2026-12-24T04:40Z"))
    assert says("pm@17:21", now=pf.ad.when("2026-12-24T17:00Z")) == []
    with mock.patch.object(pf.sf, "split_slips", lambda rows: (rows, [])):
        assert says("am@10:02") == [], "the scorer's own rule decides"


def test_decisions():
    n, row = last(D)
    good = "call,2026-12-23,10:30,Jackson,JHRV,,2026-12-31,2027-01-02,,WATCH,low,1,m9,opus-5.5/scan,,,,\n"
    assert run((D, None, good)) == []
    for old, new, words in (("10:30", "~10:30", "bad time"), ("WATCH", "MAYBE", "unknown call"), ("JHRV", "CLN", "is in Utah"), ("call,", "cal,", "kind 'cal'"),
                            ("low,1", "low,", "tier"), ("2027-01-02,,", "2026-12-30,,", "ski_from is after"), ("opus-5.5/scan,", "opus-5.5/scan, a note,", "19 fields")):
        one(words, (D, None, good.replace(old, new, 1)), n=n + 1)
    one("header", (D, "kind,issued", "issued,kind"))


def test_timing():
    n, _ = last(T)
    good = "2026-12-23,STORM,2026-12-26,2,2.5,1,0.5,HRRR 12z,m9,opus-5.5/scan\n"
    assert run((T, None, good)) == []
    for old, new in (("STORM", "SBT"), (",2,2.5", ",3,2.5"), ("2.5,1", "2.5,1\""), ("HRRR 12z", ""), ("2026-12-26", "2026-12-23")):
        one("refused", (T, None, good.replace(old, new, 1)), n=n + 1)
    one("not YYYY-MM-DD", (T, None, good.replace("2026-12-23", "Dec 23", 1)), n=n + 1)


def test_setup_reads():
    f = "live/setup_reads.csv"
    n, _ = last(f)
    good = '2026-12-23,09:58,CLN,2026-12-28,2026-12-29,14,over,1,"cold, with the jet to the south",opus-5.6/morning\n'
    assert run((f, None, good)) == [] and run((f, None, good.replace("CLN", "CABTP"))) == []
    for old, new, words in ((",over,", ",above,", "lean 'above'"), (",1,", ",maybe,", "sure 'maybe'"), ("2026-12-23,09:58,CLN", "2026-12-22,09:58,JHRV", "4 to 5 days"), (",14,", ",,", "number ''"), ("12-29", "12-30", "3 mornings"),
                            ("2026-12-23", "Dec 23", "YYYY-MM-DD"), ('"cold, with the jet to the south"', "cold, with the jet", "11 fields"), ("CLN", "GTFM", "site 'GTFM'")):
        one(words, (f, None, good.replace(old, new, 1)), n=n + 1)


def test_lookbacks():
    f = "live/lookbacks.csv"
    n, _ = last(f)
    good = 'before,setup,2026-12-28 04:30,Alta,2027-01-02,2027-01-03,"whether the low goes north, over Nebraska",north,60,,,,,,opus-5.6/scan\n'
    after = "after,setup,2027-01-03 09:50,Alta,2027-01-02,2027-01-03,,,,that way,no,yes,none,the count of members was the thing to watch,opus-5.6/morning\n"
    assert run((f, None, good)) == [] and run((f, None, good + after)) == []
    for old, new, words in ((",60,", ",95,", "chance '95'"), ("Alta", "Snowbird", "where 'Snowbird'"), ("12-28 04:30", "12-28", "when '2026-12-28'"), ("2026-12-28", "2027-01-01", "two days or more before"),
                            (",north,60,,,", ",north,60,that way,,", "went belongs to the other kind"), (",north,", ",,", "way is empty"), (",north,", ",no lean,", "chance 50")):
        one(words, (f, None, good.replace(old, new, 1)), n=n + 1)
    for old, new, words in (("that way", "north", "went 'north'"), ("2027-01-03 09:50", "2027-01-02 09:50", "waits for the last report"), (",none,", ",luck,", "miss 'luck'"), ("Alta", "Jackson", "answers no open storm"), ("2027-01-02,", "2027-01-03,", "answers no open storm")):
        one(words, (f, None, good + after.replace(old, new, 1)), n=n + 2)
    one("answers no open storm", (f, None, good + after + after), n=n + 3)
    one("before the row above it", (f, None, good + after + good), n=n + 3)
    one("decide_by belongs to a trip's before row", (f, None, good[:-1] + ",2026-12-28 20:00,\n"), n=n + 1)
    # a trip: a second opinion and how it came out
    trip = 'before,trip,2026-12-28 14:10,Alta,2026-12-31,2027-01-03,the cold comes in on time,"Good, not a trip",25,,,,,,opus-5.6/afternoon,2026-12-29 20:00,\n'
    then = "after,trip,2027-01-04 09:50,Alta,2026-12-31,2027-01-03,,,,passed,no,yes,timing,the cold came a day late,opus-5.6/morning,,1 of 4\n"
    look = trip.replace("12-28 14:10", "12-29 16:10").replace("Good, not a trip", "Yes, it's good")
    colorado = trip.replace("Alta", "Colorado").replace(",25,", ",,")
    assert run((f, None, trip)) == run((f, None, trip + look + then)) == run((f, None, good.replace("04:30", "04:31") + trip)) == run((f, None, colorado)) == run((f, None, trip + then.replace(",1 of 4", ","))) == []
    for old, new, words in (("Good, not a trip", "Skip it", "way 'Skip it'"), (",25,", ",97,", "chance '97' is not 5 to 95"), (",25,", ",,", "chance ''"), ("2026-12-29 20:00", "Tuesday before work", "and nothing else"), ("2026-12-29 20:00", "2026-12-28 09:00", "written after decide_by"),
                            ("2027-01-03", "2027-01-04", "5 ski days"), ("2026-12-31", "2026-12-28", "7 ski days"), (",2026-12-29 20:00,", ",2026-12-29 20:00,1 of 4", "good_days belongs to a trip's after row")):
        one(words, (f, None, trip.replace(old, new, 1)), n=n + 1)
    one("chance is left empty in Colorado", (f, None, trip.replace("Alta", "Colorado")), n=n + 1)
    # the test it named: a number, and an hour before he decides
    test = trip.replace("2026-12-29 20:00,\n", "2026-12-29 20:00,,the European average at 15 inches or more,2026-12-29 13:20\n")
    assert run((f, None, test)) == []
    for old, new, words in (("15 inches or more", "about the same", "has no number"), ("2026-12-29 13:20", "", "go together"), ("the European average at 15 inches or more", "", "go together"), ("2026-12-29 13:20", "Tuesday afternoon", "known 'Tuesday afternoon'"),
                            ("2026-12-29 13:20", "2026-12-29 20:00", "before decide_by"), ("2026-12-29 13:20", "2026-12-28 09:00", "before decide_by")):
        one(words, (f, None, test.replace(old, new, 1)), n=n + 1)
    one("turns_if belongs to a trip's before row", (f, None, good[:-1] + ",,,15 inches,\n"), n=n + 1)
    assert run((f, None, trip + then.replace("passed", "not said"))) == []
    one("before its first ski day", (f, None, trip.replace("2026-12-28 14:10", "2026-12-31 05:10").replace("2026-12-29 20", "2026-12-31 20")), n=n + 1)
    for old, new, words in (("passed", "that way", "went 'that way'"), ("2027-01-04 09:50", "2027-01-03 09:50", "the morning after the last ski day"), ("1 of 4", "1 of 3", "good_days '1 of 3'"), ("1 of 4", "5 of 4", "good_days '5 of 4'"), ("Alta", "Jackson", "answers no open storm")):
        one(words, (f, None, trip + then.replace(old, new, 1)), n=n + 2)
    one("or is for Colorado", (f, None, colorado + then.replace("Alta", "Colorado")), n=n + 2)
    one("before the row above it", (f, None, good + good.replace("04:30", "04:10")), n=n + 2)


def test_why_a_number_moved():
    f = "live/lookbacks.csv"
    n, _ = last(f)
    move = "before,move,2026-12-31 14:20,Winter Park,2026-12-31,2027-01-01,the front goes north overnight,22 to 16,70,,,,,,opus-5.6/chat\n"
    then = "after,move,2027-01-01 09:50,Winter Park,2026-12-31,2027-01-01,,,,right by luck,no,partly,ratio,the front stayed and the snow was lighter,opus-5.6/morning\n"
    blank = move.replace("the front goes north overnight", "not known").replace(",70,", ",,")
    assert run((f, None, move + then)) == run((f, None, blank)) == run((f, None, move + then.replace("right by luck", "right reason").replace("ratio", "none"))) == run((f, None, move + then.replace("right by luck", "missed").replace("ratio", "stake"))) == []
    after = move.replace("12-31 14:20", "12-31 15:20").replace("2026-12-31,2027-01-01", "2027-01-02,2027-01-03")
    assert run((f, None, move + after + then)) == []                                                    # the next storm's mornings touch, and it is another number
    for old, new, words in (("22 to 16", "down six", "way 'down six'"), (",70,", ",,", "chance is empty when"), ("the front goes north overnight", "not known", "chance is empty when"), (",70,", ",95,", "chance '95'"),
                            ("12-31 14:20", "12-31", "when '2026-12-31'"), ("2026-12-31 14:20", "2027-01-01 05:00", "before the last report morning"), ("Winter Park", "Colorado", "where 'Colorado'")):
        one(words, (f, None, move.replace(old, new, 1)), n=n + 1)
    for old, new, words in (("right by luck", "that way", "went 'that way'"), ("ratio", "none", "miss none goes with"), ("right by luck", "right reason", "miss none goes with"), ("2027-01-01 09:50", "2026-12-31 15:50", "waits for the last report")):
        one(words, (f, None, move + then.replace(old, new, 1)), n=n + 2)
    good = "after,setup,2027-01-03 09:50,Alta,2027-01-02,2027-01-03,,,,that way,no,yes,ratio,x,opus-5.6/morning\n"
    one("miss 'ratio'", (f, None, good), n=n + 1)                                                       # the setup's own words stay as they were


def test_reported():
    n, _ = last(R)
    good = "2026-12-23,copper,7,reported,28,20,05:30,2026-12-23,,report,,3\n"
    assert run((R, None, good)) == []
    for old, new, words in ((",7,", ',7in,', "snow_24h '7in'"), ("copper", "coper", "unknown resort"), ("report,,3", "report,,8", "more than the 24 h"),
                            ("copper", "winterpark", "obs.json lists as read"), ("2026-12-23,c", "12/23,c", "morning"), ("report,,3", "report", "10 fields"),
                            (",,report", ",to fill snow_since_close,report", "must repeat every other value")):
        one(words, (R, None, good.replace(old, new, 1)), n=n + 1)
    one("result 'ok'", ("live/reported_check.csv", None, "2026-12-23,2026-12-23,copper,7,x,7,ok,m/scan,\n"))


def test_a_base_that_jumped():
    n, _ = last(R)
    rows = "2026-12-22,winterpark,0,reported,36,20,05:30,2026-12-22,,report,,\n2026-12-23,winterpark,{},reported,{},20,05:30,2026-12-23,,report,,\n"
    one("base went from 36 to 50", (R, None, rows.format(0, 50)), n=n + 2)
    for snow, base in ((0, 42), (14, 50), (0, ""), ("", 50), (0, 20)):
        assert run((R, None, rows.format(snow, base))) == [], (snow, base)
    fixed = rows.format(0, 50) + rows.format(0, "").split("\n")[1] + "\n"
    assert run((R, None, fixed)) == []                                                                  # an appended correction clears it
    sure = rows.format(0, 50) + "2026-12-23,winterpark,0,reported,50,20,05:30,2026-12-23,base confirmed on the resort's page,report,,\n"
    assert run((R, None, sure)) == []                                                                   # and so does one that says the base is right
    assert run((R, None, rows.format(0, 50)), now=NOW + dt.timedelta(1)) == []                          # and no later run is red over it


def test_experts_and_overview():
    n, row = last(X)
    one("fields, want 24", (X, None, row + ",x\n"), n=n + 1)            # the row rules themselves: test_experts_log.py
    one("scan 'noon'", (X, None, row.replace(",afternoon,", ",noon,").replace(",morning,", ",noon,") + "\n"), n=n + 1)
    for scan in ("overnight", "morning", "afternoon"):
        assert not [x for x in run((X, None, re.sub(",(morning|afternoon),", f",{scan},", row) + "\n")) if "is not overnight" in x], scan
    one("Outlok", (O, "## Overall", "## Outlok"))
    one("start the brief's first paragraph in bold", (BRIEF, "**", ""))
    one("nothing under", (BRIEF, "## The big picture", "## The pattern"))


def test_a_log_that_lost_its_rows_is_named():
    for f in (F, D, R, X, "live/reported_check.csv"):
        text = (DAY / f).read_text(encoding="utf-8")
        head = "".join(x for x in text.splitlines(True)[:next(i for i, x in enumerate(text.splitlines()) if not x.startswith("#")) + 1])
        one("no rows left", (f, text, head))
    text = (DAY / R).read_text(encoding="utf-8")
    one("no row has snow_since_close", (R, text, re.sub(r"(?m)^(2026-\S.*),[\d.]+$", r"\1,", text)))


def test_a_padded_value_is_named():
    """The app and the old checks take values as written: region ' colorado ' files a post under "big", not Colorado."""
    n, row = last(X)
    region = row.split(",")[pf.COLUMNS["experts"].index("region")]
    assert region in pf.REGIONS
    one(f"region ' {region} ' has a space", (X, None, row.replace(f",{region},", f", {region} ,", 1) + "\n"), n=n + 1)
    one("snow_ml ' 3' has a space", (F, None, "2026-12-23,CLN,2026-12-24,2026-12-24,0.1,0.1,0.2, 3,low,system,x,1,5,2026-12-24,2026-12-24,,,,m9,opus-5.5/scan\n"))
    assert run((X, None, row.replace(row.split(",")[-1], row.split(",")[-1] + " ") + "\n")) == [], "a note may end in a space"


def test_the_live_trip_inches():
    one("live-trip test", ("playbook/chase-rules.md", "Target conditions for", "Conditions for"))


def test_a_check_that_stops_is_never_a_pass():
    for name in ("sf.main", "rules_check.cli", "bv.draw", "ad.build"):
        mod, f = name.split(".")
        with mock.patch.object(getattr(pf, mod), f, side_effect=ValueError("boom")):
            assert len([x for x in run() if "boom" in x]) == 1, name
    with tempfile.TemporaryDirectory() as t:
        assert len(pf.problems(t, NOW)) >= 9


def test_command():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert pf.main(["--main", str(DAY / "none"), "--now", "2026-12-23T18:00Z"]) == 1
    assert out.getvalue().startswith("FIX: ") and "never holds an update back" in out.getvalue()
    with mock.patch.object(pf, "problems", return_value=[]), contextlib.redirect_stdout(out):
        assert pf.main([]) == 0


def test_long_lines_are_cut_in_the_middle():
    out = io.StringIO()
    with mock.patch.object(pf, "problems", return_value=["live/x.csv line 3: \n" + "z" * 5000 + " write it so", "short"]), contextlib.redirect_stdout(out):
        pf.main([])
    a, b, _ = out.getvalue().splitlines()
    assert len(a) < 620 and a.startswith("FIX: live/x.csv line 3: z") and a.endswith("write it so") and b == "FIX: short", a


def test_a_crash_is_one_line_and_never_holds_an_update_back():
    """Whatever breaks before the checks start: a module that won't import, or this script's own constants."""
    for f, old, new in (("nws_rows.py", None, "def ("), ("score_forecasts.py", "SNOW_FIELDS = ", "SNOW_FIELD = ")):
        with tempfile.TemporaryDirectory() as t:
            pipe = pathlib.Path(t) / "pipeline"
            shutil.copytree(HERE, pipe, ignore=shutil.ignore_patterns("fixtures", "test_*", "__pycache__"))
            s = (pipe / f).read_text(encoding="utf-8")
            assert old is None or old in s, old
            (pipe / f).write_text(s + "\n" + new if old is None else s.replace(old, new, 1), encoding="utf-8")
            p = subprocess.run([sys.executable, str(pipe / "preflight.py"), "--main", str(DAY)], capture_output=True, text=True)
        assert p.returncode == 1 and p.stderr == "" and p.stdout.count("\n") == 1, (f, p)
        assert p.stdout.startswith("FIX: preflight itself stopped") and "push all the same" in p.stdout, p.stdout


def against_main(ours, theirs):
    """(exit code, what is printed) for a change against main: each a function that edits its copy of the sample."""
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        mains = sample(a), sample(b)
        for main, edit in zip(mains, (ours, theirs)):
            edit(main)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = pf.main(["--main", str(mains[0]), "--base", str(mains[1]), "--now", "2026-12-23T18:00Z"])
    return code, out.getvalue()


def test_a_file_main_cannot_read_is_not_the_pull_requests():
    more = lambda main: (main / "live/radar.md").open("a", encoding="utf-8").write("More.\n")  # noqa: E731

    def both(broken):
        return against_main(lambda main: (broken(main), more(main)), broken)
    for f in (F, D, T, R, X, "live/reported_check.csv"):
        code, said = both(lambda main: (main / f).unlink())
        assert code == 0 and " 0 on main" not in said, (f, said)
    for f in (F, D, T, R, X, O, BRIEF):                         # a bad byte, further down in the change than on main
        ours, theirs = (lambda main, top=top: (main / f).write_bytes(top + (main / f).read_bytes().replace(b"20", b"\xff0", 1)) for top in (b"# a line above\n", b""))
        code, said = against_main(ours, theirs)
        assert code == 0 and " 0 on main" not in said, (f, said)


def test_a_known_problem_does_not_hide_a_new_one_in_the_same_file():
    n, row = last(F)

    def edit(head=lambda b: b, tail=b""):
        return lambda main: (main / F).write_bytes(head((main / F).read_bytes()) + tail)
    header = lambda b: b.replace(b",method,writer", b",method,wrote", 1)  # noqa: E731
    open_quote, byte, junk = b'"' + row.encode() + b"\n", b"# \xff\n", row.replace("2026-12-23", "12/23/26", 1).encode() + b"\n"
    for name, head, tail in (("a wrong header", header, b""), ("a bad byte", bytes, byte), ("an open quote", bytes, open_quote)):
        code, said = against_main(edit(head, tail), edit(head, tail))
        assert code == 0 and " 0 on main" not in said, (name, said)
        code, said = against_main(edit(head, tail + junk), edit(head, tail))
        at = n + 1 + tail.count(b"\n")
        assert code == 1 and said.count("FIX: ") == 1 and f"{F} line {at}: issued '12/23/26'" in said, (name, said)
    one("not closed on its line", (F, None, open_quote.decode()), n=n + 1)


def test_a_pull_request_answers_only_for_its_own_lines():
    n, row = last(F)
    bad = row.replace("2026-12-23", "12/23/26", 1) + "\n"

    def compare(ours, theirs):
        def add(text):
            def f(main):
                with (main / F).open("a", encoding="utf-8") as fh:
                    fh.write(text)
            return f
        return against_main(add(ours), add(theirs))
    assert compare(bad, bad)[0] == 0, "main's own bad line"
    assert compare(row + "\n" + bad, bad)[0] == 0, "the same line, moved down"
    code, said = compare(bad + bad, bad)
    assert code == 1 and said.count("FIX: ") == 1 and f"line {n + 2}:" in said, said
    assert compare(bad, "")[0] == 1


def test_the_pull_request_check():
    """live.yml, run on a real little repo as GitHub hands it over: the merge commit, whose first parent is main."""
    wf = (HERE.parent / ".github" / "workflows" / "live.yml").read_text(encoding="utf-8")
    on = wf.split("\non:")[1].split("\npermissions:")[0]
    assert re.findall(r"^  (\w+):", on, re.M) == ["pull_request"] and re.findall(r'- "(.*)"', on) == ["live/**"], on
    assert "fetch-depth: 2" in wf
    step = "\n".join(x[10:] for x in wf.split("run: |\n")[1].splitlines())
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        shutil.copytree(HERE, main / "pipeline", ignore=shutil.ignore_patterns("fixtures", "test_*", "__pycache__"))
        git = lambda *a: subprocess.run(["git", "-C", str(main), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)  # noqa: E731
        go = lambda i: subprocess.run(["bash", "-e", "-c", step], cwd=main, capture_output=True, text=True, env={**os.environ, "RUNNER_TEMP": f"{t}/{i}", "GITHUB_STEP_SUMMARY": f"{t}/said"})  # noqa: E731
        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "main")
        for i, (f, text, code) in enumerate(((X, ",".join(["x"] * 30) + "\n", 1), (O, "\nMore.\n", 0))):
            (pathlib.Path(t) / str(i)).mkdir()
            with (main / f).open("a", encoding="utf-8") as fh:
                fh.write(text)
            git("commit", "-qam", "change")
            p = go(i)
            assert p.returncode == code and ("FIX: live/experts.csv" in p.stdout) == bool(code), (p.stdout, p.stderr)


def test_every_run_has_it_last_before_the_push():
    scan, five, short = ((HERE / f).read_text(encoding="utf-8") for f in ("SCAN.md", "SCAN-EARLY.md", "SCAN-SHORT.md"))
    at = [short.find(x) for x in ("python3 pipeline/save_update.py --short", "python3 pipeline/brief_check.py --short --issued", "python3 pipeline/preflight.py", "One commit", "Push to `main`")]
    assert -1 not in at and at == sorted(at), at
    finish = scan.split("### Write step 7")[1].split("\n### ")[0]
    at = [finish.find(x) for x in ("`python3 pipeline/save_update.py`", "`python3 pipeline/brief_check.py --issued", "`python3 pipeline/preflight.py`", "One commit", "Push to `main`")]
    assert -1 not in at and at == sorted(at), at
    assert "push all the same" in finish and "the script stopping" in finish and "doesn't exist" not in finish
    morning = re.search(r"^14\. .*", scan.split("## Run order")[1], re.M)[0]
    assert re.search("save, check, pre-push check, commit", morning), morning
    link = "(#write-step-7-check-save-then-commit)"
    afternoon = scan.split("## The afternoon update")[1].split("\n## ")[0]
    assert link in morning and link in afternoon and "pre-push check](#write-step-7" in scan.split("| Push refused |")[1].split("\n")[0]
    last = re.search(r"^9\. .*", five, re.M)[0]
    assert 0 < last.find("[pre-push check](SCAN.md#write-step-7") < last.find("push; ["), last


def test_scan_few_messages():
    """SCAN.md's table of what goes in one message keeps the order that matters, and the limit it states is the check's. What the kit holds: test_read_kit.py."""
    scan = (HERE / "SCAN.md").read_text(encoding="utf-8")
    part = scan.split("## Few messages, each a full one\n")[1].split("\n## ")[0]
    rows = dict(re.findall(r"(?m)^\| ([A-Z][\w ]+) \| (.+) \|$", part))
    names = [n for n in rows if n != "Message"]
    assert names == ["Start", "Our side", "Morning pages", "Runs", "Short range", "Posts", "Live trip", "Rows", "Check"], names
    assert "read_kit.py start" in rows["Start"] and "read_kit.py runs" in rows["Runs"] and "project memory" in rows["Start"] and "browser_batch" in rows["Start"]
    assert "but the `short-range` ones" in rows["Runs"] and "with a candidate for the [trial](#short-range-guidance-trial), once the provisional call is written down" in rows["Short range"], "no short-range page before the provisional call"
    assert "At every update" in rows["Short range"] and "with none, together with the rest" in rows["Short range"], "a quiet day opens it too"
    assert "print it whole, no `head` or `grep` first" in part and "by the tool or by you, is finished in the next message" in part and "missing, stale or in part: open it" in part
    assert "No post yet" in rows["Morning pages"] and rows["Posts"].index("the lock") < rows["Posts"].index("OpenSnow"), "our number is locked before a forecaster's post is opened"
    assert "blind" in rows["Live trip"] and "draft call" in rows["Live trip"] and "second opinion" in rows["Live trip"] and "wait for their answers" in rows["Live trip"], rows["Live trip"]
    assert "day_split" not in rows["Rows"] and rows["Check"].index("day_split") < rows["Check"].index("save_update") < rows["Check"].index("preflight"), "the split comes once every row and word is written (Write step 7)"
    assert "Pull before your first write" in part and "Never side by side" in part and "two that use the browser" in part
    by_hand = part.split("**The kit fails:**")[1]
    asked = set(re.findall(r"git show origin/([\w-]+):", scan)) | set(re.findall(r"(?m)^  - `([\w-]+)`(?: \([^)]*\))?(?=:)", scan.split("- **Generated branches**")[1].split("\n- **")[0]))
    assert asked - {"research-data"} <= set(re.findall(r"`([\w-]+)`", by_hand)), (asked, by_hand)
    with tempfile.TemporaryDirectory() as t:   # the fetch by hand, against a remote with that branch
        run = lambda *a, cwd: subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True)  # noqa: E731
        far, near = pathlib.Path(t) / "far", pathlib.Path(t) / "near"
        run("git", "init", "-q", "-b", "main", str(far), cwd=t)
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x", cwd=far)
        run("git", "branch", "flow", cwd=far)
        run("git", "clone", "-q", "--single-branch", far.as_uri(), str(near), cwd=t)
        run(*re.search(r"`(git fetch [^`]+)`", by_hand)[1].split(), cwd=near)
        run("git", "rev-parse", "--verify", "refs/remotes/origin/flow", cwd=near)
    said = int(re.search(r"\*\*`summary`: (\d+) characters at most", scan)[1])
    source = (HERE / "preflight.py").read_text(encoding="utf-8")
    assert f'len(d["summary"]) > {said}:' in source, said


def test_no_daily_file_can_turn_a_pull_request_red():
    wf = HERE.parent / ".github" / "workflows"
    tests, alarm = ((wf / f).read_text(encoding="utf-8") for f in ("tests.yml", "freshness.yml"))
    assert "live/" not in tests.split("jobs:")[0].split("\non:")[1], "a daily commit must not start the code tests"
    assert tests.index("rm -rf live cases playbook") < tests.index("for f in pipeline/test_*.py"), "the code tests run without the daily files"
    step = alarm.split("(evening run only)")[1].split("run: |\n")[1]
    ran = {}
    with tempfile.TemporaryDirectory() as t:
        for name, text in (("date", 'case "$1" in +%F) echo $DAY;; *) echo $HOUR;; esac'), ("python3", "echo CHECKED"), ("tee", "cat")):
            (pathlib.Path(t) / name).write_text(f"#!/bin/sh\n{text}\n", encoding="utf-8")
            (pathlib.Path(t) / name).chmod(0o755)
        for day, hour in (("2026-12-23", 21), ("2026-12-24", 21), ("2026-12-24", 9), ("2027-01-05", 5), ("2027-01-05", 21)):
            env = {**os.environ, "PATH": f"{t}:{os.environ['PATH']}", "DAY": day, "HOUR": str(hour), "GITHUB_STEP_SUMMARY": "x"}
            ran[day[5:], hour] = "CHECKED" in subprocess.run(["bash", "-c", step], env=env, capture_output=True, text=True).stdout
    assert ran == {("12-23", 21): False, ("12-24", 21): True, ("12-24", 9): False, ("01-05", 5): False, ("01-05", 21): True}, ran
    assert step.count("TZ=America/Denver") == 2, "04:40 UTC is the evening here, 16:40 UTC the morning"
    assert "pipeline/preflight.py" in alarm and "pull_request:" not in alarm and "\n  push:" not in alarm


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e)[:1500])
    sys.exit(1 if fails else 0)
