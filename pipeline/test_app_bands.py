"""Tests for app_bands.py: python3 pipeline/test_app_bands.py   (no network, made-up fields)"""
import datetime as dt
import json
import math
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_bands as ab  # noqa: E402

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 25, 4, 20, tzinfo=UTC)
T = lambda d, h: dt.datetime(2026, 12, d, h, tzinfo=UTC)  # noqa: E731
FIXED = json.loads(ab.FIXED.read_text())


def test_a_morning_is_12z_to_12z_and_the_first_is_under_way():
    assert ab.mornings(NOW)[:2] == [T(24, 12), T(25, 12)] and len(ab.mornings(NOW)) == ab.MORNINGS
    assert ab.mornings(T(25, 12))[0] == T(25, 12) and ab.mornings(T(25, 11))[0] == T(24, 12)


def test_runs_that_hold_a_whole_morning():
    assert ab.candidates(NOW, T(24, 12), "hrrr")[0] == T(24, 12)            # a run after it started misses its first hours
    assert ab.candidates(NOW, T(25, 12), "hrrr")[:2] == [T(25, 0), T(24, 18)]
    assert ab.candidates(NOW, T(26, 12), "hrrr") == []                      # 36 + 24 h is past HRRR's 48
    assert ab.candidates(NOW, T(27, 12), "rrfs")[0] == T(25, 0) and ab.candidates(NOW, T(28, 12), "rrfs") == []      # 60 + 24 is RRFS's last hour, 84


def test_the_files_a_morning_needs():
    assert ab.hours("nbm", T(25, 0), T(25, 12)) == [18, 24, 30, 36]
    assert ab.hours("hrrr", T(25, 0), T(25, 12)) == [12, 36]
    assert ab.hours("rrfs", T(25, 12), T(25, 12)) == [24]                   # nothing to take away at the start


def test_our_average_is_one_run_that_all_three_have():
    late = {("rrfs", T(25, 0))}                                             # RRFS's 00z isn't up yet
    got = ab.choose(lambda m, r, d: (m, r) not in late, NOW, ab.mornings(NOW))
    assert got["nbm"][1] == T(25, 0) and got["rrfs"][1] == T(24, 18) and got["avg"][1] == T(24, 18)
    assert got["hrrr"][2] is None and got["avg"][2] is None and got["nbm"][2] == T(25, 0)


def reader():
    r = ab.Reader(FIXED)
    c = r.cells["hrrr"][0]
    r.fields = {("hrrr", T(25, 0), 12): {c: .0127}, ("hrrr", T(25, 0), 36): {c: .0889}, ("rrfs", T(25, 12), 24): {c: .0254},
                **{("nbm", T(25, 0), f): {c: .0254} for f in (18, 24, 30, 36)}}
    return r, c


def test_inches_from_run_totals_and_from_six_hour_amounts():
    r, c = reader()
    assert r.inches("hrrr", T(25, 0), T(25, 12), [c]) == [3.0]              # 3.5" by hour 36 less 0.5" by hour 12, meters in
    assert r.inches("nbm", T(25, 0), T(25, 12), [c]) == [4.0]
    r.fields["rrfs", T(25, 12), 24][c] = math.nan
    for bad in (math.nan, 3.):                                              # missing, or 118"
        r.fields["rrfs", T(25, 12), 24][c] = bad
        try:
            r.inches("rrfs", T(25, 12), T(25, 12), [c])
        except ValueError:
            continue
        raise AssertionError(bad)


def test_a_changed_grid_or_another_run_stops_it():
    import numpy as np

    class Head:
        year, month, day, hour = 2026, 12, 25, 0
    rows, cols, a, b, c, d = FIXED["grids"]["hrrr"]
    lat, lon = np.zeros((rows, cols)), np.zeros((rows, cols))
    lat[0, 0], lon[0, 0], lat[-1, -1], lon[-1, -1] = a, b + 360, c, d
    r, was = ab.Reader(FIXED), ab.am.grib
    try:
        ab.am.grib = lambda _: (np.ones((rows, cols)), lat, lon, Head)
        assert set(r.decode(("hrrr", T(25, 0), 12), b"").values()) == {1.0}
        for key, move in ((("hrrr", T(24, 18), 12), 0), (("hrrr", T(25, 0), 12), .03)):
            lat[0, 0] = a + move
            try:
                r.decode(key, b"")
            except ValueError:
                continue
            raise AssertionError(key)
    finally:
        ab.am.grib = was


