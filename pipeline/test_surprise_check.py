#!/usr/bin/env python3
"""Tests for surprise_check.py: python3 pipeline/test_surprise_check.py (no network)."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import surprise_check as sc  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
WINTER, SPRING = dt.datetime(2026, 12, 16, 12, tzinfo=UTC), dt.datetime(2027, 3, 20, 11, tzinfo=UTC)      # 5 am in standard and in daylight time


def rows(**x):
    return {c: {"evening": 1.0, "runs": 1.0, "gauge": 0.0, "rest": 0.0} | x.get(c, {}) for c in sc.SITES}


def source(amount, broken=()):
    """Every NBM hour is `amount`, every HRRR total its lead times that."""
    def read(model):
        def f(client, grid, run, todo, want):
            if (model, run.hour) in broken:
                raise OSError("cut")
            return {h: {c: amount * (h if model == "hrrr" else 1) for c in sc.SITES} for h in todo}, "", None
        return f
    return {m: (None, None, read(m)) for m in ("hrrr", "nbm")}


def test_the_pieces_cover_the_24_hours_once():
    for end in (WINTER, SPRING):
        p = {n: (run + (a - (m == "nbm")) * H, run + b * H) for n, m, run, a, b in sc.wanted(end)}
        assert p["day1"][1] == p["day2"][0] == p["eve_nbm"][0] == p["eve_hrrr"][0]
        assert p["day2"][1] == p["night_nbm"][0] == p["night_hrrr"][0] and p["night_hrrr"][1] == p["last_hrrr"][0]
        assert {p[n][1] for n in ("eve_nbm", "eve_hrrr", "night_nbm", "last_hrrr")} == {end}
        assert p["day1"][0] == end - (24 if end == WINTER else 23) * H         # the test's own gap in daylight time


def test_still_to_come_is_4_am_to_noon():
    for end in (WINTER, SPRING):
        p = {n: (run, a, b) for n, _, run, a, b in sc.wanted(end)}
        assert p["to4_hrrr"][0] + 3 * H == end - H and p["noon_hrrr"][0] + 11 * H == end + 7 * H
        run, a, b = p["rest_nbm"]
        assert run + (a - 1) * H == end - H and run + b * H == end + 7 * H
    f, _ = sc.forecasts(WINTER, source(0.1))
    assert abs(sc.numbers(f, dict.fromkeys(sc.SITES))["STORM"]["rest"] - 0.8) < 1e-9
    f, _ = sc.forecasts(WINTER, source(0.1, {("hrrr", 8)}))
    assert sc.numbers(f, dict.fromkeys(sc.SITES))["STORM"]["rest"] is None


def test_a_failed_later_hour_never_costs_the_hint():
    src = source(0.1)
    def cut(read, last):
        def f(client, grid, run, todo, want):
            if max(todo) >= last:
                raise OSError("cut")
            return read(client, grid, run, todo, want)
        return f
    src["nbm"] = (None, None, cut(src["nbm"][2], 19))
    x = sc.numbers(sc.forecasts(WINTER, src)[0], dict.fromkeys(sc.SITES))["STORM"]
    assert x["rest"] is None and abs(x["runs"] - 2.4) < 1e-9 and abs(x["evening"] - 2.4) < 1e-9
    src = source(0.1)
    def f(client, grid, run, todo, want, read=src["hrrr"][2]):
        if run.hour == 8 and 11 in todo:
            raise OSError("cut")
        return read(client, grid, run, todo, want)
    src["hrrr"] = (None, None, f)
    x = sc.numbers(sc.forecasts(WINTER, src)[0], dict.fromkeys(sc.SITES))["STORM"]
    assert x["rest"] is None and abs(x["runs"] - 2.4) < 1e-9


def test_more_to_come_lowers_the_line_and_never_raises_it():
    assert [sc.line_at("STORM", r) for r in (None, 0.0, 1.0, 1.5, 1.96, 9.0)] == [5, 5, 5, 4.5, 4, 4]
    assert sc.line_at("SMASS") == 9 and sc.line_at("SMASS", 2.0) == 8 and abs(sc.line_at("SMASS", 9.0) - 20 / 3) < 1e-9
    r = rows(STORM={"rest": 2.0}, CO070={"rest": 1.5}, CABTP={"rest": None})
    assert sc.rings({"STORM": (4, 5), "CO070": (4, 5), "CABTP": (4, 5)}, r) == ["STORM"] and sc.rings({"STORM": (3, 9)}, rows(STORM={"rest": 9.0})) == []
    assert sc.decide(rows(STORM={"runs": 5.0, "rest": 2.0}))[0] == 'LOOK: Steamboat (rings at 4" or more; about 2" more due by noon)'
    assert sc.decide(rows(SMASS={"runs": 7.0, "rest": 5.0}))[0].startswith('LOOK: Snowmass (rings at 6.7" or more')
    assert [sc.coming(r) for r in (None, 0.7, 1.0, 2.3)] == ["still to come: not read", "little more due by noon", 'about 1" more due by noon', 'about 2.5" more due by noon']


def test_numbers_add_up_and_a_missing_piece_is_none():
    f, gaps = sc.forecasts(WINTER, source(0.1))
    x = sc.numbers(f, dict.fromkeys(sc.SITES))["STORM"]
    assert not gaps and abs(x["evening"] - 2.4) < 1e-9 and abs(x["runs"] - 2.4) < 1e-9
    f, gaps = sc.forecasts(WINTER, source(0.1, {("hrrr", 8)}))
    x = sc.numbers(f, dict.fromkeys(sc.SITES))["STORM"]
    assert gaps == ["hrrr 08Z OSError"] and x["runs"] is None and abs(x["evening"] - 2.4) < 1e-9


def test_hint_lines():
    assert sc.decide(rows())[1] == []
    assert sc.decide(rows(STORM={"runs": 4.0}))[1] == ["STORM"] and sc.decide(rows(STORM={"runs": 3.9}))[1] == []
    assert sc.decide(rows(CABTP={"gauge": 0.35}))[1] == ["CABTP"] and sc.decide(rows(CABTP={"gauge": 0.34}))[1] == []
    assert sc.decide(rows(SMASS={"runs": 6.6, "gauge": 0.58}))[1] == [] and sc.decide(rows(SMASS={"runs": 6.7}))[1] == ["SMASS"]
    line, look = sc.decide(rows(STORM={"runs": 5.0}, CO070={"evening": 6.0}))
    assert line.startswith("STOP: not a surprise") and look == []
    assert sc.decide(rows(STORM={"runs": None, "gauge": None}))[1] == []
    none = {c: x | {"evening": None, "runs": 9.0} for c, x in rows().items()}
    assert sc.decide(none)[0].startswith("STOP: last evening's models not read")


def test_what_the_eye_read():
    got = sc.heard(["Winter Park=5-7", "Copper=4", "A-Basin=none", "Snowmass=8-12"])
    assert got == {"CABTP": (5, 7), "CO070": (4, 4), "SCEC2": None, "SMASS": (8, 12)} and sc.rings(got) == ["CABTP"]
    assert sc.rings({"SMASS": (9, 10)}) == ["SMASS"]
    for bad in ("Vail=6", "Copper", "Copper=7-5", "Copper=-3", "Copper=600"):
        try:
            sc.heard([bad])
        except ValueError:
            continue
        raise AssertionError(bad)


def test_gauges_take_the_middle_reading_and_a_silent_station_is_left_out():
    a = WINTER - 24 * H
    def values(rise):
        return [{"date": f"{(a + k * H).astimezone(dt.timezone(-8 * H)):%Y-%m-%d %H:%M}", "value": 5 + (rise if k > 6 else 0) + (3 if k == 20 else 0)} for k in range(-3, 22)]
    raw = [{"stationTriplet": f"{g}:CO:SNTL", "data": [{"stationElement": {"elementCode": "PREC"}, "values": values(r)}]} for g, r in ((825, 0.4), (709, 0.6))]
    got, gaps = sc.gauge_water(WINTER, WINTER - H, lambda *x: raw)
    assert got["STORM"] == 0.5 and got["CABTP"] is None and "gauges at Winter Park" in gaps
    assert sc.gauge_water(WINTER, WINTER, lambda *x: None) == (dict.fromkeys(sc.SITES), ["gauges"])


def run(argv, now, d, held=None):
    keep, out = d / "hint.json", io.StringIO()
    if held is not None:
        keep.write_text(json.dumps(held))
    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return now
    with mock.patch.object(sc.dt, "datetime", Clock), contextlib.redirect_stdout(out):
        sc.main(argv, d / "surprises.csv", keep)
    return out.getvalue().splitlines()[0]


def test_ring_rings_logs_and_stays_quiet():
    held, now = {"day": "2026-12-16", "look": ["STORM", "CO070"], "rows": rows(STORM={"runs": 5.0})}, dt.datetime(2026, 12, 16, 10, 45, tzinfo=UTC)
    d = pathlib.Path(tempfile.mkdtemp())
    assert run(["ring", "Steamboat=6-7", "Copper=none"], now, d, held) == 'RING: Steamboat 6 to 7" on the stake, little more due by noon'
    got = list(csv.DictReader((d / "surprises.csv").open()))
    assert [(r["resort"], r["stake_low"], r["rang"]) for r in got] == [("Steamboat", "6", "yes"), ("Copper", "", "no")]
    assert run(["ring", "Steamboat=4-7"], now, d) == "STOP: no stake shows it"
    assert run(["ring", "Winter Park=9"], now, d).startswith("STOP: no hint")          # a mountain nobody asked about
    assert run(["ring", "Steamboat=9"], now + dt.timedelta(1), d).startswith("STOP: no hint")      # yesterday's hint
    assert run(["ring", "Steamboat=9"], now + 2 * H, d) == "STOP: too late"
    assert run([], now + 5 * H, d).startswith("STOP: outside")


def test_the_first_line_is_the_answer_whatever_the_readers_print():
    def noisy(*x):
        print("gauges: try 1 of 3 failed")
        return dict.fromkeys(sc.SITES), []
    now = dt.datetime(2026, 12, 16, 10, 41, tzinfo=UTC)
    with mock.patch.object(sc, "gauge_water", noisy), mock.patch.object(sc, "forecasts", lambda end: (sc_forecast(), [])), contextlib.redirect_stderr(io.StringIO()):
        assert run([], now, pathlib.Path(tempfile.mkdtemp())).startswith("LOOK: ")
        assert run([], now.replace(month=7), pathlib.Path(tempfile.mkdtemp())) == "STOP: out of season"


def sc_forecast():
    """A dry evening, a big night."""
    return {n: dict.fromkeys(sc.SITES, 0.0 if n.startswith(("eve", "day")) else 5.0) for n, *_ in sc.wanted(WINTER)}


def test_the_check_and_the_words_agree():
    here = pathlib.Path(__file__).resolve().parent
    early, notes = (here / "SCAN-EARLY.md").read_text(encoding="utf-8"), (here / "SCAN-NOTES.md").read_text(encoding="utf-8")
    assert "python3 pipeline/surprise_check.py ring" in early and "## The surprise alarm" in early
    assert "`STOP: no GO covers today`" in early and '"no GO covers today"' in (here / "early_check.py").read_text(encoding="utf-8")
    assert 'do "The surprise alarm" in `pipeline/SCAN-EARLY.md`' in notes


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
