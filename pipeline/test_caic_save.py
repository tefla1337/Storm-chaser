#!/usr/bin/env python3
"""Tests for caic_save.py. No network. Run: python3 pipeline/test_caic_save.py"""
import csv
import datetime as dt
import itertools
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
assert fails(PAGE.replace("MST        MST", "MDT        MDT")) and fails(PAGE.replace("MST        MST", "UTC        UTC")) and fails(PAGE.replace("NCPCP CNPCP", "CNPCP NCPCP"))
assert fails(PAGE.replace(row + "\n", "")) and fails(PAGE.replace("TOTAL SNOW:", "SNOW:"))
assert fails(PAGE.replace(row, row.replace("0.00  0.00", " ***  0.00"))) and fails(PAGE.replace(row, row.replace("0.00  0.00", "-0.10  0.00")))
assert not fails(PAGE.replace(row, row.replace("CLEAR   ", "LT SNOW ")))            # a two-word weather moves nothing


summer = PAGE.replace("MST        MST", "MDT        MDT")
for i in reversed(range(85)):                                                       # a page on daylight time: every stamp an hour later
    t = run + dt.timedelta(hours=i)
    summer = summer.replace(f"\n{t - dt.timedelta(hours=7):%m/%d/%Y %H:%M}", f"\n{t - dt.timedelta(hours=6):%m/%d/%Y %H:%M}")
assert cs.parse(summer, "COPPERMTN") == (run, about, rows)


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


def turn(sites, hour):
    """sites in the order that hour's check asks them."""
    k = hour % len(cs.SITES)
    return [x for x in cs.SITES[k:] + cs.SITES[:k] if x in sites]


with tempfile.TemporaryDirectory() as tmp:
    waits, log, tmp = [], pathlib.Path(tmp) / "caic" / "runs.csv", pathlib.Path(tmp)

    def go(up, at):
        got = cs.save(tmp, when(at), get=up, pause=waits.append)
        return got, up.asked

    # the first check takes all five, one at a time
    got, asked = go(Site(all="2026122712"), "2026-12-27 21:00")
    assert got == (5, 5, []) and asked == turn(cs.SITES, 21) and waits == [cs.PAUSE_S] * 4
    held = list(csv.DictReader(log.open()))
    assert [r["site"] for r in held] == turn(cs.SITES, 21) and held[0]["posted_utc"] == "2026-12-27T20:26Z" and held[2]["model_ft"] == "10724"
    saved = list(csv.DictReader((tmp / "caic/2026122712/COPPERMTN.csv").open()))
    assert len(saved) == 85 and saved[80]["snow_in"] == "0.1"
    # nothing is asked until the 18z run could be up, 13 h after the 12z one started
    assert go(Site(all="2026122712"), "2026-12-28 00:59") == ((0, 0, []), [])
    # then two pages, and only two, while the old run is still there
    assert go(Site(all="2026122712"), "2026-12-28 01:00") == ((0, 2, []), turn(cs.SITES, 1)[:2])
    # a new run that is up for three mountains: the other two show the old one and are not saved again
    half = Site(all="2026122718", COPPERMTN="2026122712", AHIGHLANDS="2026122712")
    assert go(half, "2026-12-28 02:00") == ((3, 5, []), turn(cs.SITES, 2))
    # the ones it lacks are asked for at the next check, and nothing else
    assert go(Site(all="2026122718"), "2026-12-28 03:00") == ((2, 2, []), turn(["COPPERMTN", "AHIGHLANDS"], 3))
    assert go(Site(all="2026122718"), "2026-12-28 04:00") == ((0, 0, []), [])
    # one page down and one unreadable: the rest are saved, both are named, the odd page is kept
    bad = Site(all="2026122800", WINTERPARK=OSError("timed out"), FWAB="<html>\nmoved")
    (done, n, wrong), asked = go(bad, "2026-12-28 09:00")
    assert (done, n) == (3, 5) and {w.split(":")[0] for w in wrong} == {"WINTERPARK", "FWAB"}
    assert (tmp / "caic/unread/FWAB.txt").read_text() == "<html>\nmoved" and not (tmp / "caic/2026122800/FWAB.csv").exists()
    # the two are asked for again, but not once the run is 12 h old
    assert go(Site(all="2026122718"), "2026-12-28 11:59")[1] == turn(["WINTERPARK", "FWAB"], 11) and not go(Site(all="2026122800"), "2026-12-28 12:00")[1]
    # a run lost altogether doesn't stop the next: the two mountains just skip it
    assert go(Site(all="2026122812"), "2026-12-28 21:00")[0] == (5, 5, [])
    runs = [(r["run_utc"], r["site"]) for r in csv.DictReader(log.open())]
    assert len(runs) == len(set(runs)) == 18 and log.read_text().count("run_utc") == 1
    # one mountain stuck on an old run, the first asked or a later one, never stops the others
    for stuck, at, run_up in (("STEAMBOAT", "2026-12-29 02:00", "2026122818"), ("FWAB", "2026-12-29 09:00", "2026122900")):
        assert go(Site(**{"all": run_up, stuck: "2026122812"}), at)[0] == (4, 5, []), stuck
    # the server down: two tries, no more
    (done, n, wrong), asked = go(Site(all=OSError("refused")), "2026-12-29 15:00")
    assert (done, n, len(wrong)) == (0, 2, 2)
    # over after its last day
    assert go(Site(all="2027050100"), "2027-04-30 23:59")[1] and not go(Site(all="2027050106"), "2027-05-01 14:00")[1]


# four days of hourly checks, runs up 8.4 h after they start: any one, two or three mountains dead or stuck never cost the others a run
real, cs.parse = cs.parse, lambda text, site: (text, [""] * 6, [["0"] * len(cs.ROWS)])
for n in (0, 1, 2, 3):
    for out in itertools.combinations(cs.SITES, n):
        for stuck in ((False, True) if n else (False,)):
            with tempfile.TemporaryDirectory() as tmp:
                pages, newest, posted = 0, None, set()

                def get(site):
                    if site in out and not stuck:
                        raise OSError("refused")
                    return (when("2026-12-27 12:00") if site in out else newest), ""

                for h in range(96):
                    now = when("2026-12-28 00:20") + dt.timedelta(hours=h)
                    up = now - dt.timedelta(hours=8.4)
                    newest = up.replace(hour=up.hour // 6 * 6, minute=0)
                    posted.add(f"{newest:%Y%m%d%H}")
                    pages += cs.save(tmp, now, get=get, pause=lambda s: None)[1]
                got = [(r["run_utc"], r["site"]) for r in csv.DictReader((pathlib.Path(tmp) / "caic" / "runs.csv").open())]
                live = [s for s in cs.SITES if s not in out]
                assert len(got) == len(set(got)) and all({r for r, x in got if x == s} == posted for s in live), (out, stuck, got)
                assert pages <= 96 * 2.6, (out, stuck, pages)       # never much over two and a half pages an hour
                if not n:
                    assert pages <= 4 * 40, pages
cs.parse = real

print("test_caic_save: ok")