def test_the_run_total_record_is_found_by_its_hours():
    idx = "\n".join(["1:0:d=2026122500:ASNOW:surface:35-36 hour acc fcst:", "2:100:d=2026122500:ASNOW:surface:0-36 hour acc fcst:", "3:250:d=2026122500:TMP:surface:36 hour fcst:"])
    was = ab.am.get
    try:
        ab.am.get = lambda url: idx.encode()
        assert ab.span("hrrr", T(25, 0), 36) == (100, 249)
        ab.am.get = lambda url: idx.replace("0-36 hour", "0-1 day").encode()
        assert ab.span("rrfs", T(25, 0), 24) == (100, 249)
        ab.am.get = lambda url: None
        assert ab.span("rrfs", T(25, 0), 24) is None
    finally:
        ab.am.get = was


def test_lean():
    assert ab.lean([(20, 270, 0)]) is None
    assert ab.lean([(12, 270, 5)])["q"] == [0] * 8                          # at 12 mph and under it moves nothing
    got = ab.lean([(30, 270, 3), (40, 292.5, 1)])                           # 40 mph counts no more than 30; 292.5 is half west, half northwest
    assert got["q"] == [0, 0, 0, 0, 0, 0, .525, .075] and got["mph"] == 32 and 270 < got["dir"] < 292
    assert ab.lean([(30, 350, 1), (30, 10, 1)])["dir"] in (0, 360)


def test_summit_wind_only_when_it_holds_the_whole_morning():
    hours = [{"t": ab.am.iso(T(25, 12) + dt.timedelta(hours=k)), "mph": 20, "dir": 270, "snow": .1} for k in range(1, 25)]
    storm = {"maps": {"snowbird": {"hours": hours}}}
    assert len(ab.summit(storm, "altabird", T(25, 12))) == 24 and ab.summit(storm, "jackson", T(25, 12)) is None and ab.summit(None, "jackson", T(25, 12)) is None
    early = [{"t": ab.am.iso(T(25, 12)), "mph": 40, "dir": 90, "snow": 9}, *hours]      # the hour that ends as the morning begins
    assert ab.summit({"maps": {"jackson": {"hours": early}}}, "jackson", T(25, 12)) == [(20, 270, .1)] * 24
    dry = {"maps": {"jackson": {"hours": [{**h, "snow": 0} for h in hours]}}}
    assert ab.summit(dry, "jackson", T(25, 12)) is None                     # nothing to time it by: ECMWF's turn
    hours[5]["snow"] = None
    assert ab.summit(storm, "altabird", T(25, 12)) is None


def test_ecmwf_takes_the_newest_run_that_starts_in_time():
    def run(r, rise):
        return r, {"frames": [{"h": h} for h in range(6, 361, 6)], "sites": {"JHRV": [[h * 9, h * rise, h] for h in range(6, 361, 6)]}}
    old = [run(T(25, 0), .1), run(T(24, 12), .2)]
    jh = FIXED["maps"]["jackson"]
    assert ab.ecmwf(None, old, T(25, 12), jh)[0] == T(25, 0)
    r, four = ab.ecmwf(None, old, T(24, 12), jh)                            # starts with the run: hour 0 is no snow
    assert r == T(24, 12) and [round(x, 1) for x in four] == [1.2] * 4
    assert ab.ecmwf(None, old, T(24, 0), jh) is None


