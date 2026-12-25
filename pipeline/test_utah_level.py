"""python3 pipeline/test_utah_level.py: research/utah_level.py on invented numbers. No network; the picture check needs tesseract, as test_utah_fam.py does."""
import datetime as dt
import pathlib
import shutil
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
keep = u.p15.load, u.stake
u.p15.load = lambda *a, **k: {(f, "gauge", "CLN", day): member for f in u.FAMS} | {("ecmwf", "gauge", "CLN", D(2024, 1, 11)): member}
got = u.totals(None, {"ecmwf": (2, 5), "gefs": (1, 10)})
check([(r[2], r[1]) for r in got] == [(3, m) for m in range(3, 8)] + [(2, m) for m in range(3, 9)] and {r[0] for r in got} == {day}, "eleven totals a run, the last morning 9 at most, and only runs both ensembles have")
check([r[3]["ecmwf"] for r in got] == [20, 40, 20, 20, 0] + [20, 20, 20, 20, 0, 0], "a total first due on morning m starts with gauge day m-1")
by_day = {day + dt.timedelta(days=k): r for k, r in ((1, 9), (2, 9), (3, 10), (4, 20), (5, 30), (6, 9), (7, 9))}
u.p15.load = lambda *a, **k: {(f, "gauge", "CLN", day): member for f in u.FAMS}
got = {(r[2], r[1]): r[3]["ecmwf"] for r in u.totals(None, {"ecmwf": (2, 1.1), "gefs": (1, 1)}, by_day)}
check(np.isclose(got[3, 4], 2 * 1.1 * (2 * 10 + 0 * 20 + 2 * 30)) and np.isclose(got[2, 6], 2 * 1.1 * 2 * 30) and (2, 8) not in got, "each day's water takes that stake day's ratio, and a total with a day missing is out")
with tempfile.TemporaryDirectory() as t:
    pathlib.Path(t, "d.csv").write_text("run,family,day,date,utah_water,utah_snow\n" + "".join(f"x,{f},{n},2024-01-{12 + n},{w},{s}\n" for f in u.FAMS for n, w, s in ((1, 1, 99), (3, 1, 33), (9, 1, 99))))
    check(np.isclose(u.over_formula(f"{t}/d.csv", {D(2024, 1, 15): 30, D(2024, 1, 21): 30, D(2024, 1, 13): 1})["gefs"], 132 / 60), "Utah's ratio over the formula's: days 3 to 9 only, added up")
check(u.settled(["Raise it"] * 3).startswith("Changed") and u.settled(["Raise it", "Raise it", "Leave it: x"]) == "Closed: Utah's middle stays the start. Raising holds at the measured level but not within 5% of it."
      and u.settled(["Raise it", "Leave it: x", "Leave it: x"]) == "Closed: Utah's middle stays the start. Leave it: x.", "settled one way or the other")
snow = {D(2024, 1, 13): 7., D(2024, 1, 14): 0., D(2024, 1, 15): 5.}
check(u.fell(snow, day, 4, 3) == 12 and u.fell(snow, day, 4, 2) == 7 and u.fell(snow, day, 5, 3) is None, "the stake's days are the same ones, and a gap drops the total")

rng = np.random.default_rng(3)
said, y = rng.uniform(5, 30, 200), rng.gamma(2, 8, 200)
tries = np.arange(.3, 3, .001)
check(abs(u.times(said, y) - tries[np.argmin([np.abs(y - t * said).sum() for t in tries])]) < .003, "the raise is the one with the smallest average miss")
lo, hi = u.lean([D(2020, 11, 14) + dt.timedelta(days=int(i)) for i in range(200)], np.full(200, 10.), 12 * rng.lognormal(0, .3, 200))
check(1.05 < lo < 1.2 < hi < 1.35, f"the raise's range holds the lean: {lo:.2f} to {hi:.2f}")
check(u.others([D(2021, 1, 1), D(2022, 1, 1), D(2023, 1, 1)], np.array([10., 10, 20]), np.array([10., 20, 60])) == {2020: 3.0, 2021: 3.0, 2022: 1.0}, "a winter is raised by the other winters only")
check(u.is_split({"ecmwf": 6., "gefs": 10.}) and not u.is_split({"ecmwf": 6., "gefs": 9.5}) and not u.is_split({"ecmwf": 9., "gefs": 13.}), "a split is 1.5 times and 4 inches")

