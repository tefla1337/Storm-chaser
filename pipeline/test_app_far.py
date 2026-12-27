"""python3 pipeline/test_app_far.py: the word for the mornings past the end of NBM, with invented ensembles. No network."""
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


def plain(x):
    """A place's word without section 70's details."""
    return {k: x[k] for k in ("word", "of", "to")}


def test_from_the_10th_or_11th_report_to_the_14th():
    fell = np.zeros((2, 360))
    fell[0, 24 * 9 + 11] = 1                                                     # the last hour of the 9th morning
    fell[0, 24 * 9 + 12] = 2                                                     # the first of the 10th
    fell[1, 24 * 10 + 12] = 4                                                    # the first of the 11th
    fell[1, 24 * 14 + 11] = 8                                                    # the last of the 14th
    fell[1, 24 * 14 + 12] = 16                                                   # past it
    assert af.left(fell) == {"10": 7, "11": 6, "12": 4, "13": 4}


def test_the_word_and_its_share():
    assert set(af.USUAL) == set(af.MODELS.values()) and all(set(v) == set(af.MORNING) | set(ar.PLACES) and all(len(x) == 120 and min(x) > 0 for by in v.values() for x in by.values()) for v in af.USUAL.values())
    for times, word in ((1, "about usual"), (1.25, "snowier"), (1.24, "about usual"), (.75, "quieter"), (.76, "about usual")):
        got = af.words(RUN_ID, usual(times + 1e-9 * (times > 1)))
        assert set(got) == set(af.MORNING) | set(ar.PLACES) and list(got["STORM"]) == ["2027-01-03", "2027-01-04"] and all(plain(x) == {"word": word, "of": times, "to": "2027-01-07"} for by in got.values() for x in by.values()), (times, got)
    both = {"European": usual(1.6)["European"], "American": usual(.8)["American"]}
    assert plain(af.words(RUN_ID, both)["SMASS"]["2027-01-03"]) == {"word": "about usual", "of": 1.2, "to": "2027-01-07"}                    # the two weigh alike


def test_the_details():
    got = af.words(RUN_ID, usual(.7))
    assert got["STORM"]["2027-01-04"] == {"word": "quieter", "of": .7, "to": "2027-01-07", "much": False, "usual": 9, "range": [0, 7], "held": 8, "big": 2, "any": 4}            # by hand: 4 mornings at 2.27" are 9.08"; 0 to .79 of it; .425 x .47 = .20
    assert got["STORM"]["2027-01-03"] | {"usual": 11, "range": [0, 9], "held": 7, "big": 2, "any": 5} == got["STORM"]["2027-01-03"]                                           # 11.35"; 0 to .76; .49 x .51 = .25, which is 2 in 10
    assert set(got["CLN"]["2027-01-04"]) == {"word", "of", "to"}                                                                                                             # Alta and Jackson were not in that test
    assert [af.words(RUN_ID, usual(x))["CO070"]["2027-01-04"]["much"] for x in (.5, .51, 1.6)] == [True, False, False]
    for more, lean in ((1, None), (1.3, ["2027-01-04", "2027-01-05"]), (.7, ["2027-01-06", "2027-01-07"])):
        by = usual()
        for v in by.values():                                                    # the 11th and 12th morning at `more` times their usual, the 13th and 14th at what is left of 2
            x = v["STORM"]
            x["11"], x["13"] = more * (x["11"] - x["13"]) + (2 - more) * x["13"], (2 - more) * x["13"]
        assert af.words(RUN_ID, by)["STORM"]["2027-01-04"].get("lean") == lean, more
    old = {n: {c: {m: x for m, x in v.items() if m in ("10", "11")} for c, v in p.items()} for n, p in usual().items()}
    assert "lean" not in af.words(RUN_ID, old)["STORM"]["2027-01-04"] and af.words(RUN_ID, old)["STORM"]["2027-01-04"]["any"] == 4
    assert all("range" in x for d in ("2026-11-24", "2027-03-23") for x in af.words(d + "T00:00Z", usual())["SMASS"].values())                                               # both ends of the season


def test_they_are_the_tested_details():
    import far_detail as fd
    assert (fd.MUCH["quieter"], fd.LEAN) == (af.MUCH, af.LEAN) and [(str(a[0]), a[1] + 1, b[0], b[-1]) for a, b in fd.SPANS.values()] == [(m, int(m) + 2, int(m) + 2, af.LAST) for m in af.DETAIL["from"]]
    assert set(af.DETAIL["usual"]) == set(fd.HOME) and all(len(v) == 13 for v in af.DETAIL["usual"].values()) and all(set(x["any"]) == set(fd.HOME) and all(set(x[k]) == set(fd.WORDS) for k in ("step", "half", "held")) for x in af.DETAIL["from"].values())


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


