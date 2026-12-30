"""Tests for short_read.py: python3 pipeline/test_short_read.py   (no network; the single run's pictures need pillow, as the script does)"""
import datetime as dt
import io
import json
import pathlib
import subprocess
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import short_read as sr  # noqa: E402

UTC, TODAY = dt.timezone.utc, dt.date(2026, 12, 26)
T = lambda h: dt.datetime(2026, 12, 26, h, tzinfo=UTC)  # noqa: E731
DAYS = [f"2026-12-{d}" for d in range(26, 32)]
K = {"first": "2026-12-28", "last": "2026-12-29", "ml": 12.0, "lo": 5.0, "hi": 20.0}
BASE = {"at": "2026-12-26T15:30Z", "models": {"CLN": [{"d": d, "nbm": 6.0, "ecmwf": 6.0, "gefs": 6.0} for d in DAYS]}}


def runs(*waters):
    """An ensemble's runs, one every 6 h from 00z, each with this much water a day."""
    return [(T(6 * n + 5), f"20261226{6 * n:02d}", {"CLN": dict.fromkeys(DAYS, w)}, {}) for n, w in enumerate(waters)]


def begun_today(*waters, hours=24, lost=6):
    """The same, but each run holds only what is left of today, 6 h less than the one before, with a water of its own: (today's, each later day's)."""
    return [(T(6 * n + 5), f"20261226{6 * n:02d}", {"CLN": dict.fromkeys(DAYS[1:], w) | ({DAYS[0]: t} if not n else {})}, {"CLN": {DAYS[0]: (t, hours - lost * n)} if n else {}}) for n, (t, w) in enumerate(waters)]


def said(nbm=6.0, gefs=(.5, .5, .5), ecmwf=(.5, .5, .5), k=K, base=BASE, charts=None):
    waters = lambda v: v if v and isinstance(v[0], tuple) and len(v[0]) == 4 else runs(*v)   # noqa: E731
    got = sr.card("CLN", k, base, {"ecmwf": waters(ecmwf), "gefs": waters(gefs)}, {"CLN": dict.fromkeys(DAYS, nbm)}, TODAY, charts)
    return f"{got['name']}. {got['text']}", got["look"]


def test_one_new_run_is_one_vote_of_three():
    line, look = said()
    assert look is False and line == 'Alta 2026-12-28..2026-12-29: ours 12" (5-20). Average 12.0" -> 12.0" (NBM 12.0 -> 12.0, European 12.0, no newer run for it, American 12.0, no newer run for it): no newer ensemble run, so only NBM could move it', line
    line, look = said(gefs=(.5, .5, 0.05))                            # the American lost nine tenths: 10.8" of its 12", 3.6" of the average, under a third
    assert look is False and 'Average 12.0" -> 8.4"' in line and line.endswith(": stands"), line
    assert said(gefs=(.5, .5, 0))[1] is True, 'all of it: 4" of 12" is a third'
    assert said(gefs=(.5, .5, 1.75))[1] is True and said(gefs=(.5, .5, .95))[1] is False, 'up by 5" or a third too'
    assert "no newer run for it" in said(gefs=(.5, .1, .1))[0], "the run in by the last update is what it is set against, not the one before"


