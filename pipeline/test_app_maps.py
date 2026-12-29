"""Tests for app_maps.py: python3 pipeline/test_app_maps.py   (needs numpy; no network)"""
import base64
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402


def utc(d, h):
    return dt.datetime(2026, 12, d, h, tzinfo=am.UTC)


def raises(f, *a):
    try:
        f(*a)
    except ValueError:
        return True
    return False


def test_every_run_hour_gives_whole_days_with_no_gap_or_overlap():
    for h in (0, 5, 6, 11, 12, 17, 18, 23):
        run = utc(22, h)
        days = am.snow_hours(run)
        ends = [r + dt.timedelta(hours=f) for _, ps in days for r, f in ps]
        assert all(b - a == dt.timedelta(hours=6) for a, b in zip(ends, ends[1:]))
        assert all(ps[-1][0] + dt.timedelta(hours=ps[-1][1]) == dt.datetime.combine(d, dt.time(12), am.UTC) for d, ps in days)
        assert all(r <= run and f >= 6 and (r == run or f == 6) for _, ps in days for r, f in ps)
        assert days[0][0] == dt.date(2026, 12, 23 if h >= 12 else 22) and days[-1][1][-1][1] <= 264


def test_asnow_record_is_the_plain_six_hour_one():
    rec = ["1:0:d:ASNOW:surface:18-24 hour acc fcst:", "2:100:d:ASNOW:surface:18-24 hour acc fcst:ens std dev", "3:180:d:ASNOW:surface:0-24 hour acc fcst:", "4:300:d:TMP:x:y:"]
    real = am.get
    try:
        am.get = lambda url: "\n".join(rec).encode()
        assert am.asnow_span(utc(22, 12), 24) == (0, 99)
        assert raises(am.asnow_span, utc(22, 12), 30)            # not there
        assert am.posted(utc(22, 12), 24) and not am.posted(utc(22, 12), 30)
        rec.insert(1, rec[0])
        assert raises(am.asnow_span, utc(22, 12), 24)            # two of them
        am.get = lambda url: None
        assert am.asnow_span(utc(22, 12), 24) is None
    finally:
        am.get = real


def test_grids_survive_packing():
    a = np.array([[5400.4, 5399, 5700], [4900, 5000.2, 5001]])
    d = np.frombuffer(base64.b64decode(am.pack_delta(a)), "<i2").reshape(a.shape)
    assert (np.cumsum(d, axis=1) == np.round(a)).all()
    assert raises(am.pack_delta, np.array([[1.0, np.nan]]))
    b = np.frombuffer(base64.b64decode(am.pack8(np.array([[0, 1.1, 80, np.nan, -1]]), .2)), "u1")
    assert list(b) == [0, 6, 254, 255, 0]


def test_resampling_keeps_place_and_amount():
    r = {"w": -112, "e": -111, "s": 40, "n": 41, "nx": 40}
    la, lo = np.meshgrid(np.arange(39.8, 41.2, .023), np.arange(-112.2, -110.8, .028), indexing="ij")
    ids, ws = am.weights(la, lo, r)
    nx, ny, _ = am.shape(r)
    f = lambda v: (v.ravel()[ids] * ws).sum(1).reshape(ny, nx)
    assert np.allclose(f(np.full(la.shape, 3.0)), 3)
    assert f(la)[0, 0] > f(la)[-1, 0] and abs(f(la)[0].mean() - 41) < .03       # north first
    p = {"lat": 40.5, "lon": -111.5}
    k = am.nearest(la, lo, p)
    assert abs(la.ravel()[k] - 40.5) < .012 and abs(lo.ravel()[k] + 111.5) < .015
    assert abs(f(lo)[:, 0].mean() + 112) < .03 and abs(f(lo)[:, -1].mean() + 111) < .03


