"""python3 pipeline/test_rrfs_chart_ratio.py: research/rrfs_chart_ratio.py on invented data. No network."""
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import rrfs_chart_ratio as rc  # noqa: E402


def test_ours_is_the_apps_ratio():
    """The same number the app makes from a column of air: Utah's formula, then the live bend."""
    ground = am.STAKE["CLN"] * .3048
    up = np.array([-600, 0, 400, 1500, 2400, 4000, 5000.])                       # one height for each of the app's levels
    assert len(up) == len(am.LEVELS)
    for top in (-30, -14, -2):
        t, w = top + np.array([5, 3, 0, -8, -13, -24, -30.]), np.array([4, 5, 10, 14, 18, 22, 25.])
        u, _ = am.ratios((t + 273.15)[:, None], w[:, None], (ground + up)[:, None], np.array([ground]))
        assert abs(rc.corrected(t[2], t[4], w[2], w[4]) - np.clip(u[0] * ar.bend("CLN", t[2]), 2, 35)) < 1e-6


def test_a_stretch_is_the_difference_of_two_hours_and_a_gap_is_left_out():
    k0 = dt.datetime(2026, 12, 20)
    air = {k0 + dt.timedelta(hours=12 * i): [-10. - i, -20., 10., 20.] for i in range(7)}
    water = {h: .02 * h for h in range(61)}
    snow = {h: .3 * h for h in range(61)}
    r, when = rc.steps({"2026122000": (water, snow)}, air)
    assert len(r) == 5 and np.allclose(r[:, 0], .24) and np.allclose(r[:, 1], 3.6) and when[1] == dt.datetime(2026, 12, 20, 12)
    assert abs(r[0, 2] - -10.5) < 1e-9                                           # the 12 hours' own average, between the two balloons
    del snow[24]
    assert len(rc.steps({"2026122000": (water, snow)}, air)[0]) == 3             # both stretches that need hour 24
    assert not len(rc.steps({"2026122000": ({h: .008 * h for h in water}, snow)}, air)[0])     # under a tenth of an inch


def test_only_verified_mean_lines_at_alta():
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "rrfs").mkdir()
    head = "run_utc,site,part,member,var,lead_h,valid_utc,value_in,file_value,file_units,point_lat,point_lon,point_km,status,note\n"
    row = "2026122000,{},B,{},{},12,x,{},,,,,,{},\n".format
    (d / "rrfs/20261220.csv").write_text(head + row("CLN", "mean", "apcp", .5, "verified") + row("CLN", "mean", "snow_utah", 8, "verified") + row("CLN", "vis1", "apcp", 9, "verified")
                                         + row("STORM", "mean", "apcp", 9, "verified") + row("CLN", "mean", "apcp", 9, "unverified"))
    (d / "rrfs/20261220-log.csv").write_text("nothing like it\n")
    assert dict(rc.charts(d)) == {"2026122000": ({12: .5}, {12: 8.})}


def test_the_reading():
    good = (.05, 0, .001, 0, 5, 0)
    assert rc.verdict([good, good]) == "HOLDS"
    for g in ((.049, 0, .001, 0, 7, 0), (.2, 0, -.001, 0, 7, 0), (.2, 0, .1, 0, 4, 0)):
        assert rc.verdict([good, g]) == rc.verdict([g, good]) == "DOES NOT HOLD"


