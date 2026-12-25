"""python3 pipeline/test_utah_level.py: research/utah_level.py on invented numbers. No network."""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import utah_level as u  # noqa: E402

D = dt.date


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


day = D(2024, 1, 10)
member = np.zeros((13, 2))
member[2:5] = [[1, 3], [0, 0], [2, 2]]                                              # water on gauge days 3, 4 and 5 only
u.p15.load, was = (lambda *a, **k: {(f, "gauge", "CLN", day): member for f in u.FAMS} | {("ecmwf", "gauge", "CLN", D(2024, 1, 11)): member}), u.p15.load
got = u.totals(None, {"ecmwf": (2, 5), "gefs": (1, 10)})
u.p15.load = was
check([r[1] for r in got] == [3, 4, 5, 6, 7] and {r[0] for r in got} == {day}, "five totals a run, and only runs both ensembles have")
check([r[2]["ecmwf"] for r in got] == [20, 40, 20, 20, 0], "a total first due on morning m takes gauge days m-1 to m+1")
snow = {D(2024, 1, 13): 7., D(2024, 1, 14): 0., D(2024, 1, 15): 5.}
check(u.fell(snow, day, 4) == 12 and u.fell(snow, day, 5) is None, "the stake's days are the same ones, and a gap drops the total")

rows = [(D(2021, 1, 1), 3, {"ecmwf": 5., "gefs": 10.}, 10.), (D(2022, 1, 1), 3, {"ecmwf": 5., "gefs": 10.}, 20.), (D(2023, 1, 1), 3, {"ecmwf": 10., "gefs": 10.}, 30.)]
check(np.allclose([list(x.values()) for x in u.raised(rows)], [[5 * 50 / 15, 25], [5 * 40 / 15, 20], [10 * 30 / 10, 15]]), "a winter is raised by the other winters only")
check(u.is_split({"ecmwf": 6., "gefs": 10.}) and not u.is_split({"ecmwf": 6., "gefs": 9.5}) and not u.is_split({"ecmwf": 9., "gefs": 13.}), "a split is 1.5 times and 4 inches")

ok = (.8, (.7, .9), 1.0, (-.02, .1), 5)
check(u.verdict(*ok) == "Raise it", "low, brought level, no worse miss: raise it")
for i, v in ((1, (.7, 1.01)), (2, .83), (2, 1.17), (3, (-.1, -.01)), (4, 3)):
    check(u.verdict(*ok[:i], v, *ok[i + 1:]).startswith("Leave it"), f"left alone on {('', 'its range', 'the raised level', 'its miss', 'its winters')[i]}: {v}")

from PIL import Image  # noqa: E402
a = np.full((1962, 1984, 3), 255, np.uint8)
a[[120, 617], 114:965] = 0
a[300:309, 900:964], a[500:509, 900:964] = (128, 0, 0), (255, 165, 0)
with tempfile.TemporaryDirectory() as t:
    Image.fromarray(a).save(f"{t}/x.png")
    w = u.water_lines(f"{t}/x.png", 10)
check(abs(w["gefs"] - (617 - 304) / 497 * 12.6) < .03 and abs(w["ecmwf"] - (617 - 504) / 497 * 12.6) < .03, "a water line is read at its middle on Utah's axis")

# --- six invented winters: raw water at a third of the truth, Utah's two lines worth .7 and 1 of what fell ---
def world(low, seed=1):
    rng, fc, days = np.random.default_rng(seed), {}, {}
    for s in u.p15.OLD + u.p15.NEW:
        real = rng.gamma(.35, 6, 170)
        for i in range(170):
            days[D(s, 11, 14) + dt.timedelta(days=i)] = real[i]
        for i in range(140):
            said = real[i + 1:i + 14] * rng.lognormal(-.08, .4, 13)
            for f, share in (("ecmwf", low), ("gefs", 1)):
                fc[f, "gauge", "CLN", D(s, 11, 14) + dt.timedelta(days=i)] = np.tile(said[:, None] * share / 25, (1, 3))
    return fc, days


for low, says in ((.6, "Raise it"), (1, "Leave it: Utah's own start is not shown low")):
    fc, days = world(low)
    keep = u.p15.load, u.stake
    u.p15.load, u.stake = (lambda *a, **k: fc), (lambda data: days)
    page = u.score(None, {f: (1.65, 25 / 1.65) for f in u.FAMS})
    u.p15.load, u.stake = keep
    check(f"**{says}.**" in page, f"European at {low} of the truth: {says}")