def test_storm_track_picture_holds_amount_and_kind():
    n = 24
    tp, sf = np.zeros((n, n)), np.zeros((n, n))
    tp[:, 6:] = .25                                      # dry | snow | rain | ice, each six cells wide
    sf[:, 6:12] = .25
    kind = np.zeros((n, n))
    kind[:, 6:12], kind[:, 12:18], kind[:, 18:] = 5, 1, 3
    tp[0, 20], tp[1, 20], tp[2, 20], tp[3, 20] = 9, -.01, .01, 2
    a = am.water_picture(tp, sf, am.icy([kind, kind])).astype(int)
    inches = (a[..., 0] / 100) ** 2
    assert abs(inches[12, 6:] - .25).max() < 1e-9 and inches[12, :6].max() == 0
    assert abs(inches[0, 20] - 6.5) < .01 and inches[1, 20] == 0 and abs(inches[2, 20] - .01) < 1e-9 and abs(inches[3, 20] - 2) < .02
    snow, ice = a[12, :, 1] > 127, a[12, :, 2] > 127
    assert list(snow) == [False] * 3 + [True] * 9 + [False] * 12          # dry cells next to snow lean snow, so its edge isn't drawn as rain
    assert list(ice) == [False] * 18 + [True] * 6
    half = am.water_picture(tp, sf, am.icy([kind, np.where(kind == 3, 1, kind), np.where(kind == 3, 1, kind)]))
    assert (half[12, 20:, 2] < 128).all()                                 # icy one time in three: not shown as ice
    kind[:], kind[12, 9], kind[4:20, 15] = 1, 3, 3                        # one icy cell, and a band one cell wide: both kept
    thin = am.water_picture(tp, sf, am.icy([kind, kind]))[..., 2] > 127
    assert thin.sum() == 17 and thin[12, 9] and thin[4:20, 15].all()


def test_every_storm_track_hour_has_the_hour_six_before():
    h = am.TRACK_HOURS
    assert h == sorted(set(h)) and h[0] == 6 and h[-1] == 360 and all(x - 6 in h for x in h if x > 9)


def test_the_models_own_grid_lands_in_the_right_place():
    lat, count, first = am.native_rows()
    assert lat[0] > 89.9 and 0 < lat[-1] < .04 and (np.diff(lat) < 0).all() and count[0] == 20 and first[-1] + count[-1] == 6599680 // 2
    lo, hi, ids, ws = am.native_cells(*(am.FINE[k] for k in ("w", "e", "s", "n", "step")))
    rows = np.repeat(np.arange(1280), count)
    at = np.arange(first[-1] + count[-1]) - first[rows]
    y, x = lat[rows][lo:hi], (at / count[rows] * 360)[lo:hi] - 360
    f = lambda v: (v[ids] * ws).sum(0)
    want_y, want_x = np.arange(57, 25 - 1e-6, -.1), np.arange(-152, -92 + 1e-6, .1)
    assert ids.min() >= 0 and ids.max() < hi - lo and np.allclose(ws.sum(0), 1) and (ws > -1e-9).all()
    assert abs(f(y) - want_y[:, None]).max() < 1e-6 and abs(f(x) - want_x).max() < 1e-6


def test_a_fast_run_counts_only_when_all_of_it_is_there():
    run, was = utc(24, 12), am.get
    m = {"completed": True, "reference_time": "2026-12-24T12:00:00Z", "variables": ["precipitation", "snowfall_water_equivalent", "pressure_msl"],
         "valid_times": [am.iso(run + dt.timedelta(hours=h)) for h in [*range(91), *range(93, 145, 3), *range(150, 361, 6)]]}
    try:
        am.get = lambda url, **_: json.dumps(m).encode()
        assert am.fast_hours(run)[-1] == 360 and am.fast_hours(utc(24, 0)) is None
        for k, v in (("completed", False), ("variables", ["precipitation"]), ("valid_times", m["valid_times"][:-1])):
            am.get = lambda url, k=k, v=v, **_: json.dumps(m | {k: v}).encode()
            assert am.fast_hours(run) is None
        am.get = lambda url, **_: None
        assert am.fast_hours(run) is None

        def down(url, **_):
            raise RuntimeError("503")
        am.get = down
        with contextlib.redirect_stderr(io.StringIO()) as said:
            assert am.fast_hours(run) is None and "503" in said.getvalue()
    finally:
        am.get = was