def boards(work, name, winters, snow):
    """Invented boards, two a storm, a storm a week; snow(ours, water, C) is what the stake got."""
    rng = np.random.default_rng(3)
    rows = []
    for y in winters:
        for k in range(20):
            for half in (0, 12):
                c, w = rng.uniform(-22, 0), rng.uniform(.2, 1)
                t = dt.datetime(y, 11, 5, 4) + dt.timedelta(days=7 * k, hours=half)
                ours = float(rc.corrected(c, c - 12, 10., 18.))
                rows.append([t, y, snow(ours, w, c), w, 0, c, c - 12, 10, 18])
    (work / name).write_text("start,winter,snow,water,before,t400,t2400,w400,w2400\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))


def test_the_whole_read_both_ways():
    import contextlib
    import io
    warm_only = lambda ours, w, c: w * 1.02 * (ours if c >= -5 else rc.CHART)                                # noqa: E731
    for snow, want in ((lambda ours, w, c: w * ours * 1.02, "HOLDS"), (lambda ours, w, c: w * rc.CHART * 1.02, "DOES NOT HOLD"), (warm_only, "DOES NOT HOLD")):
        work = pathlib.Path(tempfile.mkdtemp())
        boards(work, "boards.csv", rc.rf.TUNE, snow)
        boards(work, "aside.csv", rc.rf.ASIDE, snow)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc.water(work)
        assert f"The reading: {want}\n" in out.getvalue(), out.getvalue()


def test_storms_keep_their_boards_when_the_rainy_ones_go():
    t = {"t400": np.array([-9., -4, -5, -8, -3]), "storm": np.array([0, 0, 1, 2, 2]), "snow": np.arange(5.)}
    got = rc.without_rainy(t)
    assert list(got["storm"]) == [0, 1] and list(got["snow"]) == [0, 3]


def test_k_is_all_water_over_all_water_by_spells():
    d = [dt.date(2026, 11, 1) + dt.timedelta(i) for i in range(6)]
    caught, said = dict(zip(d, (.02, .5, .05, .02, .2, .02))), dict(zip(d, (.01, .2, .3, .01, .02, .01)))
    assert list(rc.spells(d, caught, said)) == [0, 1, 1, 2, 3, 4]
    k, lo, hi, n, a, b = rc.factor(caught, {**said, dt.date(2027, 1, 1): 9})
    assert abs(k - .81 / .55) < 1e-9 and n == 6 and lo <= k <= hi


def test_a_day_needs_every_run_and_both_hours():
    w = pathlib.Path(tempfile.mkdtemp())
    (w / "rrfs").mkdir()
    (w / "snotel").mkdir()
    head = "run_utc,site,part,member,var,lead_h,status,value_in\n"
    row = lambda day, m, h, v, z="06": f"202611{day:02}{z},CLN,A,{m},apcp,{h},ok,{v}\n"                  # noqa: E731
    text = "".join(row(2, m, 2, .1) + row(2, m, 26, .1 + i) + row(3, m, 2, 0) + row(2, m, 26, 99, "12") for i, m in enumerate(rc.rs.FALL_MEMBERS))
    (w / "rrfs/20261102.csv").write_text(head + text)
    assert rc.rrfs_days(w, dt.date(2026, 11, 1)) == {dt.date(2026, 11, 2): 2.5}
    f = w / "snotel/2026.csv"
    f.write_text("mst,PREC,TOBS\n2026-11-02 00:00,1,0\n2026-11-02 01:00,1.1,0\n2026-11-03 00:00,1.6,0\n2026-11-04 00:00,1.5,0\n2026-11-05 00:00,,0\n")
    got = rc.gauge_days(f, dt.date(2026, 11, 1))
    assert list(got) == [dt.date(2026, 11, 2), dt.date(2026, 11, 3)] and abs(sum(got.values()) - .5) < 1e-9      # its jitter is not water


def test_the_stake_over_the_gauge_is_whole_winters():
    w = pathlib.Path(tempfile.mkdtemp())
    (w / "snotel").mkdir()
    for y in range(2004, 2024):
        (w / f"snotel/{y}.csv").write_text(f"mst,PREC,TOBS\n{y}-10-31 00:00,1,0\n{y}-11-01 00:00,3,0\n{y + 1}-05-01 00:00,13,0\n{y + 1}-05-01 05:00,20,0\n")
    (w / "b.csv").write_text("t,s,w\n" + "".join(f"{y}-10-31 16,0,9\n{y}-11-01 04,0,5\n{y + 1}-04-30 16,0,7\n" for y in range(2004, 2024)))
    k, each = rc.stake_over_gauge(w, rc.stake([w / "b.csv"]))
    assert abs(k - 1.2) < 1e-9 and len(each) == 20


def test_no_read_before_the_review():
    for args in (["water", "nowhere"], ["short", "a", "b", "c", "d", "e"]):
        got = subprocess.run([sys.executable, str(ROOT / "research/rrfs_chart_ratio.py"), *args], capture_output=True, text=True)
        assert got.returncode and "--reviewed" in got.stderr


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