def test_ecmwf_is_read_at_the_ratio_the_total_snow_map_draws():
    """Both ways in, the resort's own number and the picture's color, give Kuchera's inches, not Utah's (red) or the water (blue)."""
    from PIL import Image
    data = pathlib.Path(tempfile.mkdtemp())
    j = {"w": -115, "n": 45, "step": .05, "frames": [{"h": h, "img": f"{h}.png"} for h in range(6, 31, 6)], "sites": {"JHRV": [[h, 2 * h, h / 10] for h in range(6, 31, 6)]}}
    for h in range(6, 31, 6):
        Image.new("RGB", (400, 400), (200, round(255 * (h / 150) ** .5), 90)).save(data / f"{h}.png")
    _, stake = ab.ecmwf(data, [(T(25, 0), j)], T(25, 0), FIXED["maps"]["jackson"])
    _, color = ab.ecmwf(data, [(T(25, 0), j)], T(25, 0), FIXED["maps"]["highlands"])
    assert stake == [12] * 4 and all(abs(x - 6) < .2 for x in color)
    root = pathlib.Path(__file__).resolve().parents[1]
    assert f"KUCHERA = {ab.KUCHERA};" in (root / "app" / "maps.js").read_text(encoding="utf-8")
    assert f'kuchera: {{ name: "Kuchera ratio", from: {ab.KUCHERA} }}' in (root / "v2" / "maps.js").read_text(encoding="utf-8")


def test_ecmwf_leaves_the_06z_and_18z_runs_out():
    data = pathlib.Path(tempfile.mkdtemp())
    for r in (T(25, 0), T(25, 6), T(24, 18), T(24, 12)):
        d = data if r == T(25, 0) else data / "runs" / f"{r:%Y%m%d%H}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "total.json").write_text(json.dumps({"run": ab.am.iso(r)}))
    assert [r for r, _ in ab.totals(data)] == [T(25, 0), T(24, 12)]


def test_the_whole_file():
    class Fake(ab.Reader):
        def posted(self, model, run, start):
            return not (model == "rrfs" and run == T(25, 0))

        def load(self, keys):
            self.fields = {k: dict.fromkeys(self.cells[k[0]], (.0254 if k[0] == "nbm" else k[2] * .00254) if k[1] == T(25, 0) else .0127) for k in keys}
    site = pathlib.Path(tempfile.mkdtemp())
    (site / "data").mkdir()
    sites = [m["site"] for m in FIXED["maps"].values() if m["site"]]
    from PIL import Image
    Image.new("RGB", (400, 400), (0, 0, 0)).save(site / "data" / "t.png")
    (site / "data" / "total.json").write_text(json.dumps({"run": "2026-12-25T00:00Z", "w": -115, "n": 45, "step": .05, "frames": [{"h": h, "img": "t.png"} for h in range(6, 361, 6)],
                                                          "sites": {s: [[h, h / 6, 0] for h in range(6, 361, 6)] for s in sites}}))
    asked = []

    def wind(run, h, maps):
        asked.append((run, h))
        return dict.fromkeys(maps, [10., 0.])                               # from the west, 22 mph
    j = json.loads(json.dumps(ab.build(site, NOW, Fake(FIXED), wind), allow_nan=False))
    b = j["maps"]["jackson"]
    assert j["ends"][:2] == ["2026-12-25T12:00Z", "2026-12-26T12:00Z"] and len(j["maps"]) == 8
    assert b["r"]["nbm"][1] == "2026-12-25T00:00Z" and b["avg"]["r"][1] == "2026-12-24T18:00Z" and b["avg"]["r"][2] is None
    assert b["p"]["nbm"][0][3][1] == 4 and b["avg"]["k"]["1"]["nbm"][0] == 2                                                 # newest run alone; the shared run in the average
    assert b["p"]["hrrr"][0][3][2] is None and b["s"]["hrrr"][1] == 2.4
    assert b["p"]["ecmwf"][0][3][1] == 4 and b["p"]["ecmwf"][0][3][0] is None and b["wind"][0] is None
    assert b["wind"][1]["dir"] == 270 and b["wind"][1]["mph"] == 22 and j["maps"]["copper"]["wind"][1]["mph"] == 13                # 600 hPa times 0.6
    assert j["maps"]["highlands"]["stake"] is None and j["maps"]["highlands"]["wind"][1] is None                              # no snow on the map there
    assert len(asked) == len(set(asked))
    # measured heights go through to the page; the other mountains keep the steady rate alone
    assert b["curve"] == FIXED["maps"]["jackson"]["curve"]
    assert not any("curve" in m for n, m in j["maps"].items() if n != "jackson")


