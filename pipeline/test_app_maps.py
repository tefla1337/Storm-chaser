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
    a = am.water_picture(tp, sf, [kind, kind]).astype(int)
    inches = (a[..., 0] / 100) ** 2
    assert abs(inches[12, 6:] - .25).max() < 1e-9 and inches[12, :6].max() == 0
    assert abs(inches[0, 20] - 6.5) < .01 and inches[1, 20] == 0 and abs(inches[2, 20] - .01) < 1e-9 and abs(inches[3, 20] - 2) < .02
    snow, ice = a[12, :, 1] > 127, a[12, :, 2] > 127
    assert list(snow) == [False] * 3 + [True] * 9 + [False] * 12          # dry cells next to snow lean snow, so its edge isn't drawn as rain
    assert list(ice) == [False] * 18 + [True] * 6
    half = am.water_picture(tp, sf, [kind, np.where(kind == 3, 1, kind), np.where(kind == 3, 1, kind)])
    assert (half[12, 20:, 2] < 128).all()                                 # icy one time in three: not shown as ice


def test_every_storm_track_hour_has_the_hour_six_before():
    h = am.TRACK_HOURS
    assert h == sorted(set(h)) and h[0] == 6 and h[-1] == 360 and all(x - 6 in h for x in h if x > 9)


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
    (out / "flow.json").write_text('{"run": "last good"}')
    real = am.flow, am.flow_ai, am.track, am.snow
    try:
        done = []
        am.flow, am.flow_ai, am.track, am.snow = (lambda *a: 1 / 0,) + tuple(lambda *a, n=n: done.append(n) for n in range(3))
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert am.main(["--out", str(out)]) == 1
    finally:
        am.flow, am.flow_ai, am.track, am.snow = real
    assert done == [0, 1, 2] and "flow map not updated" in err.getvalue() and am.old_run(out / "flow.json") == "last good"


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
            bad = am.earlier(out, run(0), "track", {"track": track}, was)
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
    (am.folder(out, run(12)) / "track.json").unlink()
    assert step({"track.json": (out / "track.json").read_bytes()})[1] == got and read[1] == run(12)       # nothing new: read again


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


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