def test_a_number_that_starts_tomorrow():
    """Review of 9b25ca5e, E1: its first report takes today's hours, which a run that began today holds only in part."""
    k = {**K, "first": "2026-12-27", "last": "2026-12-28", "ml": 8.0}
    new = lambda t, w: begun_today((.5, .5), (.4, .5), (t, w))  # noqa: E731   the 06z run is the one at hand
    line, look = said(k=k, gefs=new(1.2, 1.5), ecmwf=new(1.2, 1.5))
    assert look is True and "European 12.0 -> 36.0 to 41.3" in line and "stands" not in line, line                    # tripled: whatever the lost hours held
    line, look = said(k=k, gefs=new(0, .1), ecmwf=new(0, .1))
    assert look is None and 'Average 12.0" -> 4.9" to 8.4"' in line and "European 0.40\" in 18 h of today -> 0.00\" in its last 12 h" in line, line   # gone, or it fell this morning
    line, look = said(k=k, gefs=new(.25, .5), ecmwf=new(.25, .5))
    assert look is False and line.endswith(": stands"), "neither end reaches the bar: " + line
    alone = {**k, "last": "2026-12-27"}
    assert said(k=alone, gefs=new(1.2, 1.5), ecmwf=new(1.2, 1.5))[1] is True and said(k=alone, gefs=new(0, 0), ecmwf=new(0, 0))[1] is None
    same = begun_today((.5, .5), (.4, .5))
    assert "no newer ensemble run" in said(k=k, gefs=same, ecmwf=same)[0] and "stands" not in said(k=k, gefs=same, ecmwf=same)[0], "one run on both sides is never 'stands'"
    padded = [*runs(.5, .5), (T(17), "2026122612", {"CLN": dict.fromkeys(DAYS, .5)}, {})]
    assert "European 12.0, no newer run for it" in said(ecmwf=padded)[0], "a run past its own end holds the one before it"
    short = [*runs(.5, .5), (T(17), "2026122612", {}, {})]
    assert "European can't be compared" in said(ecmwf=short)[0], "the newest run without this place: never the older one in its stead"


def test_flow_runs_keeps_the_day_a_run_begins_on_apart():
    day = lambda h: {"hours": h, "water_in": [1, 1, 1]}  # noqa: E731
    j = {"run": "2026122612", "fetched": "2026-12-26T18:47+00:00", "sites": {"CLN": {"days": {"2026-12-26": day(19), "2026-12-27": day(24), "2026-12-28": day(16)}}, "SMASS": {"error": "x"}}}
    (_, run, whole, part), = sr.flow_runs(mock.Mock(newest=lambda *a: ["x"], read=lambda *a: json.dumps(j)), "m")
    assert whole["CLN"] == {"2026-12-27": 1.0} and part["CLN"] == {"2026-12-26": (1.0, 19)} and whole["SMASS"] == {}, "the last, cut day is never a first one"


def test_each_number_is_set_against_the_update_that_logged_it():
    """An update that left the number alone, main or short, doesn't start the count again."""
    k = {**K, "issued": "2026-12-26", "trend": [{"day": "2026-12-26", "pm": False, "ml": 12.0}]}
    save = lambda n, *cards, models=BASE["models"]: {"at": n, "models": models, "calls": {"CLN": list(cards)}}  # noqa: E731
    was = {**k, "ml": 9.0}
    saves = [save(4, k), save(3, k), save(2, was, k), save(1, was)]
    assert sr.since(saves, "CLN", k)["at"] == 2 and sr.since(saves, "CLN", {**k, "ml": 10.0})["at"] == 4
    assert sr.since([save(4, k), save(3, k), save(2, k, models={})], "CLN", k)["at"] == 3, "one that couldn't read the page has nothing to compare"
    again = {**k, "trend": [*k["trend"], {"day": "2026-12-26", "pm": True, "ml": 12.0}]}
    assert sr.since([save(4, again), save(3, k)], "CLN", again)["at"] == 4, "logged again, the same amount: weighed then"
    left = {**k, "rest": {**k, "ml": 3.0}}
    assert sr.since([save(4, left), save(3, k)], "CLN", left)["at"] == 4


def test_the_bar():
    for was, now, want in ((12, 8, True), (12, 8.1, False), (3, 1, True), (3, 1.1, False), (20, 25, True), (20, 24.9, False), (1, 2.9, False)):
        assert sr.moved(was, now) is want, (was, now)


def test_what_cannot_be_compared_is_by_eye():
    none = {**BASE, "models": {"CLN": [{"d": d, "nbm": 6.0} for d in DAYS]}}
    line, look = said(base=none)
    assert look is None and "BY EYE: fewer than two models can be compared (NBM 12.0 -> 12.0)" in line, line
    assert said(k={**K, "last": "2027-01-02"})[1] is None                      # beyond what any run holds
    line, look = said(gefs=(.01, .01, .3))
    assert look is None and 'BY EYE: American was dry and now has 0.6" of water' in line, line           # no share to take, so never "stands"
    assert "European 12.0 -> 12.0" in said(ecmwf=(.01, .01, .02))[0], "dry then and now: it hasn't moved"