def test_the_measured_curve_makes_sense():
    for n, m in FIXED["maps"].items():
        if "curve" in m:
            ft, share = zip(*m["curve"])
            assert list(ft) == sorted(ft) and list(share) == sorted(share) and share[-1] == 1 and ft[-1] == m["stake"][2], n      # 1 at the stake


def test_a_silent_model_keeps_the_last_file_for_a_while():
    def made(at, **runs):
        return {"made": ab.am.iso(at), "maps": {"copper": {"r": {k: runs.get(k, ["2026-12-25T00:00Z"]) for k in (*ab.LAST, "ecmwf")}}}}
    f = pathlib.Path(tempfile.mkdtemp()) / "bands.json"
    read = lambda: json.loads(f.read_text())["made"]  # noqa: E731
    assert ab.save(f, made(T(25, 0)), T(25, 0)) == [] and read() == "2026-12-25T00:00Z"
    assert ab.save(f, made(T(25, 1), rrfs=[None]), T(25, 1)) == ["rrfs"] and read() == "2026-12-25T00:00Z"
    assert ab.save(f, made(T(25, 13), rrfs=[None]), T(25, 13)) == ["rrfs"] and read() == "2026-12-25T13:00Z"      # too old: the others go on
    assert ab.save(f, made(T(25, 14), rrfs=[None]), T(25, 14)) == ["rrfs"] and read() == "2026-12-25T14:00Z"
    assert ab.save(f, made(T(25, 15), rrfs=[None], ecmwf=[None]), T(25, 15)) == ["rrfs", "ecmwf"] and read() == "2026-12-25T14:00Z"             # a second one goes
    assert len(ab.save(f, made(T(27, 0), nbm=[None], hrrr=[None], rrfs=[None]), T(27, 0))) == 3 and read() == "2026-12-25T14:00Z"


def card(first, last, ml, split=(), **more):
    return {"issued": "2026-12-28", "first": first, "last": last, "head": "H", "lo": ml / 2, "ml": ml, "hi": ml * 2, "band": [1, 2], "split": list(split), **more}


def box(at, share, steps=2):
    return {"at": at, "steps": steps, "share": share, "in": 0, "label": ""}


def test_our_call_is_copied_and_ends_on_our_number():
    c = card("2026-12-31", "2027-01-01", 12., [box("2026-12-30T12:00Z", .25), box("2026-12-31T00:00Z", .375), box("2026-12-31T12:00Z", .375), box("2027-01-01T00:00Z", 0)])
    nbm = {"from": "2026-12-30T06:00Z", "in": [9, 1, 2, 0, 0, 3, 1]}        # the first step is before the storm; the last box is past its end
    w, = ab.windows({"calls": [c], "nbm6": nbm})
    assert (w["in"], w["likely"], w["days"], w["issued"], w["first"], w["last"]) == (12, [1, 2], "H", "2026-12-28", "2026-12-31", "2027-01-01")
    assert w["t"][0] == "2026-12-30T12:00Z" and w["t"][-1] == "2027-01-01T12:00Z" and len(w["t"]) == 9
    assert w["so_far"] == [0, 1, 3, 5.25, 7.5, 10.88, 12, 12, 12]           # by NBM's hours in the first box; evenly in the second, where NBM has no snow


def test_our_call_with_long_boxes_and_shares_that_miss_one():
    c = card("2027-01-02", "2027-01-03", 14., [box("2027-01-01T12:00Z", .5, 4), box("2027-01-02T12:00Z", .499, 4)])
    w, = ab.windows({"calls": [c]})
    assert len(w["t"]) == 9 and w["so_far"][-1] == 14 and w["so_far"][4] == 7.01


