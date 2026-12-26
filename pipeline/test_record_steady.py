"""Tests for research/record_steady.py (research/PLAN.md section 49), on invented winters only."""
import datetime as dt
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import record_steady as rs  # noqa: E402

RNG = np.random.default_rng(1)


def daily(by, key="water"):
    """A record whose every ski day in season y holds by[y]."""
    return {d: {key: v} for y, v in by.items() for d in rs.bc.ski_days(y)}


def test_step_is_found_where_it_was_planted():
    x = RNG.normal(0, 0.05, 40)
    x[10:25] -= 0.3
    a, b, size, p = rs.stretch(x, 1000)
    assert abs(a - 10) <= 1 and abs(b - 25) <= 1 and abs(size + 0.3) < 0.05 and p < 0.01


def test_nothing_planted_is_seldom_called():
    ps = [rs.stretch(RNG.normal(0, 0.1, 30), 500, seed=i)[3] for i in range(60)]
    assert sum(p < 0.05 for p in ps) <= 9


def test_beside_takes_out_each_neighbors_own_level():
    own = {y: 2.0 for y in range(2000, 2020)}
    ys, x, each = rs.beside(own, [{y: k for y in own} for k in (1.0, 4.0, 9.0)])
    assert len(ys) == 20 and np.allclose(x, 0) and np.allclose(each, 0)


def test_a_neighbors_own_fault_does_not_pass_as_the_records():
    own = {y: 2.0 * math.exp(RNG.normal(0, 0.03)) for y in range(1980, 2020)}
    near = [{y: math.exp(RNG.normal(0, 0.05)) * (0.6 if k == 0 and y < 1995 else 1) for y in own} for k in range(5)]
    _, x, each = rs.beside(own, near)
    assert rs.judge(x, each)[2] != "off"


def test_off_and_today_level():
    x = RNG.normal(0, 0.04, 40)
    x[:15] -= 0.4
    steps, power, label = rs.judge(x, np.stack([x + RNG.normal(0, 0.03, 40) for _ in range(6)]))
    assert label == "off" and power > 0.8
    up = rs.today(steps, 40)
    assert abs(up[0] - 0.4) < 0.06 and up[-1] == 0          # the old winters are raised, the newest stand


def test_today_level_when_the_newest_winters_are_the_odd_ones():
    assert np.allclose(rs.today([(30, 40, 0.2, 0.001, 1.0, "off")], 40), [0.2] * 30 + [0] * 10)


def test_levelling_moves_the_rare_mark():
    days, r = {}, np.random.default_rng(3)
    for y in range(1990, 2020):
        for d in rs.bc.ski_days(y):
            days[d] = {"water": float(r.exponential(0.2)) * (0.6 if y < 2005 else 1)}
    rows = rs.moved(days, "water", 0.2, rs.scaled(days, "water", {y: 1 / 0.6 for y in range(1990, 2005)}))
    assert all(b["cuts"][1] > a["cuts"][1] and m for _, a, b, _, _, _, m in rows)
    same = rs.moved(days, "water", 0.2, rs.scaled(days, "water", {}))
    assert all(abs(dr) < 1e-9 and abs(db) < 1e-9 and not m for *_, dr, db, m in same)


def test_a_winter_with_gaps_is_not_counted():
    d = daily({2000: 1.0, 2001: 1.0})
    for day in rs.bc.ski_days(2001)[:30]:
        del d[day]
    assert list(rs.winters(d, "water")) == [2000]


def test_a_winter_with_too_few_neighbors_takes_the_nearest_correction():
    days = daily({y: 1.0 for y in range(1978, 1983)})
    assert rs.every(days, {1980: 1.3, 1981: 1.0, 1982: 1.0})[1978] == 1.3


def resort(tmp, odd):
    """Six invented winters at one resort and five gauges; `odd` multiplies the resort's reports in those seasons."""
    r = np.random.default_rng(5)
    keys = ["766:UT:SNTL", *"abcde"]
    src = {"stations": {k: {"elevation": 9000} for k in [*keys, *rs.RESORTS.values()]}, "dist": {t: {k: i for i, k in enumerate(keys)} for t in rs.RESORTS.values()}, "days": {k: {} for k in keys}}
    with open(tmp / "resort_daily_snow.csv", "w") as f:
        f.write("resort,date,snow_in,estimated\n")
        for y in range(2020, 2026):
            for d in rs.bc.ski_days(y):
                q = float(r.exponential(1.0)) * (r.random() < 0.5) * 4
                f.write(f"Alta,{d},{round(q * odd.get(y, 1))},no\n")
                for k in keys:
                    g = q * r.uniform(0.9, 1.1)
                    src["days"][k][d] = {"gain": g / 2, "water": g / 12}
    out = []
    rs.resorts(src, tmp, out.append)
    return "\n".join(x for x in out if "Alta" in x or "levelled" in x or "beside" in x)


def test_resorts(tmp_path=None):
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        assert "OFF" not in resort(t, {}) and "day shift 0" in resort(t, {})
        one = resort(t, {2022: 1.6})
        assert one.count("OFF") == 1 and ("2022-23: 1.59" in one or "2022-23: 1.6" in one) and "MATTERS" in one
        half = resort(t, {2023: 1.6, 2024: 1.6, 2025: 1.6})
        up = [float(x.split("rare cut ")[1].split(";")[0].split(" -> ")[1]) / float(x.split("rare cut ")[1].split(" ->")[0]) for x in half.splitlines() if "levelled" in x]
        assert half.count("OFF") >= 3 and all(u >= 1 for u in up)          # the older half is raised to the newest winters' level


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