def radar(times=1., runs=(RUN_ID,), day=30):
    """radar.json with these runs, every member at `times` what its ensemble usually shows on Dec 24, all of mornings 11 to 14 in the 12th's third quarter, the 10th's in its last; and 9" before and 7" after, which must not count."""
    def member(name, c):
        ten, rest = (af.USUAL[name][c][m][day] * times * ar.WATER[c][name] * 10 for m in ("10", "11"))
        fell = np.zeros(61)
        fell[38], fell[42], fell[48], fell[59] = 90, ten - rest, rest, 70                                          # hour 228 ends the 9th morning, 252 the 10th, 276 to 300 is the 12th, 348 ends the 14th
        return fell.cumsum().tolist()
    return {"raised": ar.WATER, "runs": {n: {r: {c: [member(n, c)] * ar.MEMBERS[n] for c in ar.PLACES} for r in runs} for n in af.MODELS.values()}}


def test_alta_and_jackson_from_the_chart():
    with tempfile.TemporaryDirectory() as t:
        site = pathlib.Path(t)
        (site / "data").mkdir()
        put = lambda j: (site / "data" / "radar.json").write_text(json.dumps(j))  # noqa: E731
        for times, word in ((1, "about usual"), (1.3, "snowier"), (.7, "quieter")):
            put(radar(times))
            run, by = af.chart(site, NOW)
            assert run == RUN_ID and af.words(run, by) == {c: {d: {"word": word, "of": times, "to": "2027-01-07"} for d in ("2027-01-03", "2027-01-04")} for c in ar.PLACES}, (times, af.words(run, by))
        twice = radar(1)
        for c in ar.PLACES:                                                                                         # another water factor moves the inches, not the word
            twice["raised"] = twice["raised"] | {c: {n: 2 * v for n, v in ar.WATER[c].items()}}
            for n in af.MODELS.values():
                twice["runs"][n][RUN_ID][c] = [[2 * x for x in m] for m in twice["runs"][n][RUN_ID][c]]
        put(twice)
        assert af.words(*af.chart(site, NOW))["CLN"]["2027-01-03"]["of"] == 1
        noon, next_day = "2026-12-24T12:00Z", "2026-12-25T00:00Z"
        put(radar(1, (RUN_ID, noon)))
        assert af.chart(site, NOW + dt.timedelta(hours=12))[0] == RUN_ID                                            # a 12z run gets no word
        j = radar(1, (RUN_ID, next_day))
        del j["runs"]["American"][next_day]
        put(j)
        assert af.chart(site, NOW + dt.timedelta(days=1))[0] == RUN_ID                                              # nor a run one ensemble has alone
        assert af.chart(site, RUN + dt.timedelta(days=2, hours=1)) == (None, {})                                    # nor one over two days old
    assert ar.TRIM == {"CLN": .9, "JHRV": 1}, "far_usual.json was made with this much off: make Alta's and Jackson's usual again (research/far_utah_wyoming.py usual)"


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
        assert len(bad) == 1 and bad[0].startswith("Alta and Jackson, from radar.json: ") and j["chart"] is None     # no chart: said, and Colorado goes on
        (site / "data" / "radar.json").write_text(json.dumps(radar(1.3)))
        bad, j, ask = run_far(site, {eu: RUN - dt.timedelta(hours=6), us: RUN - dt.timedelta(hours=6)})
        assert not bad and ask == [] and j["run"] is None and j["chart"] == RUN_ID and set(j["places"]) == set(ar.PLACES)     # Alta and Jackson don't wait for Colorado's reads
        bad, j, ask = run_far(site, {eu: RUN, us: RUN - dt.timedelta(hours=6)})
        assert not bad and ask == [] and j["run"] is None and set(j["places"]) == set(ar.PLACES)                               # one ensemble alone says nothing; an 18z is never read
        bad, j, ask = run_far(site, {eu: RUN + dt.timedelta(hours=6), us: RUN})
        assert not bad and set(ask) == {us} and j["run"] == RUN_ID and j["last"] == "2027-01-07" and j["places"]["STORM"]["2027-01-03"]["word"] in ("snowier", "about usual", "quieter") and j["places"]["CLN"]["2027-01-03"]["word"] == "snowier"
        assert run_far(site, {eu: RUN, us: RUN})[2] == []                                                            # held: nothing is asked again
        was, ar.newest = ar.newest, lambda model: (_ for _ in ()).throw(SystemExit(json.loads((site / "data" / "far-words.json").read_text())["made"]))
        try:
            af.far(site, NOW + dt.timedelta(minutes=30))
            raise AssertionError("the read should have been cut off")
        except SystemExit as e:
            assert str(e) == am.iso(NOW + dt.timedelta(minutes=30))                                                  # cut off in its reads, it has already written what was at hand
        finally:
            ar.newest = was
        bad, j, _ = run_far(site, {eu: next_day, us: next_day}, fail=(us,), now=next_day + dt.timedelta(hours=9))
        assert len(bad) == 1 and bad[0].startswith("American: ") and j["run"] == RUN_ID                              # the last run both have
        bad, j, _ = run_far(site, {eu: RUN, us: RUN}, now=RUN + dt.timedelta(days=2, hours=1))
        assert j["run"] is None and j["places"] == {} and j["last"] is None                                          # and none when that is over two days old


if __name__ == "__main__":
    for name, t in list(globals().items()):
        if name.startswith("test_"):
            t()
            print("ok", name)