def test_an_index_without_its_file_is_not_a_run_yet():
    """ECMWF's index comes up to three minutes before the file it lists (seen Dec 29 2026, 08:22z): until both are there, the run before it is the newest."""
    was, late = am.get, "20261229000000-240h-enfo-ep.grib2"
    row = json.dumps({"param": "gh", "levelist": "500", "type": "em", "step": "0", "_offset": 0, "_length": 9}).encode()
    try:
        for there, want in ((False, dt.datetime(2026, 12, 28, 12, tzinfo=am.UTC)), (True, dt.datetime(2026, 12, 29, 0, tzinfo=am.UTC))):
            am.get = lambda url, span=None, there=there, **_: (None if url.endswith(late) and not there else b"G") if span else row
            assert am.newest_flow(dt.datetime(2026, 12, 29, 8, 22, tzinfo=am.UTC))[0] == want
        am.get = lambda url, span=None, **_: None if url.endswith(".index") else b"G"
        assert am.index_of("x") is None
    finally:
        am.get = was


def test_06z_and_18z_runs_end_at_hour_144():
    was, asked = (am.get, am.fast_hours), []
    m = {"completed": True, "variables": ["precipitation", "snowfall_water_equivalent", "pressure_msl"]}
    hours = [*range(91), *range(93, 145, 3)]
    try:
        for run, whole in ((utc(24, 18), True), (utc(24, 6), True), (utc(24, 12), False)):
            am.get = lambda url, **_: json.dumps(m | {"reference_time": f"{run:%Y-%m-%dT%H}:00:00Z", "valid_times": [am.iso(run + dt.timedelta(hours=h)) for h in hours]}).encode()
            assert bool(am.fast_hours(run)) == whole and am.reach(run, am.TRACK_HOURS)[-1] == am.reach(run, am.TOTAL_HOURS)[-1] == (144 if whole else 360)
        am.fast_hours, am.get = lambda run: True, lambda url, *_, **__: asked.append(url) or b"{}"
        for now, long, short in ((utc(25, 5), utc(25, 0), utc(24, 18)), (utc(25, 13), utc(25, 12), utc(25, 6)), (utc(25, 18), utc(25, 12), utc(25, 18)), (utc(25, 23), utc(25, 12), utc(25, 18))):
            assert am.newest_single(now) == long and am.newest_single(now, upper=True, short=True) == short
        assert all("-144h-" in x for x in asked)
    finally:
        am.get, am.fast_hours = was


