"""python3 pipeline/test_alta_ratio_fit.py: research/alta_ratio_fit.py's boards, storms, fit and reads, on invented data. No network."""
import csv
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import alta_ratio_ahead as ra  # noqa: E402
import alta_ratio_fit as rf  # noqa: E402
import app_radar as ar  # noqa: E402

H = dt.timedelta(hours=1)


def test_a_board_reads_the_balloons_at_its_own_ends():
    work = pathlib.Path(tempfile.mkdtemp())
    (work / "raob").mkdir()
    (work / "snotel").mkdir()
    start = dt.datetime(2020, 1, 5, 4)                                           # 4 am MST, 11Z: the balloons of 12Z on the 5th and 00Z on the 6th
    with open(work / "raob/m202001.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("station,validUTC,levelcode,pressure_mb,height_m,tmpc,dwpc,drct,speed_kts,bearing,range_sm".split(","))
        for when, t in (("2020-01-05 00:00:00", 9), ("2020-01-05 12:00:00", -4), ("2020-01-06 00:00:00", -8), ("2020-01-06 12:00:00", 9)):
            for p, z in ((850, 1500), (700, 3000), (500, 5500), (400, 7000), (300, 9000)):
                w.writerow(["KSLC", when, 9, p, z, t, t - 1, 270, 20, "M", "M"])
    with open(work / "snotel/2019.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mst", "PREC", "TOBS"])
        w.writerows([f"{start + k * H:%Y-%m-%d %H:%M}", 10 + .1 * min(k, 4), 20] for k in range(13))
    (work / "stake.csv").write_text("Time (LST),snow,water\n2020-01-04 16,3,.3\n2020-01-05 04,5,.4\n2020-01-05 16,1,.02\n2005-12-05 04,9,.9\n")
    rf.table(work, [work / "stake.csv"], rf.TUNE, "boards.csv")
    b = rf.load(work / "boards.csv")
    assert list(b["start"]) == [start - 12 * H, start] and list(b["winter"]) == [2019, 2019], b["start"]       # too little water, and a set-aside winter, stay out
    assert abs(b["t400"][1] + 6) < 1e-6 and abs(b["u400"][1] - 20 * .514444) < .01 and b["before"][1] == 3 and np.isnan(b["part1"][0])
    assert [round(b[f"part{k}"][1], 2) for k in (1, 2, 3)] == [.4, 0, 0] and 88 < b["h400"][1] < 100 and b["storm"][0] == b["storm"][1]