def test_the_running_count_meets_the_table_each_morning():
    """By raw shares the picture read 4 at Alta on Dec 31 2026 where its table said 5; by half inches it could read 5 on a second morning where the table's sum is 6."""
    at = ("2026-12-30T12:00Z", "2026-12-31T00:00Z", "2026-12-31T12:00Z", "2027-01-01T00:00Z")
    split = [{**box(t, share), "in": x} for t, share, x in zip(at, (.152, .207, .355, .286), (2, 3, 4, 3))]
    w, = ab.windows({"calls": [card("2026-12-31", "2027-01-01", 12., split)]})
    assert (w["so_far"][0], w["so_far"][4], w["so_far"][8]) == (0, 5, 12) and 0 < w["so_far"][2] < 5
    cut = ab.day_split.pieces(ab.dt.date(2027, 1, 2), ab.dt.date(2027, 1, 5), ab.dt.date(2027, 1, 1))
    k = card("2027-01-02", "2027-01-05", 9., ab.day_split.boxes(9, cut, [x / 9 for x in (2.5, 0, 2.5, 0, 2.5, 0, 1.5, 0)]))
    w, = ab.windows({"calls": [k]})
    assert [w["so_far"][w["t"].index(f"{d}T12:00Z")] for d in ab.day_split.by_morning(k)] == [3, 6, 8, 9]


def test_our_call_without_a_split_or_without_a_number():
    w, = ab.windows({"calls": [card("2026-12-31", "2026-12-31", 4., split=()), card("2027-01-02", "2027-01-02", 0.)]})
    assert w["so_far"] == [0, 1, 2, 3, 4] and w["t"][0] == "2026-12-30T12:00Z"
    assert ab.windows({}) == [] and ab.windows({"calls": [{**card("2026-12-31", "2026-12-31", 1.), "ml": None, "lo": None, "hi": None}]}) == []


def test_a_storm_under_way_shows_what_is_left_and_the_mornings_it_gained():
    left = {k: v for k, v in card("2026-12-31", "2027-01-01", 5., issued="2026-12-31").items() if k != "head"}
    gained = [{"first": "2027-01-01", "last": "2027-01-01", "lo": 1., "ml": 2., "hi": 4.}, {"first": "2027-01-02", "last": "2027-01-02", "lo": 2., "ml": 3., "hi": 6.}]
    a, b = ab.windows({"calls": [card("2026-12-30", "2027-01-01", 12., rest=left, added=gained)]})
    assert (a["in"], a["days"], a["issued"], a["t"][0]) == (5, "Wed to Fri morning", "2026-12-31", "2026-12-30T12:00Z")
    odd = [{"first": "2027-01-02", "last": "2027-01-02", "lo": 0., "ml": 1., "hi": 4.}]
    assert ab.windows({"calls": [card("2026-12-30", "2027-01-01", 12., added=odd)]})[1]["likely"] is None          # the app shows no likely range there either
    assert (b["in"], b["days"], b["t"][-1]) == (3, "Fri to Sat morning", "2027-01-02T12:00Z") and tuple(b["likely"]) == tuple(ab.bs.band(2., 3., 6.))


def test_a_newer_call_goes_onto_a_file_that_was_kept():
    site = pathlib.Path(tempfile.mkdtemp())
    (site / "data").mkdir()
    f = site / "data" / "bands.json"
    put = lambda ml: (site / "data" / "app.json").write_text(json.dumps({"sites": {"JHRV": {"calls": [card("2026-12-31", "2026-12-31", ml)]}}}))  # noqa: E731
    put(4.)
    ab.put_calls(site / "data")
    assert not f.exists()                                                   # nothing to put it on
    f.write_text(json.dumps({"made": "x", "maps": {"jackson": {"g": 1, "call": []}, "highlands": {}, "copper": {}}}))
    ab.put_calls(site / "data")
    put(6.)
    was = ab.build
    try:
        def broken(*_):
            raise OSError("a model's file didn't come")
        ab.build = broken
        ab.main([str(site)])
    except OSError:
        pass
    else:
        raise AssertionError("the job has to end red")
    finally:
        ab.build = was
    j = json.loads(f.read_text())
    assert j["made"] == "x" and j["maps"]["jackson"]["g"] == 1 and j["maps"]["jackson"]["call"][0]["in"] == 6
    assert j["maps"]["highlands"]["call"] == [] and j["maps"]["copper"]["call"] == []        # no number of ours: the maps show the models


