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


def call(day, clock, region, site, a, b, word, alt="", run="afternoon", best=""):
    return f"call,{day},{clock},{region},{site},{alt},{a},{b},{best},{word},medium,3,m1,x-1/{run},,,,\n"


GO = call("2026-12-21", "17:32", "Colorado", "CABTP", "2026-12-22", "2026-12-22", "GO", "SMASS")


def repo(rows):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live").mkdir()
    (d / "live" / "decisions.csv").write_text(HEAD + rows, encoding="utf-8")
    return d


def test_the_gate():
    g = lambda rows, now=NOW: ec.gate(repo(rows), now)  # noqa: E731
    assert g("") == ("no GO covers today", {})
    why, calls = g(GO)
    assert why is None and list(calls) == ["colorado"] and calls["colorado"]["site"] == "CABTP"
    assert g(GO, NOW + dt.timedelta(days=1))[0], "yesterday's call"
    assert g(GO + call("2026-12-21", "21:00", "Colorado", "", "2026-12-22", "2026-12-22", "SKIP", run="chat"))[0], "cancelled in a chat that night"
    assert g(call("2026-12-21", "17:32", "Jackson", "JHRV", "2026-12-20", "2026-12-23", "GO"))[0] is None, "a trip GO, mid-window"
    assert g(call("2026-12-21", "17:32", "Colorado", "CABTP", "2026-12-22", "2026-12-22", "SKIP"))[0]
    assert g(GO, NOW.replace(hour=5, minute=29))[0] is None and "too late" in g(GO, NOW.replace(hour=5, minute=30))[0]
    assert g(GO + call("2026-12-22", "03:52", "Colorado", "CO070", "2026-12-22", "2026-12-22", "GO", run="5am@03:52"), NOW.replace(hour=4))[0] == "already done today"
    night = lambda run, clock, word="SKIP", to="2026-12-22": call("2026-12-21", clock, "Colorado", "STORM", "2026-12-22", to, word, run=run)  # noqa: E731
    assert g(GO + night("short@18:22", "18:22"))[0], "the 6:20 pm short update settles it"
    assert g(GO + night("short@23:31", "23:31"))[0] is None, "one after 9 pm never takes the place of the call he decided on"
    assert g(GO + night("chat@23:31", "23:31"))[0], "a chat's does"
    held = ec.ad.decisions(repo(GO + night("short@23:31", "23:31", "WATCH", "2026-12-23")), NOW.date())["colorado"]
    assert [(c["call"], c["from"], c["to"]) for c in held] == [("GO", "2026-12-22", "2026-12-22"), ("WATCH", "2026-12-23", "2026-12-23")], held
    late = dt.datetime(2026, 12, 22, 12, 29, tzinfo=dt.timezone.utc)
    assert g(GO, late)[0] is None, "the clock is Mountain time, whatever the machine's"


def test_the_standing_call_is_the_latest_by_its_stamp_not_the_lowest_line():
    day, dec22 = NOW.date(), "2026-12-22"
    late = call(dec22, "05:45", "Colorado", "CO070", dec22, dec22, "GO", "CABTP", run="chat")
    got = ec.gate(repo(GO + late), NOW)[1]["colorado"]                      # Dec 22 2026 as it was logged, replayed at 3:45
    assert (got["site"], got["alt"], got["time"]) == ("CABTP", ["SMASS"], "17:32")
    assert ec.ad.decisions(repo(GO + late), day, NOW.replace(hour=5, minute=50))["colorado"][0]["site"] == "CO070"
    old = lambda word: call("2026-12-21", "12:00", "Colorado", "" if word == "SKIP" else "STORM", dec22, dec22, word, run="chat")  # noqa: E731
    skip = call("2026-12-21", "21:00", "Colorado", "", dec22, dec22, "SKIP", run="chat")
    assert ec.gate(repo(GO + old("SKIP")), NOW)[1]["colorado"]["site"] == "CABTP", "an older SKIP appended late"
    assert ec.gate(repo(skip + old("GO")), NOW) == ("no GO covers today", {}), "an older GO appended late"
    check = lambda clock: call(dec22, clock, "Colorado", "CABTP", dec22, dec22, "GO", run="5am")  # noqa: E731
    assert ec.gate(repo(GO + check("03:52")), NOW)[0] is None and ec.gate(repo(GO + check("03:45")), NOW)[0] == "already done today"
    fast = call(dec22, "03:55", "Colorado", "CO070", dec22, dec22, "GO", run="chat")
    assert ec.gate(repo(fast), NOW)[1]["colorado"]["site"] == "CO070", "a clock ten minutes ahead must not hide a GO"
    assert ec.gate(repo(GO + "call,2026-12-22\n"), NOW)[1]["colorado"]["site"] == "CABTP", "a cut-off row stops nothing"