def test_two_06z_and_18z_runs_are_kept_beside_the_long_ones():
    out, now, was, read, broken = pathlib.Path(tempfile.mkdtemp()), utc(25, 20), am.newest_single, [], set()
    (out / "track").mkdir()

    def part(kind):
        def f(d, now, force, r):
            read.append((kind, r))
            if (kind, r) in broken:
                raise RuntimeError("gone")
            (d / f"{kind}.json").write_text(json.dumps({"run": am.iso(r)}))
            (out / "track" / f"{r:%Y%m%d%H}-006.webp").write_bytes(b"x")
        return f
    parts = {k: part(k) for k in am.SINGLE}

    def look(long, short):
        am.newest_single = short if callable(short) else lambda now, **k: short
        read.clear()
        for k in am.SINGLE:
            (out / f"{k}.json").write_text(json.dumps({"run": am.iso(long)}))
        with contextlib.redirect_stdout(io.StringIO()):
            bad = am.short_runs(out, now, parts)
            am.earlier(out, now, "track", parts["track"], {})
            am.list_runs(out)
        got = json.loads((out / "runs.json").read_text())
        assert got["track"] == [am.iso(long - dt.timedelta(hours=12 * k)) for k in range(3)]
        return bad, [[int(f"{am.when(r):%d%H}") for r in got["short"][k]] for k in am.SINGLE]
    try:
        assert look(utc(25, 0), utc(25, 6)) == ([], [[2506, 2418]] * 2)
        assert read[:4] == [("track", utc(25, 6)), ("total", utc(25, 6)), ("track", utc(24, 18)), ("total", utc(24, 18))]    # a run's water is read once
        assert look(utc(25, 12), utc(25, 6)) == ([], [[2506, 2418]] * 2) and not any(am.is_short(r) for _, r in read)       # here already: not read again
        broken.add(("total", utc(25, 18)))
        bad, got = look(utc(25, 12), utc(25, 18))
        assert len(bad) == 1 and "gone" in bad[0] and got == [[2518, 2506], [2506, 2418]]                                      # one map failing costs neither the other nor an older run
        broken.clear()
        assert look(utc(25, 12), utc(25, 18)) == ([], [[2518, 2506]] * 2)
        assert not am.folder(out, utc(24, 18)).exists() and not list((out / "track").glob("2026122418*"))

        def down(now, **k):
            raise RuntimeError("no answer")
        bad, got = look(utc(25, 12), down)
        assert len(bad) == 1 and got == [[2518, 2506]] * 2                                                                  # no answer costs nothing
        assert look(utc(29, 0), down)[1] == [[], []]                                                                        # but days old they are not offered
    finally:
        am.newest_single = was


def test_water_adds_up_from_either_source():
    """Open-Meteo gives what fell since the file before, ECMWF what fell since the start: the same totals come out."""
    run, was = utc(24, 12), (am.fast_hours, am.native, am.ec_fields, am.cf.ProcessPoolExecutor, am.native_cells)
    hours = [*range(91), *range(93, 145, 3), *range(150, 361, 6)]
    gap = {f"{run + dt.timedelta(hours=b):%Y-%m-%dT%H%M}.om": b - a for a, b in zip(hours, hours[1:])}
    grid = np.ones((2, 2))
    am.native = lambda url, want: {k: grid * (101300 if k == "pressure_msl" else gap[url.split("/")[-1]] * 2.54) for k in want}
    am.ec_fields = lambda base, want, r, h, box: {"tp": grid * h * .00254, "sf": grid * h * .00254}
    am.cf.ProcessPoolExecutor, am.native_cells = am.cf.ThreadPoolExecutor, lambda *a: None
    try:
        for fast in (hours, None):
            am.fast_hours = lambda r: fast
            am.water.cache_clear()
            with contextlib.redirect_stdout(io.StringIO()):
                w = am.water(run)
            assert sorted(w) == am.RUN_HOURS and all(np.allclose(w[h]["sf"], h * .1, rtol=1e-4) and np.allclose(w[h]["tp"], h * .1, rtol=1e-4) for h in w)
            assert (abs(w[6]["msl"] - 1013).max() < .01) if fast else "msl" not in w[6]
    finally:
        am.fast_hours, am.native, am.ec_fields, am.cf.ProcessPoolExecutor, am.native_cells = was
        am.water.cache_clear()


def test_ecmwfs_own_files_step_in_when_the_fast_ones_fail():
    run, was, asked = utc(24, 12), (am.fast_hours, am.read_water, am.get), []

    def read(r, hours):
        asked.append(hours)
        if hours:
            raise ValueError("cut short")
        return {}
    try:
        am.fast_hours, am.read_water = lambda r: [0, 360], read
        for theirs in (b"{}", None):
            am.water.cache_clear()
            asked.clear()
            am.get = lambda url, *_, **__: theirs
            with contextlib.redirect_stderr(io.StringIO()):
                assert raises(am.water, run) if theirs is None else am.water(run) == {}
            assert asked == ([[0, 360]] if theirs is None else [[0, 360], None])
    finally:
        am.fast_hours, am.read_water, am.get = was
        am.water.cache_clear()


