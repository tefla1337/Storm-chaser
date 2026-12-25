"""python3 pipeline/test_alta_trim.py: research/alta_trim.py's days, storms and verdict, on invented data. No network."""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import alta_trim as tr  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

H = (3050, 4250, 5600, 7200)


def hours(first, n, temp, rain):
    """n hourly rows from `first`; temp(i) shifts the whole column, rain(i) is the water stamped at hour i."""
    out = []
    for i in range(n):
        r = {"time": f"{first + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}", "precipitation": str(rain(i))}
        for p, t, z in zip(ar.LEVELS, (-8, -15, -25, -36), H):
            r |= {f"temperature_{p}hPa": str(t + temp(i)), f"wind_speed_{p}hPa": "10", f"geopotential_height_{p}hPa": str(z)}
        out.append(r)
    return out


def test_the_formula_is_the_charts():
    n = 408
    got = {"time": [f"{dt.datetime(2026, 12, 24) + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(n)], "precipitation": np.ones((31, n))}
    for p, t, z in zip(ar.LEVELS, (-8, -15, -25, -36), H):
        got |= {f"temperature_{p}hPa": np.full((31, n), float(t)), f"wind_speed_{p}hPa": np.full((31, n), 10.0), f"geopotential_height_{p}hPa": np.full((31, n), float(z))}
    s, w = ar.snow(got, dt.datetime(2026, 12, 24, tzinfo=am.UTC), "CLN", "American")
    col = lambda v: np.array(v, dtype=float)[:, None]  # noqa: E731
    mine = tr.formula(col((-8, -15, -25, -36)), col((10,) * 4), col(H))[0]
    chart = s[0].sum() / w[0].sum() / getattr(ar, "TRIM", {}).get("CLN", 1)
    assert abs(chart - mine) < 1e-9 and 10 < mine < 20


def test_a_stake_day_is_4_am_to_4_am():
    # warm until 11Z on the 2nd, cold after; the hour stamped 11Z still belongs to day 1, the one stamped 12Z to day 2
    first = dt.datetime(2024, 1, 1)
    r = tr.day_ratios(hours(first, 96, lambda i: 0 if i <= 35 else -8, lambda i: 1))
    assert sorted(r) == [dt.date(2024, 1, 1), dt.date(2024, 1, 2), dt.date(2024, 1, 3)], sorted(r)
    assert r[dt.date(2024, 1, 2)] == r[dt.date(2024, 1, 3)] > r[dt.date(2024, 1, 1)] + 3
    # all of a day's water in its one cold hour: the cold ratio, not the day's average
    r = tr.day_ratios(hours(first, 48, lambda i: -8 if i == 20 else 0, lambda i: 5 if i == 20 else 0))
    warm = tr.day_ratios(hours(first, 48, lambda i: 0, lambda i: 0))
    assert r[dt.date(2024, 1, 1)] > warm[dt.date(2024, 1, 1)] + 3


def test_storms():
    d = lambda k: dt.date(2023, 11, 1) + dt.timedelta(days=k)  # noqa: E731
    fell = {d(k): (12 * w, w, None) for k, w in enumerate((0, .2, .5, .05, .2, 0, .4, 0, .4))}
    ratio = {d(k): 10.0 for k in range(9) if k != 8}
    got = tr.storms(ratio, fell, 2023)       # .2 alone is too small, and the last has no weather
    assert [[x[0] for x in s] for s in got] == [[d(1), d(2)], [d(6)]], got
    assert np.allclose(tr.table(got), [[8.4, .7, 7], [4.8, .4, 4]])


def invented(true, seed, noise=.3, n=25, by_winter=0):
    rng = np.random.default_rng(seed)
    out = {}
    for y in tr.WINTERS:
        w, f = rng.gamma(1.5, .8, n) + .3, rng.normal(13.5, 2, n)
        out[y] = np.stack([w * f * true * (1 + rng.normal(0, by_winter)) * np.exp(rng.normal(-noise ** 2 / 2, noise, n)), w, w * f], 1)
    return out


def test_verdict():
    assert tr.verdict(invented(.85, 1, .05))[0] == "CHANGED"
    word, c, *_, why = tr.verdict(invented(1, 1, .05))
    assert word == "CLOSED" and "under 5%" in why and abs(c - 1) < .05
    by = invented(.85, 2, .05)
    for y in (2024, 2025):
        by[y][:, 0] *= 1.25                  # the two new winters lean the other way
    assert "a group of winters leans the other way" in tr.verdict(by)[-1]


def test_the_balloon_can_only_stop_a_change():
    by = invented(.85, 1, .05)
    assert tr.verdict(by, by)[0] == "CHANGED"
    other = {y: t * (1, 1, .8) for y, t in by.items()}      # the balloons' formula makes less snow than the stake got
    word, *_, why = tr.verdict(by, other)
    assert word == "CLOSED" and why == ["with balloon weather it leans the other way"], why


def test_score_waits_for_review():
    p = subprocess.run([sys.executable, str(ROOT / "research/alta_trim.py"), "score", ".", "."], capture_output=True, text=True)
    assert p.returncode and "--reviewed" in p.stderr


if __name__ == "__main__":
    if sys.argv[1:] == ["tries"]:            # how often the rules say CHANGED in invented winters
        for noise, bw in ((.25, .03), (.35, .06)):
            for true in (1, .95, .92, .9, .85):
                print(noise, bw, true, np.mean([tr.verdict(invented(true, s, noise, by_winter=bw))[0] == "CHANGED" for s in range(100)]))
        sys.exit()
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