def test_only_a_go_is_checked():
    for region, site in (("Jackson", "JHRV"), ("Utah", "CLN"), ("Colorado", "CO070")):
        watch = call("2026-12-21", "17:32", region, site, "2026-12-22", "2026-12-23", "WATCH", best="2026-12-22")
        assert ec.gate(repo(watch), NOW) == ("no GO covers today", {}), region
        go = call("2026-12-21", "21:00", region, site, "2026-12-22", "2026-12-22", "GO", run="chat")
        assert len(ec.gate(repo(watch + go), NOW)[1]) == 1, "a chat's GO that night, once its row is in"
    watch = call("2026-12-21", "17:32", "Jackson", "JHRV", "2026-12-22", "2026-12-23", "WATCH")
    assert list(ec.gate(repo(watch + GO), NOW)[1]) == ["colorado"], "a WATCH doesn't ride along"
    here = pathlib.Path(ec.__file__).parent
    for f in ("SCAN-EARLY.md", "SCAN-NOTES.md"):
        assert "STOP: no GO covers today" in (here / f).read_text(encoding="utf-8"), f"{f} must name the line the code prints"


def test_a_go_runs_on_every_day_it_covers():
    go = call("2026-12-21", "17:32", "Colorado", "CO070", "2026-12-22", "2026-12-24", "GO", best="2026-12-24")
    assert ec.gate(repo(go), NOW)[1]["colorado"]["best"] == "2026-12-24"


def first_lines(rows, now):
    out, was = io.StringIO(), ec.gauges
    ec.gauges = lambda *a: []
    try:
        with contextlib.redirect_stdout(out):
            assert ec.main(["--now", now], repo(rows)) == 0
    finally:
        ec.gauges = was
    return out.getvalue().splitlines()[:2]


def test_the_check_line_names_a_best_day_that_is_not_today():
    row = lambda best: call("2026-12-21", "17:32", "Colorado", "CO070", "2026-12-22", "2026-12-24", "GO", best=best)  # noqa: E731
    got = first_lines(row("2026-12-24"), "2026-12-22T10:45Z")
    assert "best day Thu 2026-12-24" in got[0] and got[0].endswith("NOT TODAY: say so in line 1"), got
    assert "NOT TODAY" not in first_lines(row("2026-12-22"), "2026-12-22T10:45Z")[0] and "NOT TODAY" not in first_lines(row(""), "2026-12-22T10:45Z")[0]
    assert got[1] == "Leave Denver: Copper, Winter Park, A-Basin by 5:15"


def test_a_leave_time_that_has_passed_is_never_printed_as_one():
    at = lambda h, m: ec.leave(["CO070", "SMASS"], NOW.replace(hour=h, minute=m))  # noqa: E731
    assert at(3, 45) == "Leave Denver: Copper by 5:15; Snowmass by 4:15" and "Snowmass by 4:15" in at(4, 5)
    assert at(4, 6) == at(4, 40) == "Leave Denver: Copper by 5:15; Snowmass now, 4:15 is too close or past"
    assert "Copper, Snowmass" not in at(5, 20) and "by" not in at(5, 20)
    table = (pathlib.Path(ec.__file__).parent / "SCAN-EARLY.md").read_text(encoding="utf-8").split("### When to leave")[1]
    for c, t in ec.LEAVE.items():
        assert any(ec.NAMES[c] in x and f"| {t:%-H:%M}" in x for x in table.splitlines()), f"SCAN-EARLY.md's table disagrees on {c}"


def test_an_unknown_site_code_loses_nothing_else():
    a = {"event": "Winter Storm Warning", "status": "Actual", "messageType": "Alert", "onset": "2026-12-21T22:55:00-07:00", "ends": "2026-12-22T17:00:00-07:00"}
    got = ec.alert_lines({"colorado": ["COPPER", "CABTP"]}, NOW, lambda lat, lon: [a])
    assert "Winter Storm Warning" in got[0] and got[1] == "- alerts not read for COPPER", got
    assert ec.gauges(["COPPER"], NOW, lambda *a: 1 / 0) == ["- no gauge known for COPPER"]


