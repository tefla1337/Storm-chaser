#!/usr/bin/env python3
"""Offline checks for pipeline/owed.py. No network, no pytest: python3 pipeline/test_owed.py (exits 1 on a failure)."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import owed as o  # noqa: E402

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 22, 17, 10, tzinfo=UTC)     # 10:10 am MST, Tue Dec 22: mornings Wed 23 to Tue 29
D = lambda n: dt.date(2026, 12, n)  # noqa: E731
DRY = [0] * 7


def nbm(site="CLN", snow=DRY, run="2026-12-22T15:00:00+00:00", stem="202612221700"):
    """A stored NBM fetch: snow by morning from Dec 23 on; more than 7 values run past the window."""
    days = [{"morning": (D(23) + dt.timedelta(k)).isoformat(), "snow_in": x} for k, x in enumerate(snow)]
    return stem, {"run": run, "sites": {site: {"days": days}}}


def nws(site="CLN", snow=DRY, update="2026-12-22T14:00:00+00:00"):
    """A stored grid from 12Z Dec 22: each morning's snow in its first 6 h step."""
    t0 = dt.datetime(2026, 12, 22, 12, tzinfo=UTC)
    rows = [{"t": f"{t0 + dt.timedelta(hours=6 * i):%Y-%m-%dT%H:%MZ}", "snow_in": 0 if i % 4 else snow[i // 4]} for i in range(4 * len(snow))]
    return "202612221700", {"sites": {site: {"wfo": "SLC", "elev_ft": 9436, "update": update, "rows": rows}}}


def chart(day0=0, ecmwf=DRY, gefs=DRY, run="2026122200", shared=()):
    """A saved family reading: day0 inches by 12Z on the run's day, then each morning's snow in the step that ends it. shared: steps
    where the lines hide each other (both carry one value)."""
    t0, line = o.ft.run_time(run), {}
    for f, snow in (("ecmwf", ecmwf), ("gefs", gefs)):
        line[f] = [0, day0] + [day0 + sum(snow[:(i - 1) // 4]) for i in range(2, 2 + 4 * len(snow))]
    flags = ["overlap" if i in shared else "" for i in range(len(line["gefs"]))]
    return {"run": run, "status": "read", "reason": "", "title": {"lat": 40.6, "lon": -111.6, "members": 82}, "in_per_px": 0.1, "y_range": [0.0, 60.0],
            "T": {"gefs": 15.0, "ecmwf": 15.0}, "times": [f"{t0 + dt.timedelta(hours=6 * i + 6):%Y-%m-%dT%H:%MZ}" for i in range(len(flags))],
            **line, "flags": {"gefs": flags, "ecmwf": flags}}


def find(n=(), g=(), charts=(), now=NOW, **kw):
    """find() on these sources; charts: (site, saved reading) pairs."""
    with tempfile.TemporaryDirectory() as t:
        for site, j in charts:
            d = pathlib.Path(t) / "utah" / f"{o.ft.uf.SITES[site]}-fam"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{j['run']}.json").write_text(json.dumps(j))
        return o.find(list(n), list(g), pathlib.Path(t), now, **kw)


def got(found, site="CLN"):
    return [(s["source"], s["first"].day, s["last"].day, s["total"]) for s in found["storms"] if s["site"] == site]


def row(a, b, site="CLN", issued="2026-12-22", ml="1", source="system"):
    return {"issued": issued, "site": site, "start": a, "end": b, "snow_from": a, "snow_to": b, "snow_ml": ml, "source": source}


def due(found, *rows, site="CLN"):
    return [(s["source"], s["first"].day) for s in o.owed(found, list(rows))[0].get(site, [])]


def test_three_inches_in_one_source_is_owed_and_sources_are_never_added():
    assert got(find([nbm(snow=[0, 0, 1.4, 1.6, 0, 0, 0])])) == [("NBM", 25, 26, (3.0, 3.0))]
    f = find([nbm(snow=[0, 0, 1.4, 1.5, 0, 0, 0])], [nws(snow=[0, 0, 2.9, 0, 0, 0, 0])])      # 2.9" in each
    assert got(f) == [] and o.owed(f, [])[0] == {}
    assert got(find(g=[nws(snow=[0, 0, 0, 3.2, 0, 0, 0])])) == [("NWS", 26, 26, (3.2, 3.2))]


def test_a_morning_under_half_an_inch_ends_the_storm():
    assert got(find([nbm(snow=[2, 0.4, 2, 0, 0, 0, 0])])) == []
    assert got(find([nbm(snow=[2, 0.5, 2, 0.4, 0.4, 0, 0])])) == [("NBM", 23, 25, (4.5, 4.5))]
    assert got(find([nbm(snow=[0.4] * 7)])) == []                                            # a week of traces


def test_a_wet_spell_a_drier_morning_breaks_is_printed_not_owed():
    said = lambda *a: "Alta: NBM 5.4\" Fri 12/25 to Sun 12/27" in o.report(find(*a), []).partition("Not owed, for you to judge")[2]  # noqa: E731
    broken = nbm(snow=[0, 0, 2.9, 0.4, 2.1, 0, 0])
    assert said([broken]) and due(find([broken])) == []
    assert not said([broken], [nws(snow=[0, 0, 3.0, 0, 0, 0, 0])])                           # owed there already
    assert not find([nbm(snow=[0, 0, 2.9, 0, 2.1, 0, 0])])["spells"]                         # a dry morning between: two spells


def test_two_storms_in_a_week_are_two_numbers():
    f = find([nbm(snow=[4, 0, 0, 1, 3, 0, 0])])
    assert got(f) == [("NBM", 23, 23, (4, 4)), ("NBM", 26, 27, (4, 4))]
    assert due(f, row("2026-12-23", "2026-12-23")) == [("NBM", 26)]
    assert due(f, row("2026-12-23", "2026-12-23"), row("2026-12-26", "2026-12-27")) == []


def test_a_storm_across_the_seven_day_edge_counts_only_its_mornings_inside():
    assert got(find([nbm(snow=[0, 0, 0, 0, 0, 1, 2.5, 9])])) == [("NBM", 28, 29, (3.5, 3.5))]
    assert got(find([nbm(snow=[0, 0, 0, 0, 0, 0, 2.5, 9])])) == []
    assert got(find([nbm(snow=[0, 0, 0, 0, 0, 0, 2.5, 9])], now=NOW + dt.timedelta(hours=1))) == []


def test_each_family_on_its_own_from_the_saved_chart():
    f = find(charts=[("CLN", chart(2))])                      # Alta before its text page is in: read with the chart's own check
    assert not [u for u in f["unread"] if u["site"] == "CLN" and u["source"] in ("European", "American")]
    f = find(charts=[("JHRV", chart(2, ecmwf=[0, 0, 1, 1.5, 0, 0, 0], gefs=[0, 0, 2, 5, 0, 0, 0]))])
    assert got(f, "JHRV") == [("American", 25, 26, (7, 7))]
    assert not [u for u in f["unread"] if u["site"] == "JHRV" and u["source"] in ("European", "American")]


def test_hidden_lines_give_a_total_that_may_not_settle_it():
    # hidden from Dec 24 on: a reading there is good to 1.5"
    f = find(charts=[("JHRV", chart(0, ecmwf=[0, 0, 0, 2, 0, 0, 0], gefs=[0, 0, 0, 2, 0, 0, 0], shared=range(10, 30)))])
    low, high = got(f, "JHRV")[0][3]
    assert low < 3 <= high and due(f, site="JHRV") == []
    assert any("Jackson, can't tell: European" in x for x in o.owed(f, [])[2])
    assert not any("Jackson" in x for x in o.owed(f, [row("2026-12-26", "2026-12-26", "JHRV")])[2])
    # a flat hidden line is dry mornings, though each could hold 1.5": no week-long storm
    f = find(charts=[("JHRV", chart(0, ecmwf=[6, 0, 0, 0, 0, 0, 0], gefs=[6, 0, 0, 0, 0, 0, 0], shared=range(10, 30)))])
    assert [(s[1], s[2]) for s in got(f, "JHRV")] == [(23, 23)] * 2


def test_a_missing_or_stale_source_is_unknown_never_under_three():
    f = find()
    assert f["storms"] == [] and {(u["source"], len(u["mornings"])) for u in f["unread"] if u["site"] == "CLN"} == {
        ("NBM", 7), ("NWS", 7), ("European", 7), ("American", 7)}
    text = o.report(f, [])
    assert "UNKNOWN, not under 3" in text and "Snowmass, Steamboat, can't tell: no source read for any morning" in text and "Nothing is owed" not in text
    f = find([nbm(snow=[5] * 7, run="2026-12-22T04:00:00+00:00")], [nws(snow=[5] * 7, update="2026-12-22T01:00:00+00:00")],
             [("JHRV", chart(gefs=[5] * 7, run="2026122012"))])
    why = " ".join(u["why"] for u in f["unread"])
    assert f["storms"] == [] and "13 h old" in why and "grid is STALE" in why and "2026122012, is STALE" in why
    assert {u["why"] for u in o.find([], [], "could not fetch runs", NOW)["unread"] if u["source"] == "European"} == {"could not fetch runs"}


def test_a_gap_asks_for_a_row_only_where_it_could_hide_three_inches():
    asks = lambda f, *r: [x for x in o.owed(f, list(r))[2] if "Alta" in x and ("NBM" in x or "no source" in x)]  # noqa: E731
    gap = nbm(snow=[0, 2, None, 0, 0, 0, 0])
    f = find([gap], [nws(snow=[0, 0, 1.0, 0, 0, 0, 0])])                                     # 2.0", then up to 1.0"
    assert got(f) == [] and asks(f) == ["Alta, can't tell: NBM Thu 12/24 to Fri 12/25 (no figure)"]
    assert asks(f, row("2026-12-24", "2026-12-24")) == []                                    # the same rule holds it
    f = find([gap], [nws(snow=[0, 0, 0.9, 0, 0, 0, 0])])                                     # 2.9" at most
    assert asks(f) == [] and "NBM, Alta: Fri 12/25 (no figure)" in o.report(f, []).partition("Not read (")[2]
    f = find([nbm(snow=[0, 0, 0, 2, 1, 0, None])], [nws()])                                  # an unread morning away from the storm
    assert asks(f) == []
    f = find([nbm(snow=[0] * 6 + [None])], [nws(snow=[0] * 6)])                              # no source has Dec 29
    assert asks(f) == ["Alta, can't tell: no source read for Tue 12/29"] and asks(f, row("2026-12-29", "2026-12-29")) == []


def test_a_source_that_goes_unread_keeps_the_storm_only_it_showed():
    asks = lambda f, *r: [x for x in o.owed(f, list(r))[2] if "Alta, can't tell: NBM" in x]  # noqa: E731
    dry, stale = [nws()], [nbm(snow=[0, 2, 3, 0, 0, 0, 0], run="2026-12-22T04:00:00+00:00")]
    first = find([nbm(snow=[0, 2, 3, 0, 0, 0, 0])], dry)
    want = ["Alta, can't tell: NBM Thu 12/24 to Fri 12/25 (run is 13 h old)"]
    f = find(stale, dry, last=first)
    assert asks(find(stale, dry)) == [] and asks(f) == want and f["storms"] == []
    assert asks(f, row("2026-12-24", "2026-12-25")) == []                                    # a row of ours holds it
    assert asks(find(stale, dry, last=f)) == want                                            # run again, or still unread at the next update
    assert asks(find([nbm()], dry, last=f)) == []                                            # read, and dry
    assert asks(find(stale, dry, last=find([nbm(snow=[0, 2, .9, 0, 0, 0, 0])], dry))) == []  # it had 2.9"
    f = find(stale, [nws(snow=[0, 2, 3, 0, 0, 0, 0])], last=first)
    assert asks(f) == want                                                                   # said once, though the NWS says it too
    f = find(stale, [nws(snow=[0, 0, 0, 0, 4, 0, 0])])                                       # another source's number is not handed on
    assert asks(f) and asks(find(stale, dry, last=f)) == []


def test_the_first_morning_is_tomorrow_in_mountain_time():
    f = find([nbm(snow=[4] + [0] * 6)], now=dt.datetime(2026, 12, 23, 0, 25, tzinfo=UTC))    # 5:25 pm MST, Dec 22
    assert (f["from"], f["to"]) == (D(23), D(29)) and got(f) == [("NBM", 23, 23, (4, 4))]


def test_a_family_run_newer_than_now_is_not_read():
    late = [("JHRV", chart(gefs=[0, 0, 5, 0, 0, 0, 0])), ("JHRV", chart(gefs=[0] * 7, run="2026122218"))]
    assert got(find(charts=late), "JHRV") == [("American", 25, 25, (5, 5))]


def test_a_window_that_shrinks_leaves_the_older_number_graded():
    """Why SCAN.md says a window never shrinks: final_calls and the standing forecast's rule, on one storm's three rows."""
    def graded(first, *rest):
        rows = [dict(row(a, b, issued=i, ml=ml), snow_lo="1", snow_hi="20", writer="m/am@10:10") for i, a, b, ml in (first, *rest)]
        xs = [{"site": "CLN", "issued": r["issued"], "a": o.sf.snow_window(r)[0], "b": o.sf.snow_window(r)[1], "ml": r["snow_ml"], "_i": i} for i, r in enumerate(rows)]
        was, o.sf.STANDING_START = o.sf.STANDING_START, dt.date(2026, 12, 1)
        try:
            return [x["ml"] for x in o.sf.final_calls(xs, "a", "b")[1]], [rows[i]["snow_ml"] for i in o.sf.standing(rows)]
        finally:
            o.sf.STANDING_START = was
    d22, d23 = ("2026-12-22", "2026-12-26", "2026-12-27", "6"), ("2026-12-23", "2026-12-26", "2026-12-28", "7")
    assert graded(d22, d23, ("2026-12-25", "2026-12-26", "2026-12-27", "14"))[0] == ["7"]    # the reviewer's case
    assert graded(d22, d23, ("2026-12-25", "2026-12-26", "2026-12-28", "14")) == (["14"], ["14"])
    early = ("2026-12-23", "2026-12-25", "2026-12-27", "7")                                  # grown at the front
    assert graded(d22, early, ("2026-12-24", "2026-12-26", "2026-12-27", "14")) == (["7"], ["7"])
    assert graded(d22, early, ("2026-12-24", "2026-12-25", "2026-12-27", "14")) == (["14"], ["14"])
    assert graded(d22, ("2026-12-24", "2026-12-26", "2026-12-28", "14"), ("2026-12-26", "2026-12-29", "2026-12-29", "2"))[1] == ["14", "2"]     # falling: added morning alone


def test_a_row_holds_a_storm_with_its_wettest_morning_and_half_its_total():
    f = find([nbm(snow=[0, 1, 2, 4, 3, 0, 0])])                  # 10" over Dec 24 to 27, the wettest Dec 26
    assert due(f, row("2026-12-26", "2026-12-27")) == []
    assert due(f, row("2026-12-26", "2026-12-26")) == [("NBM", 24)]            # the wettest alone, 4 of 10
    assert due(find([nbm(snow=[0, 0, 2, 4, 2, 0, 0])]), row("2026-12-26", "2026-12-26")) == []      # 4 of 8: half is enough
    assert due(f, row("2026-12-24", "2026-12-25")) == [("NBM", 24)]            # not the wettest
    assert due(f, row("2026-12-24", "2026-12-25"), row("2026-12-26", "2026-12-26")) == []      # two rows between them
    assert due(f, row("2026-12-26", "2026-12-27", ml="0")) == []               # 0" is an answer
    for r in (row("2026-12-26", "2026-12-27", "JHRV"), row("2026-12-26", "2026-12-27", source="nws"), row("2026-12-26", "2026-12-26", source="system-day"),
              row("2026-12-26", "2026-12-27", ml=""), row("2026-12-26", "2026-12-27", issued="2026-12-21"), row("2026-12-26", "2026-12-27", issued="2026-12-23")):
        assert due(f, r) == [("NBM", 24)], r


def test_a_storm_already_falling_keeps_its_older_number():
    f = find([nbm(snow=[4, 0, 0, 0, 0, 0, 0])])                  # Dec 23, the last morning of a row for 22 to 23
    old = row("2026-12-22", "2026-12-23", issued="2026-12-21")
    assert due(f, old) == []
    f = find([nbm(snow=[1, 3, 0, 0, 0, 0, 0])])                  # it grew by a morning: the added one gets its own row
    assert due(f, old) == [("NBM", 23)] and due(f, old, row("2026-12-24", "2026-12-24")) == []


def test_a_later_row_replaces_one_it_shares_a_morning_with():
    f = find([nbm(snow=[0, 0, 4, 0, 0, 0, 0])])
    first, moved = row("2026-12-25", "2026-12-26"), row("2026-12-26", "2026-12-27")
    assert due(f, first) == [] and due(f, first, moved) == [("NBM", 25)] and due(f, moved, first) == []


def test_targhee_only_when_a_jackson_trip_is_planned():
    snow = [nbm("GTFM", [9] * 7)]
    assert got(find(snow), "GTFM") == [] and not [u for u in find(snow)["unread"] if u["site"] == "GTFM"]
    f = find(snow, targhee=True)
    assert got(f, "GTFM") == [("NBM", 23, 29, (63, 63))] and due(f, site="GTFM") == [("NBM", 23)]
    assert {u["why"] for u in f["unread"] if u["site"] == "GTFM" and u["source"] == "American"} == {o.NEVER_READ}


def test_the_command_writes_the_file_the_check_reads_and_gives_no_number_of_ours():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for lane, (stem, data) in (("nbm", nbm(snow=[0, 0, 0, 4, 2, 0, 0])), ("nws", nws())):
            (t / "runs" / lane).mkdir(parents=True)
            (t / "runs" / lane / f"{stem}.json").write_text(json.dumps(data))
        (t / "live").mkdir()
        (t / "live" / "forecasts.csv").write_text("issued,site,start,end,snow_ml,source,snow_from,snow_to\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert o.main(["--flow", str(t), "--runs", str(t), "--main", str(t)], NOW) == 0
        back = o.load(t / "live" / "owed.json")
        assert back["made"] == NOW and got(back) == [("NBM", 26, 27, [6, 6])] and due(back) == [("NBM", 26)]
        assert '  Alta (CLN): NBM 6.0" Sat 12/26 to Sun 12/27\n' in out.getvalue(), out.getvalue()
        for text in (None, "{"):                                                             # by then that NBM is old: the file it left is read, or said to be broken
            if text:
                (t / "live" / "owed.json").write_text(text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                assert o.main(["--flow", str(t), "--runs", str(t), "--main", str(t)], NOW + dt.timedelta(hours=11)) == 0
            assert ("Alta, can't tell: NBM Sat 12/26 to Sun 12/27" in out.getvalue()) != bool(text) == ("can't be read" in out.getvalue()), out.getvalue()


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, type(e).__name__, e)
    sys.exit(1 if fails else 0)
