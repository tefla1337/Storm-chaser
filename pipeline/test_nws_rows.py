#!/usr/bin/env python3
"""Offline checks for pipeline/nws_rows.py. No network, no pytest: python3 pipeline/test_nws_rows.py (exits 1 on a failure)."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nws_rows as n  # noqa: E402
import score_forecasts as sf  # noqa: E402

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 21, 17, 28, tzinfo=UTC)   # 10:28 am MST
HEAD = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,"
        "pw_ml,pw_lo,pw_hi,method,writer")
D22, D23 = dt.date(2026, 12, 22), dt.date(2026, 12, 23)


def grid(start, snow, update="2026-12-21T15:02:09+00:00", **kw):
    """A stored site grid whose 6 h steps start at `start` (UTC)."""
    t0 = dt.datetime.fromisoformat(start).replace(tzinfo=UTC)
    return {"wfo": "SLC", "elev_ft": 9436, "update": update,
            "rows": [{"t": (t0 + dt.timedelta(hours=6 * i)).strftime("%Y-%m-%dT%H:%MZ"), "snow_in": x}
                     for i, x in enumerate(snow)], **kw}


def snap(stem, g, site="CLN"):
    return stem, {"sites": {site: g}}


# Alta, the grid stored Dec 21 2026 17:11Z: Monday 5 am MST on (its text periods summed to 11-22", midpoint 16.5")
ALTA = [3.8, 3.6, 0.6, 0.0, 1.8, 2.0, 1.0, 0.3, 0.2, 0.0, 0.0, 0.0, 9.0, 9.0, 9.0, 9.0]
GOOD = snap("202612211711", grid("2026-12-21T12:00", ALTA))


def line(source="system", site="CLN", a="2026-12-22", b="2026-12-23", issued="2026-12-21", note="x"):
    return f"{issued},{site},{a},{b},0.9,0.6,1.3,12,high,{source},{note},8,17,{a},{b},,,,m3,opus-5.5/scan"


def log(*lines):
    return list(csv.DictReader([HEAD, *lines]))


def refused(snaps, a=D22, b=D23, now=NOW, site="CLN"):
    try:
        n.window(snaps, site, a, b, now)
    except ValueError as e:
        return str(e)
    raise AssertionError("not refused")


def test_sums_each_step_once():
    ml, note = n.window([GOOD], "CLN", D22, D23, NOW)
    assert ml == "13.1"
    assert note == ("grid-steps NWS SLC grid issued Mon 12/21 08:02 MT; issued inside its first step; "
                    "cell 9436 ft; fetch 202612211711Z; "
                    "steps 3.8 3.6 0.6 0 1.8 2 1 0.3"), note
    assert n.window([GOOD], "CLN", D22, D22, NOW)[0] == "8.0" and n.window([GOOD], "CLN", D23, D23, NOW)[0] == "5.1"


def test_12z_is_the_nearest_step_edge_at_every_stated_stake():
    assert [t.isoformat() for t in (n.needed(D22, D22)[0], n.needed(D22, D22)[-1])] == \
        ["2026-12-21T12:00:00+00:00", "2026-12-22T06:00:00+00:00"]
    off = {}
    for site, xs in json.loads((HERE / "obs.json").read_text())["reports"].items():
        clock = next(x for x in xs if x.get("primary")).get("report_mt")
        if clock:
            for day in (dt.date(2027, 1, 15), dt.date(2027, 3, 20)):
                tz = dt.timezone(dt.timedelta(hours=-7)) if clock.endswith(" MST") else sf.MT
                at = dt.datetime.combine(day, dt.time.fromisoformat(clock.split()[0]), tz)
                off.setdefault(site, []).append((dt.datetime.combine(day, dt.time(12), UTC) - at).total_seconds() / 3600)
    assert off == {"CLN": [1, 1], "JHRV": [0, 1], "GTFM": [-2, -1], "STORM": [0, 1], "SCEC2": [0, 1], "CO070": [0, 1]}, \
        f"the header's stake clocks: {off}"


def test_uses_the_whole_grid_and_refuses_missing_or_blank_steps():
    d25, d26 = dt.date(2026, 12, 25), dt.date(2026, 12, 26)
    assert n.window([GOOD], "CLN", d25, d25, NOW)[0] == "36.0"             # the grid's last four steps
    assert n.window([GOOD], "CLN", D22, d25, NOW)[0] == "49.3"             # to the grid's last step
    assert "holds every step" in refused([GOOD], b=d26)                    # one morning past the end
    ends_blank = snap("202612211711", grid("2026-12-21T12:00", ALTA[:-1] + [None]))   # as the last stored row often is
    assert "holds every step" in refused([ends_blank], a=d25, b=d25)
    assert "holds every step" in refused([snap("202612211711", grid("2026-12-21T12:00", [3.8, None] + ALTA[2:]))])


def test_after_11am_uses_the_last_grid_that_has_the_first_step():
    late = snap("202612211931", grid("2026-12-21T18:00", [1.2] + ALTA[2:], update="2026-12-21T18:30:00+00:00"))
    ml, note = n.window([GOOD, late], "CLN", D22, D23, NOW.replace(hour=20))
    assert ml == "13.1" and "fetch 202612211711Z" in note, "one issue for every step, never two mixed"
    assert "fetch 202612211931Z" in n.window([GOOD, late], "CLN", D23, D23, NOW.replace(hour=20))[1]


def test_marks_a_grid_issued_inside_the_rows_first_step():
    def marked(update, a=D22):
        g = snap("202612211711", grid("2026-12-21T12:00", ALTA, update=update))
        return n.IN_STEP in n.window([g], "CLN", a, D23, NOW)[1]
    assert marked("2026-12-21T12:00:00+00:00") and marked("2026-12-21T15:02:09+00:00")
    assert not marked("2026-12-21T11:59:59+00:00"), "issued before the step began"
    assert not marked("2026-12-21T15:02:09+00:00", a=D23), "the first step is the row's own, not the grid's"
    assert f'"{n.IN_STEP}"' in " ".join(sf.__doc__.split()), "the scorer's reading rule names the mark"


def test_total_needs_no_row_and_writes_nothing():
    real = n.LOG

    def run(*args):
        o, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
            try:
                code = n.main(["--flow", str(t), "--total", *args], now=NOW)
            except SystemExit as x:
                code = x.code
        return code, o.getvalue(), e.getvalue()

    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "runs/nws").mkdir(parents=True)
        (t / "runs/nws/202612211711.json").write_text(json.dumps(GOOD[1]))
        n.LOG = t / "no-log-here.csv"
        try:
            ml, note = n.window([GOOD], "CLN", D22, D23, NOW)
            assert run("CLN", "2026-12-22", "2026-12-23") == \
                (0, f'CLN report mornings 2026-12-22..2026-12-23: {ml}" ({note})\n', "")
            for args, code, why in ((("CLN", "2026-12-25", "2026-12-26"), 1, "holds every step"),
                                    (("XXX", "2026-12-22", "2026-12-23"), 1, "no stored grid for this site"),
                                    (("CLN", "2026-12-23", "2026-12-22"), 1, "last morning is before the first"),
                                    (("CLN", "Tuesday", "2026-12-22"), 2, "Tuesday"),
                                    (("CLN", "2026-12-22", "2026-12-23", "--write"), 2, "writes nothing")):
                got = run(*args)
                assert got[0] == code and got[1] == "" and why in got[2], (args, got)
            assert not n.LOG.exists()
        finally:
            n.LOG = real


def test_total_says_when_a_newer_grid_is_partial():
    def go(*snaps, now=NOW.replace(hour=23), a=D22, b=D23):
        return n.newer_line(list(snaps), "CLN", a, b, now)
    new = grid("2026-12-21T18:00", [3.0, 1.0, 0.5, 2.0, 2.0, 1.0, 0.5, 0.0], update="2026-12-21T21:01:00+00:00")
    late = snap("202612212221", new)
    got = go(GOOD, late)
    assert "NOT THE NEWEST GRID: that total is from the Mon 12/21 08:02 MT issue. The Mon 12/21 14:01 MT issue" in got
    assert 'PARTIAL, its last 7 of 8 steps, from Mon 12/21 11:00 MT: 10.0"' in got and got.endswith('has 9.3" for those steps.')
    assert "(steps 3 1 0.5 2 2 1 0.5; issued inside its first step, so that step may hold only what is left); the older" in got
    before = go(GOOD, snap("202612212221", dict(new, update="2026-12-21T17:59:00+00:00")))
    assert "steps 3 1 0.5 2 2 1 0.5); the older" in before and n.IN_STEP not in before        # issued before that step began
    assert n.window([GOOD, late], "CLN", D22, D23, NOW.replace(hour=23)) == n.window([GOOD], "CLN", D22, D23, NOW), "the row's own number holds"
    assert go(GOOD, late, a=D23) is None                                    # the newest grid holds this window: it was used
    same = dict(new, update=GOOD[1]["sites"]["CLN"]["update"])
    assert go(GOOD, snap("202612212221", same)) is None                     # fetched later, the same issue
    assert go(GOOD, late, now=NOW) is None                                  # not fetched yet at this read
    hole = snap("202612212221", dict(new, rows=[r for i, r in enumerate(new["rows"]) if i != 3]))
    assert "no partial total" in go(GOOD, hole)
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "runs/nws").mkdir(parents=True)
        for stem, data in (GOOD, late):
            (t / f"runs/nws/{stem}.json").write_text(json.dumps(data))
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            n.main(["--flow", str(t), "--total", "CLN", "2026-12-22", "2026-12-23"], now=NOW.replace(hour=23))
    assert o.getvalue().startswith('CLN report mornings 2026-12-22..2026-12-23: 13.1" (') and "PARTIAL" in o.getvalue().split("\n")[1]


def test_refuses_stale_and_missing():
    old = snap("202612211621", grid("2026-12-21T12:00", ALTA, update="2026-12-21T02:00:00+00:00"))
    assert refused([old]) == "grid is STALE (15 h old)"                    # 15 h 28 min: over the 15 h limit
    assert n.window([old], "CLN", D22, D23, NOW.replace(minute=0)), "15 h exactly is not over it"
    now_partial = snap("202612211721", grid("2026-12-21T18:00", ALTA))
    assert "holds every step" in refused([old, now_partial])               # never falls back onto a stale grid
    assert refused([GOOD], site="JHRV") == refused([]) == "no stored grid for this site"


def test_one_row_per_window_we_called_today():
    rows = log(line(), line(), line("blind", a="2026-12-22", b="2026-12-22"), line(issued="2026-12-20", b="2026-12-22"),
               line("opensnow", a="2026-12-23"), line("nws", note="NWS SLC point text today 6-10"), line(site="JHRV"))
    out, why = n.rows(rows, [GOOD], NOW)
    assert [(r["site"], r["snow_from"], r["snow_to"], r["start"], r["end"]) for r in out] == \
        [("CLN", "2026-12-22", "2026-12-23", "2026-12-22", "2026-12-23")]
    assert why == ["no nws row, JHRV 2026-12-22..2026-12-23: no stored grid for this site"]
    assert n.rows(rows + log(line("nws", note="grid-steps x")), [GOOD], NOW)[0] == [], "already logged by this script"


def test_write_appends_once_and_dry_run_does_not():
    real = n.LOG
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "runs/nws").mkdir(parents=True)
        (t / "runs/nws/202612211711.json").write_text(json.dumps(GOOD[1]))
        n.LOG = t / "forecasts.csv"
        before = "# c\n" + HEAD + "\n" + line() + "\n"
        n.LOG.write_text(before)
        try:
            for args, count in (([], 0), (["--write"], 1), (["--write"], 1)):
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    assert n.main(["--flow", str(t), *args], now=NOW) == 0
                text = n.LOG.read_text()
                assert text.startswith(before) and text.count(",nws,") == count, args
        finally:
            n.LOG = real
    r = list(csv.DictReader(text.splitlines()[1:]))[-1]
    assert (r["snow_ml"], r["snow_lo"], r["snow_hi"], r["water_ml"], r["conf"], r["writer"]) == ("13.1", "", "", "", "", "")
    assert "," not in r["note"] and r["note"].startswith(sf.GRID_STEPS)

def test_a_grid_fetched_after_the_read_never_counts():
    later = snap("202612211817", grid("2026-12-21T12:00", [9.0] * 16))
    assert n.window([GOOD, later], "CLN", D22, D23, NOW)[0] == "13.1", "a later fetch never replaces the one held then"
    assert refused([later]) == "no stored grid for this site", "nor fills a gap"
    same_minute = snap("202612211728", grid("2026-12-21T12:00", [9.0] * 16))
    assert n.window([GOOD, same_minute], "CLN", D22, D23, NOW.replace(second=59))[0] == "13.1"
    assert n.window([GOOD, same_minute], "CLN", D22, D23, NOW.replace(minute=29))[0] == "72.0"


TEXT = line("nws", note="NWS SLC point text today 6-10")
DEC21 = dt.date(2026, 12, 21)
MADE = dt.datetime(2026, 12, 22, 3, 0, tzinfo=UTC)


def test_rebuild_makes_the_row_the_rule_gave_at_issue():
    later = snap("202612220117", grid("2026-12-21T12:00", [9.0] * 16, update="2026-12-22T01:00:00+00:00"))
    out, why = n.rebuild(log(line(), TEXT), [GOOD, later], DEC21, NOW, MADE)
    ml, note = n.window([GOOD], "CLN", D22, D23, NOW)
    normal = n.rows(log(line()), [GOOD], NOW)[0]
    assert not why and len(out) == 1 and {**out[0], "note": note} == normal[0], "same row as the scan would have logged"
    assert out[0]["issued"] == "2026-12-21" and out[0]["snow_ml"] == ml == "13.1"
    assert out[0]["note"] == (f"{note}; rebuilt 2026-12-22T03:00Z as of the brief's issue 2026-12-21T17:28:00Z from grids "
                              "fetched by then; replaces a text-period sum"), out[0]["note"]
    assert sf.is_rebuilt(out[0]) and not sf.is_rebuilt(normal[0]) and "," not in out[0]["note"]


def test_rebuild_refuses_and_skips():
    def go(*lines, snaps=(GOOD,), day=DEC21):
        return n.rebuild(log(*lines), list(snaps), day, NOW, MADE)
    assert go(TEXT, line("nws", note="grid-steps x").replace("opus-5.5/scan", "")) == ([], []), "already rebuilt, and a tagged row is not a refusal"
    assert go(line())[0] == [], "only windows an nws row was logged for"
    assert go(line("nws", issued="2026-12-20"))[0] == [], "only that day's rows"
    out, why = go(TEXT.replace("/scan", "/afternoon"))
    assert out == [] and "written by opus-5.5/afternoon" in why[0]
    out, why = go(TEXT, snaps=[snap("202612211817", GOOD[1]["sites"]["CLN"])])
    assert out == [] and why == ["not rebuilt, 2026-12-21 CLN 2026-12-22..2026-12-23: no stored grid for this site"]
    assert "holds every step" in go(line("nws", a="2026-12-25", b="2026-12-26"))[1][0]
    for day in (dt.date(2026, 12, 17), D22):
        try:
            go(line("nws", issued=day.isoformat()), day=day)
        except ValueError as e:
            assert "not one of the days" in str(e)
        else:
            raise AssertionError(f"{day} was rebuilt")


def test_rebuild_reads_the_issue_record_and_appends_once():
    real = n.LOG
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "runs/nws").mkdir(parents=True)
        (t / "briefs").mkdir()
        (t / "runs/nws/202612211711.json").write_text(json.dumps(GOOD[1]))
        (t / "runs/nws/202612211817.json").write_text(json.dumps(snap("", grid("2026-12-21T12:00", [9.0] * 16))[1]))
        rec = t / "briefs/2026-12-21.inputs.json"
        n.LOG = t / "forecasts.csv"
        before = "# c\n" + HEAD + "\n" + line() + "\n" + TEXT + "\n"
        n.LOG.write_text(before)

        def run(*args):
            e = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(e):
                try:
                    return n.main(["--flow", str(t), "--rebuild", "2026-12-21", *args], now=MADE), e.getvalue()
                except SystemExit as x:
                    return x.code, e.getvalue()
        try:
            code, err = run("--write")
            assert code == 2 and "no issue record" in err
            rec.write_text(json.dumps({"issued_utc": "2026-12-22T17:28:27Z"}))
            code, err = run("--write")
            assert code == 2 and "written on another day" in err
            rec.write_text(json.dumps({"issued_utc": "2026-12-21T17:28:27Z"}))
            for args in ((), ("--write",), ("--write",)):
                assert run(*args)[0] == 0
                assert n.LOG.read_text().startswith(before), "the original is never edited"
                assert n.LOG.read_text().count(",nws,") == (2 if args else 1)
        finally:
            n.LOG = real
        r = list(csv.DictReader((t / "forecasts.csv").read_text().splitlines()[1:]))[-1]
    assert (r["issued"], r["snow_ml"], r["snow_lo"], r["writer"]) == ("2026-12-21", "13.1", "", "")
    assert "as of the brief's issue 2026-12-21T17:28:27Z" in r["note"]


def test_origin_rebuild_reads_flow_and_the_season_archive():
    real, seen = n.js.snaps_from_origin, []

    def fake(day, lane, branch="flow"):
        seen.append((day, lane, branch))
        return [("202612211017", "archive only")] if branch != "flow" else [GOOD]
    n.js.snaps_from_origin = fake
    try:
        assert dict(n.snaps_as_of(NOW)) == {"202612211017": "archive only", GOOD[0]: GOOD[1]}
    finally:
        n.js.snaps_from_origin = real
    assert sorted(seen) == [(DEC21, "nws", "flow"), (DEC21, "nws", "runs-2026-27")]


def test_pieced_keeps_a_begun_step_from_the_last_grid_issued_before_it():
    """Report morning Dec 22: steps 12Z, 18Z, 00Z, 06Z. The evening grid has lost the first and cut the second short."""
    early = snap("202612211117", grid("2026-12-21T06:00", [9, 3.0, 2.0, 1.0, 0.5], "2026-12-21T11:00:00+00:00"))
    inside = snap("202612211417", grid("2026-12-21T12:00", [0.7, 2.2, 1.2, 0.6], "2026-12-21T14:00:00+00:00"))
    late = snap("202612212117", grid("2026-12-21T18:00", [0.4, 4.0, 2.5], "2026-12-21T21:00:00+00:00"))
    late2 = snap("202612212217", grid("2026-12-21T18:00", [0.4, 4.0, 2.5], "2026-12-21T21:00:00+00:00"))
    at = lambda h, m=30: dt.datetime(2026, 12, 21, h, m, tzinfo=UTC)
    xs, issues = n.pieced([late, early, inside, late2], "CLN", D22, at(22))
    assert xs == [3.0, 2.2, 4.0, 2.5] and [u.hour for u in issues] == [11, 14, 21, 21], (xs, issues)
    assert n.pieced([early, inside, late], "CLN", D22, at(15))[0] == [3.0, 2.2, 1.2, 0.6], "no grid from after `now`"
    # a step's own start is inside it: a grid issued on the edge may already be cut
    edge = snap("202612211217", grid("2026-12-21T12:00", [0.1, 2, 1, 0], "2026-12-21T12:00:00+00:00"))
    assert n.pieced([early, edge], "CLN", D22, at(13))[0] == [3.0, 2, 1, 0]
    # with one grid issued before the morning's first step it is that grid's plain sum, as pick() has it
    assert n.pieced([early], "CLN", D22, at(12))[0] == n.pick([early], "CLN", D22, D22, at(12))[2] == [3.0, 2.0, 1.0, 0.5]


def test_pieced_gives_no_number_rather_than_a_low_or_an_old_one():
    def why(snaps, now, day=D22):
        try:
            return n.pieced(snaps, "CLN", day, now)
        except ValueError as e:
            return str(e)
    now = dt.datetime(2026, 12, 21, 22, 30, tzinfo=UTC)
    late = snap("202612212117", grid("2026-12-21T12:00", [0.4, 1, 4, 2.5], "2026-12-21T17:00:00+00:00"))
    assert why([late], now) == "no current grid issued before Mon 12/21 05:00 MT holds the 6 h from then"
    blank = snap("202612211117", grid("2026-12-21T12:00", [None, 1, 1, 1], "2026-12-21T11:00:00+00:00"))
    assert "05:00 MT holds" in why([late, blank], now)
    old = snap("202612202017", grid("2026-12-20T18:00", [5] * 9, "2026-12-20T20:30:00+00:00"))        # 15.5 h before 12Z
    assert "05:00 MT holds" in why([late, old], now)
    fine = snap("202612202117", grid("2026-12-20T18:00", [5] * 9, "2026-12-20T21:30:00+00:00"))       # 14.5 h before 12Z, a day old by now
    assert why([late, fine], now)[0] == [5, 1, 4, 2.5]
    night = snap("202612210517", grid("2026-12-21T00:00", [5] * 9, "2026-12-21T05:00:00+00:00"))      # 17.5 h old by now
    assert "17:00 MT holds" in why([night], now), "a step still to come needs a grid that is current now"
    moved = snap("202612202117", {**fine[1]["sites"]["CLN"], "point": {"lat": 1.0, "lon": 2.0}})
    assert isinstance(why([late, moved], now), str), "never two points in one sum"
    assert why([], now) == "no stored grid for this site"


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
