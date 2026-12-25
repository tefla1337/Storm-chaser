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
    assert rc.verdict((.05, 0, .001, 0, 5, 0), 7) == "HOLDS"
    for g in ((.049, 0, .001, 0, 7, 0), (.2, 0, -.001, 0, 7, 0), (.2, 0, .1, 0, 4, 0)):
        assert rc.verdict(g, 7) == "DOES NOT HOLD"


def test_no_read_before_the_review():
    got = subprocess.run([sys.executable, str(ROOT / "research/rrfs_chart_ratio.py"), "water", "nowhere"], capture_output=True, text=True)
    assert got.returncode and "--reviewed" in got.stderr


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
