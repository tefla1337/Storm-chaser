#!/usr/bin/env python3
"""Offline checks for pipeline/nws_rows.py. No network, no pytest: python3 pipeline/test_nws_rows.py (exits 1 on a failure)."""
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
    assert n.window([GOOD], "CLN", d25, d25, NOW)[0] == "36.0"             # past the page's 72 h (12 steps)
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


def test_refuses_stale_and_missing():
    old = snap("202612211711", grid("2026-12-21T12:00", ALTA, update="2026-12-21T02:00:00+00:00"))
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
