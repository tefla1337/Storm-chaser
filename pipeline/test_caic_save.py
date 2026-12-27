#!/usr/bin/env python3
"""Tests for caic_save.py. No network. Run: python3 pipeline/test_caic_save.py"""
import csv
import datetime as dt
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import caic_save as cs  # noqa: E402

PAGE = (HERE / "fixtures" / "caic" / "COPPERMTN-2026122712.txt").read_text()      # as served Dec 27 2026

run, about, rows = cs.parse(PAGE, "COPPERMTN")
assert run == dt.datetime(2026, 12, 27, 12) and about == ["39.4843", "-106.1555", "10724", "0.01", "0.00", "0.40"]
assert len(rows) == 85 and rows[0] == ["0", "15", "-17", "22", "220", "10", "10", "0.00", "0.00", "0.0", "9"]
by = {r[0]: dict(zip(cs.ROWS, r)) for r in rows}
assert by["84"]["temp_f"] == "21"                                                   # 12/30 17:00 MST
assert by["80"] == dict(zip(cs.ROWS, ["80", "26", "16", "65", "270", "16", "30", "0.01", "0.00", "0.1", "22"]))   # 12/30 13:00 MST
assert round(sum(float(r["snow_in"]) for r in by.values()), 1) == 0.3               # the hours lose some of the 0.40


def fails(text, site="COPPERMTN"):
    try:
        cs.parse(text, site)
    except cs.PageError:
        return True
    return False


row = next(line for line in PAGE.splitlines() if line.startswith("12/28/2026 05:00"))
assert not fails(PAGE)
assert fails(PAGE, "FWAB") and fails("") and fails("<html>moved</html>")
assert fails(PAGE.replace("WRF  2.0 km", "WRF  4.0 km")) and fails(PAGE.replace("263611200", "263611300"))
assert fails(PAGE.replace("263611200", "264001200"))                                # day 400
assert fails(PAGE.replace("263611200", "263611800"))                                # rows that don't start with the run
assert fails(PAGE.replace("MST        MST", "MDT        MDT")) and fails(PAGE.replace("NCPCP CNPCP", "CNPCP NCPCP"))
assert fails(PAGE.replace(row + "\n", "")) and fails(PAGE.replace("TOTAL SNOW:", "SNOW:"))
assert fails(PAGE.replace(row, row.replace("0.00  0.00", " ***  0.00"))) and fails(PAGE.replace(row, row.replace("0.00  0.00", "-0.10  0.00")))
assert not fails(PAGE.replace(row, row.replace("CLEAR   ", "LT SNOW ")))            # a two-word weather moves nothing


def page(site, stamp="2026122712"):
    """The sample as another mountain's page, or another run's."""
    start = dt.datetime.strptime(stamp, "%Y%m%d%H")
    out = PAGE.replace("COPPERMTN", site).replace("263611200", f"{start:%y%j%H%M}")
    for i in range(85):
        old = f"{run + dt.timedelta(hours=i - 7):%m/%d/%Y %H:%M}"
        out = out.replace(f"\n{old}", f"\n@{i}@")
    for i in range(85):
        out = out.replace(f"\n@{i}@", f"\n{start + dt.timedelta(hours=i - 7):%m/%d/%Y %H:%M}")
    return out


class Site:
    """The center's folder: {site: run up there, or an error}."""
    def __init__(self, **up):
        self.up, self.asked = up, []

    def __call__(self, site):
        self.asked.append(site)
        got = self.up.get(site, self.up.get("all"))
        if isinstance(got, Exception):
            raise got
        return (got if "\n" in got else page(site, got)), "2026-12-27T20:26Z"


def when(text):
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M")


with tempfile.TemporaryDirectory() as tmp:
    waits, log, tmp = [], pathlib.Path(tmp) / "caic" / "runs.csv", pathlib.Path(tmp)

    def go(up, at):
        got = cs.save(tmp, when(at), get=up, pause=waits.append)
        return got, up.asked

    # the first check takes all five, one at a time
    got, asked = go(Site(all="2026122712"), "2026-12-27 21:00")
    assert got == (5, 5, []) and asked == cs.SITES and waits == [cs.PAUSE_S] * 4
    held = list(csv.DictReader(log.open()))
    assert [r["site"] for r in held] == cs.SITES and held[0]["posted_utc"] == "2026-12-27T20:26Z" and held[3]["model_ft"] == "10724"
    saved = list(csv.DictReader((tmp / "caic/2026122712/COPPERMTN.csv").open()))
    assert len(saved) == 85 and saved[80]["snow_in"] == "0.1"
    # nothing is asked until the 18z run could be up, 13 h after the 12z one started
    assert go(Site(all="2026122712"), "2026-12-28 00:59") == ((0, 0, []), [])
    # then one page, and only one, while the old run is still there
    assert go(Site(all="2026122712"), "2026-12-28 01:00") == ((0, 1, []), ["STEAMBOAT"])
    # a new run that is up for three mountains: the fourth still shows the old one, so the check stops there
    half = Site(all="2026122718", COPPERMTN="2026122712", AHIGHLANDS="2026122712")
    assert go(half, "2026-12-28 02:00") == ((3, 4, []), cs.SITES[:4])
    # the ones it lacks go first, and soon; nothing else is asked
    assert go(Site(all="2026122718"), "2026-12-28 03:00") == ((2, 2, []), ["COPPERMTN", "AHIGHLANDS"])
    assert go(Site(all="2026122718"), "2026-12-28 04:00") == ((0, 0, []), [])
    # one page down and one unreadable: the rest are saved, both are named, the odd page is kept
    bad = Site(all="2026122800", WINTERPARK=OSError("timed out"), FWAB="<html>\nmoved")
    (done, n, wrong), asked = go(bad, "2026-12-28 09:00")
    assert (done, n) == (3, 5) and [w.split(":")[0] for w in wrong] == ["WINTERPARK", "FWAB"]
    assert (tmp / "caic/unread/FWAB.txt").read_text() == "<html>\nmoved" and not (tmp / "caic/2026122800/FWAB.csv").exists()
    # a run lost altogether doesn't stop the next: the two mountains just skip it
    assert go(Site(all="2026122812"), "2026-12-28 21:00")[0] == (5, 5, [])
    runs = [(r["run_utc"], r["site"]) for r in csv.DictReader(log.open())]
    assert len(runs) == len(set(runs)) == 18 and log.read_text().count("run_utc") == 1
    # over after its last day
    assert go(Site(all="2027050100"), "2027-04-30 23:59")[1] and not go(Site(all="2027050106"), "2027-05-01 14:00")[1]

print("test_caic_save: ok")
