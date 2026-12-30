"""Tests for app_days.py and log_answer.py: python3 pipeline/test_app_days.py   (no network)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_days as ad  # noqa: E402
import avalanche as av  # noqa: E402
import log_answer as la  # noqa: E402
import score_forecasts as sf  # noqa: E402
import snow_hours as sh  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
NOW = dt.datetime(2026, 12, 23, 3, tzinfo=UTC)          # Tue Dec 22, 8 pm MST
HEAD = "# note\n" + ",".join(la.COLS) + "\n"


def refuses(f, words):
    try:
        f()
    except ValueError as e:
        assert words in str(e), str(e)
    else:
        raise AssertionError(f"should refuse: {words}")


def test_the_day_turns_over_at_eleven():
    at = lambda h, m=0: ad.next_day(dt.datetime(2026, 12, 22, h, m, tzinfo=ad.MT)).isoformat()
    assert (at(5), at(10, 59), at(11), at(23)) == ("2026-12-22", "2026-12-22", "2026-12-23", "2026-12-23")


def test_wind_chill_matches_the_nws_chart():
    chart = {(0, 15): -19, (-10, 30): -39, (20, 10): 9, (5, 40): -22, (30, 5): 25}
    assert {k: ad.feels(*k) for k in chart} == chart
    assert ad.feels(10, 3) == 10 and ad.feels(55, 20) == 55


def test_tags_follow_the_written_rule_at_its_edges():
    t = lambda sky=20, gust=10, feel=20, snow=0.0, rain=False: ad.tag(sky, gust, feel, snow, rain)[0]
    assert t() == t(sky=50) == t(gust=29) == t(feel=5) == "good"
    assert t(sky=51) == t(gust=30) == t(feel=4) == t(gust=44) == t(feel=-17) == "ok"
    assert t(gust=45) == t(feel=-18) == t(rain=True) == "rough"
    assert t(sky=88) == t(sky=70, snow=0.1) == "ok"                      # flat light alone
    assert t(sky=88, gust=35) == t(sky=70, snow=0.1, feel=0) == "rough"   # with wind or cold
    assert t(sky=70, gust=35) == "ok"                                    # cloud without snow isn't called flat
    assert ad.tag(70, 36, -20, 0.3, False)[1] == ["windy", "bitter cold", "flat light likely"]
    assert ad.tag(40, 10, 20, 0, False)[1] == ["partly sunny"]


def test_new_snow_is_weighed_against_the_weather():
    def t(new, sky=20, gust=10, feel=20, heavy=False, rain=False, before=0, more=0, light=None):
        return ad.tag(sky, gust, feel, 0, rain, light, {"in": new, "before": before, "more": more, "heavy": heavy})
    word = lambda *a, **k: t(*a, **k)[0]
    assert word(12, sky=70) == "great" and t(12, light={"kind": "soft", "says": "patchy light"}) == ("great", ['12" new', "dry snow", "patchy light"])   # Jackson, Dec 26 2026
    assert word(6, sky=100) == word(6, gust=35) == word(6, feel=0) == word(6, heavy=True) == "good"                                   # one trouble
    assert word(6, sky=100, gust=35) == "ok" and word(6, sky=100, gust=35, feel=0) == "rough"                                        # they add up
    assert word(10, sky=100) == word(10, sky=100, gust=35) == "good" and word(10, sky=100, gust=35, feel=0) == "ok"                   # deep gives one back, never "great"
    assert word(6, gust=45) == word(6, feel=-18) == word(20, gust=45) == word(20, gust=45, sky=100) == "ok"                           # lifts on hold: OK at best
    assert word(6, gust=45, sky=100) == word(20, gust=45, sky=100, heavy=True) == word(30, rain=True) == "rough"
    assert word(20, gust=45, sky=100, feel=-20) == word(10, sky=100, heavy=True) == "ok" and word(20, heavy=True) == "good" and word(10, sky=100, heavy=True, gust=35) == "rough"  # deep and dry is never rough; deep and heavy earns nothing
    good = {w: i for i, w in enumerate(ad.WORDS)}
    for sky in (20, 60, 100):                                                                                                       # more snow never makes a day worse, nor does new snow at all
        for gust in (10, 32, 35, 45):
            for feel in (20, 2, 0, -18):
                for heavy in (True, False):
                    got = [good[word(n, sky=sky, gust=gust, feel=feel, heavy=heavy)] for n in (0, 5, 6, 10, 20)]
                    assert got == sorted(got, reverse=True), (sky, gust, feel, heavy, got)
    assert word(5, sky=100, gust=35) == word(3, sky=100, gust=35) == "rough" and word(5) == "good" and word(5, heavy=True) == "good"   # under 6" the old rule
    assert word(5.4) == "good" and word(5.5) == word(4, more=1.6) == "great" and t(4, more=1.6)[1][0] == '4" new, 2" more by 11 am'
    said = lambda **s: ad.tag(20, 10, 20, 0, False, None, s)[1][0]
    assert said(more=7) == said(**{"in": 0, "more": 7}) == '7" new by 11 am' and said(**{"in": 6.1, "from": "nbm"}) == '6" new' and said(**{"in": 9.5, "from": "report"}) == '9.5" new'
    assert t(1, before=9) == ("great", ['1" new on 9" the day before', "dry snow", "sunny"]) and word(1, before=8) == "good"
    morning = {"kind": "am", "says": "flat light until about noon"}                                                                  # he skis about 9 to 1
    assert word(8, light=morning) == "good" and word(8, light=morning | {"kind": "pm"}) == "great" and word(2, light=morning) == "ok"
    assert t(8, heavy=None)[1] == ['8" new', "sunny"]


def test_what_to_ski_only_on_powder_days_that_need_it():
    s = lambda n: {"in": n, "before": 0, "more": 0}
    assert ad.where("CLN", 10, ["flat light likely"], s(8)).startswith("Flat light: ski the trees off Gad 2")
    assert ad.where("JHRV", 36, ["flat light likely"], s(8)).startswith("Flat light and wind: ski the Alta Chutes")
    assert "Saratoga" in ad.where("JHRV", 50, ["sunny"], s(8)) and "Gad" not in ad.where("CLN", 50, ["sunny"], s(8)) and "If wind holds" in ad.where("JHRV", 36, ["sunny"], s(8)) and ad.where("JHRV", 36, ["sunny"], s(8)).startswith("Wind: ")
    assert ad.where("CLN", 10, ["sunny"], s(8)) is ad.where("CLN", 50, ["cloudy"], s(3)) is ad.where("CLN", 50, ["rain"], s(8)) is ad.where("CLN", 9, ["flat light after about noon"], s(8)) is None
    assert set(ad.TREES) == {s["code"] for s in json.loads((HERE / "flow.json").read_text())["sites"]}


def test_heavy_snow_comes_from_the_water_or_the_air():
    d, at = dt.date(2026, 12, 26), lambda *c: {f"2026-12-{x}Z": (t, w) for x, t, w in zip(("25T18:00", "26T00:00", "26T06:00", "26T12:00", "26T18:00"), c, (0, 0, .5, 1, 0))}
    assert ad.heavy(d, at(0, 0, -7, -7, -6)) is True and ad.heavy(d, at(0, 0, -9, -8, -6)) is False                    # only the wet hours count
    assert ad.heavy(d, at(0, 0, -9, -8, -3)) is True and ad.heavy(d, {}, 13.3) is False and ad.heavy(d, {}, 9) is True  # warm by 11; the report's own water
    assert ad.heavy(d, {}) is None and ad.heavy(d - dt.timedelta(1), at(0, 0, -9, -8, -2), 14, d) is True              # yesterday's snow, warmed today


def test_colorado_snow_judged_by_temperature_alone_gets_a_milder_word_and_the_same_rating():
    at = lambda noon: {"2026-12-26T18:00Z": (noon, 1)}
    d = dt.date(2026, 12, 26)
    assert not ad.thaw(at(-6), d) and not ad.thaw({}, d) and ad.thaw(at(-3), d)
    for new in (3, 6, 8, 12, 20):
        for gust in (10, 36, 46):
            a, b = (ad.tag(95, gust, 10, 2, False, None, {"in": new, "before": 8, "heavy": True} | g) for g in ({}, {"guess": True}))
            assert a[0] == b[0] and [x.replace("milder storm", "heavy snow") for x in b[1]] == a[1]
            assert "milder storm" in b[1] or "heavy snow" not in a[1]


def test_one_scale_of_words_for_snow():
    said = {5: "heavy", 9.4: "heavy", 9.5: "dense", 10: "dense", 11.4: "dense", 11.5: "medium", 14.4: "medium", 14.5: "light", 19.4: "light", 19.5: "blower", 40: "blower"}
    assert {r: ad.density(r) for r in said} == said and set(ad.FELT) == {w for _, w in ad.DENSITY}
    for r in said:
        a, b = (ad.tag(20, 10, 20, 0, False, None, {"in": 12, "heavy": r < 11} | g) for g in ({}, {"ratio": r}))
        assert a[0] == b[0] and b[1][1] == ad.FELT[said[r]]          # the words, never the rating


def step(t, **kv):
    return {"t": t, "lo": 10, "hi": 20, "wind": 5, "gust": 12, "snow": 0.0, "sky": [90, 10], "wx": ""} | kv


def test_a_day_needs_both_steps_and_every_number():
    a, b = step("2026-12-23T12:00Z", lo=4, gust=33), step("2026-12-23T18:00Z", sky=[10, 40], snow=0.2)
    d, = ad.weather([a, b, step("2026-12-24T12:00Z")], dt.date(2026, 12, 23))
    assert (d["d"], d["lo"], d["hi"], d["gust"], d["sky"], d["snow"]) == ("2026-12-23", 4, 20, 33, 20, 0.2)     # the 5 to 8 am block is left out
    assert (d["tag"], d["why"], d["new"], d["ski"]) == ("ok", ["breezy", "sunny"], None, None)
    new = lambda **x: ad.weather([a, b], dt.date(2026, 12, 23), snow={"2026-12-23": {"in": 8, "before": None, "heavy": True, **x}})[0]["new"]
    assert new(**{"from": "report"}) == {"in": 8, "from": "report"} and new(**{"from": "report", "ratio": 9.0}) == {"in": 8, "from": "report", "measured": True}
    assert new(**{"from": "ours", "thaw": True}) == {"in": 8, "from": "ours", "thaw": True}
    for k in ("gust", "wind", "snow", "hi"):
        assert ad.weather([a, b | {k: None}], dt.date(2026, 12, 23)) == []
    assert ad.weather([a, b | {"sky": [10, None]}], dt.date(2026, 12, 23)) == []


class Hours:
    def __init__(self, files):
        self.files = files

    def newest(self, branch, folder, n, pat):
        assert (branch, folder) == ("flow", "hours")
        return [p for p in self.files if re.search(pat, p)]

    def read(self, branch, path):
        return json.dumps(self.files[path])


def test_snow_by_part_never_calls_a_missing_hour_dry():
    run = dt.datetime(2026, 12, 22, 18)
    hrs = lambda n, v: {"read": "2026-12-22T20:00Z", "snow": {str(h): {c: v(h) for c in sh.SITES} for h in range(1, n + 1)}}
    git = Hours({"hours/cells.json": {}, f"hours/nbm-{run:%Y%m%d%H}.json": hrs(29, lambda h: 0.1), f"hours/hrrr-{run:%Y%m%d%H}.json": hrs(20, lambda h: 0.2 * h)})
    snow, runs = ad.snow_by_part(git, NOW, dt.date(2026, 12, 23))
    assert runs == {"hrrr": "2026-12-22T18:00Z", "nbm": "2026-12-22T18:00Z"}
    assert snow["CLN"] == {"nbm": [1.3, 0.4, 0.3, 0.4], "hrrr": [2.6, None, None, None]}      # HRRR here stops at 14Z
    refuses(lambda: ad.snow_by_part(git, NOW + 12 * H, dt.date(2026, 12, 23)), "no run")


def test_hrrr_by_the_next_report_leaves_out_a_place_missing_an_hour():
    hrs = lambda n, v, skip=(): {"read": "2026-12-22T20:00Z", "snow": {str(h): {c: v * h for c in sh.SITES if (c, h) not in skip} for h in range(1, n + 1)}}
    end = dt.datetime(2026, 12, 23, 12, tzinfo=dt.timezone.utc)
    files = {"hours/hrrr-2026122212.json": hrs(48, 0.1), "hours/hrrr-2026122218.json": hrs(48, 0.2, {("CLN", 18)})}
    snow, run = ad.report_snow(Hours(files), NOW, end)          # 6 hours of the 12z run, then 18 of the newer one
    assert run == "2026-12-22T18:00Z" and snow["JHRV"] == 4.2 and "CLN" not in snow
    refuses(lambda: ad.report_snow(Hours(files), NOW + 12 * H, end), "no run")
    del files["hours/hrrr-2026122212.json"]
    assert ad.report_snow(Hours(files), NOW, end)[0] == {}       # the first six hours are missing everywhere


class Center:
    """caic/ on the runs branch: {run: {site: (inches an hour, the page's printed total)}}."""

    def __init__(self, runs):
        self.files = {f"caic/{r}/{s}.csv": "lead_h,snow_in\n" + "".join(f"{h},{v if h else 0}\n" for h in range(85)) for r, x in runs.items() for s, (v, _) in x.items()}
        self.files["caic/runs.csv"] = "run_utc,site,total_snow_in\n" + "".join(f"{r},{s},{t}\n" for r, x in runs.items() for s, (_, t) in x.items())

    def read(self, branch, path):
        assert branch == "runs"
        return self.files[path]


def test_the_avalanche_centers_model_by_the_next_report():
    end = dt.datetime(2026, 12, 23, 12, tzinfo=UTC)                 # the 24 h from 12z 12/22
    old, new = {"STEAMBOAT": (0.1, 8.4), "FWAB": (0.1, 8.4), "WINTERPARK": (0, 0.3), "AHIGHLANDS": (0.1, 16.8)}, {"STEAMBOAT": (0.2, 16.8)}
    snow, runs = ad.center_snow(Center({"2026122206": old, "2026122218": new}), "runs", NOW, end)
    assert snow == {"STORM": 4.2, "SCEC2": 2.4, "CABTP": 0, "SMASS": 4.8}      # 6 hours of the older run, then 18; all of the older; no hour with snow; the printed total doubles the hours; no Copper
    assert runs == {"STORM": "2026-12-22T18:00Z", "SCEC2": "2026-12-22T06:00Z", "CABTP": "2026-12-22T06:00Z", "SMASS": "2026-12-22T06:00Z"}
    refuses(lambda: ad.center_snow(Center({"2026122218": new}), "runs", NOW, end), "no run")            # its first six hours are in no run
    refuses(lambda: ad.center_snow(Center({"2026122206": old}), "runs", NOW + 25 * H, end + 24 * H), "no run")      # too old
    assert ad.center_snow(None, "runs", dt.datetime(2027, 5, 2, tzinfo=UTC), end) == ({}, {})             # the saves are over: no complaint


def zone(level, word, lat=40.577, lon=-111.638, **kv):
    box = [[lon - 0.1, lat - 0.1], [lon + 0.1, lat - 0.1], [lon + 0.1, lat + 0.1], [lon - 0.1, lat + 0.1], [lon - 0.1, lat - 0.1]]
    return {"id": 1, "geometry": {"type": "Polygon", "coordinates": [box]},
            "properties": {"off_season": False, "danger_level": level, "danger": word, "center_id": "UAC", "name": "Salt Lake", "link": "https://uac",
                           "start_date": "2026-12-22T13:00:00", "end_date": "2026-12-23T13:00:00", "warning": {"product": None}} | kv}


def with_feed(zones, forecast, f):
    was = av.fetch, av.forecast
    av.fetch, av.forecast = lambda: zones, forecast
    try:
        return f()
    finally:
        av.fetch, av.forecast = was


def test_avalanche_keeps_the_higher_rating_and_says_when_there_is_none():
    higher = lambda *a: {"level": 3, "problem": "wind slab", "tomorrow": (dt.date(2026, 12, 23), 4)}
    got = with_feed([zone(2, "moderate", warning={"product": "warning"})], higher, lambda: ad.avalanche(NOW))
    assert got["CLN"] == {"center": "UAC", "link": "https://uac", "warn": "warning", "level": 3, "word": "considerable", "problem": "wind slab",
                          "start": "2026-12-22T13:00Z", "until": "2026-12-23T13:00Z", "next": {"d": "2026-12-23", "level": 4, "word": "high"}}
    assert got["STORM"]["why"] and "level" not in got["STORM"]

    def down(*a):
        raise OSError
    assert with_feed([zone(2, "moderate")], down, lambda: ad.avalanche(NOW))["CLN"]["level"] == 2
    none = with_feed([zone(-1, "no rating")], higher, lambda: ad.avalanche(NOW))["CLN"]
    assert none["why"] == "no rating posted" and "level" not in none


def test_the_floyd_hill_alert_point_is_where_the_road_is():
    import app_drive
    assert ad.ROUTES["colorado"]["points"]["Floyd Hill"] == app_drive.SPOTS["floyd"][2:4], "a mile west is the mountains' forecast zone"


def test_alerts_are_grouped_by_drive_and_past_ones_dropped():
    a = {"event": "Winter Storm Warning", "status": "Actual", "messageType": "Alert", "onset": "2026-12-22T17:00:00-07:00", "ends": "2026-12-23T17:00:00-07:00"}
    over, test, gone = a | {"event": "Old", "ends": "2026-12-22T19:00:00-07:00"}, a | {"event": "Test", "status": "Test"}, a | {"event": "Gone", "messageType": "Cancel"}
    no_end = a | {"event": "Wind Advisory", "ends": None, "expires": "2026-12-23T06:00:00-07:00"}

    def get(lat, lon):
        return [a, over, test, gone] if lat in (39.68, 39.53, 39.5) else [no_end] if lat == 43.497 else []
    (x, y), missed = ad.alerts({"colorado": {"CO070": (39.5, -106)}}, NOW, get)
    assert missed == {}
    assert x == {"region": "colorado", "event": "Winter Storm Warning", "from": "2026-12-23T00:00Z", "to": "2026-12-24T00:00Z",
                 "on": ["Eisenhower Tunnel", "Vail Pass"], "at": ["CO070"]}
    assert (y["region"], y["event"], y["to"], y["on"]) == ("wyoming", "Wind Advisory", "2026-12-23T13:00Z", ["Teton Pass"])

    def some(lat, lon):
        if lat in (43.497, 39.5):
            raise OSError("502")
        return get(lat, lon)
    (x,), missed = ad.alerts({"colorado": {"CO070": (39.5, -106)}}, NOW, some)          # one place without an answer doesn't hide the rest, and is named
    assert (x["on"], x["at"], missed) == (["Eisenhower Tunnel", "Vail Pass"], [], {"colorado": ["CO070"], "wyoming": ["Teton Pass"]})
    def none_in_utah(lat, lon):
        if lat == 40.57:
            raise OSError("502")
        return []
    assert ad.alerts({}, NOW, none_in_utah) == ([], {"utah": True})                      # nothing answered on that drive: not "no alerts at the places that answered"
    try:
        ad.alerts({}, NOW, lambda *a: (_ for _ in ()).throw(OSError("502")))
        raise AssertionError("no answer at all isn't \"no alerts\"")
    except OSError:
        pass


# ------------------------------------------------------------------ the answer
def event(body, title="Ski day 2026-12-22", who="owner"):
    return {"repository": {"owner": {"login": "owner"}}, "issue": {"title": title, "body": body, "user": {"login": who}, "created_at": "2026-12-23T03:15:00Z"}}


SKIED = "did: skied\r\nwhere: CO070\r\nregion: Colorado\r\nworth: 4\r\nnote: light, dry snow"


def file(ev, text=HEAD):
    """(exit code, reply, the log after)"""
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live").mkdir()
    (d / "live" / "decisions.csv").write_text(text, encoding="utf-8")
    (d / "event.json").write_text(json.dumps(ev), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = la.main([str(d / "event.json"), "--main", str(d)])
    return code, out.getvalue().strip(), d


def test_an_answer_becomes_a_row_the_scorer_reads():
    code, said, d = file(event(SKIED), HEAD.rstrip("\n"))
    calls, answers, bad, old = sf.load_decisions(d)
    assert code == 0 and not (calls or bad or old)
    a, = answers
    assert (a["did"], a["where"], a["worth"], a["region"], a["from"].isoformat(), a["issued"].isoformat()) == ("skied", "CO070", 4, "Colorado", "2026-12-22", "2026-12-22")
    line = (d / "live" / "decisions.csv").read_text().splitlines()[-1]
    assert line == "did,2026-12-22,20:15,Colorado,,,2026-12-22,2026-12-22,,,,,,,skied,CO070,4,light; dry snow"
    assert said.startswith("Filed: Tue Dec 22, skied CO070, worth 4 of 5.")


def test_not_skied_and_other_places():
    code, said, d = file(event("did: not\nwhere:\nregion: Utah\nworth: \nnote: "))
    assert code == 0 and "not skied" in said and sf.load_decisions(d)[1][0]["region"] == "Utah"
    r = la.row(event("did: skied\nwhere: Snowbird\nregion: Utah\nworth: 5\nnote: a\nwhere: CLN\nb"))
    assert (r["where"], r["note"]) == ("Snowbird", "a where: CLN b")        # after "note:" everything is the note
    assert la.row(event(SKIED.replace("region: Colorado", "region: Utah")))["region"] == "Colorado"      # the site settles it


def test_bad_answers_change_nothing():
    for ev, words in ((event(SKIED, who="stranger"), "owner"), (event(SKIED, title="Ski day soon"), "title"), (event(""), "region"),
                      (event(SKIED.replace("4", "9")), "worth"), (event(SKIED, title="Ski day 2026-12-25"), "before the day"),
                      (event(SKIED, title="Ski day 2026-13-45"), "bad date"), (event("did: skied\nwhere: Snowbird\nregion: Mars"), "region"),
                      (event("did: skied\nregion: Utah"), "where")):
        code, said, d = file(ev)
        assert code == 3 and words in said and (d / "live" / "decisions.csv").read_text() == HEAD, (said, words)


def test_a_note_can_only_be_a_note():
    r = la.row(event(SKIED.replace("light, dry snow", '=cmd|"x"\u0007\n\n#did,2026\n$(rm -rf)' + "z" * 900)))
    assert r["note"].startswith("cmd|in xin  #did;2026 $(rm -rf)".replace("  ", " ")) and len(r["note"]) == la.NOTE_MAX and "," not in r["note"]
    assert la.clean("-10 at the top, =5") == "-10 at the top; =5"
    wf = (HERE.parent / ".github/workflows/answers.yml").read_text()
    assert "github.event.issue.body" not in wf and wf.count("github.event.issue.title") == 1
    assert "concurrency:" not in wf             # a waiting run would be dropped, and an answer lost
    assert "github.event.issue.user.login == github.repository_owner" in wf


def test_a_saved_log_has_our_columns():
    d = pathlib.Path(tempfile.mkdtemp()) / "decisions.csv"
    d.write_text((HERE / "fixtures" / "day" / "live" / "decisions.csv").read_text(encoding="utf-8"), encoding="utf-8")
    la.add(d, la.row(event(SKIED)))


def test_the_form_and_the_filing_script_agree():
    js = (HERE.parent / "app" / "app.js").read_text(encoding="utf-8")
    places = dict(re.findall(r'\["([A-Z0-9]+)", "(Colorado|Utah|Jackson)"\]', js))
    assert places and all(sf.SLICE_REGION[c] == r for c, r in places.items())
    assert "Ski day ${d}" in js and all(f"`{k}: ${{" in js for k in la.FIELDS)


def test_the_go_page():
    """app.js goPage() on its worked example, run by node: what is missing reads "Not read", never none or 0; another day's file says so first; a stake
    that can't be read gives way to the gauge by name; the write-up keeps its length and comes before what is still to come; how it will ski is ski_day.py's, its two lift lists apart; the drive is app_drive.py's words, only for the same day; the storm map's words are copied and never change the pick."""
    if not shutil.which("node"):
        return
    js = (HERE.parent / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    code = (pick("  const $ =", "  const ago =") + "const addEventListener = () => 0;" + pick("  const goSpan =", "  function go()") + """
      const all = JSON.parse(process.argv[1]), e = { ...all, road: JSON.parse(process.argv[2]) }, at = (iso) => { Date.now = () => Date.parse(iso); }, copy = () => structuredClone(e), out = {};
      at("2026-12-22T10:55Z"); out.day = goPage(e);
      at("2026-12-23T10:55Z"); out.late = goPage(e);
      at("2026-12-22T10:55Z");
      let x = copy(); x.resorts[1].gauge_in = x.resorts[1].stake = null; delete x.resorts[1].more["9"]; out.gap = goPage(x);
      x = copy(); x.resorts[1].stake = { in: [3, 5], since: "4 pm" }; delete x.stakes.example; out.stake = goPage(x);
      x = copy(); x.pick.call = "SKIP"; out.off = goPage(x);
      x = copy(); x.pick.why = x.read[0] = "<img src=x>"; x.rival.url = "javascript:alert(1)"; out.safe = goPage(x);
      x = copy(); x.road.day = "2026-12-21"; out.nodrive = goPage(x);
      x = copy(); x.pick.leave = "4:45"; x.road.table.floyd.hours.splice(2, 1); x.road.table.berthoud.home = null; out.unknown = goPage(x);
      x = copy(); x.pick.site = "SCEC2"; out.basin = goPage(x);
      out.hour = [["None", 0, 0.01], ["Light", 0, 0.08], ["Maybe", 0.04, 0.43], ["Snow", 0.17, 0.35], ["Snow", 0.39, 0.43], ["Snow", null, 0.4], [null, 0, 0]].map(([word, lo, hi]) => goHour({ word, lo, hi }).join(" ").trim());
      x = copy(); x.road.table.denver.hours[1].road = "maybe"; x.road.table.floyd.hours[1].road = "unknown"; x.road.table.berthoud.hours[2].road = "wet"; x.road.denver = null; out.expect = goPage(x);
      x = copy(); x.where.maps.CABTP.say = "<b>Elsewhere</b>"; x.where.maps.CABTP.pic = "https://x.example/a.png"; delete x.where.maps.CO070; out.map = goPage(x);
      x = copy(); x.where = null; out.asked = goPage(x); at("2026-12-23T10:55Z"); out.nomap = goPage(x); at("2026-12-22T10:55Z");
      x = copy(); Object.assign(x.road.spots.denver.now, { state: "Moist", at: "2026-12-22T10:09Z" }); x.road.spots.golden.now = x.road.spots.berthoud.now = null; x.road.spots.berthoud.beside = []; x.road.spots.golden.beside = [];
      Object.assign(x.road.spots.idaho, { now: { state: "Frost", at: "2026-12-22T10:10Z", near: null, temp: 14.6 } }); out.surf = goPage(x);
      x = copy(); const seen = (k, level, words, from, at = "2026-12-22T10:50Z") => Object.assign(x.road.spots[k], { estimated: false, look: { level, words, from, at } });
      seen("denver", "snow", "I-70 at I-25, milepost 274", "road camera"); seen("idaho", "wet", "Wet.", "state road report", "2026-12-22T10:00Z"); seen("winterpark", "spots", "US 40 at Mary Jane Road, milepost 235", "road camera"); seen("berthoud", "spots", "Icy <spots>.", "state road report");
      x.road.table.floyd.hours[1].road = "spots";
      x.road.look = { closed: [{ road: "US 6", way: null, says: "Closed.", from: 222.1, to: 229.9 }, { road: "US 40", way: null, says: "Closed.", from: 240, to: 250.5 }], law: [{ road: "I-70", way: "westbound", says: "Traction law.", from: 200, to: 230 }] };
      x.road.trips.CABTP.up.says = "US 40 is closed from milepost 240 to 250.5, as of 3:50. " + x.road.trips.CABTP.up.says; out.look = goPage(x);
      x = copy(); x.ski.resorts.SCEC2.hold.word = "none"; x.ski.resorts.CO070.shut = null; delete x.ski.resorts.CABTP; out.ski = goPage(x);
      x = copy(); x.ski = null; out.noski = goPage(x);
      x = copy(); x.stakes.pics = "Pictures from <Dec 23>"; x.resorts[0].pic = "data:image/jpeg;base64,/9j/4AA="; x.resorts[1].pic = "https://x.example/a.png"; x.resorts[2].pic = 'data:image/jpeg;base64,"onerror="x'; out.pics = goPage(x);
      out.span = [[0, 0], [0, 0.5], [2, 2]].map((v) => goSpan(v));
      process.stdout.write(JSON.stringify(out));""")
    example = (HERE.parent / "app" / "assets" / "go-dec22.json").read_text(encoding="utf-8")
    drive = (HERE.parent / "app" / "assets" / "drive-dec22.json").read_text(encoding="utf-8")
    out = json.loads(subprocess.run(["node", "-e", code, example, drive], capture_output=True, text=True, check=True).stdout)
    text = lambda k: re.sub(r"<[^>]+>", " ", out[k])
    flat_nb = lambda k: re.sub(r"[ \n]+", " ", text(k))
    assert "Not today's" not in text("day") and text("late").split()[:2] == ["Not", "today's."]
    assert "as of 3:55 am" in text("day") and "Leave by 5:15" in text("day")
    assert text("day").count("Not read") == 1 and text("gap").count("Not read") == 3      # the foot's heading; then the stake and the 9 am range too
    assert '2" deeper gauge, since 4 pm Gauges nearby' in " ".join(text("day").split()) and 'Gauges nearby, 4 pm to 3 am: 4", 5", 2" deeper' in text("day") and '4", not read, 2" deeper' in text("gap")
    assert '3–5"' in text("stake") and "since 4 pm" in text("stake") and "Example stakes" in text("day") and "Example stakes" not in text("stake")
    order = [text("day").index(x) for x in ("Leave by", "On the stakes", "still gets the nod", "Still to come", "How it'll ski", "Where to ski", "The drive", "Avalanche danger")]
    said = " ".join(json.loads(example)["read"])
    assert order == sorted(order) and 80 <= len(said.split()) <= 110 and not re.search(r"roads? (is|are) (fine|clear|good)|\bdry\b|report", said, re.I)
    # nothing on the page sends him to look at the roads himself; no generic warning, in the example or the page's own words (Aybars, Dec 24 2026)
    page = js[js.index("  const goSpan ="):js.index("  function go()")]
    assert not re.search(r"untested|never tested|our guess|reasoned guess|rough guess|how often|keep a partner|can slide|trap you|\bcare\b", page + example + text("day") + text("basin"), re.I)
    assert "You drove it: snow-covered in stretches from downtown Denver to Copper." in text("day")
    assert not any(re.search("cotrip|check the road", out[k], re.I) for k in out if isinstance(out[k], str)) and "cotrip" not in js[js.index("  function goDrive"):js.index("  /* ---- start")].lower()
    # its styles are its own: the storm track's Play button is `btn go`, and other pages' text is `.says`
    css = (HERE.parent / "app" / "app.css").read_text(encoding="utf-8")
    assert not re.search(r"\.go(?![\w-])", css) and 'class="tell"' not in js[:js.index("  const goSpan =")] and "class=\"says" not in page
    ski = lambda k: " ".join(text(k).split())[" ".join(text(k).split()).index("How it'll ski"):]
    assert "Lifts not open yet lift list from Dec 23 Winter Park Panoramic, Eagle Wind, Iron Horse, Challenger Copper" in ski("day") and "Feels −20° typical hour −29° at 9 am −10° typical hour −15° at 3 pm −19° typical" in ski("day")
    assert "Could be on hold A-Basin Lenawee, Pallavicini: possible, around 3\u00a0pm Winter Park, Copper: no wind holds expected." in flat_nb("day")
    assert "SE, then N" in ski("day") and "summit station has been down" in ski("day") and "upper lifts at Winter Park and Copper may open late" in ski("day")
    assert "Copper Not read A-Basin Zuma, Beavers" in ski("ski") and "on hold No wind holds expected." in ski("ski") and "upper lifts at Copper may" in ski("ski") and "Feels Not read" in ski("ski")
    assert ski("noski").startswith("How it'll ski Not read") and "wind holds" not in text("noski")
    # stake pictures: only from inside the file; none in the committed example
    assert out["pics"].count("<img src=\"data:image/jpeg;base64,") == 1 and "x.example" not in out["pics"] and "onerror" not in out["pics"] and "Pictures from &" in out["pics"] and "base64" not in out["day"] + example
    assert "Stay home" in text("off") and "Leave" not in text("off")
    assert "<img src=x>" not in out["safe"] and "javascript:" not in out["safe"]
    d, w = json.loads(drive), json.loads(example)["where"]
    flat = lambda k: " ".join(text(k).split())
    same = lambda x: re.sub(r"&#\d+;|&\w+;|[\"']", "", x)
    trip = d["trips"]["CABTP"]
    for x in (trip["home"]["says"], trip["up"]["says"], d["denver"]["says"], w["general"], *(w["maps"][k][f] for k in w["maps"] for f in ("head", "say", "note"))):
        assert same(x) in same(text("day")), x      # word for word
    assert out["hour"] == ["None", 'l Light under 0.1"', 'l Maybe up to 0.4"', 's Snow 0.2–0.4"', 'h Snow 0.4"', "No reading", "No reading"]
    f = 'Light under 0.1"'
    assert f"Denver Snow-covered possible at 5:15, air 31°F {f} {f} {f} {f} {f} Floyd Hill Snow-covered likely at 5:41, estimated, air 18°F Maybe" in flat("day")
    assert 'to Winter Park Snow-covered likely at 6:18, estimated, air 0°F Maybe up to 0.2" Maybe up to 0.3" Maybe up to 0.4" Snow 0.5–0.7" Snow 0.4–0.6" Eisenhower Tunnel to Copper, A-Basin Snow-covered likely at 6:12, estimated, air −3°F' in flat("day")
    assert all(x in flat("expect") for x in ("Floyd Hill Not known at 5:41", "Winter Park Wet at 6:18", "Snow in Denver: no reading."))
    surf = lambda k: flat(k)[flat(k).index("Road now"):flat(k).index("Going up")]
    assert surf("day") == surf("late") == ("Road now Denver Dry sensor, 36°F, 3:46 Golden Dry sensor, 3:45 Idaho Springs Snow sensor, 25°F, 3:46 Georgetown Wet sensor, 22°F, 3:46 "
                                           "Berthoud Pass No sensor Either side: the Empire turnoff wet, Herman Gulch snow, 3:45 Tunnel, west side Snow sensor, 18°F, 3:46 ")
    assert surf("surf").startswith("Road now Denver Wet sensor, 36°F, 3:09, over 45 min old Golden No reading Idaho Springs Ice sensor, 15°F, 3:10 Georgetown") and "Berthoud Pass No sensor Either side: no reading Tunnel" in surf("surf")
    # a camera or the state's report stands before the sensor, by name; a closure off his way and the traction law are said, one on his way only once
    assert surf("look").startswith("Road now Denver Snow camera, 3:50 I-70 at I-25. Sensor: dry, 36°F, 3:46 Golden Dry sensor, 3:45 Idaho Springs Wet state report, 3:00, over 45 min old Wet. Sensor: snow, 25°F, 3:46")
    assert "Berthoud Pass Patchy state report, 3:50 Icy &#60;spots&#62;. Tunnel" in surf("look").replace("&lt;", "&#60;").replace("&gt;", "&#62;") and "Winter Park Patchy camera, 3:50 US 40 at Mary Jane Road Patchy: icy" in surf("look") and "Patchy" not in surf("day")
    assert "US 6 : Closed. From milepost 222.1 to 229.9. I-70 westbound : Traction law. From milepost 200 to 230. US 40 is closed from milepost 240 to 250.5" in flat("look") and flat("look").count("240 to 250.5") == 1
    assert "Floyd Hill Icy or snowy spots at 5:41" in flat("look")
    ons = lambda k: re.findall(r'<div class="(\w* on)">', out[k])
    assert ons("day") == ["l on", "l on", "l on", "l on"] and not ons("unknown")
    assert 'Floyd Hill 0.1–0.7" Berthoud Pass 0.6–2" Eisenhower Tunnel 0.5–1.3"' in flat("day") and "Loveland Pass" not in text("day")
    assert flat("unknown").count("No reading") == 1 and flat("unknown").count("no reading") == 1 and flat("unknown").count("Not known as you pass") == 4
    assert "Tunnel to Copper Snow-covered likely" in flat("basin") and "Loveland Pass to A-Basin Snow-covered likely at 6:22, estimated, air −3°F Maybe: the models disagree. Driving home" in flat("basin")
    assert "not read" in text("nodrive") and "Driving home" not in text("nodrive") and "Snow in Denver" not in text("nodrive") and "Flurries" not in text("day") and "Maybe: the models disagree. Driving home" in flat("day")
    assert "<b>Elsewhere" not in out["map"] and "x.example" not in out["map"] and "No map read for Copper" in text("map")
    top = lambda k: out[k][: out[k].index("How it'll ski")]
    assert top("map") == top("asked") == top("day") and "Where to ski" not in text("nomap")
    # a real morning: the storm map itself, asked for that day and only once he opens the section
    assert re.findall(r'data-map="(\w+)" data-day="([\d-]+)"', out["asked"]) == [("winterpark", "2026-12-22"), ("copper", "2026-12-22")] and "<iframe" not in out["asked"]
    assert out["span"] == ["None", '0–0.5"', 'about 2"']
    assert not re.search(r"roads? (is|are) clear", js, re.I)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
