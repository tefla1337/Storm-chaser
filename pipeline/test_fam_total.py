#!/usr/bin/env python3
"""Offline checks for pipeline/fam_total.py. Needs numpy; no network, no pytest: python3 pipeline/test_fam_total.py (exits 1 on a failure)."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_radar as ar  # noqa: E402
import fam_total as ft  # noqa: E402

NOW = dt.datetime(2026, 12, 22, 17, tzinfo=dt.timezone.utc)   # 10 am MST
EC = [1, 1, 2, 2, 3, 3, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10]      # every 6 h from the run's start + 6 h, 4 days
GE = [3, 5, 6, 7, 8, 9, 9, 9, 10, 12, 14, 16, 18, 20, 20, 21]


def saved(run, ecmwf=EC, gefs=GE, shared=(), missing=(), lat=43.587, **kw):
    """One saved reading; `shared` steps carry the overlap flag for both, `missing` ones have no European line."""
    t0 = ft.run_time(run)
    flags = ["overlap" if i in shared else "" for i in range(len(gefs))]
    return {"run": run, "status": "read", "reason": "", "title": {"lat": lat, "lon": -110.871, "members": 82},
            "in_per_px": 0.1, "y_range": [0.0, 60.0], "T": {"gefs": 15.0, "ecmwf": 15.0},
            "times": [f"{t0 + dt.timedelta(hours=6 * i + 6):%Y-%m-%dT%H:%MZ}" for i in range(len(gefs))],
            "ecmwf": [None if i in missing else x for i, x in enumerate(ecmwf)], "gefs": list(gefs),
            "flags": {"gefs": flags, "ecmwf": ["missing: line not found" if i in missing else x for i, x in enumerate(flags)]},
            **kw}


def run(*files, first="2026-12-24", last="2026-12-25", site="JHRV", now=NOW, text=None, lines=None, charts=(), name=None):
    """(exit code, stdout, stderr) with these files saved (name: the text file's, if not its run); nothing else may appear in the folder."""
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "utah" / f"{ft.uf.SITES.get(site, 'x')}-fam"
        d.mkdir(parents=True)
        for j in files:
            (d / f"{j['run']}.json").write_text(json.dumps(j))
        if lines:
            (d.parent / d.name.replace("-fam", "-lines")).mkdir()
            (d.parent / d.name.replace("-fam", "-lines") / f"{lines['run']}.json").write_text(json.dumps(lines))
        if text:
            (d.parent / "alta").mkdir()
            (d.parent / "alta" / f"{name or text['run']}.json").write_text(text if isinstance(text, str) else json.dumps(text))
        for f, j in charts:
            (d.parent.parent / "snow15" / f).mkdir(parents=True, exist_ok=True)
            (d.parent.parent / "snow15" / f / f"{j['run']}.json").write_text(json.dumps(j))
        before, out, err = sorted(pathlib.Path(t).rglob("*")), io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ft.main([site, first, last, "--runs", t], now)
        assert sorted(pathlib.Path(t).rglob("*")) == before, "it writes nothing"
    return code, out.getvalue(), err.getvalue()


def test_subtracts_5am_to_5am_and_splits_by_morning():
    # 00z Dec 22: step 5 = 12z Dec 23, step 9 = 12z Dec 24, step 13 = 12z Dec 25
    code, out, err = run(saved("2026122200"))
    assert (code, err) == (0, "")
    assert "snow Wed 12/23 5 am to Fri 12/25 5 am MST" in out and "started 17 h ago" in out and "43.587 -110.871" in out
    assert 'European: 7.0". By report morning: Thu 12/24 3.0", Fri 12/25 4.0"\n' in out, out
    assert 'American: 11.0". By report morning: Thu 12/24 3.0", Fri 12/25 8.0"\n' in out, out
    assert 'For the brief: European ensemble 7", American 11" (00z Tue 12/22 run).' in out
    assert "NOTE" not in out and "none saved" in out


def test_small_amounts_keep_a_decimal_in_the_brief_line():
    code, out, _ = run(saved("2026122200", ecmwf=[x / 4 for x in EC]))
    assert code == 0 and 'European ensemble 1.8"' in out, out


def test_overlap_at_the_start_prints_the_possible_error():
    # both carry 9.0 at 12z Dec 23 (T = 1.5"); clear European readings: 8.2 before, 11 after; American 8 and 12
    ec, ge = [8.2] * 5 + [9] + [11] * 7 + [14] * 3, [8] * 5 + [9] + [12] * 7 + [20] * 3
    code, out, _ = run(saved("2026122200", ec, ge, shared=[5]))
    assert code == 0
    assert 'European: 3.5 to 5.8". By report morning: Thu 12/24 0.5 to 2.8", Fri 12/25 3.0"\n' in out, out
    assert 'American: 9.5 to 12.0"' in out and "the two lines hide each other at Wed 12/23 5 am\n" in out, out
    assert 'European ensemble 4 to 6", American 10 to 12" (00z' in out, "ranges apart: the families can be told apart\n" + out


def test_overlap_ruled_out_by_its_own_later_reading():
    # Jackson Dec 22 2026's shape: the shared 9.0 is the American line's, since the European reads 8.2 six hours later
    ec, ge = [9] * 6 + [8.2] + [11] * 6 + [14] * 3, [9] * 6 + [10] + [12] * 6 + [20] * 3
    code, out, _ = run(saved("2026122200", ec, ge, shared=range(6)))
    assert code == 0
    assert 'European: 5.8 to 6.5"' in out and 'European ensemble 5.8 to 6.5", American' in out, out
    assert 'The bare subtraction, 5.0", is ruled out' in out, out
    assert 'American: 11.0". By' in out, "the visible line is its own, so no range\n" + out


def seen(gefs=(), ecmwf=(), status="read"):
    """A covered-line file: {step: [inches, +- inches, how]} for each family."""
    return {"run": "2026122200", "status": status, "gefs": [dict(gefs).get(i) for i in range(16)],
            "ecmwf": [dict(ecmwf).get(i) for i in range(16)]}


def test_covered_lines_give_plain_numbers():
    # Jackson Dec 22 2026's shape: both carry 9.0 at 12z Dec 23; the picture shows the American at 9.0 and the European's edge at 8.1
    ec, ge = [8] * 5 + [9] + [11] * 7 + [14] * 3, [8] * 5 + [9] + [12] * 7 + [20] * 3
    j = saved("2026122200", ec, ge, shared=[5])
    out = run(j, lines=seen({5: [9.0, 0.15, "top"]}, {5: [8.1, 0.2, "edge"]}))[1]
    assert 'European: 5.9". By' in out and 'American: 11.0". By' in out, out
    assert 'NOTE read from under the American line at Wed 12/23 5 am (+-0.2")' in out and "hide each other" not in out, out
    assert run(j)[1] == run(j, lines=seen(status="refused"))[1] and 'American: 9.5 to 12.0"' in run(j)[1], "no reading: as before"


def test_a_wide_covered_reading_stays_a_range():
    ec, ge = [6] * 5 + [9] + [11] * 7 + [14] * 3, [6] * 5 + [9] + [12] * 7 + [20] * 3
    lines = seen({5: [9.0, 0.15, "top"]}, {5: [7.5, 0.6, "hidden"]})       # over TOL_PX (2.5 px of 0.1"): 6.9 to 8.1
    out = run(saved("2026122200", ec, ge, shared=[5]), lines=lines)[1]
    assert 'European: 5.9 to 7.1"' in out and 'American: 11.0"' in out and "hide each other at Wed 12/23 5 am" in out, out
    ec[4] = 7.2                                                            # its own reading before cuts the range
    assert 'European: 5.9 to 6.8"' in run(saved("2026122200", ec, ge, shared=[5]), lines=lines)[1]


def test_a_covered_line_fills_a_step_without_a_reading():
    j = saved("2026122200", missing=[5])
    out = run(j, lines=seen({}, {5: [3.1, 0.2, "edge"]}))[1]
    assert 'European: 6.9"' in out and "NO FIGURE" in run(j)[1], out
    out = run(j, lines=seen({}, {5: [2.9, 0.6, "hidden"]}))[1]
    assert 'European: 7.0"' in out, "its own 3.0 before and after leave only 3.0\n" + out


def test_covered_lines_that_do_not_fit_the_clear_ones_are_left_out():
    ec, ge = [8] * 5 + [9] + [11] * 7 + [14] * 3, [8] * 5 + [9] + [12] * 7 + [20] * 3
    j = saved("2026122200", ec, ge, shared=[5])
    for bad in (7.0, 12.0):       # under its own 8.0 before it, over its own 11.0 after it
        assert run(j, lines=seen({5: [9.0, 0.15, "top"]}, {5: [bad, 0.2, "edge"]}))[1] == run(j)[1], bad


def test_the_bare_subtraction_is_only_ruled_out_outside_the_range():
    # Jackson Dec 13 2026's shape: both ends moved by clear readings, and 14.0 - 9.0 = 5.0 still lies inside the range
    ec, ge = [9] * 6 + [8.2] + [11] * 6 + [14, 13.4, 13.4], [9] * 6 + [10] + [12] * 6 + [14, 20, 20]
    j = saved("2026122200", ec, ge, shared=[*range(6), 13])
    out = run(j)[1]
    assert 'European: 4.3 to 5.9"' in out and "hide each other at Wed 12/23 5 am and Fri 12/25 5 am" in out, out
    assert "ruled out" not in out, out


def test_both_families_on_the_shared_value_is_not_agreement():
    ec, ge = [9] * 14 + [14] * 2, [9] * 14 + [20] * 2      # neither has a clear reading before the window's end
    out = run(saved("2026122200", ec, ge, shared=range(14)))[1]
    assert 'European ensemble 0.0 to 3.0", American 0.0 to 3.0"; the two lines overlap, so the families can\'t be told apart (00z' in out, out


def test_no_change_is_printed_when_either_side_is_a_range():
    old = saved("2026122100", ecmwf=[*EC, 11, 11], gefs=[*GE, 22, 22])
    hid = saved("2026122200", [9] * 6 + [8.2] + [11] * 6 + [14] * 3, [9] * 6 + [10] + [12] * 6 + [20] * 3, shared=range(6))
    out = run(hid, old)[1]
    assert '00z Mon 12/21: European 5.0", now 5.8 to 6.5" (a range: no change in inches can be read), American 10.0", now +1.0' in out, out
    old = saved("2026122100", ecmwf=[*EC, 11, 11], gefs=[*EC, 22, 22], shared=[9])      # hidden in the older run instead
    out = run(saved("2026122200"), old)[1]
    assert '00z Mon 12/21: European 4.0 to 6.0", now 7.0" (a range' in out, out


def test_a_newer_run_that_should_be_up_is_named():
    j = saved("2026122200")
    assert "NEWER RUN MAY" not in run(j)[1], "17 h, the morning scan"
    out = run(j, now=dt.datetime(2026, 12, 23, 0, 17, tzinfo=dt.timezone.utc))[1]      # 17:17 MT, the afternoon look
    assert "A NEWER RUN MAY BE UP: 12z Tue 12/22 should have posted" in out, out


def test_overlap_that_contradicts_both_sides_is_refused():
    ec = [9.4] * 5 + [9] + [8.2] * 10
    j = saved("2026122200", ec, shared=[5])
    j["flags"]["ecmwf"][6:] = ["overlap"] * 10
    j["ecmwf"][6:] = [20] * 10
    j["flags"]["ecmwf"][15], j["ecmwf"][15] = "", 10
    r = run(j)[1]                       # clear readings 9.4 before and 10 after: the end can't be 20
    assert "European: NO FIGURE, the two lines hide each other at Fri 12/25 5 am and its own readings either side disagree" in r, r


def test_missing_point_gives_that_family_no_figure():
    code, out, _ = run(saved("2026122200", missing=[5]))
    assert code == 0 and "European: NO FIGURE, no reading at Wed 12/23 5 am (missing: line not found)" in out, out
    assert "European ensemble no figure, American 11\"" in out
    code, out, _ = run(saved("2026122200", missing=[9]))   # only inside the window: the total stands, the split doesn't
    assert 'European: 7.0". By report morning: Thu 12/24 no reading, Fri 12/25 no reading' in out, out


def test_a_misread_step_is_not_used():
    code, out, _ = run(saved("2026122200", gefs=[*GE[:5], 2, *GE[6:]]))   # a total that falls: plausible() fails it
    assert code == 0 and "American: NO FIGURE, no reading at Wed 12/23 5 am (falls below an earlier step (8))" in out, out


def test_refused_file_falls_back_to_the_run_before_and_says_so():
    bad = {"run": "2026122200", "status": "refused", "reason": "time axis"}
    code, out, err = run(bad)
    assert (code, out) == (1, "") and "no family total, JHRV" in err and "picture refused: time axis" in err, err
    code, out, _ = run(bad, saved("2026122112"))
    assert code == 0 and "NOT THE NEWEST RUN: run 00z Tue 12/22 not used: picture refused: time axis" in out
    assert "run 12z Mon 12/21 (started 29 h ago)" in out


def test_window_outside_the_run():
    code, out, err = run(saved("2026122200"), last="2026-12-27")
    assert (code, out) == (1, "") and "its chart ends Fri 12/25 5 pm, before Sun 12/27 5 am" in err, err
    code, out, err = run(saved("2026122200"), first="2026-12-22", last="2026-12-22")
    assert code == 1 and "it began after the window starts (Mon 12/21 5 am)" in err, err
    code, out, _ = run(saved("2026122112"), first="2026-12-22", last="2026-12-22")   # starts with the window: 0" at hour 0
    assert code == 0 and 'European: 2.0"' in out, out


def test_earlier_runs_go_back_a_day_over_the_same_mornings():
    half = saved("2026122112", ecmwf=[x / 2 for x in EC])   # 12z Dec 23 = step 7, 12z Dec 25 = step 15: 5 - 2 = 3.0
    day = saved("2026122100", ecmwf=[*EC, 11, 11], gefs=[*GE, 22, 22], lat=43.6)   # steps 9 and 17: 11 - 6 and 22 - 12
    code, out, _ = run(saved("2026122200"), half, day, saved("2026122000"))
    assert code == 0
    tail = out.split("earlier runs:\n")[1].splitlines()
    assert tail[0] == '    12z Mon 12/21: European 3.0", now +4.0, American 12.0", now -1.0', tail
    assert tail[1] == '    00z Mon 12/21: European 5.0", now +2.0, American 10.0", now +1.0; read at another point (43.6 -110.871)', tail
    assert len(tail) == 2, "stops at the first run a day older"


def test_a_missing_day_compares_with_the_run_before_it():
    long = saved("2026122000", ecmwf=[*EC, *[12] * 8], gefs=[*GE, *[30] * 8])
    code, out, _ = run(saved("2026122200"), long)
    assert code == 0 and '00z Sun 12/20: European 2.0", now +5.0, American 10.0", now +1.0' in out, out


def test_stale_marked_then_refused():
    j = saved("2026122200")
    assert "STALE" not in run(j, now=NOW + dt.timedelta(hours=8))[1]
    out = run(j, now=NOW + dt.timedelta(hours=20))[1]
    assert "(STALE, 37 h old)" in out and "(00z Tue 12/22 run, STALE)" in out, out
    code, out, err = run(j, now=NOW + dt.timedelta(hours=32))
    assert (code, out) == (1, "") and "is 49 h old: too old" in err, err
    assert run(j, now=NOW - dt.timedelta(hours=18))[0] == 1, "a run from after `now` is not read"


NO_TEXT = "NOTE Alta's check against Utah's text page wasn't in yet for run 00z Tue 12/22: these amounts are read with the chart's own check only."


def test_alta_is_checked_against_its_text_run():
    ts = saved("2026122200")["times"]
    text = {"run": "2026122200", "tables": {"snow_total": {"times": ts, "rows": {"Min": [0] * 16, "Max": [19] * 16}}}}
    code, out, _ = run(saved("2026122200"), site="CLN", text=text)
    assert code == 0 and 'European: 7.0"' in out and "American: NO FIGURE, no reading at Fri 12/25 5 am (outside the pooled" in out and "text page" not in out, out
    # there but broken: refused, never the weaker check
    for bad in ("{", "[]", {"run": "2026122200"}, {"run": "2026122200", "tables": {}}, {"tables": text["tables"]}):
        code, out, err = run(saved("2026122200"), site="CLN", text=bad, name="2026122200")
        assert (code, out) == (1, "") and "unreadable file" in err, (bad, err)


def test_alta_before_its_text_run_has_the_charts_own_check():
    j = saved("2026122200")
    other = {"run": "2026122112", "tables": {"snow_total": {"times": j["times"], "rows": {"Min": [0] * 16, "Max": [1] * 16}}}}
    for kw in ({}, {"text": other, "name": "2026122200"}):                   # no file, or one that holds another run
        code, out, err = run(j, site="CLN", **kw)
        assert (code, err) == (0, "") and NO_TEXT in out and 'For the brief: European ensemble 7", American 11" (00z Tue 12/22 run).' in out, (out, err)
    low = {**j, "y_range": [0.0, 15.0]}                                      # the axis still bounds it
    assert "American: NO FIGURE, no reading at Fri 12/25 5 am (outside the chart's snow axis (0-15))" in run(low, site="CLN")[1]
    del j["y_range"]                                                         # the first reader's files: no upper bound
    assert 'American 11"' in run(j, site="CLN")[1] and "unreadable file" in run(j)[2]
    old = saved("2026122100", ecmwf=[*EC, 11, 11], gefs=[*GE, 22, 22])       # an earlier run without one says so on its own line
    out = run(saved("2026122200"), old, site="CLN")[1]
    assert out.count("the chart's own check only") == 2 and out.rstrip().endswith("; no text page, the chart's own check only"), out
    assert "text page" not in run(saved("2026122200"), old)[1], "no other site has one"


def test_split_check():
    def fam(e, g):
        return {"ecmwf": {"total": e}, "gefs": {"total": g}}
    def say(e, g, site="JHRV", lead=3, mornings=3):
        return ft.split_check(fam(e, g), site, lead, mornings)
    assert "SPLIT: the middle of the two is 13 to 14\"" in say((8.6, 10.3), (17.6, 17.6)), "Jackson, Dec 25 to 27 2026"
    assert say((6.0, 6.0), (10.0, 10.0)).startswith("SPLIT: the middle of the two is 8\"") and "Colorado" not in say((6.0, 6.0), (10.0, 10.0))
    assert "2 or 3 mornings and this is 4" in say((6.0, 6.0), (12.0, 12.0), mornings=4) and "this is 1" in say((6.0, 6.0), (12.0, 12.0), mornings=1)
    assert "stops at the morning 9" in say((6.0, 6.0), (12.0, 12.0), lead=8) and "SPLIT:" in say((6.0, 6.0), (12.0, 12.0), lead=7)
    assert "hide each other" in say((3.0, 12.0), (4.0, 13.0))
    assert say((6.0, 6.0), (9.9, 9.9)) == say((9.0, 9.0), (13.1, 13.1)) == "Split check: no split.", "under 4 in, or under 1.5 times"
    assert "may be a split" in say((5.0, 8.0), (10.0, 10.0)) and "middle of" not in say((5.0, 8.0), (10.0, 10.0))
    assert say((0.0, 0.0), (4.0, 4.0)).startswith("SPLIT")
    for lead, want in ((2, "covers first mornings"), (3, "SPLIT:"), (8, "SPLIT:"), (9, "covers first mornings")):
        assert want in say((6.0, 6.0), (12.0, 12.0), lead=lead, mornings=2), lead
    assert "can't be made" in ft.split_check({"ecmwf": {"why": "x"}, "gefs": {"total": (1, 1)}}, "JHRV", 3, 3)


def test_colorado_start():
    fam = lambda e, g: {"ecmwf": {"total": e}, "gefs": {"total": g}}  # noqa: E731
    start = lambda e, g, site="STORM", lead=3, mornings=3: ft.colorado_start(fam(e, g), site, lead, mornings)  # noqa: E731
    one = lambda x: (x, x)  # noqa: E731
    assert start(one(10), one(5)).startswith('COLORADO\'S START: 9", 70% of the European and 30% of the American, split or not.'), "8.5 rounds up"
    assert start(one(7), one(6)).startswith('COLORADO\'S START: 7"') and "far more" not in start(one(7), one(6)) + start(one(15), one(5)), "no split, or the European the higher"
    assert start((14.1, 15.6), one(5.5)).startswith('COLORADO\'S START: 12 to 13"'), "Steamboat, Jan 2 to 4 2027, 00z Dec 29: a range stays a range"
    assert "far more: past storms like it" in start(one(5), one(12)) and "far more" not in start((5, 9), one(12)), "only when every reading makes it a split"
    assert "far more" not in start(one(5), one(12), site="SMASS") and "far more" in start(one(5), one(12), site="SCEC2")
    assert [bool(start(one(9), one(9), site=x)) for x in (*ft.COLORADO, "CLN", "JHRV")] == [True] * 5 + [False] * 2
    for lead, mornings, ok in ((2, 3, 0), (3, 1, 0), (3, 4, 0), (7, 3, 1), (8, 3, 0), (8, 2, 1), (9, 2, 0)):
        assert bool(start(one(9), one(11), lead=lead, mornings=mornings)) == bool(ok), (lead, mornings)
    assert start((3.0, 12.0), (4.0, 13.0)) is None and ft.colorado_start({"ecmwf": {"why": "x"}, "gefs": {"total": (9, 9)}}, "STORM", 3, 3) is None
    line = ft.split_check(fam(one(12), one(5)), "STORM", 3, 3, "x")
    assert line.startswith("SPLIT: the two are far apart.") and "Colorado's start below, never at the American alone" in line and "middle" not in line
    assert "may be a split" in ft.split_check(fam((5, 8), one(10)), "STORM", 3, 3, "x") and "no split" in ft.split_check(fam(one(7), one(6)), "STORM", 3, 3, "x")
    out = run(saved("2026122100", ecmwf=[*EC, 11, 11], gefs=[*GE, 22, 22]), site="STORM")[1]       # 5 and 10
    assert "COLORADO'S START: 7\"" in out and "far more: past" in out and "SPLIT: the two are far apart" in out and out.index("SPLIT:") < out.index("COLORADO'S START") < out.index("Same mornings"), out
    assert "COLORADO'S START" not in run(saved("2026122200"), site="CLN")[1] + run(saved("2026122200"))[1]


def test_storm_temperature_at_jackson():
    ends, now = ft.edges(dt.date(2027, 1, 5), dt.date(2027, 1, 6)), dt.datetime(2026, 12, 31, 18, tzinfo=dt.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)

        def put(crest, run="2026123112"):
            for f in ft.CHART:
                j = {"every_h": 6, "sum": {"JHRV": [list(range(0, 410, 10))]}, "water": {"JHRV": list(range(0, 410, 10))}} | ({"crest": {"JHRV": [crest] * 40}} if crest is not None else {})
                (tmp / "snow15" / f).mkdir(parents=True, exist_ok=True)
                (tmp / "snow15" / f / f"{run}.json").write_text(json.dumps(j))
        say = lambda site="JHRV", lead=5, mornings=2: ft.storm_temperature(tmp, site, (ends[0], ends[-1]), now, lead, mornings)  # noqa: E731
        assert say() is None, "no chart run"
        for t, word in ((-110, "COLD, -11 or colder"), (-109, "in between: say nothing"), (-71, "in between"), (-70, "MILD, -7 or milder")):
            put(t)
            assert f"about {t / 10:.1f} C" in say() and word in say(), (t, say())
        assert [say(lead=x) is None for x in (3, 4, 8, 9)] == [True, False, False, True] and say("CLN") is None and say("STORM") is None and say(mornings=1) is None
        put(None)
        assert say() is None, "never read back from the ratio at Jackson"
        put(-150, "2026123100")
        assert "00z Thu 12/31" in say(), "an older run that holds the temperature"


def test_alta_start():
    fam = lambda e, g: {"ecmwf": {"total": e}, "gefs": {"total": g}}  # noqa: E731
    start = lambda e, g, site="CLN", lead=3, mornings=3, first=dt.date(2027, 1, 1): ft.alta_start(fam(e, g), site, first, lead, mornings)  # noqa: E731
    assert start((13.3, 13.3), (20.3, 20.3), lead=7).startswith('ALTA\'S START: 18", the middle of the two (17") raised by a tenth')
    for first, ok in ((dt.date(2026, 12, 31), 0), (dt.date(2027, 1, 1), 1), (dt.date(2027, 4, 10), 1), (dt.date(2027, 4, 11), 0), (dt.date(2026, 11, 20), 0)):
        assert bool(start((9.0, 9.0), (11.0, 11.0), first=first)) == bool(ok), first
    assert start((9.0, 9.0), (11.0, 11.0)).startswith('ALTA\'S START: 11"'), "split or not"
    assert 'START: 11 to 13", the middle of the two (10 to 12")' in start((8.0, 12.0), (12.0, 12.0)), "a range stays a range"
    assert start((4.0, 4.0), (5.9, 5.9)) is None and start((4.0, 4.0), (6.0, 6.0)), "a middle of 5 in or more"
    assert start((9.0, 9.0), (11.0, 11.0), site="JHRV") is None, "Alta only"
    for lead, mornings, ok in ((2, 3, 0), (3, 1, 0), (3, 4, 0), (7, 3, 1), (8, 3, 0), (8, 2, 1), (9, 2, 0)):
        assert bool(start((9.0, 9.0), (11.0, 11.0), lead=lead, mornings=mornings)) == bool(ok), (lead, mornings)
    assert start((3.0, 12.0), (4.0, 13.0)) is None, "the two lines hide each other"
    assert ft.alta_start({"ecmwf": {"why": "x"}, "gefs": {"total": (9, 9)}}, "CLN", dt.date(2027, 1, 1), 3, 3) is None
    at = lambda e, g, line=None: ft.split_check(fam(e, g), "CLN", 3, 3, line)  # noqa: E731
    assert "start the most likely at Alta's start below, never" in at((6.0, 6.0), (12.0, 12.0), "x") and "start the most likely at the middle, never" in at((6.0, 6.0), (12.0, 12.0))
    assert "start at Alta's start below" in at((5.0, 8.0), (10.0, 10.0), "x") and "no middle" in at((5.0, 8.0), (10.0, 10.0)), "one answer, not two"


JAN = dt.datetime(2027, 1, 1, 17, tzinfo=dt.timezone.utc)      # 10 am MST


def chart(water, c, run="2027010100", steps=60, corrected=True, own=None):
    """One saved 15-day chart run at Alta: `water` inches every 6 h at `c` C 400 m above the stake (or one for each step), made into snow as app_radar.py does; two members, a fifth either side. own: the temperature saved with it, none in the older files."""
    each = lambda x: x if isinstance(x, list) else [x] * steps  # noqa: E731
    snow, wet = [0.0], [0.0]
    for i, (w, t) in enumerate(zip(each(water), each(c))):
        by = 1 if not corrected else ar.NEAR["CLN"][1] * float(ar.bend("CLN", t)) if 6 * i + 6 <= ar.NEAR["CLN"][0] else ar.TRIM["CLN"]
        snow.append(snow[-1] + w * by * (t - ar.FIT[0]) / ar.FIT[1])
        wet.append(wet[-1] + w)
    return {"run": run, "every_h": 6, "sum": {"CLN": [[round(10 * k * x) for x in snow] for k in (.8, 1.2)]}, "water": {"CLN": [round(100 * x) for x in wet]},
            **({"trim": {"CLN": ar.TRIM["CLN"]}, "bend": ar.bent()} if corrected else {}), **({} if own is None else {"crest": {"CLN": [round(10 * x) for x in each(own)]}})}


def alta(*charts, first="2027-01-04", last="2027-01-05", now=JAN, gefs=(22, 22, 22, 22), missing=(), site="CLN"):
    """What is printed at Alta. Utah's 00z run of now's day: European 7.0" and American 10.0" for the third and fourth mornings after it, 60 to 108 h in."""
    j = saved(f"{now:%Y%m%d}00", [*EC, 11, 13, 13, 13], [*GE, *gefs], missing=missing)
    text = {"run": j["run"], "tables": {"snow_total": {"times": j["times"], "rows": {"Min": [0] * 20, "Max": [99] * 20}}}}
    code, out, err = run(j, first=first, last=last, site=site, now=now, text=text, charts=charts)
    assert (code, err) == (0, ""), err
    return out


OLD = 'ALTA\'S START: 9", the middle of the two (8") raised by a tenth'
NOT = "The 15-day chart isn't used for Alta's start: "


def test_alta_starts_at_the_charts_middle():
    eu, us = ("european", chart(.2, -10)), ("american", chart(.1, -10))
    out = alta(eu, us)
    # 60 to 84 h: 4 x 0.2" x 12.68 to 1 x 0.94 x 0.971 (the bend at -10 C) = 9.3"; 84 to 108 h: 4 x 0.2" x 12.68 x 0.9 = 9.1"
    assert 'ALTA\'S START: 14", the middle of the 15-day chart\'s European (18.4") and American (9.2") averages for these mornings, split or not (00z Fri 1/1 run; about -10.' in out, out
    assert "raised by a tenth" not in out and NOT not in out and 'European ensemble 7", American 10"' in out and "Split check: no split." in out, "one start; Utah's lines as drawn\n" + out
    assert "ALTA'S START: 14\"" in alta(eu, us, missing=[9]), "a Utah family without a figure doesn't stop it"
    out = alta(eu, us, gefs=(30, 30, 30, 30))
    assert "SPLIT: the middle of the two is 12\". Give both families; start the most likely at Alta's start below, never" in out and "ALTA'S START: 14\"" in out, out
    fam = {"ecmwf": {"total": (5.0, 8.0)}, "gefs": {"total": (10.0, 10.0)}}
    assert ft.split_check(fam, "CLN", 3, 3, "x", True).endswith("start at Alta's start below.") and ft.split_check(fam, "CLN", 3, 3, "x").endswith("below, whose middle is a range.")


def test_a_warm_storm_at_alta_starts_as_before():
    warm = ("european", chart(.2, -5)), ("american", chart(.2, -5))
    out = alta(*warm)
    assert OLD in out and NOT + "a warm storm, where it reads high: about -5." in out and "00z Fri 1/1 run" in out, out
    assert out.replace(out[out.index("  " + NOT):out.index("  Same mornings")], "") == alta().replace("  " + NOT + "no saved run from the last 48 h holds these mornings for both the European and the American.\n", "")
    out = alta(*((f, chart(.2, -5, "2027120100")) for f in ft.CHART), first="2027-12-04", last="2027-12-05", now=JAN.replace(month=12))
    assert "ALTA'S START" not in out and "Split check: no split." in out and NOT + "a warm storm" in out, "before January 1 there is no tenth\n" + out
    for eu, us, start in ((.3, .1, 1), (.1, .3, 0)):          # -12 and -4.5 C, by water: -10.1 and -6.4
        assert ("the 15-day chart's European (" in alta(("european", chart(eu, -12)), ("american", chart(us, -4.5)))) == bool(start), "both families together, by water"


def test_the_models_own_temperature_decides_where_the_file_has_it():
    both = lambda c, own: tuple((f, chart(.2, c, own=own)) for f in ft.CHART)  # noqa: E731
    out = alta(*both(-8.2, -6.4))                                     # the ratio reads -8.2, the model had -6.4
    assert OLD in out and NOT + "a warm storm, where it reads high: about -6.4 C 400 m above the stake, the model's own temperature, and -7 C or warmer counts" in out, out
    assert "about -8.2 C 400 m above the stake, the model's own temperature: not a warm storm)" in (out := alta(*both(-6.4, -8.2))) and "of the 15-day chart's" in out, out
    assert "the model's own temperature: not" in alta(*both(-9, -7.06)) and "a warm storm" in alta(*both(-9, -7.04)), "to a tenth, and -7.0 counts"
    out = alta(*both(-10, None))
    assert "read back from the chart's snow ratio, since the run was saved without its temperature: not a warm storm)" in out, out
    mixed = ("european", chart(.2, -10, own=-6)), ("american", chart(.2, -10))
    assert "about -8.0 C 400 m above the stake, read back" in (out := alta(*mixed)), "one file with, one without: each by what it has, and the line says so\n" + out
    wet = [.1] * 14 + [.4] * 46                                       # the window is hours 60 to 108: 4 steps at 0.1", 4 at 0.4"
    out = alta(*((f, chart(wet, -10, own=[-10] * 14 + [-5] * 46)) for f in ft.CHART))
    assert "about -6.0 C" in out, "each step by its water\n" + out
    short = chart(.2, -10, own=[-6] * 59)
    assert NOT + "no saved run" in alta(("european", short), ("american", short)), "a step without its temperature: no run"


def test_the_charts_temperature_in_the_bends_hours():
    for c in (-14, -10, -7.5, -5, 0):
        for j in (chart(.5, c), chart(.5, c, corrected=False)):       # a run saved before the corrections has neither
            snow, water = [sum(x) / 20 for x in zip(*j["sum"]["CLN"])], [x / 100 for x in j["water"]["CLN"]]
            read = ft.warmth(snow, water, j.get("trim", {}).get("CLN", 1), j["bend"]["CLN"] if "bend" in j else [[0, 1], [1, 1], 0, 1], 6)
            assert max(abs(x - c) for x in read) < .3, (c, read)
    early = [.3] * 14 + [0] * 46                                      # all of it inside the first 84 h, at -7.5 C: with the flat 10% undone instead it would read -6.2, warm
    assert "of the 15-day chart's" in alta(*((f, chart(early, -7.5)) for f in ft.CHART))
    assert NOT + "a warm storm" in alta(*((f, chart(early, -6.5)) for f in ft.CHART))


def test_the_chart_starts_with_the_morning_of_january_4():
    both = ("european", chart(.2, -10)), ("american", chart(.1, -10))
    assert ft.CHART_FROM == dt.date(2027, 1, 4)
    out = alta(*((f, j | {"run": "2026123100"}) for f, j in both), first="2027-01-03", last="2027-01-04", now=JAN - dt.timedelta(days=1))
    assert OLD in out and out == alta(first="2027-01-03", last="2027-01-04", now=JAN - dt.timedelta(days=1)), "what was printed before, and nothing more"
    was, ft.chart = ft.chart, lambda *a: ("2027010100", {"european": 12.0, "american": 8.0}, -10.0, True)
    try:
        start = lambda y, m, d, site="CLN", lead=3, n=3: ft.chart_start(None, site, dt.date(y, m, d), lead, n, None, JAN)  # noqa: E731
        for day, ok in (((2027, 1, 3), 0), ((2027, 1, 4), 1), ((2027, 4, 10), 1), ((2027, 4, 11), 0), ((2027, 11, 17), 0), ((2027, 11, 18), 1), ((2028, 1, 1), 1)):
            assert bool(start(*day)[0]) == bool(ok) and start(*day)[1] is None, day
        for lead, n, ok in ((2, 3, 0), (3, 1, 0), (3, 4, 0), (7, 3, 1), (8, 3, 0), (8, 2, 1), (9, 2, 0)):
            assert start(2027, 1, 9, lead=lead, n=n) != (None, None) if ok else start(2027, 1, 9, lead=lead, n=n) == (None, None), (lead, n)
        assert start(2027, 1, 9, "JHRV") == (None, None), "Alta only"
    finally:
        ft.chart = was


def test_when_the_chart_is_not_used_a_line_says_why():
    none = NOT + "no saved run from the last 48 h holds these mornings for both the European and the American."
    eu, us = ("european", chart(.2, -10)), ("american", chart(.1, -10))
    out = alta(("european", chart(.05, -10)), ("american", chart(.05, -10)))
    assert OLD in out and NOT + 'its middle is 4.6", under 5" (00z Fri 1/1 run).' in out, out
    cut = {**us[1], "sum": {"CLN": [x[:18] for x in us[1]["sum"]["CLN"]]}, "water": {"CLN": us[1]["water"]["CLN"][:18]}}      # to hour 102
    for what, files in (("nothing saved", ()), ("one family", (eu,)), ("the other", (us,)), ("too short", (eu, ("american", cut))), ("not Alta's", (eu, ("american", us[1] | {"sum": {}}))), ("broken", (eu, ("american", us[1] | {"trim": None}))), ("no steps", (eu, ("american", us[1] | {"every_h": 0}))),
                        ("48 h and more old", [(f, chart(.2, -10, "2026123012")) for f in ft.CHART]), ("after now", [(f, chart(.2, -10, "2027010200")) for f in ft.CHART])):
        out = alta(*files)
        assert OLD in out and none in out, what + "\n" + out
    older = [(f, chart(.2, -10, "2026123112")) for f in ft.CHART]                                                    # 29 h old: 72 to 120 h of it, and both have it
    assert "ALTA'S START: 18\"" in (out := alta(eu, *older)) and "12z Thu 12/31 run;" in out, "the newest run both have\n" + out
    assert "ALTA'S START: 14\"" in (out := alta(eu, us, *older)) and "(00z Fri 1/1 run;" in out, "the newest\n" + out
    assert "12z Thu 12/31 run, STALE, 33 h old;" in alta(eu, *older, now=JAN + dt.timedelta(hours=4))
    with tempfile.TemporaryDirectory() as t:
        for f, j in (eu, us):
            (pathlib.Path(t) / "snow15" / f).mkdir(parents=True)
            (pathlib.Path(t) / "snow15" / f / f"{j['run']}.json").write_text(json.dumps(j))
        for before, ok in ((0, 1), (6, 0)):
            t0 = ft.run_time("2027010100")
            assert bool(ft.chart(pathlib.Path(t), (t0 - dt.timedelta(hours=before), t0 + dt.timedelta(hours=48)), JAN)) == bool(ok), "a run that began after the window starts"


def test_without_numpy_the_rest_still_prints():
    files = [(f, chart(.2, -10)) for f in ft.CHART]
    held, sys.modules["numpy"] = sys.modules.get("numpy"), None
    try:
        out = alta(*files)
    finally:
        sys.modules["numpy"] = held
    assert OLD in out and NOT + "import of numpy" in out and "pip install numpy" in out, out


def test_no_other_site_reads_the_chart():
    both = [(f, chart(.2, -10) | {k: dict.fromkeys(("CLN", "JHRV"), chart(.2, -10)[k]["CLN"]) for k in ("sum", "water")}) for f in ft.CHART]
    out = alta(*both, site="JHRV").replace("the chart's own check", "")
    assert "START" not in out and "isn't used" not in out and out == alta(site="JHRV").replace("the chart's own check", ""), "without the AI's run there are no snow words, and nothing else reads it\n" + out


def flat(snow, water, run="2027010100", sites=("CLN", "JHRV"), steps=60):
    """One saved chart run: inches of snow and of water in each 6 h step (one number: the same in every step), two members a fifth either side."""
    each = lambda x: x if isinstance(x, list) else [x] * steps  # noqa: E731
    add = lambda v, k: [round(k * sum(each(v)[:i])) for i in range(steps + 1)]  # noqa: E731
    return {"run": run, "every_h": 6, "sum": {c: [add(snow, 8), add(snow, 12)] for c in sites}, "water": {c: add(water, 100) for c in sites}}


def three(eu, us, **kw):
    """The files of one run the page can draw: the AI ensemble has it too, and its own ratio (30 to 1) must never count."""
    return ("european", flat(*eu, **kw)), ("american", flat(*us, **kw)), ("european-ai", flat(3, .1, **kw))


def words(out):
    return next((x.strip() for x in out.splitlines() if x.strip().startswith("SNOW WORDS")), None)


def test_snow_words_are_the_european_and_the_americans_snow_over_their_water():
    # a morning is 4 steps. European 8" on 0.40", American 4" on 0.40": 12" on 0.80" is 15 to 1
    for site in ("CLN", "JHRV"):
        got = words(alta(*three((2, .1), (1, .1)), site=site))
        assert got.startswith("SNOW WORDS, as the app has them (15-day chart, 00z Fri 1/1 run): Mon 1/4 15 to 1, light (European 20, American 10); Tue 1/5 15 to 1, light (European 20, American 10). All together 15 to 1, light"), got
    assert "SNOW" not in run(saved("2026122200"), site="STORM")[1], "only where the page has the chart"


def test_the_words_change_at_the_pages_lines():
    for snow, water, want in ((1.47, .1, "15 to 1, light"), (1.43, .1, "14 to 1, medium"), (1.17, .1, "12 to 1, medium"), (1.13, .1, "11 to 1, dense"), (.97, .1, "10 to 1, dense"), (.93, .1, "9 to 1, heavy"), (1.97, .1, "20 to 1, blower"), (1.93, .1, "19 to 1, light"), (.6, .1, "6 to 1, heavy")):
        got = words(alta(*three((snow, water), (snow, water))))
        assert f"Mon 1/4 {want};" in got, (snow, got)
    assert "Mon 1/4 too little snow for a ratio" in words(alta(*three((.12, .01), (.12, .01)))) and "Mon 1/4 13 to 1, medium" in words(alta(*three((.26, .02), (.26, .02))))


def test_the_words_are_the_apps():
    page, charts, old = ((HERE.parent / p).read_text(encoding="utf-8") for p in ("v2/pages.js", "v2/charts.js", "app/app.js"))
    got = re.search(r"SNOW_IS = (\[\[.*?\]\]),", charts)
    ends, names = zip(*ft.ad.DENSITY)
    assert json.loads(got[1]) == [[low, w] for low, w in zip([0, *(x + 1 for x in ends[:-1])], names)][::-1] and "word: snowIs(slr)" in page
    dense, medium, light, blower = (x + 1 for x in ends[:-1])
    key = f"{dense - 1}:1 or less is heavy, {dense} or {medium - 1} dense, {medium} to {light - 1} medium, {light} to {blower - 1} light, {blower} or more blower."
    assert key in charts and key in old and f'slr <= {dense - 1} ? "heavy " : slr <= {medium - 1} ? "dense " : slr >= {blower} ? "blower " : slr >= {light} ? "light " : ""' in old
    assert "fell >= 0.5 && water > 0 ? Math.round(fell / water)" in page and 'MIX = ["European", "American"]' in charts, "the same sum"


def test_the_words_come_from_the_run_the_page_draws():
    new, old = three((1, .1), (1, .1)), three((1.5, .1), (1.5, .1), run="2026123112")
    assert "00z Fri 1/1 run): Mon 1/4 10 to 1, dense" in words(alta(*old, *new))
    assert "12z Thu 12/31 run): Mon 1/4 15 to 1, light" in words(alta(*old, *new[:2])), "the AI ensemble isn't in yet"
    assert "12z Thu 12/31 run): Mon 1/4" in words(alta(*old, *new[1:])), "nor the European"
    assert "12z Thu 12/31 run): Mon 1/4" in words(alta(*old, *new[1:], ("european", new[0][1] | {"sum": {}}))), "a broken file"
    assert "run, STALE, 33 h old): " in words(alta(*old, now=JAN + dt.timedelta(hours=4)))
    late = words(alta(*three((1, .1), (1, .1), run="2026123012")))
    assert late == "SNOW WORDS: none, no run of the 15-day chart from the last 48 h is saved whole. Say cold or mild, and none of its words." and words(alta()) == late


def test_a_morning_the_run_holds_only_in_part_counts_what_it_holds():
    snow, now = [3.0, 1.0] + [0] * 58, JAN + dt.timedelta(hours=2)         # the 12z run: its first two steps, then nothing
    out = run(saved("2027010100"), first="2027-01-02", last="2027-01-03", now=now, charts=three((snow, [.2, .2] + [0] * 58), (snow, [.2, .2] + [0] * 58), run="2027010112"))[1]
    assert "Sat 1/2 10 to 1, dense; Sun 1/3 too little snow for a ratio. All together 10 to 1, dense." in words(out), out


def test_a_morning_the_run_never_held_says_so():
    snow, now = [1.0] * 60, JAN + dt.timedelta(hours=24)                   # the 12z run on Jan 2: that morning's report was at its start
    out = run(saved("2027010100"), first="2027-01-02", last="2027-01-03", now=now, charts=three((snow, [.1] * 60), (snow, [.1] * 60), run="2027010212"))[1]
    assert "Sat 1/2 over before the run began; Sun 1/3 10 to 1, dense." in words(out), out


def test_the_words_are_there_when_utahs_chart_is_not():
    code, out, err = run(first="2027-01-14", last="2027-01-16", now=JAN, charts=three((1.3, .1), (1.3, .1)))
    assert code == 1 and "no saved run" in err and out.count("\n") == 1, (out, err)
    assert "Thu 1/14 13 to 1, medium; Fri 1/15 13 to 1, medium; Sat 1/16 past the chart's end." in out and "All together" not in out, out


def test_split_line_is_printed_and_counts_from_the_run():
    ec, far = EC + [11, 11, 12, 12], GE + [30, 32, 34, 36]
    for now in (NOW, NOW + dt.timedelta(hours=20)):      # the same run read a day later gives the same line
        out = run(saved("2026122200", ecmwf=ec, gefs=far), now=now, first="2026-12-25", last="2026-12-26")[1]
        assert "SPLIT: the middle of the two is" in out, out
    out = run(saved("2026122200", ecmwf=ec, gefs=far), first="2026-12-24", last="2026-12-26")[1]
    assert "days after the run's date and this is 2" in out, out


def test_plain_refusals():
    for want, kw in (("only CLN, JHRV", {"site": "GTFM"}), ("last morning is before", {"last": "2026-12-23"})):
        code, out, err = run(saved("2026122200"), **kw)
        assert (code, out) == (1, "") and want in err, err
    assert "no saved run" in run()[2]
    j = saved("2026122200")
    del j["flags"]
    assert "unreadable file" in run(j)[2]


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
