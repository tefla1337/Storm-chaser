"""python3 pipeline/test_app_far.py: the word for Colorado's mornings past the end of NBM, with invented ensembles. No network."""
import datetime as dt
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / "research")]
import app_far as af  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

RUN = dt.datetime(2026, 12, 24, 0, tzinfo=am.UTC)
NOW = RUN + dt.timedelta(hours=9)
RUN_ID = "2026-12-24T00:00Z"


def answer(run, members=51, wet=(300, 324)):
    """An ensemble's hours from the day before the run: every member dry but for `wet`, run hours in which half of them get 1 mm an hour (as test_app_radar.py's)."""
    zero, n = run.replace(hour=0) - dt.timedelta(days=1), 408
    got = {"time": [f"{zero + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(n)], "precipitation": np.zeros((members, n))}
    got["precipitation"][: members // 2, 24 + run.hour + wet[0] + 1:24 + run.hour + wet[1] + 1] = 1
    for p, t, z in ((700, -8, 3050), (600, -15, 4250), (500, -25, 5600), (400, -36, 7200)):
        got |= {f"temperature_{p}hPa": np.full((members, n), float(t)), f"wind_speed_{p}hPa": np.full((members, n), 10.0), f"geopotential_height_{p}hPa": np.full((members, n), float(z))}
    return got


def usual(times=1., day=30):
    """What both ensembles usually show on Dec 24 (30 days after Nov 24), at `times`."""
    return {n: {c: {m: v[day] * times for m, v in by.items()} for c, by in places.items()} for n, places in af.USUAL.items()}


def test_from_the_10th_or_11th_report_to_the_14th():
    fell = np.zeros((2, 360))
    fell[0, 24 * 9 + 11] = 1                                                     # the last hour of the 9th morning
    fell[0, 24 * 9 + 12] = 2                                                     # the first of the 10th
    fell[1, 24 * 10 + 12] = 4                                                    # the first of the 11th
    fell[1, 24 * 14 + 11] = 8                                                    # the last of the 14th
    fell[1, 24 * 14 + 12] = 16                                                   # past it
    assert af.left(fell) == {"10": 7, "11": 6}


def test_the_word_and_its_share():
    assert set(af.USUAL) == set(af.MODELS.values()) and all(set(v) == set(af.MORNING) and all(len(x) == 120 and min(x) > 0 for by in v.values() for x in by.values()) for v in af.USUAL.values())
    for times, word in ((1, "about usual"), (1.25, "snowier"), (1.24, "about usual"), (.75, "quieter"), (.76, "about usual")):
        got = af.words(RUN_ID, usual(times + 1e-9 * (times > 1)))
        assert set(got) == set(af.MORNING) and list(got["STORM"]) == ["2027-01-03", "2027-01-04"] and all(x == {"word": word, "of": times} for by in got.values() for x in by.values()), (times, got)
    both = {"European": usual(1.6)["European"], "American": usual(.8)["American"]}
    assert af.words(RUN_ID, both)["SMASS"]["2027-01-03"] == {"word": "about usual", "of": 1.2}                    # the two weigh alike


def test_no_word_outside_the_tested_dates():
    assert af.words("2026-11-23T00:00Z", usual()) == {} and af.words("2027-03-24T00:00Z", usual()) == {} and af.words("2026-08-01T00:00Z", usual()) == {}
    assert af.words("2026-11-24T00:00Z", usual(day=0))["STORM"]["2026-12-04"]["of"] == 1 and af.words("2027-03-23T00:00Z", usual(day=119))["STORM"]["2027-04-02"]["of"] == 1


def test_it_is_the_tested_word():
    import far_words as fw
    assert (fw.SNOWIER, fw.QUIETER, tuple(fw.FAR)) == (af.SNOWIER, af.QUIETER, tuple(range(10, 15))) and set(fw.HOME) == set(af.MORNING)
    assert all(af.word(x) == fw.word(x) for x in (0, .75, .7501, 1, 1.2499, 1.25, 3))
    plain, water = ar.snow(answer(RUN), RUN, "STORM", "European", 1)
    ground = am.STAKE["STORM"] * .3048
    at = lambda h: np.interp(h, (3050, 4250, 5600, 7200), (265.15, 258.15, 248.15, 237.15))  # noqa: E731
    assert abs(plain[0].sum() / water[0].sum() - (am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at(ground + 400), at(ground + 2400), 10, 10))))) < .01     # Utah's ratio, no trim and no bend
    assert abs(water[0].sum() - 24 / 25.4) < 1e-6                                                                                                                # and no factor
    assert np.allclose(ar.snow(answer(RUN), RUN, "CLN", "European")[0], ar.snow(answer(RUN), RUN, "CLN", "European", ar.WATER["CLN"]["European"])[0])             # Alta is as it was


def run_far(site, newest, fail=(), now=NOW):
    ask = []

    def read(model, place):
        ask.append(model)
        if model in fail:
            raise OSError("down")
        return answer(newest[model], ar.MEMBERS[af.MODELS[model]])
    was, ar.newest, ar.read = (ar.newest, ar.read), newest.get, read
    try:
        bad = af.far(site, now)
    finally:
        ar.newest, ar.read = was
    return bad, json.loads((site / "data" / "far-words.json").read_text()), ask


def test_what_it_keeps():
    eu, us = af.MODELS
    next_day = RUN + dt.timedelta(days=1)
    with tempfile.TemporaryDirectory() as t:
        site = pathlib.Path(t)
        (site / "data").mkdir()
        bad, j, ask = run_far(site, {eu: RUN, us: RUN - dt.timedelta(hours=6)})
        assert not bad and set(ask) == {eu} and j["run"] is None and j["places"] == {}                               # one ensemble alone says nothing; an 18z is never read
        bad, j, ask = run_far(site, {eu: RUN + dt.timedelta(hours=6), us: RUN})
        assert not bad and set(ask) == {us} and j["run"] == RUN_ID and j["last"] == "2027-01-07" and j["places"]["STORM"]["2027-01-03"]["word"] in ("snowier", "about usual", "quieter")
        assert run_far(site, {eu: RUN, us: RUN})[2] == []                                                            # held: nothing is asked again
        bad, j, _ = run_far(site, {eu: next_day, us: next_day}, fail=(us,), now=next_day + dt.timedelta(hours=9))
        assert len(bad) == 1 and bad[0].startswith("American: ") and j["run"] == RUN_ID                              # the last run both have
        bad, j, _ = run_far(site, {eu: RUN, us: RUN}, now=RUN + dt.timedelta(days=2, hours=1))
        assert j["run"] is None and j["places"] == {} and j["last"] is None                                          # and none when that is over two days old


if __name__ == "__main__":
    for name, t in list(globals().items()):
        if name.startswith("test_"):
            t()
            print("ok", name)
