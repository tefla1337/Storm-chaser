"""Tests for app_maps.py: python3 pipeline/test_app_maps.py   (needs numpy; no network)"""
import base64
import contextlib
import datetime as dt
import io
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
    for h in (0, 6, 12, 18):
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


def test_storm_track_byte_holds_amount_and_type():
    tp = np.array([[0, 0.004, 0.01, 0.1, 0.5, 2.5, 9, -0.01, 0.2]])
    sf = np.array([[0, 0, 0.01, 0.04, 0.25, 2.5, 0, 0, 0.21]])
    b = np.frombuffer(base64.b64decode(am.pack_water(tp, sf)), "u1")
    assert list(b > 127) == [False, False, True, False, True, True, False, False, True]          # half or more as snow
    got = ((b & 127) / 80.) ** 2
    assert (abs(got[:6] - tp[0, :6]) <= .013 * np.sqrt(np.maximum(tp[0, :6], .01)) + 1e-9).all() and got[7] == 0
    assert (got[1] < .01) and got[2] >= .01 and abs(got[6] - 2.52) < .01                         # capped, never wrapped round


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
    real = am.flow, am.track, am.snow
    try:
        done = []
        am.flow, am.track, am.snow = lambda *a: 1 / 0, lambda *a: done.append(0), lambda *a: done.append(1)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert am.main(["--out", str(out)]) == 1
    finally:
        am.flow, am.track, am.snow = real
    assert done == [0, 1] and "flow map not updated" in err.getvalue() and am.old_run(out / "flow.json") == "last good"


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