def invented(bend, n=900, seed=3):
    """Boards whose snow is Utah's ratio times a bend and some scatter."""
    rng = np.random.default_rng(seed)
    b = {"t400": rng.uniform(-22, -2, n), "water": rng.uniform(.1, 1, n), "utah": rng.uniform(8, 18, n), "winter": np.repeat(rf.TUNE[:9], n // 9).astype(float), "storm": np.arange(n) // 4}
    return b | {"snow": b["water"] * b["utah"] * np.interp(b["t400"], (-20, -14.5, -7), bend) * rng.normal(1, .1, n)}


def test_the_fit_finds_a_bend_that_is_there_and_no_gain_where_there_is_none():
    b = invented((.8, 1.2, .9))
    every = np.ones(len(b["snow"]), bool)
    assert np.abs(np.exp(rf.fit(b, [rf.BEND], None, every)) - (.8, 1.2, .9)).max() < .03
    s = {k: rf.by_storm(b, rf.left_out(b, *rf.TRIES[k][1:])) for k in (rf.TRIM, rf.FIRST)}
    g = rf.gain(s[rf.FIRST], s[rf.TRIM])
    assert g[0] > .3 and g[2] > 0 and g[4] == 9, g
    b = invented((.9, .9, .9))
    g = rf.gain(*(rf.by_storm(b, rf.left_out(b, *rf.TRIES[k][1:])) for k in (rf.FIRST, rf.TRIM)))
    assert abs(g[0]) < .03 and g[1] < .01, g


def test_a_storm_needs_its_water_and_the_settling_law_presses_more_on_more():
    b = {"storm": np.array([0, 0, 1]), "snow": np.array([2., 3, 1]), "water": np.array([.2, .2, .1]), "winter": np.array([2004., 2004, 2004])}
    assert rf.by_storm(b, b["snow"] + 1).tolist() == [[5, 7, .4, 2004]]
    q = {"water": np.array([.1, 2.]), "t0": np.array([-5., -5]), "utah": np.array([12., 12])} | {f"part{k}": np.array([np.nan, .5]) for k in (1, 2, 3)}
    light, heavy = rf.settle(q)
    assert .8 < heavy < light < 1


def test_forecast_temperatures_go_to_their_own_board_and_levels_come_from_day_0():
    assert ra.day(dt.datetime(2020, 1, 5, 4)) == ra.day(dt.datetime(2020, 1, 5, 16)) == dt.datetime(2020, 1, 5, 12)       # both boards of a stake day
    work, start = pathlib.Path(tempfile.mkdtemp()), [dt.datetime(2020, 1, 5, 4), dt.datetime(2020, 1, 5, 16)]
    with open(work / "ahead.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "ahead", "hour", *(f"{v}{p}" for v in "tz" for p in ra.LEVEL)])
        w.writerows(["2020-01-05", a, h, *[-h / 2 - a] * 4, 3000, 4200, 5600, 7200] for a in ra.LEADS for h in (0, 12, 24))
    t = ra.crest(work, {"start": start})
    assert t[0].tolist() == [[-3, -3], [-9, -9]] and t[9][1, 0] == -18
    rng, n = np.random.default_rng(5), 600
    b = {"winter": np.repeat([2016., 2017, 2018], 200), "storm": np.arange(n) // 2, "water": rng.uniform(.2, 1, n), "w400": np.full(n, 10.), "w2400": np.full(n, 18.)}
    true = np.column_stack([rng.uniform(-18, -5, n), rng.uniform(-30, -18, n)])
    b |= {"t400": true[:, 0], "snow": .9 * ra.made(b, true)["bent"]}
    r = {x["ahead"]: x for x in ra.compare(b, {0: true, 3: true + 1e-9, 6: rng.permutation(true), 9: true[::-1]})}
    assert r[3]["miss"]["bent"] < .01 and ra.word(r[3]["gain"]) == "BETTER" and abs(r[3]["all"]["bent"] - 1) < 1e-6      # the right temperature: the bend and its level fit exactly
    rows = lambda m3, m6, m9: [{"ahead": a, "gain": (0, .01 * m, 0, 0, 0, .02 * m), "miss": {"flat": 2, "bent": 2 - m}} for a, m in ((3, m3), (6, m6), (9, m9))]  # noqa: E731
    assert [ra.outcome(rows(*m)).split(":")[0] for m in ((1, 0, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1))] == ["STANDS", "FADE", "FADE", "WITHDRAWN"] and "day 3" in ra.outcome(rows(1, -1, 1)) and "day 6" in ra.outcome(rows(1, 1, -1))
    assert r[6]["miss"]["bent"] > 1 and ra.word(r[6]["gain"]) != "BETTER", r[6]                                         # temperatures of other days: no gain left


def test_the_page_uses_the_bend_that_was_frozen_and_the_reads_wait_for_a_review():
    assert rf.MAIN == rf.FIRST
    b = {"t400": np.linspace(-30, 5, 141), "water": np.ones(141), "utah": np.full(141, 12.)}                    # the app's bend is the research one, between the knots too
    assert np.abs(rf.snow(b, [rf.BEND], None, np.log(ar.BEND["CLN"][1])) / 12 - ar.bend("CLN", b["t400"])).max() < 1e-12
    for what in ("final", "chart"):
        r = subprocess.run([sys.executable, str(ROOT / "research/alta_ratio_fit.py"), what, "/nowhere"], capture_output=True, text=True)
        assert r.returncode and "review" in r.stderr, r.stderr


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