def test_an_older_run_never_replaces_a_newer_one():
    """Open-Meteo goes down after a run was drawn from it, before ECMWF's own files: the newest whole run is then the one before."""
    out, was = pathlib.Path(tempfile.mkdtemp()), (am.newest_single, am.has_upper, am.water)
    am.newest_single, am.has_upper, am.water = lambda now, run=None, upper=False: utc(24, 0), lambda r: True, lambda r: 1 / 0
    try:
        for k, f in (("track", am.track), ("total", am.total)):
            (out / f"{k}.json").write_text(json.dumps({"run": am.iso(utc(24, 12)), "full": False, "frames": [{"h": 360}]}))
            with contextlib.redirect_stdout(io.StringIO()):
                f(out, utc(24, 20), False)
    finally:
        am.newest_single, am.has_upper, am.water = was


def test_the_storm_track_is_drawn_again_when_its_upper_air_is_in():
    out, was, drew = pathlib.Path(tempfile.mkdtemp()), (am.newest_single, am.has_upper, am.water), []
    am.newest_single, am.water = lambda now, run=None: utc(24, 12), lambda run: drew.append(run) or 1 / 0
    try:
        for held, upper, again in ((False, False, False), (False, True, True), (True, True, False), (None, True, False)):
            (out / "track.json").write_text(json.dumps({"run": am.iso(utc(24, 12))} | ({} if held is None else {"full": held})))
            am.has_upper, drew[:] = lambda run: upper, []
            with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(ZeroDivisionError):
                am.track(out, utc(24, 20), False)
            assert bool(drew) == again
    finally:
        am.newest_single, am.has_upper, am.water = was


def test_pressure_centers_are_found_once_and_not_at_the_edge():
    box = {"w": -130, "e": -100, "s": 30, "n": 50, "step": 0.25}
    la, lo = np.meshgrid(np.arange(50, 29.9, -.25), np.arange(-130, -99.9, .25), indexing="ij")
    bump = lambda lat, lon, d: d * np.exp(-((la - lat) ** 2 + (lo - lon) ** 2) / 8)
    p = am.smooth(1012 + bump(42, -120, -20) + bump(38, -108, 15) + bump(49.5, -110, -20) + bump(33, -118, -1), 4)
    got = am.centers(p, box)
    assert sorted((k, lon, lat) for k, lon, lat, _ in got) == [("H", -108, 38), ("L", -120, 42)]
    assert abs(next(h for k, _, _, h in got if k == "L") - 992) <= 1
    flat = np.full((9, 9), 1000.)
    assert np.allclose(am.smooth(flat, 3), flat)


def test_a_failed_part_leaves_its_last_files_and_fails_the_job():
    out = pathlib.Path(tempfile.mkdtemp())
    (out / "flow.json").write_text('{"run": "2026-12-22T00:00Z"}')
    real = am.flow, am.flow_ai, am.track, am.total, am.snow
    try:
        done = []
        single, am.newest_single = am.newest_single, lambda *a, **k: utc(22, 6)
        am.flow, am.flow_ai, am.track, am.total, am.snow = (lambda *a: 1 / 0,) + tuple(lambda *a, n=n: done.append(n) for n in range(4))
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert am.main(["--out", str(out)]) == 1
    finally:
        am.flow, am.flow_ai, am.track, am.total, am.snow = real
        am.newest_single = single
    assert done[:4] == [0, 1, 2, 3] and "flow map not updated" in err.getvalue() and am.old_run(out / "flow.json") == "2026-12-22T00:00Z"