def test_only_the_mornings_still_ahead_count():
    falling = {**K, "first": "2026-12-25", "last": "2026-12-27"}
    assert '2026-12-27..2026-12-27: ours 12" (5-20). Average 6.0"' in said(k=falling)[0]
    assert 'ours 3"' in said(k={**falling, "rest": {**falling, "ml": 3.0}})[0], "what is left of a falling storm is the number that counts"


def test_utahs_charts_take_the_place_of_the_water():
    line, look = said(charts={"ecmwf": (12.0, 4.0), "gefs": (12.0, 5.0)})
    assert look is True and "European 12.0 -> 4.0, American 12.0 -> 5.0" in line


def test_the_danger_of_one_run():
    a, b = ({"CLN": {d: w for d in DAYS}} for w in (.4, .19))
    assert sr.danger(b, a, "CLN", DAYS[2:3])[2] and not sr.danger(a, a, "CLN", DAYS[2:3])[2] and not sr.danger(b, a, "CLN", ["2027-01-20"])[2]
    small = {"CLN": {d: .1 for d in DAYS}}
    assert not sr.danger({"CLN": dict.fromkeys(DAYS, 0)}, small, "CLN", DAYS[2:4])[2], 'under 0.3" there was nothing to lose'


def test_which_single_run_against_which():
    have = {"track": ["2026-12-26T12:00Z", "2026-12-26T00:00Z", "2026-12-25T12:00Z"], "short": {"track": ["2026-12-26T18:00Z", "2026-12-26T06:00Z"]}}
    assert sr.pair(have, False) == ("2026-12-26T12:00Z", "2026-12-26T00:00Z") and sr.pair(have, True) == ("2026-12-26T18:00Z", "2026-12-26T12:00Z")


class Branch:
    """The site branch with one run, 1.0" of water in every 6 h at every resort."""

    def read(self, branch, path):
        frames = [{"h": h, "img": f"track/x-{h:03d}.webp"} for h in range(6, 61, 3)]
        return json.dumps({"run": "2026-12-26T00:00Z", "w": -152, "n": 57, "step": 0.1, "frames": frames})


def test_the_single_runs_water_comes_off_the_pictures():
    try:
        from PIL import Image
    except ImportError:
        return
    buf = io.BytesIO()
    Image.new("RGB", (601, 321), (50, 0, 0)).save(buf, "PNG")                                    # 50: (50 / 100) squared, a quarter inch
    with mock.patch.object(sr.subprocess, "run", return_value=mock.Mock(stdout=buf.getvalue())) as git:
        got = sr.single(Branch(), "2026-12-26T00:00Z")
    assert got["CLN"] == {"2026-12-27": 1.0, "2026-12-28": 1.0} and set(got) == set(sr.SITES), got["CLN"]       # the 26th's morning is half a day, so out; hours 9, 15... are no 6 h step
    assert git.call_count == 10


