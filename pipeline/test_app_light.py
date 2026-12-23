"""Tests for app_light.py: python3 pipeline/test_app_light.py   (no network)"""
import datetime as dt
import json
import math
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_days as ad  # noqa: E402
import app_light as al  # noqa: E402

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 23, 13, tzinfo=UTC)          # Wed Dec 23, 6 am MST
F, S, G = "flat", "soft", "good"


def test_the_suns_height():
    up = lambda *a: math.degrees(math.asin(al.sun(dt.datetime(*a, tzinfo=UTC), 40.0, -105.0)))
    assert abs(up(2026, 12, 21, 18, 58) - 26.6) < 0.5 and abs(up(2026, 6, 21, 19, 2) - 73.4) < 0.5 and up(2026, 12, 21, 6) == 0


def test_hours_and_days_follow_the_written_rule_at_its_edges():
    assert (al.hour(119.9, 0, 1), al.hour(120, 60, 0.5), al.hour(120, 60.1, 0.5)) == (F, G, S)
    kind = lambda *h: al.day(list(h))[0]
    assert kind(F, F, G, G, G, F, F) == kind(G, G, G, F, F, F, F) == "flat"
    assert kind(F, F, F, G, G, G, G) == "am" and kind(F, F, S, G, G, G, G) == "good"
    assert kind(G, G, G, G, F, F, F) == "pm" and kind(G, G, S, S, F, F, G) == "soft"
    assert al.day([F] * 7) == ("flat", "flat light all day") and al.day([F] * 4 + [S] * 3) == ("flat", "flat light most of the day")
    assert al.day([F] * 6) is None and al.day([F] * 6 + [None]) is None


def test_the_hours_are_mountain_clock_hours_in_both_seasons():
    utc = lambda *a: [t.hour for t in al.wanted(dt.datetime(*a, tzinfo=UTC), 1)[0][1]]
    assert utc(2026, 12, 23, 13) == [16, 17, 18, 19, 20, 21, 22] and utc(2027, 4, 1, 13) == [15, 16, 17, 18, 19, 20, 21]


def reading(run, had=None, gone=(), broken=()):
    """light() with HRRR made up: no beam on Dec 24 at Copper, sun everywhere else. (the result, hours read)"""
    asked, was = [], (al.newest, al.read)

    def read(r, f, points):
        t = r + dt.timedelta(hours=f)
        asked.append(t)
        if t in broken:
            raise OSError("cut off")
        return None if t in gone else {"beam": {c: 0 if c == "CO070" and t.day == 24 else 900 for c in points}, "sky": {c: 50 for c in points}}
    out = pathlib.Path(tempfile.mkdtemp())
    if had:
        (out / "light.json").write_text(json.dumps(had))
    al.newest, al.read = lambda now: run, read
    try:
        got = al.light(out, NOW)
    finally:
        al.newest, al.read = was
    assert had and had["run"] == got["run"] or json.loads((out / "light.json").read_text()) == got
    return got, asked


def test_only_whole_days_the_run_covers_and_no_second_read():
    got, asked = reading(dt.datetime(2026, 12, 23, 6, tzinfo=UTC))
    assert len(asked) == 14 and set(got["days"]["CO070"]) == {"2026-12-23", "2026-12-24"}
    assert got["days"]["CO070"]["2026-12-24"] == {"kind": "flat", "says": "flat light all day", "hours": [F] * 7, "run": "2026-12-23T06:00Z"} and got["days"]["CLN"]["2026-12-24"]["kind"] == "good"
    assert reading(dt.datetime(2026, 12, 23, 6, tzinfo=UTC), got)[1] == []


def test_a_later_run_keeps_todays_reading_and_drops_old_days():
    today = {"kind": "am", "says": "x", "hours": [F] * 7}
    had = {"run": "2026-12-23T12:00Z", "days": {"CO070": {"2026-12-22": today, "2026-12-23": today, "2026-12-24": today}}}
    got, _ = reading(dt.datetime(2026, 12, 23, 18, tzinfo=UTC), had)
    assert got["days"]["CO070"]["2026-12-23"] == today and got["days"]["CO070"]["2026-12-24"]["kind"] == "flat" and "2026-12-22" not in got["days"]["CO070"]
    got, _ = reading(dt.datetime(2026, 12, 23, 6, tzinfo=UTC), gone=[dt.datetime(2026, 12, 24, 18, tzinfo=UTC)])
    assert set(got["days"]["CLN"]) == {"2026-12-23"}         # one hour missing: no reading, never a guess


def test_a_gap_keeps_the_older_reading_and_is_read_again():
    old, _ = reading(dt.datetime(2026, 12, 23, 6, tzinfo=UTC))
    noon, hole = dt.datetime(2026, 12, 23, 12, tzinfo=UTC), [dt.datetime(2026, 12, 24, 18, tzinfo=UTC)]
    for how in ({"gone": hole}, {"broken": hole}):
        got, _ = reading(noon, old, **how)
        x = got["days"]["CLN"]
        assert got["gaps"] == 1 and x["2026-12-24"]["run"] == "2026-12-23T06:00Z" and x["2026-12-23"]["run"] == "2026-12-23T12:00Z"
        again, asked = reading(noon, got)
        assert asked and again["gaps"] == 0 and again["days"]["CLN"]["2026-12-24"]["run"] == "2026-12-23T12:00Z"


def test_noaa_not_answering_keeps_what_is_held():
    out, was = pathlib.Path(tempfile.mkdtemp()), al.newest
    x = {"kind": "good", "says": "x", "hours": [G] * 7, "run": "2026-12-23T00:00Z"}
    (out / "light.json").write_text(json.dumps({"run": "2026-12-23T00:00Z", "days": {"CLN": {"2026-12-22": x, "2026-12-23": x}}}))

    def down(now):
        raise OSError("no answer")
    al.newest = down
    try:
        assert al.light(out, NOW)["days"]["CLN"] == {"2026-12-23": x}
        try:
            al.light(out, NOW + dt.timedelta(1))
            raise AssertionError("an old reading was passed off as a new one")
        except OSError:
            pass
    finally:
        al.newest = was


def test_an_outage_is_given_up_on_early():
    run = NOW.replace(hour=12)
    hours = [run + dt.timedelta(hours=f) for f in range(49)]
    assert len(reading(run)[1]) == 14 and len(reading(run, broken=hours)[1]) <= al.ENOUGH + 4


def test_the_reading_decides_over_the_cloud():
    say = lambda kind: {"kind": kind, "says": al.SAY[kind], "hours": []}
    assert ad.tag(100, 10, 20, 0.5, False, say("good")) == ("nice", ["good light"])          # thin cloud
    assert ad.tag(20, 40, 20, 0, False, say("flat")) == ("rough", ["windy", "flat light most of the day"])
    assert ad.tag(20, 10, 20, 0, False, say("pm")) == ("ok", ["flat light after about noon"])
    step = {"lo": 10, "hi": 20, "wind": 5, "gust": 12, "snow": 0.0, "sky": [90, 90], "wx": ""}
    days = ad.weather([step | {"t": f"2026-12-{d}T{h}:00Z"} for d in (23, 24) for h in (12, 18)], dt.date(2026, 12, 23), {"2026-12-23": say("good") | {"hours": [G] * 7}})
    assert [(x["tag"], x["why"], x["light"]) for x in days] == [("nice", ["good light"], [G] * 7), ("ok", ["flat light likely"], None)]


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