def test_a_replaced_run_is_kept_a_missing_one_read_again_and_an_old_one_dropped():
    out = pathlib.Path(tempfile.mkdtemp())
    run = lambda h: dt.datetime(2026, 12, 22, 12, tzinfo=am.UTC) - dt.timedelta(hours=h)
    read = []

    def track(d, now, force, r=None):
        if am.old_run(d / "track.json") == am.iso(r or run(0)):
            return
        read.append(r)
        if r == run(24):
            raise RuntimeError("gone")
        (d / "track.json").write_text(json.dumps({"run": am.iso(r or run(0))}))

    def step(was):
        with contextlib.redirect_stdout(io.StringIO()):
            bad = am.earlier(out, run(0), "track", track, was)
            am.list_runs(out)
        return bad, json.loads((out / "runs.json").read_text())["track"]
    (out / "track").mkdir()
    for h in (0, 12, 24, 36):
        (out / "track" / f"{run(h):%Y%m%d%H}-006.webp").write_bytes(b"x")
    stale = am.folder(out, run(36))
    stale.mkdir(parents=True)
    (stale / "track.json").write_text(json.dumps({"run": am.iso(run(36))}))
    (out / "track.json").write_text(json.dumps({"run": am.iso(run(0))}))
    bad, got = step({"track.json": json.dumps({"run": am.iso(run(12))}).encode()})
    assert read == [run(24)] and len(bad) == 1 and "gone" in bad[0]          # the replaced run was kept, not read
    assert got == [am.iso(run(0)), am.iso(run(12))] and not stale.exists()
    assert sorted(p.name[:10] for p in (out / "track").glob("*")) == ["2026122200", "2026122212"]
    real, am.get = am.get, lambda *a, **k: 1 / 0
    old = am.track
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            assert am.earlier(out, run(0), "track", old, {}) == [f"track {am.iso(run(24))}: ZeroDivisionError: division by zero"]
    finally:
        am.get = real
    assert (am.folder(out, run(12)) / "track.json").exists()                 # the network failing doesn't cost a run already here
    (am.folder(out, run(12)) / "track.json").unlink()
    assert step({"track.json": (out / "track.json").read_bytes()})[1] == got and read[1] == run(12)       # nothing new: read again


def test_an_ai_run_is_offered_only_with_the_regular_one_beside_it():
    out = pathlib.Path(tempfile.mkdtemp())
    run = lambda h: am.iso(dt.datetime(2026, 12, 22, 12, tzinfo=am.UTC) - dt.timedelta(hours=h))

    def put(h, *names):
        d = am.folder(out, am.when(run(h))) if h else out
        d.mkdir(parents=True, exist_ok=True)
        for n in names:
            (d / n).write_text(json.dumps({"run": run(h)}))
    put(0, "flow.json", "flow-height.json")
    put(12, "flow.json", "flow-height.json", "compare.json", "flow-ai-height.json")
    (out / "compare.json").write_text(json.dumps({"run": run(12)}))             # the newest AI run failed: the last one stays in its place
    (out / "flow-ai-height.json").write_text(json.dumps({"run": run(12)}))
    with contextlib.redirect_stdout(io.StringIO()):
        am.list_runs(out)
        got = json.loads((out / "runs.json").read_text())
        assert got["flow"] == [run(0), run(12)] and got["ai"] == [run(12)]
        put(0, "compare.json")
        am.list_runs(out)
        assert json.loads((out / "runs.json").read_text())["ai"] == [run(0), run(12)]
    assert {p.name for p in am.files(out, "flow")} == {"flow.json", "flow-height.json"}
    assert {p.name for p in am.files(out, "ai")} == {"flow-ai-height.json", "compare.json"}


def test_snow_ratios_follow_their_formulas():
    z = np.array([100, 800, 1500, 3000, 4200, 5600, 7200.])[:, None, None] * np.ones((1, 1, 2))
    t = 280 - .0065 * z                                                          # 280 K at sea level, 6.5 K colder a km
    wind = z / 500
    ground = np.array([[2500., 1000.]])
    utah, kuchera = am.ratios(t, wind, z, ground)
    for i, g in enumerate(ground[0]):
        lo, hi = g + 400, g + 2400
        want = 179.94046516 - .6324308 * (280 - .0065 * lo) + .00990011 * (280 - .0065 * hi) - .22083777 * lo / 500 - .03482679 * hi / 500
        assert abs(utah[0, i] - want) < 1e-6 and 5 < want < 25
    assert abs(kuchera[0, 0] - (12 + 271.16 - 263.75)) < 1e-6                    # colder than 271.16: 1 a degree
    assert abs(kuchera[0, 1] - (12 - 2 * (273.5 - 271.16))) < 1e-6               # warmer: 2 a degree
    nose = t.copy()
    nose[3] = 275                                                                # warm air aloft counts, below 500 hPa only
    assert abs(am.ratios(nose, wind, z, ground)[1][0, 0] - (12 - 2 * (275 - 271.16))) < 1e-6
    nose = t.copy()
    nose[6] = 290
    assert abs(am.ratios(nose, wind, z, ground)[1][0, 0] - kuchera[0, 0]) < 1e-6
    hot = am.ratios(t + 60, wind, z, ground)
    assert (hot[0] == 2).all() and (hot[1] == 0).all()


