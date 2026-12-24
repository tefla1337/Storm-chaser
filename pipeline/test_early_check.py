#!/usr/bin/env python3
"""Tests for early_check.py: python3 pipeline/test_early_check.py (no network)."""
import contextlib
import datetime as dt
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import early_check as ec  # noqa: E402

HEAD = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"
NOW = dt.datetime(2026, 12, 22, 3, 45, tzinfo=ec.MT)


def call(day, clock, region, site, a, b, word, alt="", run="afternoon"):
    return f"call,{day},{clock},{region},{site},{alt},{a},{b},,{word},medium,3,m1,x-1/{run},,,,\n"


GO = call("2026-12-21", "17:32", "Colorado", "CABTP", "2026-12-22", "2026-12-22", "GO", "SMASS")


def repo(rows):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live").mkdir()
    (d / "live" / "decisions.csv").write_text(HEAD + rows, encoding="utf-8")
    return d


def test_the_gate():
    g = lambda rows, now=NOW: ec.gate(repo(rows), now)  # noqa: E731
    assert g("") == ("no GO or WATCH covers today", {})
    why, calls = g(GO)
    assert why is None and list(calls) == ["colorado"] and calls["colorado"]["site"] == "CABTP"
    assert g(GO, NOW + dt.timedelta(days=1))[0], "yesterday's call"
    assert g(GO + call("2026-12-21", "21:00", "Colorado", "", "2026-12-22", "2026-12-22", "SKIP", run="chat"))[0], "cancelled in a chat that night"
    assert g(call("2026-12-21", "17:32", "Jackson", "JHRV", "2026-12-20", "2026-12-23", "WATCH"))[0] is None, "a WATCH, mid-window"
    assert g(call("2026-12-21", "17:32", "Colorado", "CABTP", "2026-12-22", "2026-12-22", "SKIP"))[0]
    assert g(GO, NOW.replace(hour=5, minute=29))[0] is None and "too late" in g(GO, NOW.replace(hour=5, minute=30))[0]
    assert g(GO + call("2026-12-22", "03:52", "Colorado", "CO070", "2026-12-22", "2026-12-22", "GO", run="5am@03:52"))[0] == "already done today"
    late = dt.datetime(2026, 12, 22, 12, 29, tzinfo=dt.timezone.utc)
    assert g(GO, late)[0] is None, "the clock is Mountain time, whatever the machine's"


def test_a_stop_reads_nothing_and_prints_one_line():
    out, was = io.StringIO(), ec.gauges
    ec.gauges = lambda *a: 1 / 0
    try:
        with contextlib.redirect_stdout(out):
            assert ec.main([], repo("")) == 0
    finally:
        ec.gauges = was
    assert out.getvalue() == "STOP: no GO or WATCH covers today\n"


def test_a_failed_reading_stops_nothing():
    out, was = io.StringIO(), (ec.gauges, ec.gate, ec.copper, ec.alert_lines, ec.aspen_lines)
    ec.gauges, ec.gate = (lambda *a: 1 / 0), (lambda *a: (None, {"colorado": {"site": "CABTP", "alt": [], "call": "GO", "issued": "d", "time": "t"}}))
    ec.copper, ec.alert_lines = (lambda now: ["- C"]), (lambda s, now: ["- A"])
    try:
        with contextlib.redirect_stdout(out):
            assert ec.main([], pathlib.Path(".")) == 0
    finally:
        ec.gauges, ec.gate, ec.copper, ec.alert_lines, ec.aspen_lines = was
    text = out.getvalue()
    assert text.startswith("CHECK: Colorado GO CABTP") and "gauges not read (ZeroDivisionError)" in text and "- C" in text and "- A" in text


def test_the_resorts_read():
    c = lambda site, alt=(): {"site": site, "alt": list(alt)}  # noqa: E731
    assert ec.in_play({"colorado": c("CABTP", ["SMASS"])}) == {"colorado": ["CABTP", "SMASS", "CO070", "SCEC2"]}, "the I-70 three, named or not"
    assert ec.in_play({"wyoming": c("JHRV")}) == {"wyoming": ["JHRV"]} and ec.in_play({"utah": c("")}) == {"utah": ["CLN"]}


def hourly(site, depth, water, hours):
    row = lambda v: [{"date": f"{h:%Y-%m-%d %H:%M}", "value": x} for h, x in zip(hours, v)]  # noqa: E731
    return {"stationTriplet": site, "data": [{"stationElement": {"elementCode": "SNWD"}, "values": row(depth)}, {"stationElement": {"elementCode": "PREC"}, "values": row(water)}]}


