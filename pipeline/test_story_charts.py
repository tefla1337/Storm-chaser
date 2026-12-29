"""Tests for story_charts.py: python3 pipeline/test_story_charts.py   (no network)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import story_charts as sc  # noqa: E402

D = dt.date
RUN = "2027-01-10T12:00Z"
NOW = sc.when(RUN) + dt.timedelta(hours=9)
OVER, ARIZONA, WYOMING = [-111.6, 40.6, 60], [-112, 34, 60], [-108, 43.5, 60]


def lows(european, american):
    """Ten runs each, the same at every hour: the lows given, and no low in the rest."""
    hours = list(range(36, 193, 12))
    model = lambda v: {"n": 10, "at": [v + [None] * (10 - len(v)) for _ in hours], "one": [v[0] if v else None for _ in hours]}  # noqa: E731
    return {"run": RUN, "hours": hours, "models": {"European": model(european), "American": model(american)}}


def radar(**daily):
    """Every run of a model gets the same inches a day, dry on the first."""
    grow = lambda x: [0, 0, 0, 0, *(round(x * 10 * k / 4) for k in range(1, 58))]  # noqa: E731
    return {"members": {n: 2 for n in daily}, "runs": {n: {RUN: {c: [grow(x)] * 2 for c in sc.PLACES}} for n, x in daily.items()}}


def test_where_they_part():
    say = sc.lows_say(lows([OVER] * 8, [ARIZONA] * 6), D(2027, 1, 14), D(2027, 1, 15), NOW)
    assert "5 pm Wednesday, January 13" in say[0], say
    assert say[1].startswith("  European, 10 runs: 0% north of Utah, 80% level with Utah and Colorado, 0% south") and "over Alta" in say[1], say
    assert "60% south of Utah and Colorado, 40% no closed low" in say[2] and "450 miles south of Alta" in say[2], say
    assert "east of Utah" in sc.lows_say(lows([[-100, 40, 60]] * 8, [OVER] * 8), D(2027, 1, 14), D(2027, 1, 15), NOW)[1], "side by side: told west to east"


def test_no_chart_when_they_agree_or_have_no_low():
    for j in (lows([OVER] * 8, [OVER] * 7), lows([OVER] * 8, [ARIZONA] * 2), lows([], [])):
        assert "nothing to draw" in sc.lows_say(j, D(2027, 1, 14), D(2027, 1, 15), NOW)[0]
    assert "a day and a half old" in sc.lows_say(lows([OVER] * 8, [ARIZONA] * 6), D(2027, 1, 14), D(2027, 1, 15), sc.when(RUN) + dt.timedelta(hours=36))[0]
    assert "nothing to draw" in sc.lows_say(lows([OVER] * 8, [ARIZONA] * 6), D(2027, 1, 25), D(2027, 1, 26), NOW)[0], "past the last hour"


def test_the_models_on_our_mornings():
    j = {"European": 6, "European AI": 9, "American": 2}
    say = sc.models_say(radar(**j), D(2027, 1, 14), D(2027, 1, 15), {"CLN": (D(2027, 1, 14), D(2027, 1, 16))})
    assert "middle half 6 to 18\"" in say[1] and "No number" not in say[1], say
    assert say[2].endswith('average 18.0": Thu 1/14 6.0, Fri 1/15 6.0, Sat 1/16 6.0'), say
    assert "No number of ours" in say[5] and say[6].endswith('average 12.0": Fri 1/15 6.0, Sat 1/16 6.0'), say
    assert all("nothing to draw" in x for x in sc.models_say(radar(**j), D(2027, 1, 26), D(2027, 1, 28), {})[1:])
    assert sc.pooled([[1, 1, 1, 1], [9]], .5) == 1 and sc.pooled([[1, 1, 1, 1], [9]], .51) == 9, "each ensemble counts the same"


def page(made, *calls, fell=(), storm=("2027-01-14", "2027-01-16")):
    """app.json with one storm; calls: (site, first, last, inches, [(when, inches)])."""
    sites = {c: {"calls": [], "fell": {"days": [{"d": d, "in": v} for s, d, v in fell if s == c]}} for c in ("CLN", "JHRV")}
    for c, a, b, ml, split in calls:
        sites[c]["calls"].append({"first": a, "last": b, "ml": ml, "split": [{"at": x, "in": v} for x, v in split], "left": None})
    return {"made": made, "sites": sites, "storms": [{"first": storm[0], "last": storm[1], "from": storm[0], "to": storm[1], "sites": ["CLN", "JHRV"]}]}


def test_the_storms_and_their_days_are_the_pages():
    alta = "CLN", "2027-01-14", "2027-01-16", 13, [("2027-01-13T12:00Z", 1), ("2027-01-14T12:00Z", 6), ("2027-01-15T12:00Z", 6)]
    assert sc.storms(page("2027-01-12T21:00Z", alta)) == [((D(2027, 1, 14), D(2027, 1, 15)), {"CLN": (D(2027, 1, 14), D(2027, 1, 16))})], "a first day with 1 of 13 inches isn't named"
    even = "JHRV", "2027-01-14", "2027-01-16", 9, []
    assert sc.storms(page("2027-01-12T21:00Z", even))[0][0] == (D(2027, 1, 13), D(2027, 1, 15))
    morning, afternoon = (sc.storms(page(f"2027-01-15T{h}:00Z", even, fell=[("JHRV", "2027-01-14", 3)]))[0][1]["JHRV"] for h in (16, 21))
    assert morning[0] == D(2027, 1, 15) and afternoon[0] == D(2027, 1, 16), "today's report counts until noon"
    j = page("2027-01-14T21:00Z", even, fell=[("JHRV", "2027-01-14", 3)])
    j["sites"]["JHRV"]["calls"][0] |= {"rest": {"first": "2027-01-15", "last": "2027-01-17", "ml": 8, "split": None}}
    j["storms"][0] |= {"to": "2027-01-17", "last": "2027-01-17"}
    assert sc.storms(j)[0][1]["JHRV"] == (D(2027, 1, 15), D(2027, 1, 17)), "already falling: the mornings left, by the newer number"
    assert sc.storms(page("2027-01-16T21:00Z", even)) == [] == sc.storms(page("2027-01-12T21:00Z"))


def test_the_command():
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "lows.json").write_text(json.dumps(lows([OVER] * 8, [ARIZONA] * 6)))
        got = io.StringIO()
        with contextlib.redirect_stdout(got):
            sc.main(["2027-01-12", "2027-01-13", "2027-01-15", "2027-01-15", "--from", t], NOW)
        got = got.getvalue()
        assert got.count("SNOW FALLING") == 2 == got.count("radar.json can't be read") and "SNOW FALLING Fri 1/15 to Fri 1/15" in got, got
        for app, says in ((page("2027-01-12T21:00Z", ("CLN", "2027-01-14", "2027-01-14", 9, [])), "SNOW FALLING Wed 1/13 to"), (page("2027-01-12T21:00Z"), "No storm ahead")):
            (pathlib.Path(t) / "app.json").write_text(json.dumps(app))
            got = io.StringIO()
            with contextlib.redirect_stdout(got):
                sc.main(["--from", t], NOW)
            assert says in got.getvalue(), got.getvalue()
        (pathlib.Path(t) / "app.json").write_text(json.dumps(page("2027-01-12T21:00Z", ("CLN", "2027-01-14", "2027-01-14", 9, []))))
        (pathlib.Path(t) / "radar.json").write_text(json.dumps(radar(**{"European": 6, "European AI": 9, "American": 2})))
        got = io.StringIO()
        with contextlib.redirect_stdout(got):
            sc.main(["2027-01-13", "2027-01-14", "--from", t], NOW)
        assert "Thu 1/14 6.0, Fri 1/15 6.0" in got.getvalue().split("Jackson")[0] and got.getvalue().count("No number of ours") == 1, "days given by hand win over the page's mornings"
        for bad in (["2027-01-12"], ["2027-01-13", "2027-01-12"]):
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    sc.main(bad)
                raise AssertionError(bad)
            except SystemExit:
                pass


def test_the_names_it_speaks_of_are_the_apps():
    import app_data
    scan = (sc.ROOT / "pipeline" / "SCAN.md").read_text(encoding="utf-8")
    shape = scan[scan.index("##### Overall, its shape"):scan.index("##### Standings for the states")]
    import re
    assert tuple(re.findall(r"(?m)^\| `(\w+)` \|", shape)) and set(re.findall(r"(?m)^\| `(\w+)` \|", shape)) == set(app_data.SHOW)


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