def test_the_page():
    """Every part of it, from saved pieces: what each of the four prints, and the last line."""
    ens = {"gefs": runs(.5, .5, .02), "ecmwf": runs(.5, .5)}
    k = {**K, "issued": "2026-12-26"}
    save = {**BASE, "runs": {}, "calls": {"CLN": [k]}}
    calls = {"utah": [{"call": "WATCH", "site": "CLN", "from": "2026-12-28", "to": "2026-12-29", "tier": "1"}, {"call": "SKIP", "site": "CLN", "from": "2026-12-30", "to": "2026-12-30", "tier": "3"}]}
    water = lambda git, run: {c: dict.fromkeys(DAYS, .5 if "T00" in run else .1) for c in sr.SITES}  # noqa: E731
    git = mock.Mock(read=lambda b, p: json.dumps({"track": ["2026-12-26T12:00Z", "2026-12-26T00:00Z"], "short": {"track": ["2026-12-26T18:00Z"]}}))

    def page(what, nbm=6.0, single=water, now=T(19), saves=(save,), since=None, charts=({}, [])):
        with mock.patch.object(sr.su, "load", return_value=list(saves)), mock.patch.object(sr, "flow_runs", lambda g, k: ens["gefs" if "gefs" in k else "ecmwf"]), \
             mock.patch.object(sr, "nbm", lambda g: {"CLN": dict.fromkeys(DAYS, nbm)}), mock.patch.object(sr, "single", single), mock.patch.object(sr, "utah", lambda *a: charts[::-1]), mock.patch.object(sr, "charts_since", lambda *a: since), \
             mock.patch.object(sr.ad, "our_calls", return_value=(None, {"CLN": [k, {**k, "first": "2026-12-25", "last": "2026-12-26"}]}, [])), mock.patch.object(sr.ad, "decisions", return_value=calls):
            return sr.report(what, git, now, None)
    noon = page("noon")
    assert noon[0] == "LAST UPDATE SAVED: Sat 8:30 AM"
    assert noon[1].startswith("EUROPEAN SINGLE RUN, 2026-12-26T12:00Z against 2026-12-26T00:00Z") and "it ends with the report of Thu 12/31" in noon[1] and "  CLN   all 2.5>0.5: Sun 12/27 0.50>0.10" in noon[2]
    assert any(x.startswith("AMERICAN ENSEMBLE, 12z Sat 12/26 (saved 10:00 AM) against 06z Sat 12/26") for x in noon)
    assert any("(newest now: European 06z Sat 12/26, American 12z Sat 12/26):" in x for x in noon) and any("Logged Sat 8:30 AM. Average" in x for x in noon)
    assert sum("ours 12" in x for x in noon) == 1, "a storm that is over isn't looked at"
    assert "WATCH Utah (Alta) 2026-12-28..2026-12-29, tier 1. Single run, water on its mornings: 1.00 -> 0.20: DANGER" in "\n".join(noon) and not any("SKIP" in x for x in noon)
    assert noon[-2] == f"A row, if one is due: method {sr.bc.current_method()}, writer <model>/short@12:00"
    assert noon[-1] == "DANGER: WATCH Utah 2026-12-28..2026-12-29.", noon[-1]
    look = page("noon", nbm=4.0)
    assert "LOOK AT: Alta 2026-12-28..2026-12-29." in look[-1] and any(x.endswith(': LOOK, start at 7"') for x in look), look       # 12" less 5.2", in whole inches
    later = {**save, "at": "2026-12-26T18:00Z", "models": {"CLN": [{"d": d, "nbm": 4.0} for d in DAYS]}}
    assert any('LOOK, start at 7". It had come to 6.8" by the last update too' in x for x in page("noon", nbm=4.0, saves=(later, save))), "nothing new since that one weighed it"
    utah = page("utah")
    assert utah[1:3] == ["UTAH'S CHARTS:", "  none newer than those our numbers had"] and utah[-1] == "NOTHING REACHES THE BAR: no number and no call moves."
    night = page("night")
    assert not any("AMERICAN" in x for x in night) and "DANGER" in night[-1]
    evening = page("evening")
    assert "UTAH'S 12z CHARTS: not in." in evening and "single run" not in evening[-1]
    gone = {"ecmwf": (12.0, 2.0), "gefs": (12.0, 2.0)}, ["  the chart"]
    evening = page("evening", since=T(18), charts=gone)
    assert any("in since Sat 11:00 AM, after the last update was saved: NEW" in x for x in evening) and "  the chart" in evening and "LOOK AT: Alta" in evening[-1]
    assert any(x.startswith("    By Utah's 12z charts: Average 12.0") and 'LOOK, start at 5"' in x for x in evening)
    evening = page("evening", since=T(15), charts=gone)
    assert any("before the last update was saved." in x for x in evening) and "  the chart" not in evening and "LOOK" not in evening[-1], "that update had them"

    def down(*a):
        raise subprocess.CalledProcessError(128, "git")
    broken = page("night", single=down)
    assert "EUROPEAN SINGLE RUN: couldn't be read (CalledProcessError" in broken[1] and broken[-1].startswith("NOTHING"), "the ensembles still count"
    late = page("noon", now=T(22))
    assert "2026-12-26T12:00Z, not a new one" in late[1] and "DANGER" not in late[-1], "a run already read says nothing new"