def test_the_maps_say_which_update_they_show():
    data = pathlib.Path(tempfile.mkdtemp())
    (data / "bands.json").write_text(json.dumps({"made": "x", "maps": {"jackson": {}}}))
    app = {"made": "2026-12-30T01:00Z", "sites": {"JHRV": {"calls": [card("2026-12-31", "2026-12-31", 4.)]}}}
    at = "2026-12-29T20:23Z"
    same, moved = ({"at": None, "changed": {"since": at, "calls": [], "numbers": n}} for n in ([], [{"site": "JHRV"}]))
    for up, want in (({"at": at}, at), (same, at), (moved, None), ({"at": None}, None), (None, None), ("odd", None)):
        (data / "app.json").write_text(json.dumps(app | {"updates": up}))
        ab.put_calls(data)                                                  # no radar.json at all: still our call
        j = json.loads((data / "bands.json").read_text())
        assert (j["as_of"], j["update"], j["maps"]["jackson"]["call"][0]["in"]) == ("2026-12-30T01:00Z", want, 4)
        assert j["maps"]["jackson"]["call"][0]["density"] is None


def test_wind_and_density_ride_beside_the_steps():
    t = ["2026-12-30T12:00Z", "2026-12-30T18:00Z", "2026-12-31T00:00Z", "2026-12-31T06:00Z"]
    site = {"flow": [{"t": t[0], "dir": 250, "kt": [10, 20, 30], "c": [-12, -10, -8]}, {"t": t[2], "dir": 300, "kt": [30, 40, 50], "c": [-1, 0, 1]}]}
    assert ab.upper_wind(site, t) == [{"mph": 23, "deg": 250, "f": 14}, None, {"mph": 46, "deg": 300, "f": 32}, None]
    run = "2026-12-30T06:00Z"
    # 6 h steps from the run: tenths of an inch of snow for each member, hundredths of water for the run
    radar = {"runs": {"European": {run: {"JHRV": [[0, 0, 20, 22, 60], [0, 0, 40, 42, 80]]}}, "American": {run: {"JHRV": [[0, 0, 10, 12, 50]]}}, "European AI": {run: {}}},
             "water": {"European": {run: {"JHRV": [0, 0, 20, 22, 50]}}, "American": {run: {"JHRV": [0, 0, 10, 11, 30]}}}}
    # first step: 3 and 1 inches are 2 on average, over .15 of water; the second has .2 of an inch; the third 3.8 over .235
    assert ab.density(radar, "JHRV", t) == [13, None, 16]
    assert ab.density(radar, "JHRV", [*t, "2026-12-31T12:00Z"])[-1] is None          # past the run's end
    assert ab.density(radar, "STORM", t) is None and ab.density({}, "JHRV", t) is None
    # a run the European AI doesn't have yet isn't the app's run
    new = {k: {m: v[m] | {"2026-12-30T12:00Z": v[m].get(run)} for m in v if m != "European AI"} for k, v in radar.items()}
    new["runs"]["European AI"] = {run: {}}
    assert ab.density(new, "JHRV", t) == [13, None, 16]


def test_an_odd_value_beside_our_call_never_costs_the_call():
    site = {"calls": [card("2026-12-31", "2026-12-31", 4.)]}
    want = ab.windows(site)[0]
    flow = [{"t": want["t"][0], "dir": 250, "kt": [1, 2, 3], "c": None}]
    run = "2026-12-30T06:00Z"
    for radar in ({"runs": {m: {run: {"JHRV": [[None] * 9]}} for m in ("European", "American", "European AI")}, "water": {m: {run: {"JHRV": [None] * 9}} for m in ("European", "American")}},
                  {"runs": {m: {"odd": None} for m in ("European", "American", "European AI")}, "water": {m: {"odd": []} for m in ("European", "American")}}, [1]):
        got = ab.windows(site | {"flow": flow}, radar, "JHRV")[0]
        assert got["wind"] is None and got["density"] is None
        assert {k: got[k] for k in ("in", "likely", "t", "so_far")} == {k: want[k] for k in ("in", "likely", "t", "so_far")}


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
