#!/usr/bin/env python3
"""Checks for opensnow_row.py. No network: python3 pipeline/test_opensnow_row.py (exits 1 on any failure).

Fixture: fixtures/opensnow/daily_forecast_snowmass_20261221.txt. Real, from the Snowmass page read Mon Dec 21 2026
4:10 pm MST: the layout, both Mon 21 periods line for line, and every day's snowfall ranges. Synthetic: every other
number in Tue 22 to Sat 26 (temperature, ratio, level, chance, water, humidity, wind, cloud)."""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import opensnow_row as o  # noqa: E402
import score_forecasts as sf  # noqa: E402

TEXT = (HERE / "fixtures/opensnow/daily_forecast_snowmass_20261221.txt").read_text()
MON = dt.date(2026, 12, 21)
AT = dt.datetime(2026, 12, 21, 10, 30, tzinfo=sf.MT)


def refused(text, today=MON):
    try:
        o.half_days(text, today)
    except ValueError as e:
        return str(e)
    return ""


def swap(old, new, text=TEXT):
    assert old in text
    return text.replace(old, new, 1)


def test_ten_half_days():
    # Mon day .. Fri night; Sat is not read, and no water amount (0.03") is taken for snow
    assert o.half_days(TEXT, MON) == [(0, 1), (5, 9), (2, 4), (0, 1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (1, 2)]


def test_row():
    header = next(x for x in (HERE / "fixtures/day/live/forecasts.csv").read_text().splitlines() if not x.startswith("#"))
    r = next(csv.DictReader([header, o.row(TEXT, "SMASS", AT)]))
    # midpoints 0.5 + 7 + 3 + 0.5 + 0 * 5 + 1.5 = 12.5
    assert {k: v for k, v in r.items() if v} == {
        "issued": "2026-12-21", "site": "SMASS", "start": "2026-12-22", "end": "2026-12-26", "snow_from": "2026-12-22",
        "snow_to": "2026-12-26", "snow_ml": "12.5", "source": "opensnow-model",
        "note": "half-days read 10:30 MT: 0-1 5-9 2-4 0-1 0 0 0 0 0 1-2"}, r


def test_single_value_is_itself():
    assert o.half_days(swap('5-9"', '3"'), MON)[1] == (3, 3)


def test_refuses_short_table():
    assert "4 days" in refused(TEXT[:TEXT.index("Fri\n25")])


def test_refuses_missing_period():
    assert "Fri 25 has 1 periods" in refused(TEXT[:TEXT.rindex("\t20 °F", 0, TEXT.index("Sat\n26"))])   # cut before the last night
    assert "Mon 21 has 1 periods" in refused(swap(TEXT[TEXT.index("\t28 °F"):TEXT.index("8 °F\t\t\t17:1")], ""))


def test_refuses_wrong_day():
    assert "day 1 is Mon 21, expected Tue 22" in refused(TEXT, dt.date(2026, 12, 22))
    assert "day 1 is Mon 21, expected Sat 21" in refused(TEXT, dt.date(2026, 11, 21))    # same number, other month
    assert "day 3 is Thu 24, expected Wed 23" in refused(swap(TEXT[TEXT.index("Wed\n23"):TEXT.index("Thu\n24")], ""))


def test_refuses_unreadable_snowfall():
    assert "no whole-inch snowfall" in refused(swap('5-9"\n', ""))         # the next line holds 0.38": never read as snow
    assert "no whole-inch snowfall" in refused(swap('5-9"', '0.38"'))
    assert "no whole-inch snowfall" in refused(swap('5-9"', '<1"'))
    assert "backwards" in refused(swap('5-9"', '9-5"'))


def test_refuses_after_6pm():
    assert o.row(TEXT, "SMASS", AT.replace(hour=17, minute=59))
    try:
        o.row(TEXT, "SMASS", AT.replace(hour=18, minute=0))
    except ValueError as e:
        assert "after 6 pm" in str(e)
    else:
        raise AssertionError("a row was made at 6 pm")


def test_cli_refusal_prints_no_row():
    out, err, stdin = io.StringIO(), io.StringIO(), sys.stdin
    sys.stdin = io.StringIO("nothing here")
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = o.main(["SMASS"])
    finally:
        sys.stdin = stdin
    assert code == 1 and out.getvalue() == "" and err.getvalue().startswith("no row: ")


def test_colorado_sites_only():
    codes = set(sf.load_resorts(HERE.parent)[0])
    assert set(o.SITES) == {"STORM", "CABTP", "SCEC2", "CO070", "SMASS"} <= codes
    real_row, real_stdin = o.row, sys.stdin
    o.row = lambda text, site, now: site
    try:
        for site in sorted(codes):
            out, err, code = io.StringIO(), io.StringIO(), 0
            sys.stdin = io.StringIO("")
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = o.main([site])
                except SystemExit as e:
                    code = e.code
            assert (code, out.getvalue()) == ((0, site + "\n") if site in o.SITES else (2, "")), (site, code)
    finally:
        o.row, sys.stdin = real_row, real_stdin
    assert codes - set(o.SITES), "no other site to refuse"


def test_the_short_copy_scan_asks_for():
    """SCAN.md: a day's name and number, each temperature-and-ratio line and the snow line under it are all it reads."""
    lines, keep = [x.strip() for x in TEXT.splitlines() if x.strip()], []
    for a, b in zip(lines, lines[1:]):
        if a in o.WEEKDAYS or o.PERIOD.fullmatch(a):
            keep += [a, b]
    assert len(keep) < len(lines) / 2 and o.row("\n".join(keep), "SMASS", AT) == o.row(TEXT, "SMASS", AT)
    scan = (HERE / "SCAN.md").read_text(encoding="utf-8")
    shown = scan.split("the script reads only each day's name and number, each `")[1].split("`")[0]
    assert o.PERIOD.fullmatch(shown), shown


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
