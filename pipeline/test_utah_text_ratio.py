"""python3 pipeline/test_utah_text_ratio.py: research/utah_text_ratio.py on invented data. No network."""
import datetime as dt
import pathlib
import pickle
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import utah_text_ratio as u  # noqa: E402

RUN = dt.datetime(2026, 1, 5, 6)


def hrrr_text(skip=None):
    head = "BASED ON 06Z 05-JAN-2026 INITIALIZED HRRR\n"
    line = " {0:2d}  11 PM Mon Jan 05 2026     S20G43    S14G29  SSW20G35   17F  19F  20F  25F  22F    5300FT    {1:2d}:1/12%    0.10/{2:.2f}     1.2/{3:4.1f}\n"
    return head + "".join(line.format(h, 0 if h == 7 else 12, h / 10, h * 1.2) for h in range(1, 49) if h != skip)


def gfs_text():
    line = '{0:<4d} 05 PM Mon Jan 05 2026   34F        29F /  44%     WSW  12 G  20 MPH   7900 FT       11:1 /  9%      0.02"  /   0.3"       {1:.2f}"    /  {2:.1f}"\n'
    return "Based on 06Z 05-Jan-2026 intialized GFS\n" + "".join(line.format(h, h / 50, h * .3) for h in range(0, 121))


def test_both_files_are_read_with_their_own_column_order():
    h, g = u.parse("hrrr", hrrr_text(), RUN), u.parse("gfs", gfs_text(), RUN)
    assert sorted(h) == sorted(g) == list(range(5, 30))
    assert h[10] == (12, .1, 1.0, 12.0) and h[7][0] == 0 and g[10] == (11, .02, .2, 3.0)


def test_a_missing_hour_or_another_run_is_refused():
    assert u.parse("hrrr", hrrr_text(skip=20), RUN) is None and u.parse("hrrr", hrrr_text(skip=40), RUN) is not None
    try:
        u.parse("hrrr", hrrr_text(), RUN + u.DAY)
    except ValueError:
        return
    raise AssertionError("another run's file was read")


def test_a_days_ratio_follows_its_water():
    assert u.weigh([10, 20], [3, 1]) == 12.5 and u.weigh([10, 20], [0, 0]) == 15


def test_storms():
    d = u.FIRST
    obs = {d + i * u.DAY: (0, w) for i, w in enumerate([.2, .2, 0, .15, .1, .02, .5])}
    assert [len(s) for s in u.water_storms(obs)] == [2, 1]


def test_the_reading():
    assert u.reading(.12, .01, .3) == "CLOSER" and u.reading(.09, .01, .3) == u.reading(.2, -.01, .3) == "CAN'T TELL" and u.reading(-.12, -.3, -.01) == "FURTHER"
    g, lo, hi, n = u.redraw([2., 2., 2.], [1., 1., 1.])
    assert (g, lo, hi, n) == (.5, .5, .5, 3)


def test_a_value_between_the_sets_heights():
    x = {f"T{h // 100:02d}K": np.array([float(h)]) for h in range(300, 2401, 300)}
    assert [u.aloft(x, "T", h)[0] for h in (300, 400, 2400)] == [300, 400, 2400]


def test_right_way_round():
    assert u.auc(np.array([5., 8., 15., 20.]), np.array([True, True, False, False])) == 1 and u.auc(np.array([9., 9.]), np.array([True, False])) == .5


class Bad:
    def __reduce__(self):
        return eval, ("1+1",)


def test_a_pickle_cant_run_code():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "x"
        p.write_bytes(pickle.dumps(Bad()))
        try:
            u.opened(p)
        except pickle.UnpicklingError:
            p.write_bytes(pickle.dumps(np.arange(3.), protocol=5))
            assert list(u.opened(p)) == [0, 1, 2]
            return
    raise AssertionError("a pickle ran code")


def test_score_runs_on_invented_storms():
    import contextlib
    import io
    day = lambda i: u.FIRST + i * u.DAY  # noqa: E731
    wet = [day(i) for i in range(40) if i % 4 < 2]
    obs = {day(i): (5., .5) if day(i) in wet else (0., 0.) for i in range(40)}
    keep = u.stake, u.ratios, u.forecasts
    u.stake = lambda rd: obs
    u.ratios = lambda work, need: {d: {"ours": 14., "gfs": 10., "hrrr": 20., "t400": -12. + d.day % 7} for d in need}
    u.forecasts = lambda work, rd: {d: {"N": 6., "H": 3., "U": 4., "G": 5.} if d in wet else dict.fromkeys("NHUG", 0.) for d in obs}
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            u.score(None, None)
    finally:
        u.stake, u.ratios, u.forecasts = keep
    lines = [x for x in out.getvalue().splitlines() if " against ours: " in x or "in a morning" in x]
    assert [x.rsplit(": ", 1)[1] for x in lines] == ["CLOSER", "FURTHER", "CLOSER", "CLOSER", "CLOSER"], out.getvalue()


def test_reports_stay_shut_without_the_flag():
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / "research/utah_text_ratio.py"), "score", tempfile.gettempdir(), "/nowhere"], capture_output=True, text=True)
    assert r.returncode == 1 and "--reviewed" in r.stderr


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
