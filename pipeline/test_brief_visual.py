"""Tests for brief_visual.py: python3 pipeline/test_brief_visual.py"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import re
import sys
import tempfile
import xml.dom.minidom

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402

DAY = dt.date(2026, 12, 21)


def row(site="CLN", issued="2026-12-21", first="2026-12-22", last="2026-12-23", lo="10", ml="16", hi="30",
        source="system", writer="m/scan"):
    return {"site": site, "issued": issued, "start": first, "end": last, "snow_from": first, "snow_to": last,
            "snow_lo": lo, "snow_ml": ml, "snow_hi": hi, "source": source, "writer": writer}


def one(*rows, pm=False):
    c, = bv.calls(rows, "2026-12-21", pm)
    return c


def test_newest_row_and_morning_mode():
    am, pm = row(ml="11", lo="6", hi="17"), row(ml="10", lo="6", hi="16", writer="m/afternoon")
    assert (one(am, pm)["ml"], one(am, pm)["am"]) == (11, (6, 11, 17))
    c = one(am, pm, pm=True)
    assert (c["ml"], c["am"], bv.since_morning(c)) == (10, (6, 11, 17), '11" → 10"')
    assert one(am, pm=True)["ml"] == 11                                 # an untouched call still shows after noon
    assert bv.calls([pm], "2026-12-21") == [] and one(pm, pm=True)["am"] is None
    assert bv.calls([row(source="NBM")], "2026-12-21") == []
    assert bv.calls([row(issued="2026-12-22")], "2026-12-21") == []     # never a later issue's row
    c = one(row(), row(hi="34", writer="m/afternoon"), pm=True)
    assert bv.since_morning(c) == 'range 10–30" → 10–34"'


def test_trend_same_mornings_only():
    c = one(row(issued="2026-12-19", ml="14"), row(issued="2026-12-20", ml="18"),
            row(issued="2026-12-20", ml="19", writer="m/afternoon"), row())
    assert c["then"] == [("2026-12-19", 14), ("2026-12-20", 19)] and bv.change(c, DAY) == (-3, "")
    assert bv.change(one(row(issued="2026-12-18", ml="15"), row()), DAY) == (1, "Fri")
    c = [c for c in bv.calls([row(issued="2026-12-20", last="2026-12-24"), row()], "2026-12-21")]
    assert len(c) == 1 and bv.change(c[0], DAY) is None                 # other mornings are another forecast


def test_odds():
    assert bv.odds(one(row())) == [(t, bs.chance(t, 10, 16, 30)) for t in (6, 12, 18, 24)]
    assert [t for t, _ in bv.odds(one(row(lo="3", ml="6", hi="11")))] == [6, 12]
    assert bv.odds(one(row(lo="0", ml="0", hi="3"))) == []


def test_window_text():
    d = dt.date
    assert bv.window_text(d(2026, 12, 22), d(2026, 12, 23)) == ("Tue + Wed total", "Dec 22–23 morning reports")
    assert bv.window_text(d(2027, 1, 1), d(2027, 1, 1)) == ("Fri", "Jan 1 morning report")
    assert bv.window_text(d(2026, 12, 31), d(2027, 1, 3)) == ("Thu–Sun total", "Dec 31–Jan 3 morning reports")


DCOLS = ("kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,"
         "did,where,worth,note").split(",")


def decision(root, *rows):
    (root / "live").mkdir(exist_ok=True)
    with open(root / "live" / "decisions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, DCOLS, restval="")
        w.writeheader()
        for r in rows:
            w.writerow({"kind": "call", "issued": "2026-12-21", "time": "05:30", "region": "Jackson", "site": "JHRV",
                        "ski_from": "2026-12-26", "ski_to": "2026-12-27", "conf": "low", "tier": "2", "method": "m1",
                        "writer": "m/scan", **r})


def test_tags():
    cs = bv.calls([row("JHRV", first="2026-12-25", last="2026-12-27"), row("JHRV")], "2026-12-21")
    key = ("JHRV", dt.date(2026, 12, 25), dt.date(2026, 12, 27))
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        decision(d, {"call": "WATCH"})
        assert bv.tags(d, "2026-12-21", cs) == {key: "WATCH"}           # not the window it doesn't reach
        decision(d, {"call": "WATCH"}, {"call": "GO", "time": "16:30", "writer": "m/afternoon"})
        assert bv.tags(d, "2026-12-21", cs) == {key: "WATCH"}
        assert bv.tags(d, "2026-12-21", cs, True) == {key: "GO"}
        decision(d, {"call": "GO"}, {"call": "SKIP", "time": "16:30", "site": ""})
        assert bv.tags(d, "2026-12-21", cs) == {}                       # a newer SKIP takes the tag away
        decision(d, {"call": "GO", "site": "GTFM"})
        assert bv.tags(d, "2026-12-21", cs) == {}                       # only the resort the call picks


def test_draws_every_shape():
    rows = [row(hi="46", ml="28"), row("JHRV", lo="6.5", ml="12.5", hi="20", first="2026-12-31", last="2027-01-02"),
            row("SMASS", lo="0", ml="0", hi="3"), row("CO070", lo="1", ml="", hi="4"), row("NEWSITE", lo="0.5", ml="2", hi="5"),
            row("GTFM", writer="m/afternoon")]
    cs = bv.calls(rows, "2026-12-21", True)
    for theme in bv.THEMES:
        svg = bv.draw(cs, {("JHRV", dt.date(2026, 12, 31), dt.date(2027, 1, 2)): "WATCH"}, DAY, theme, True)
        doc = xml.dom.minidom.parseString(svg)
        assert "None" not in svg and "nan" not in svg
        xs = [float(t.getAttribute("x")) for t in doc.getElementsByTagName("text")]
        assert 0 <= min(xs) and max(xs) <= bv.W
        for t in ("NEWSITE", "WATCH", "Likely band and odds n/a", "new call", "Thu + Fri + Sat total"):
            assert t in svg, t
    assert "Since this morning" not in bv.draw(cs, {}, DAY, "light")


def test_bar_ends_on_scale():
    svg = bv.draw(bv.calls([row()], "2026-12-21"), {}, DAY, "light")
    x = lambda v: bv.X0 + (bv.X1 - bv.X0) * v / 30                      # a 24"+ box needs room to 30
    b0, b1 = bs.band(10, 16, 30)
    for a, b in ((10, 30), (b0, b1)):
        assert re.search(f'<rect x="{x(a):.1f}" y="[0-9.]+" width="{x(b) - x(a):.1f}"', svg), (a, b)


def test_main_writes_pair_and_line():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "live" / "briefs").mkdir(parents=True)
        with open(d / "live" / "forecasts.csv", "w", newline="") as f:
            w = csv.DictWriter(f, list(row()))
            w.writeheader()
            w.writerows([row(), row(ml="18", writer="m/afternoon")])
        for args, stem in ((), "2026-12-21"), (("--afternoon",), "2026-12-21-pm"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                bv.main(["--issued", "2026-12-21", "--main", str(d), *args])
            line = out.getvalue().strip()
            assert "\n" not in line and all(f"{stem}.{t}.svg" in line for t in bv.THEMES)
            assert all((d / "live" / "briefs" / f"{stem}.{t}.svg").exists() for t in bv.THEMES)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bv.main(["--issued", "2026-12-25", "--main", str(d)])
        assert out.getvalue().startswith("no picture")


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