def test_the_aspen_drive_is_asked_for_snowmass_only():
    asked = []
    get = lambda lat, lon: asked.append((lat, lon)) or []  # noqa: E731
    none = ec.alert_lines({"colorado": ["CABTP"]}, NOW, get)[0]
    assert not set(ec.ASPEN_DRIVE.values()) & set(asked) and "Glenwood" not in none
    none = ec.alert_lines({"colorado": ["SMASS"]}, NOW, get)[0]
    assert set(ec.ASPEN_DRIVE.values()) <= set(asked) and "Glenwood Canyon" in none and "CO-82" in none
    assert not set(ec.ASPEN_DRIVE) & set(ec.days.ROUTES["colorado"]["points"]), "the app's list is untouched"

    def down(lat, lon):
        if (lat, lon) in ec.ASPEN_DRIVE.values():
            raise OSError("x")
        return []
    assert ec.alert_lines({"colorado": ["SMASS"]}, NOW, down) == ["- alerts not read for Glenwood Canyon, CO-82 at Basalt"]


def test_a_stop_reads_nothing_and_prints_one_line():
    out, was = io.StringIO(), ec.gauges
    ec.gauges = lambda *a: 1 / 0
    try:
        with contextlib.redirect_stdout(out):
            assert ec.main([], repo("")) == 0
    finally:
        ec.gauges = was
    assert out.getvalue() == "STOP: no GO covers today\n"


def light(rows, now):
    out, was = io.StringIO(), ec.gauges
    ec.gauges = lambda *a: 1 / 0
    try:
        with contextlib.redirect_stdout(out):
            assert ec.main(["--light", "--now", now], repo(rows)) == 0
    finally:
        ec.gauges = was
    return out.getvalue().splitlines()


def test_the_small_run_skips_only_a_day_no_go_covers():
    every = "CRON_TZ=America/Denver 40 3 * * "
    assert light("", "2026-12-28T10:10Z") == ["STOP: no GO covers today", f"SKIP: {every}0,2,3,4,5,6"]     # a Monday
    assert light("", "2026-12-27T10:10Z")[1] == f"SKIP: {every}1,2,3,4,5,6"                                 # a Sunday
    assert light("", "2027-01-03T05:10Z")[1] == f"SKIP: {every}0,1,2,3,4,5"                                 # Saturday evening in Denver, Sunday in UTC
    go = light(GO, "2026-12-22T10:10Z")
    assert len(go) == 1 and go[0].startswith("CHECK: Colorado GO CABTP"), "a GO: no SKIP line, and nothing read that could fail"
    assert light(GO, "2026-12-22T13:00Z") == ["STOP: started too late (6:00)"], "any other STOP leaves the schedule alone"
    assert len(light(GO + call("2026-12-22", "03:05", "Colorado", "CABTP", "2026-12-22", "2026-12-22", "GO", run="5am"), "2026-12-22T10:10Z")) == 1


def test_the_schedule_in_the_notes_is_the_one_the_code_writes():
    notes = (pathlib.Path(ec.__file__).parent / "SCAN-NOTES.md").read_text(encoding="utf-8")
    assert ec.without_today(NOW).rsplit(" ", 1)[0] + " *" in notes, "the full check's own schedule must have the same hour in both"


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


def test_aspens_hour_is_denvers_clock():
    def at(now, page_day, hour):
        cell = lambda d, h, v: (d, h, "Timbline", "New Snow", "in", v)  # noqa: E731
        four = ec.close(now).astimezone(dt.timezone(dt.timedelta(hours=-7)))
        was = ec.aspen.parse
        ec.aspen.parse = lambda page, html: ([cell(f"{four:%m/%d}", f"{four:%H}:00", "1.0"), cell(page_day, hour, "2.0")], "")
        try:
            return ec.aspen_lines(now, lambda url: ("", ""))[0]
        finally:
            ec.aspen.parse = was
    assert "to 4 am: 1.0\"" in at(dt.datetime(2027, 3, 20, 4, 10, tzinfo=ec.MT), "03/20", "03:00"), "the page's 3:00 is 4 am in summer time"
    assert "to 7 pm: 1.0\"" in at(dt.datetime(2026, 12, 22, 19, 10, tzinfo=ec.MT), "12/22", "19:00")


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
    assert ec.alert_lines({"colorado": ["CABTP"]}, NOW, lambda *x: []) == [
        "- none at Floyd Hill, Eisenhower Tunnel, Vail Pass, Berthoud Pass, Rabbit Ears Pass, Winter Park"]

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
    assert ask(silent(drive), utah=["CLN"]) == ["- none at the canyon, Alta"], "a gap in a region not asked about"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