def test_whether_one_is_due():
    at = lambda h, m, day=28: dt.datetime(2026, 12, day, h, m, tzinfo=sr.ad.MT)  # noqa: E731
    save = lambda t, **more: {"at": t.astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ"), **more}  # noqa: E731
    done, pm = "## Colorado (2026-12-28, afternoon)\nx\n", "## Colorado (2026-12-28, morning)\nx (2026-12-28, afternoon)\n"
    main = [save(at(13, 55))]
    assert [sr.due(at(h, m), main, done) for h, m in ((12, 15), (16, 15), (18, 15), (23, 15))] == ["DUE: noon", "DUE: utah", "DUE: evening", "DUE: night"]
    assert all(sr.due(at(h, m), main, done).startswith("NOT DUE") for h, m in ((3, 40), (11, 30), (14, 0), (21, 0)))
    saves = [save(at(16, 41), short="16:41"), *main, save(at(12, 30), short="12:30"), save(at(18, 30, 27), short="18:30")]
    assert sr.due(at(16, 50), saves, done) == "ALREADY DONE: utah, saved at 16:41." and sr.due(at(18, 15), saves, done) == "DUE: evening", "yesterday's isn't today's"
    assert sr.due(at(16, 15), main, pm).startswith("AFTERNOON MISSED"), "only a heading counts"
    assert sr.due(at(16, 15, 27), main, done).startswith("NOT DUE") and sr.due(at(18, 15, 27), main, done) == "DUE: evening", "on Dec 27 the afternoon update itself runs then"


HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,pw_ml,pw_lo,pw_hi,method,writer".split(",")


def moved_row(first, last, ml, new, lo=2, hi=20, water="1.0", began=None, site="CLN", **card):
    """The lines --row prints for a number of 2026-12-26 that moves."""
    r = dict.fromkeys(HEAD, "") | {"issued": "2026-12-26", "site": site, "source": "system", "conf": "low", "water_ml": water, "water_lo": "0.5", "water_hi": "2.0",
                                   "snow_lo": str(lo), "snow_ml": str(ml), "snow_hi": str(hi), "snow_from": first, "snow_to": last, "start": first, "end": last, "writer": "opus-5.5/scan"}
    k = {"first": began or first, "last": last, "ml": ml, "lo": lo, "hi": hi} | card
    text = sr.row([r], {site: [k]}, site, (k.get("rest") or k)["first"], new, dt.datetime(2026, 12, 26, 23, 41, tzinfo=UTC))
    return [dict(zip(HEAD, x.split(","))) for x in text.splitlines()]


def test_the_row_of_a_number_that_moved():
    """Review of 9b25ca5e, E2: range, water, confidence and mornings without a guess."""
    r, = moved_row("2026-12-31", "2027-01-01", 8, 12)
    assert [r[x] for x in ("snow_ml", "snow_lo", "snow_hi")] == ["12", *map(str, (sr.bs.half_up(12 * x) for x in sr.bs.start_shares(12, 5)))], "band_score.py's own range, 5 days out"
    assert [r[x] for x in ("water_ml", "water_lo", "water_hi", "pw_ml", "conf")] == ["1.50", "0.75", "3.00", "", "low"]
    assert (r["issued"], r["start"], r["end"], r["snow_from"], r["snow_to"]) == ("2026-12-26", "2026-12-30", "2026-12-31", "2026-12-31", "2027-01-01") and r["writer"] == "<model>/short@16:41"
    r, = moved_row("2026-12-31", "2027-01-01", 8, 12, site="STORM")
    assert (r["snow_lo"], r["snow_hi"]) == tuple(map(str, sr.bs.learned_range("STORM", 12, 5, 2))) != ("4", "26"), "Colorado's range from past storms"
    _, one = moved_row("2026-12-27", "2026-12-28", 9, 9, site="CABTP", alone={"day": "2026-12-27", "lo": 2, "ml": 4.0, "hi": 5})
    assert (one["snow_ml"], one["snow_lo"], one["snow_hi"]) == ("4", "2", "8"), "tomorrow's report by itself too"
    r, = moved_row("2026-12-28", "2026-12-28", 6, 3)
    assert [r[x] for x in ("snow_lo", "snow_hi")] == ["1", "10"], "under 6 inches or nearer than 4 days: the old ends in proportion"
    r, = moved_row("2026-12-28", "2026-12-28", 0, 3, 0, 2, "0.0")
    assert [r[x] for x in ("snow_lo", "snow_hi", "water_ml")] == [*map(str, sr.rs.spread(3)), ""], "nothing to scale from 0"
    r, = moved_row("2026-12-27", "2026-12-27", 3, 6)
    assert (r["start"], r["end"]) == ("2026-12-26", "2026-12-26")
    r, one = moved_row("2026-12-27", "2026-12-28", 6, 3, alone={"day": "2026-12-28", "lo": 2, "ml": 5.0, "hi": 9})
    assert (r["start"], r["end"]) == ("2026-12-27", "2026-12-27") and (one["source"], one["snow_from"], one["start"], one["snow_ml"], one["water_ml"]) == ("system-day", "2026-12-28", "2026-12-28", "3", "")


def test_the_row_of_a_storm_already_falling():
    rest = {"first": "2026-12-27", "last": "2026-12-28", "ml": 2, "lo": 0, "hi": 5}
    r, = moved_row("2026-12-27", "2026-12-28", 2, 6, 0, 5, began="2026-12-25", rest=rest)
    assert [r[x] for x in ("snow_from", "snow_to", "snow_ml", "snow_lo", "snow_hi")] == ["2026-12-27", "2026-12-28", "6", *map(str, sr.rs.spread(6))], "what is left, by rest_of_storm.py's range"
    for k in ({}, {"rest": {**rest, "first": "2026-12-26"}}):
        try:
            moved_row("2026-12-26", "2026-12-28", 9, 12, began="2026-12-25" if k else None, **k)
            raise AssertionError("no row for what is left: rest_of_storm.py asks for it")
        except SystemExit as e:
            assert "rest_of_storm.py" in str(e)


def test_whether_a_main_update_landed():
    """Real git: a clone whose push was refused, with a short update and then a main one pushed since it was pulled."""
    top = pathlib.Path(tempfile.mkdtemp())
    git = lambda d, *a: subprocess.run(["git", "-C", str(top / d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)  # noqa: E731

    def save(d, name, **more):
        (top / d / "live/updates").mkdir(parents=True, exist_ok=True)
        (top / d / "live/updates" / name).write_text(json.dumps({"at": "x", **more}))
        git(d, "add", "-A")
        git(d, "commit", "-qm", name)
    (top / "one").mkdir()
    git("one", "init", "-qb", "main")
    save("one", "2026-12-28-1355.json")
    subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{top}/one", str(top / "two")], check=True)
    save("two", "2026-12-28-1641.json", short="16:41")
    with mock.patch.object(sr.ad, "ROOT", top / "two"):
        save("one", "2026-12-28-1640.json", short="16:40")
        assert sr.landed().startswith("NO MAIN UPDATE LANDED: rebase")
        save("one", "2026-12-28-1642.json")
        assert sr.landed() == "A MAIN UPDATE LANDED (2026-12-28-1642.json): push nothing and end."


def test_the_steps_name_the_commands_that_exist():
    """SCAN-SHORT.md: the four names, in the script's words, and short enough to be read whole."""
    text = (pathlib.Path(__file__).resolve().parent / "SCAN-SHORT.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) < 80 and all(f"| `{x}` |" in text for x in sr.STARTS) and all(f"short_read.py {x}" in text for x in ("--due", "--for", "--row", "--landed"))
    scan = (pathlib.Path(__file__).resolve().parent / "SCAN.md").read_text(encoding="utf-8")
    for title in ("Draft call and live trips", "At WATCH or higher", "Write step 3: open calls and the decision log", "The afternoon update", "Method version"):
        assert title in text and f" {title}\n" in scan, title


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
