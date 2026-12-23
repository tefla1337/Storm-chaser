#!/usr/bin/env python3
"""Tests for preflight.py, and for the rule it stands on: a code test never reads a file the daily runs rewrite.
Run: python3 pipeline/test_preflight.py   (no network, no pytest)

The sample, pipeline/fixtures/day/, is live/ and TODO.md as committed on Dec 23 2026 (6669a28), whose radar holds the "Chrome check"
bullet that turned every pull request red that day. Cut down: the last 40 expert rows, five briefs, three storm logs (front matter; of
the scored one also its score) and two rule cards. The other tests read it too. Never "refresh" it from today's files: add a line that
broke something as a case here instead."""
import contextlib
import datetime as dt
import io
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight as pf  # noqa: E402

DAY = HERE / "fixtures" / "day"
NOW = dt.datetime(2026, 12, 23, 18, tzinfo=dt.timezone.utc)
BRIEF, F, D, T, R, X, O = ("live/briefs/2026-12-23.md", "live/forecasts.csv", "live/decisions.csv", "live/timing.csv", "live/reported.csv",
                           "live/experts.csv", "live/overview.md")
ODD = next(x for x in (DAY / BRIEF).read_text(encoding="utf-8").splitlines() if x.startswith("- **Chrome check:**"))


def run(*edits, now=NOW):
    """problems() on the sample with the odd bullet out, after (file, old, new) edits; old None appends."""
    with tempfile.TemporaryDirectory() as t:
        main = pathlib.Path(t) / "main"
        shutil.copytree(DAY, main)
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


def test_a_good_day_passes_and_dec_23_is_named():
    with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network")):
        assert run() == [], run()
    out = pf.problems(DAY, NOW)
    assert len(out) == 1 and BRIEF in out[0] and "Chrome check" in out[0] and "write it `- **" in out[0] and "Data gaps" in out[0], out


def test_any_later_day_reads_the_same():
    for now in ("2027-02-10T18:00Z", "2027-07-15T18:00Z"):
        assert run(now=pf.ad.when(now)) == [], now


def test_radar():
    at = "- **Sat 12/26 · Steamboat (Tier 3): possible soft refresh**"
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
    """Same answers from app_data.states() and from the lines that stand in until it is there."""
    assert with_states(STATES) == [], with_states(STATES)
    assert with_states(STATES.replace("(2026-12-23)", "(2026-12-23, afternoon)")) == []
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


def test_what_the_app_will_name_once_updates_are_kept():
    real = pf.ad.build
    more = [{"what": "words", "why": "boom"}, {"what": "the kept update 2026-12-23-1034.json", "why": "can't be read"}, {"what": "NWS grid", "why": "old"}]

    def build(*a, **k):
        data = real(*a, **k)
        return data | {"problems": data["problems"] + more}
    with mock.patch.object(pf.ad, "build", build):
        out = run()
    assert len(out) == 2 and "live/states.md: the app can't read it (boom)" in out[0] and out[1].startswith("live/updates/2026-12-23-1034.json: can't be read"), out


def test_the_brief_is_checked_until_it_stops():
    lead, odd = (BRIEF, "**", ""), (BRIEF, "## On the radar\n", "## On the radar\nA note.\n")
    same, later = with_states(STATES, lead, odd), with_states(STATES.replace("2026-12-23", "2026-12-24"), lead, odd, now=NOW + dt.timedelta(days=1))
    assert len([x for x in same if x.startswith(BRIEF)]) == 2, same
    assert later == [], later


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


def test_reported():
    n, _ = last(R)
    good = "2026-12-23,copper,7,reported,28,20,05:30,2026-12-23,,report,,3\n"
    assert run((R, None, good)) == []
    for old, new, words in ((",7,", ',7in,', "snow_24h '7in'"), ("copper", "coper", "unknown resort"), ("report,,3", "report,,8", "more than the 24 h"),
                            ("copper", "winterpark", "obs.json lists as read"), ("2026-12-23,c", "12/23,c", "morning"), ("report,,3", "report", "10 fields"),
                            (",,report", ",to fill snow_since_close,report", "must repeat every other value")):
        one(words, (R, None, good.replace(old, new, 1)), n=n + 1)
    one("result 'ok'", ("live/reported_check.csv", None, "2026-12-23,2026-12-23,copper,7,x,7,ok,m/scan,\n"))


def test_experts_and_overview():
    n, row = last(X)
    one("fields, want 24", (X, None, row + ",x\n"), n=n + 1)            # the row rules themselves: test_experts_log.py
    one("scan 'noon'", (X, None, row.replace(",afternoon,", ",noon,").replace(",morning,", ",noon,") + "\n"), n=n + 1)
    one("Outlok", (O, "## Overall", "## Outlok"))
    one("start the brief's first paragraph in bold", (BRIEF, "**", ""))
    one("nothing under", (BRIEF, "## The big picture", "## The pattern"))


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
        assert pf.main(["--main", str(DAY), "--now", "2026-12-23T18:00Z"]) == 1
    assert out.getvalue().startswith("FIX: ") and "never holds an update back" in out.getvalue()
    with mock.patch.object(pf, "problems", return_value=[]), contextlib.redirect_stdout(out):
        assert pf.main([]) == 0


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