def test_gauges_count_from_4_pm_and_never_from_the_future():
    # the feed's clock is UTC-8: 15:00 there is 4 pm in Denver, 02:00 is 3 am
    hours = [dt.datetime(2026, 12, 21, 14) + dt.timedelta(hours=n) for n in range(15)]
    depth, water = [14, 14, 14] + [16] * 7 + [19, 19, 19] + [99, 99], [4.0, 4.0, 4.0] + [4.1] * 7 + [4.2, 4.2, 4.2] + [9, 9]
    asked = []
    get = lambda path, p, what, end: asked.append(p) or [hourly("415:CO:SNTL", depth, water, hours)]  # noqa: E731
    assert ec.gauges(["CO070"], NOW, get) == ["- Copper, Copper Mountain gauge 10,500 ft, 4 pm to 3 am: depth +5\", water 0.2\""]
    assert asked[0]["beginDate"] == "2026-12-21 00:00"
    assert "no reading in the last 4 hours" in ec.gauges(["CO070"], NOW, lambda *a: [hourly("415:CO:SNTL", depth[:8], water[:8], hours)])[0]
    assert ec.gauges(["CO070"], NOW, lambda *a: None) == ["- gauges not read"], "a feed that is down is not a gauge without snow"


def test_aspen_since_4_pm():
    cell = lambda d, h, v, g="Timbline": (d, h, g, "New Snow", "in", v)  # noqa: E731
    pages = {"snowmass": [cell("12/21", "16:00", "1.5"), cell("12/22", "03:00", "6.3"), cell("12/21", "16:00", "2.0", "Mid Alt"), cell("12/22", "03:00", "0.4", "Mid Alt")], "highlands": []}
    was = ec.aspen.parse
    ec.aspen.parse = lambda page, html: (pages[page], "")
    try:
        got = ec.aspen_lines(NOW, lambda url: ("", ""))
    finally:
        ec.aspen.parse = was
    assert "to 3 am: 4.8\" since 4 pm" in got[0] and "cleared since 4 pm; 0.4\" since then" in got[1] and "no reading" in got[2], got

    def down(url):
        raise OSError("x")
    assert all("not read" in x or "no reading" in x for x in ec.aspen_lines(NOW, down))


def test_an_old_copper_report_is_never_quoted():
    x = [{"date": "2026-12-21 05:00:00", "amount": 88, "overnight_amount": 77}]
    assert "not posted yet" in ec.copper(NOW, lambda: x)[0] and "88" not in ec.copper(NOW, lambda: x)[0]
    x[0]["date"] = "2026-12-22 05:00:00"
    assert "88\" in 24 hours, 77\" since the lifts closed" in ec.copper(NOW, lambda: x)[0]
    assert "feed not read" in ec.copper(NOW, lambda: 1 / 0)[0]


def test_alerts_keep_the_offices_words_and_only_these_regions():
    a = {"event": "Winter Weather Advisory", "status": "Actual", "messageType": "Update", "onset": "2026-12-21T22:55:00-07:00", "ends": "2026-12-22T17:00:00-07:00",
         "description": "* WHAT...Snow. Additional snow accumulations\nbetween 3 and 6 inches.\n\n* WHERE...I-70.\n\n* IMPACTS...Slick roads."}
    got = ec.alert_lines({"colorado": ["CABTP"]}, NOW, lambda lat, lon: [a])
    assert len(got) == 1 and "Mon 22:55 to Tue 17:00" in got[0] and "Eisenhower Tunnel" in got[0] and "Winter Park" in got[0]
    assert "accumulations between 3 and 6 inches. Slick roads." in got[0]
    assert ec.alert_lines({"colorado": ["CABTP"]}, NOW, lambda *x: []) == ["- none on the drive or at the resorts"]

    def down(lat, lon):
        raise OSError("x")
    assert "not read" in ec.alert_lines({"colorado": ["CABTP"]}, NOW, down)[0]


def test_a_place_with_no_alert_answer_is_named_and_never_none():
    gone = {ec.days.ROUTES["colorado"]["points"]["Vail Pass"], tuple(ec.days.av.sites()["CABTP"][1][k] for k in ("lat", "lon"))}

    def silent(places, found=()):
        def get(lat, lon):
            if (lat, lon) in places:
                raise OSError("x")
            return list(found)
        return get
    ask = lambda get, **s: ec.alert_lines(s or {"colorado": ["CABTP", "CO070"]}, NOW, get)  # noqa: E731
    assert ask(silent(gone)) == ["- alerts not read for Vail Pass, Winter Park"], "no 'none' beside a gap"
    a = {"event": "Winter Storm Warning", "status": "Actual", "messageType": "Alert", "onset": "2026-12-21T22:55:00-07:00", "ends": "2026-12-22T17:00:00-07:00"}
    got = ask(silent(gone, [a]))
    assert len(got) == 2 and "Winter Storm Warning" in got[0] and got[1] == "- alerts not read for Vail Pass, Winter Park", got
    drive = set(ec.days.ROUTES["colorado"]["points"].values())
    assert ask(silent(drive), colorado=[]) == ["- alerts not read for any place in Colorado"]
    assert ask(silent(drive), utah=["CLN"]) == ["- none on the drive or at the resorts"], "a gap in a region not asked about"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
