"""python3 pipeline/test_app_later.py: Colorado's mornings past the end of NBM, with invented ensembles. No network."""
import datetime as dt
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_later as al  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

RUN = dt.datetime(2026, 12, 24, 0, tzinfo=am.UTC)
NOW = RUN + dt.timedelta(hours=12)


def answer(run, members=51, wet=(300, 324)):
    """An ensemble's hours from the day before the run: every member dry but for `wet`, run hours in which half of them get 1 mm an hour (as test_app_radar.py's)."""
    zero, n = run.replace(hour=0) - dt.timedelta(days=1), 408
    got = {"time": [f"{zero + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(n)], "precipitation": np.zeros((members, n))}
    got["precipitation"][: members // 2, 24 + run.hour + wet[0] + 1:24 + run.hour + wet[1] + 1] = 1
    for p, t, z in ((700, -8, 3050), (600, -15, 4250), (500, -25, 5600), (400, -36, 7200)):
        got |= {f"temperature_{p}hPa": np.full((members, n), float(t)), f"wind_speed_{p}hPa": np.full((members, n), 10.0), f"geopotential_height_{p}hPa": np.full((members, n), float(z))}
    return got


def test_a_morning_is_the_24_hours_to_5_am():
    fell = np.zeros((2, 360))
    fell[0, 24 * 9 + 12] = 1                                                     # the hour after the 9th morning's report closes: the 10th's first
    fell[1, 24 * 10 + 11] = 2                                                    # the 10th's last
    got = al.mornings(fell, RUN)
    assert len(got) == 13 and got[10 - 2] == [10, 20] and sum(map(sum, got)) == 30
    noon = np.zeros((1, 360))
    noon[0, 24 * 9] = 1                                                          # a 12z run: morning 10 opens 9 whole days in
    got = al.mornings(noon, RUN + dt.timedelta(hours=12))
    assert got[10 - 2] == [10] and sum(map(sum, got)) == 10


def test_the_snow_is_the_tested_factor_times_utahs_ratio_and_nothing_else():
    plain, wet = ar.snow(answer(run=RUN), RUN, "STORM", "European", 1)
    more, water = ar.snow(answer(run=RUN), RUN, "STORM", "European", 1.32)
    assert np.allclose(more, plain * 1.32) and np.allclose(water, wet * 1.32)
    ratio = plain[0].sum() / wet[0].sum()
    ground = am.STAKE["STORM"] * .3048
    at = lambda h: np.interp(h, (3050, 4250, 5600, 7200), (265.15, 258.15, 248.15, 237.15))  # noqa: E731
    assert abs(ratio - (am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at(ground + 400), at(ground + 2400), 10, 10))))) < .01      # no trim, no bend
    assert np.allclose(ar.snow(answer(run=RUN), RUN, "CLN", "European")[0], ar.snow(answer(run=RUN), RUN, "CLN", "European", ar.WATER["CLN"]["European"])[0])    # Alta is as it was


def test_each_ensemble_weighs_the_same():
    held = {"European": {"2026-12-24T00:00Z": {c: [[0] * 41 + [100] * 10] * 13 for c in al.FACTOR}}, "American": {"2026-12-24T00:00Z": {c: [[20] * 31] * 13 for c in al.FACTOR}, "2026-12-24T12:00Z": {}}}
    run, got = al.days(held)
    assert run == "2026-12-24T00:00Z" and set(got) == set(al.FACTOR) and not set(got) & set(al.OUT)      # the newest run both have
    d = got["STORM"]
    assert list(d)[0] == "2026-12-26" and list(d)[-1] == "2027-01-07" and len(d) == 13
    assert d["2027-01-07"] == {"v": round((100 * 10 / 51 / 10 + 2) / 2, 2), "lo": 0, "hi": 2}              # 10 of 51 members at 10" are just under a tenth of the whole
    assert al.days({"European": held["European"]}) == (None, {})


def test_the_range_is_the_charts():
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
    import chart_level as cl
    rng = np.random.default_rng(3)
    for _ in range(20):
        sets = [rng.integers(0, 90, n).tolist() for n in (51, 31)]
        assert np.allclose(al.ends(sets), [x / 10 for x in cl.quantiles([np.array(s) for s in sets], (.1, .9))])


def run_later(site, newest, fail=()):
    ask = []

    def read(model, place):
        ask.append(model)
        if model in fail:
            raise OSError("down")
        return answer(run=newest[model], members=ar.MEMBERS[al.MODELS[model]], wet=(300, 324))
    was, ar.newest, ar.read = (ar.newest, ar.read), newest.get, read
    try:
        bad = al.later(site, NOW)
    finally:
        ar.newest, ar.read = was
    return bad, json.loads((site / "data" / "later.json").read_text()), ask


def test_what_it_keeps():
    eu, us = al.MODELS
    with tempfile.TemporaryDirectory() as t:
        site = pathlib.Path(t)
        (site / "data").mkdir()
        bad, j, ask = run_later(site, {eu: RUN, us: RUN})
        assert not bad and j["run"] == "2026-12-24T00:00Z" and len(ask) == 2 * len(al.FACTOR) and j["out"] == ["CABTP"]
        assert j["places"]["STORM"]["2027-01-06"]["v"] > 0 and j["places"]["STORM"]["2027-01-03"]["v"] == 0          # rain hours 300 to 324 end on the 13th morning's report
        assert run_later(site, {eu: RUN, us: RUN})[2] == []                                                          # held: nothing is asked again
        later = RUN + dt.timedelta(hours=12)
        bad, j, _ = run_later(site, {eu: later, us: later}, fail=(us,))
        assert len(bad) == 1 and bad[0].startswith("American: ") and j["run"] == "2026-12-24T00:00Z" and list(j["held"]["European"]) == ["2026-12-24T12:00Z", "2026-12-24T00:00Z"]
        bad, j, ask = run_later(site, {eu: RUN + dt.timedelta(hours=6), us: later})
        assert not bad and set(ask) == {us} and j["run"] == "2026-12-24T12:00Z"                                      # an 06z is never read
        f = site / "data" / "later.json"
        f.write_text(json.dumps(j | {"factor": {}}))
        assert len(run_later(site, {eu: later, us: later})[2]) == 2 * len(al.FACTOR)                                 # a new factor starts over


if __name__ == "__main__":
    for name, t in list(globals().items()):
        if name.startswith("test_"):
            t()
            print("ok", name)