def test_snow_adds_up_step_by_step():
    step = lambda water, utah, kuchera: np.array([water, utah, kuchera], "f8")[:, None]
    a, b, c = step(0, 10, 20), step(.5, 20, 30), step(.4, 8, 8)
    one = am.add_up(a, b, np.zeros((3, 1)))
    assert np.allclose(one[:, 0], [7.5, 12.5, .5])
    assert np.allclose(am.add_up(b, c, one), one)                                # a total that dips by rounding takes nothing back
    g = np.arange(12.).reshape(3, 4)
    assert am.between(g, 1.5, .5) == 3.5 and am.between(g, 3, 2) == 11 and am.between(np.stack([g, g + 1]), 0, 1).tolist() == [4, 5]
    assert am.TOTAL_HOURS[0] == 0 and set(np.diff(am.TOTAL_HOURS)) == {6} and set(am.STAKE) == set(am.SITES)


def test_two_ensembles_compared():
    f = am.FLOW
    lat = np.arange(f["n"], f["s"] - 1e-6, -1.)[:, None]
    lon = np.arange(f["w"], f["e"] + 1e-6, 1.)[None]
    dip = lambda at: 5600 - 150 * np.exp(-((lon - at) / 8) ** 2 - ((lat - 43) / 10) ** 2)
    norm, one = np.full((lat.size, lon.size), 5600.), np.full((lat.size, lon.size), 20.)
    same = am.compare(dip(-130), dip(-130), one, one, norm)
    assert same["match"] == 100 and same["low"] == [130, 130] and not same["clear"]
    east = am.compare(dip(-130), dip(-122), one, one, norm)
    assert east["low"] == [130, 122] and east["west"][1] < east["west"][0] < 0 and east["clear"] and east["match"] < 90
    # a few meters is not called a difference, however little the members spread; no trough, no longitude
    near = am.compare(norm + lat / 9, norm + lat / 9 - 10 * np.exp(-((lon + 115) / 8) ** 2), one * 0, one * 0, norm)
    assert not near["clear"] and near["low"] == [None, None]


def test_the_day_a_writer_reads_is_the_mountain_one():
    at = lambda *a: am.mountain(dt.datetime(*a, tzinfo=am.UTC))  # noqa: E731
    assert at(2027, 1, 1, 0) == "Thu Dec 31, 5 PM" and at(2027, 1, 1, 12) == "Fri Jan 1, 5 AM" and at(2027, 4, 2, 0) == "Thu Apr 1, 6 PM"


def test_a_run_still_arriving_is_left_for_the_next_hour():
    """NOAA had posted the 20z run's last hour before f190 (Dec 23 2026): the run before, already held, stays, and nothing fails."""
    full, late, was, asked = utc(23, 18), utc(23, 20), (am.posted, am.old_run), []
    am.posted = lambda run, f: asked.append((run, f)) or run in (full, utc(23, 14), utc(23, 12)) or run == late and f != 190
    am.old_run = lambda path: am.iso(full)
    try:
        am.snow(pathlib.Path("nowhere"), utc(23, 20) + dt.timedelta(minutes=48) + dt.timedelta(hours=1), False)
    finally:
        am.posted, am.old_run = was
    assert (late, 190) in asked


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