ok = (.62, (.53, .7), .5, .04, 5)
check(u.verdict(*ok) == "Raise it", "low, brought to the middle, a smaller miss: raise it")
for i, v in ((1, (.5, .7)), (2, .58), (2, .4), (3, 0), (4, 3)):
    check(u.verdict(*ok[:i], v, *ok[i + 1:]).startswith("Leave it"), f"left alone on {('', 'its range', 'the raised share', 'its miss', 'its winters')[i]}: {v}")

g = np.random.default_rng(5)
said = np.tile([7., 12, 20], 400)
dates = [D(s, 11, 14) + dt.timedelta(days=int(i)) for s in u.p15.OLD + u.p15.NEW for i in np.repeat(np.arange(67), 3)[:200]]
y = said * np.tile([1.5, 1.2, .9], 400) * g.lognormal(0, .4, 1200)
words, v = u.read(dates, said, y)
check(words == "Raise it" and v["covers"] == [(5, 10), (10, 15)], "big totals already high enough are left out of the raise")

if shutil.which("tesseract"):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1984, 1962), "white")
    dr, font = ImageDraw.Draw(im), ImageFont.load_default(20)
    for x0, y0 in ((114, 120), (1114, 120), (114, 750), (1114, 750), (114, 1380), (1114, 1380)):
        dr.rectangle((x0, y0, x0 + 848, y0 + 497), outline="black")
        for i in range(4):                                                            # labels 0 to 3 with the frame ending at 3.0, not at 1.26 of anything
            yy = y0 + 497 - round(i * 497 / 3)
            dr.line((x0 - 5, yy, x0, yy), fill="black")
            dr.text((x0 - 12, yy), f"{i}.0", fill="black", font=font, anchor="rm")
    dr.rectangle((900, 300, 970, 308), fill=(128, 0, 0), outline="black", width=2)
    dr.rectangle((900, 500, 970, 508), fill=(255, 165, 0), outline="black", width=2)
    dr.rectangle((900, 540, 970, 556), fill=(255, 165, 0))                            # a pile of member lines, taller than the family's own
    with tempfile.TemporaryDirectory() as t:
        im.save(f"{t}/x.png")
        w, none = u.water_lines(f"{t}/x.png", (240, 120))
    check(none == {}, "an hour with no line on it is left out")
    check(abs(w["gefs"] - (617 - 304) / 497 * 3) < .02 and abs(w["ecmwf"] - (617 - 504) / 497 * 3) < .02, "a water line is read at its middle on the panel's own labels, past a pile of member lines")
else:
    print("skipped: the picture check, no tesseract here")


# --- six invented winters: what fell, and two ensembles that say `low` and all of it, give or take ---
def world(low, seed=1):
    g, fc, days = np.random.default_rng(seed), {}, {}
    for s in u.p15.OLD + u.p15.NEW:
        real = g.gamma(.35, 14, 170)
        for i in range(170):
            days[D(s, 11, 14) + dt.timedelta(days=i)] = real[i]
        for i in range(140):
            told = real[i + 1:i + 14] * g.lognormal(0, .4, 13)
            for f in u.FAMS:
                fc[f, "gauge", "CLN", D(s, 11, 14) + dt.timedelta(days=i)] = np.tile(told[:, None] * low / 25, (1, 3))
    return fc, days


for low, says in ((.6, "Raise it"), (1.05, "Leave it: Utah's own start is not shown low")):
    fc, days = world(low)
    u.p15.load, u.stake = (lambda *a, **k: fc), (lambda data: days)
    check(f"**{says}.**" in u.score(None, {f: (1.65, 25 / 1.65) for f in u.FAMS}), f"Utah's lines at {low} of the truth: {says}")
u.p15.load, u.stake = keep
