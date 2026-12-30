"""research/vernier_wind.py on invented numbers: iced hours, the fall-off down the mountain, and the verdict."""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import vernier_wind as v  # noqa: E402

T = dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc)


def at(step, *mph):
    return {T + k * step * v.H: (m, 270.0, 10.0) for k, m in enumerate(mph)}


def test_clean():
    assert len(v.clean(at(1, 5, 0, 0, 7))) == 4 and len(v.clean(at(1, 5, 0, 0, 0, 7))) == 2          # hourly: three zeros running
    assert len(v.clean(at(3, 5, 0, 0, 7))) == 2 and len(v.clean(at(1, 5, 0, 7), True)) == 2          # every third hour: two; every zero
    assert len(v.clean(at(1, *[9] * 5))) == 5 and len(v.clean(at(1, *[9] * 6))) == 0 and len(v.clean(at(2, *[9] * 3))) == 0


def test_hourly():
    got = v.hourly({T + dt.timedelta(minutes=m): (x, d, 20.0) for m, x, d in ((-20, 10, 350), (20, 10, 10), (45, 40, 90))})
    assert got[T][0] == 10 and min(got[T][1], 360 - got[T][1]) < 0.01 and got[T + v.H][0] == 40


def test_share():
    assert v.share(-50) == v.share(0) == 1 and abs(v.share(v.DEEP / 2) - 0.74) < 1e-9 and abs(v.share(2000) - 0.48) < 1e-9


def test_learn_leaves_the_month_out():
    rows = [{"s": "A", "month": m, "v": 10, "mph": x} for m, x in (("1", 10), ("2", 20), ("3", 30))]
    assert v.learn(rows, "v") == {("A", "1"): 2.5, ("A", "2"): 2, ("A", "3"): 1.5}


def test_judge():
    cells = lambda a, b: {p: {(2026, w): [a * 10, b * 10, 10] for w in range(8)} for p in "ABCDEFGHI"}  # noqa: E731
    assert [v.judge(cells(a, 5))["say"] for a in (4, 4.8, 6)] == ["Better", "No real difference", "Worse"]
    few = cells(6, 5) | {p: {(2026, w): [10, 50, 10] for w in range(8)} for p in "ABCDE"}
    assert v.judge(few)["say"] == "No real difference"                                                 # a big gain at five places only
    assert v.judge(cells(0.9, 0.8), 0.05, 5, True)["say"] == "Better"


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
    print("ok")
