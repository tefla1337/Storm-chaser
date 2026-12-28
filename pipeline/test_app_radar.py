"""python3 pipeline/test_app_radar.py: the storm radar's arithmetic and what it keeps. No network."""
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

RUN = dt.datetime(2026, 12, 24, 12, tzinfo=am.UTC)
N = 408
ROOT = pathlib.Path(__file__).resolve().parents[1]


def answer(run=RUN, members=51, wet=(300, 324)):
    """An ensemble's hours from 00z of the run's day: every member dry but for `wet`, run hours in which half of them get 1 mm an hour."""
    zero = run.replace(hour=0) - dt.timedelta(days=1)
    got = {"time": [f"{zero + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(N)], "precipitation": np.zeros((members, N))}
    got["precipitation"][: members // 2, 24 + run.hour + wet[0] + 1:24 + run.hour + wet[1] + 1] = 1
    for p, t, z in ((700, -8, 3050), (600, -15, 4250), (500, -25, 5600), (400, -36, 7200)):
        got |= {f"temperature_{p}hPa": np.full((members, N), float(t)), f"wind_speed_{p}hPa": np.full((members, N), 10.0), f"geopotential_height_{p}hPa": np.full((members, N), float(z))}
    return got


def test_a_members_snow_adds_up_at_the_right_hours():
    fell, rain = ar.snow(answer(), RUN, "CLN", "European")
    ground = am.STAKE["CLN"] * .3048
    at = lambda v, h: np.interp(h, (3050, 4250, 5600, 7200), v)
    ratio = am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at((265.15, 258.15, 248.15, 237.15), ground + 400), at((265.15, 258.15, 248.15, 237.15), ground + 2400), 10, 10)))
    base = 24 / 25.4 * ar.WATER["CLN"]["European"] * ratio
    want = base * .9                                                             # 10% off at Alta, days ahead
    cold = lambda wet: {k: v - 5 if k.startswith("temperature") else v for k, v in answer(wet=wet).items()}  # noqa: E731
    near, far = (ar.snow(cold(w), RUN, "CLN", "European")[0][0].sum() for w in ((60, 84), (84, 108)))      # its bend and level to hour 84, the hour stamped 84 too
    bent = np.exp(np.interp(at((-13, -20, -30, -41), ground + 400), (-20, -14.5, -7), np.log((.845, 1.192, .847)))) * .94
    assert abs(near / far - bent / .9) < 1e-9 and bent > 1.1, (near / far, bent)
    assert abs(ar.snow(answer(wet=(84, 108)), RUN, "CLN", "European")[0][0].sum() - want) < 1e-6
    assert abs(fell[0].sum() - want) < 1e-6 and fell[-1].sum() == 0, (fell[0].sum(), want)
    got = ar.reduce(fell)
    # it falls in run hours 300 to 324: nothing by step 50, half by step 52, all by step 54
    assert want > 18 and len(got) == 51 and all(len(m) == 61 for m in got) and not any(got[-1])
    # its water, before Utah's ratio: 24 mm raised to the stake
    assert abs(rain[0].sum() - 24 / 25.4 * ar.WATER["CLN"]["European"]) < 1e-6 and rain.shape == fell.shape
    # Jackson keeps the formula as it is
    fell, rain = ar.snow(answer(), RUN, "JHRV", "European")
    ground = am.STAKE["JHRV"] * .3048
    ratio = am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at((265.15, 258.15, 248.15, 237.15), ground + 400), at((265.15, 258.15, 248.15, 237.15), ground + 2400), 10, 10)))
    assert abs(fell[0].sum() / rain[0].sum() - ratio) < 1e-6
    assert (got[0][50], got[0][52], got[0][54], got[0][60]) == (0, round(want * 5), round(want * 10), round(want * 10))


def test_the_temperature_kept_is_the_waters():
    got = answer(wet=(300, 324))
    ground = am.STAKE["CLN"] * .3048
    crest = float(np.interp(ground + 400, (3050, 4250), (-8, -15)))
    fell, rain, c = ar.made(got, RUN, "CLN", "European")
    assert c.shape == rain.shape and np.allclose(c, crest) and [np.array_equal(a, b) for a, b in zip((fell, rain), ar.snow(got, RUN, "CLN", "European"))] == [True, True]
    assert ar.mild(c, rain) == [round(10 * crest)] * 60, "a dry step has the members' plain average"
    got["temperature_700hPa"][:25] += 4                                                    # the wet members are the mild ones
    got["temperature_600hPa"][:25] += 4
    fell, rain, c = ar.made(got, RUN, "CLN", "European")
    out = ar.mild(c, rain)
    assert len(out) == 60 and set(out[50:54]) == {round(10 * (crest + 4))} and set(out[:50] + out[54:]) == {round(10 * (crest + 4 * 25 / 51))}, out
    c, w = np.array([[-10.] * 6, [-4.] * 6]), np.array([[.1] * 6, [.2] * 3 + [0.] * 3])     # 0.6" at -10, 0.6" at -4
    assert ar.mild(c, w) == [-70]
    w = np.array([[.1, -.3, 0, 0, 0, 0], [.2, 0, 0, 0, 0, 0]])                              # hours a hair under nothing all but cancel the wet ones
    assert 0 < w.sum() < 1e-15 and ar.mild(np.array([[-10.] * 6, [-4.] * 6]), w) == [-60]
    assert ar.mild(np.array([[-10.] * 6, [-4.] * 6]), np.minimum(w, 0)) == [-70]            # and alone they are a dry step


def test_a_run_with_a_gap_is_refused():
    for harm in ("member", "hour"):
        got = answer(members=50) if harm == "member" else answer()
        if harm == "hour":
            got["temperature_700hPa"][3, 300:310] = np.nan
        try:
            ar.snow(got, RUN, "CLN", "European")
        except ValueError:
            continue
        raise AssertionError(harm)


def test_runs_are_kept_and_one_ensemble_down_leaves_the_rest():
    was = ar.newest, ar.read
    asked, now, run = [], RUN + dt.timedelta(hours=9), {"t": RUN}
    names = {k: ar.MEMBERS[n] for k, n in ar.MODELS.items()}

    def read(model, place):
        asked.append(model)
        if model == "ncep_gefs05" and down:
            raise OSError("no answer")
        return answer(run["t"], names[model])
    ar.newest, ar.read = lambda k: run["t"], read
    try:
        out, down = pathlib.Path(tempfile.mkdtemp()), True
        held = lambda: {n: list(v) for n, v in json.loads((out / "radar.json").read_text())["runs"].items()}
        assert [x.split(":")[0] for x in ar.radar(out, now)] == ["American"]
        assert held() == {"European": ["2026-12-24T12:00Z"], "European AI": ["2026-12-24T12:00Z"]}
        first = json.loads((out / "radar.json").read_text())
        assert all(len(first["crest"][n]["2026-12-24T12:00Z"][c]) == 60 for n in ("European", "European AI") for c in ar.PLACES)
        del first["crest"]                                                                 # as it was saved before the temperature was
        (out / "radar.json").write_text(json.dumps(first))
        down, asked[:] = False, []
        assert ar.radar(out, now) == [] and set(asked) == {"ncep_gefs05"}                  # the other two are held
        assert {n: list(v) for n, v in json.loads((out / "radar.json").read_text())["crest"].items()} == {"European": [], "European AI": [], "American": ["2026-12-24T12:00Z"]}
        run["t"] = RUN + dt.timedelta(hours=6)                                             # an 18z run is no row
        asked[:] = []
        assert ar.radar(out, now + dt.timedelta(hours=6)) == [] and asked == [] and set(map(len, held().values())) == {1}
        run["t"] = RUN + dt.timedelta(hours=12)
        assert ar.radar(out, now + dt.timedelta(hours=12)) == [] and held()["American"] == ["2026-12-25T00:00Z", "2026-12-24T12:00Z"]
        ar.newest = lambda k: 1 / 0
        assert len(ar.radar(out, now + dt.timedelta(hours=13))) == 3 and set(map(len, held().values())) == {2}
    finally:
        ar.newest, ar.read = was


def test_our_own_early_read_holds_the_place_until_open_meteo_has_the_run():
    was, k = (ar.newest, ar.read), {m: n for n, m in ar.MODELS.items()}
    old, new, now = am.iso(RUN), am.iso(RUN + dt.timedelta(hours=12)), RUN + dt.timedelta(hours=21)
    at = dict.fromkeys(ar.MODELS, RUN + dt.timedelta(hours=12)) | {k["European"]: RUN}                      # the others are in, the European isn't
    ar.newest, ar.read = lambda m: at[m], lambda m, p: answer(at[m], ar.MEMBERS[ar.MODELS[m]])
    total = {c: [list(range(61))] * 51 for c in ar.PLACES}
    own = {"run": "2026122500", "hours": 360, "raised": {c: ar.WATER[c]["European"] for c in ar.PLACES}, "trim": ar.TRIM, "bend": ar.bent(), "sum": total, "water": {c: list(range(61)) for c in ar.PLACES}}
    own = json.loads(json.dumps(own))                                                                       # as it comes from the branch
    try:
        out = pathlib.Path(tempfile.mkdtemp())

        def build(mine):
            assert ar.radar(out, now, mine) == []
            j = json.loads((out / "radar.json").read_text())
            return j, j["early"], list(j["runs"]["European"])
        for bad in (lambda: None, lambda: own | {"hours": 240}, lambda: own | {"raised": {"CLN": 1, "JHRV": 1}}, lambda: 1 / 0, lambda: own | {"sum": total | {"CLN": total["CLN"][1:]}},
                    lambda: own | {"water": {c: [0] for c in ar.PLACES}}):
            assert build(bad)[1:] == (None, [old])
        j, early, runs = build(lambda: own)
        assert (early, runs) == (new, [new, old]) and j["runs"]["European"][new] == total and j["water"]["European"][new] == own["water"] and list(j["crest"]["European"]) == [old]
        assert "our own early read from ECMWF's files" in ar.report(j).splitlines()[1] and "On the one day checked" in ar.report(j).splitlines()[1]
        assert build(lambda: None)[1:] == (new, [new, old])                                                 # it stays while the branch can't be read
        alone = j | {"runs": j["runs"] | {n: {old: j["runs"][n].get(old, j["runs"][n][new])} for n in ("European AI", "American")}, "water": j["water"] | {n: {old: j["water"][n][new]} for n in ("European AI", "American")}}
        assert 'the European ensemble\'s 00z 12/25 run, our own early read, averages 6" for the days both hold, against ' in ar.report(alone)      # tenths 0 to 58
        at[k["European"]] = RUN + dt.timedelta(hours=12)
        j, early, runs = build(lambda: own)
        assert (early, runs) == (None, [new, old]) and j["runs"]["European"][new] != total and list(j["crest"]["European"]) == [new, old]      # one run, now Open-Meteo's copy
        assert build(lambda: own)[0]["runs"] == j["runs"] and "early read" not in ar.report(j)
    finally:
        ar.newest, ar.read = was


def test_our_own_early_read_never_passes_for_open_meteo_s_when_that_copy_is_missed():
    """Open-Meteo's European stays away from one early run to the next: the first must not stay on unmarked, or the season's archive takes it for good and Alta's start is read from there."""
    from keep_runs import keep_snow15
    was, k = (ar.newest, ar.read), {m: n for n, m in ar.MODELS.items()}
    first, second = RUN + dt.timedelta(hours=12), RUN + dt.timedelta(hours=24)
    at = dict.fromkeys(ar.MODELS, RUN)
    ar.newest, ar.read = lambda m: at[m] or 1 / 0, lambda m, p: answer(at[m], ar.MEMBERS[ar.MODELS[m]])

    def own(run, inches):
        return lambda: {"run": f"{run:%Y%m%d%H}", "hours": 360, "raised": {c: ar.WATER[c]["European"] for c in ar.PLACES}, "trim": ar.TRIM, "bend": ar.bent(), "sum": {c: [[inches * i for i in range(61)]] * 51 for c in ar.PLACES}, "water": {c: list(range(61)) for c in ar.PLACES}}
    try:
        out = pathlib.Path(tempfile.mkdtemp())

        def build(mine, hours):
            """One build of the page and the archive job after it: (the early run, the European runs shown, those archived)."""
            ar.radar(out, first + dt.timedelta(hours=hours), mine)
            keep_snow15(out / "radar.json", out / "season")
            j = json.loads((out / "radar.json").read_text())
            assert j["runs"]["European"].keys() == j["water"]["European"].keys()
            return j["early"], list(j["runs"]["European"]), sorted(p.stem for p in (out / "season/snow15/european").iterdir())
        assert build(lambda: None, -3) == (None, [am.iso(RUN)], ["2026122412"])
        at |= dict.fromkeys(ar.MODELS, first) | {k["European"]: None}                                       # the others arrive, Open-Meteo's European doesn't answer
        assert build(own(first, 1), 9) == (am.iso(first), [am.iso(first), am.iso(RUN)], ["2026122412"])
        assert build(own(second, 2), 21) == (am.iso(second), [am.iso(second), am.iso(RUN)], ["2026122412"])
        at[k["European"]] = first                                                                           # back, with the run it owed: read as any other
        assert build(own(second, 2), 21.5) == (am.iso(second), [am.iso(second), am.iso(first), am.iso(RUN)], ["2026122412", "2026122500"])
        at[k["European"]] = second
        assert build(own(second, 2), 25) == (None, [am.iso(second), am.iso(first), am.iso(RUN)], ["2026122412", "2026122500", "2026122512"])
        for run in ("2026122500", "2026122512"):                                                            # both archived runs are Open-Meteo's
            kept = json.loads((out / f"season/snow15/european/{run}.json").read_text())
            assert kept["sum"]["CLN"][0][:3] not in ([0, 1, 2], [0, 2, 4]) and len(kept["crest"]["CLN"]) == 60
    finally:
        ar.newest, ar.read = was


def test_a_changed_factor_restates_the_runs_already_held_once():
    was, now = ar.newest, RUN + dt.timedelta(hours=9)
    old = {c: by | {"European": by["European"] / 2} for c, by in ar.WATER.items()}
    run = am.iso(RUN)
    j = {"trim": ar.TRIM, "bend": ar.bent(), "raised": old, "runs": {n: {run: {c: [[0, 11, 40], [0, 0, 7]] for c in ar.PLACES}} for n in ("European", "American")}, "water": {n: {run: {c: [0, 9, 30] for c in ar.PLACES}} for n in ("European", "American")}}
    ar.newest = lambda k: RUN if k != "ecmwf_aifs025_ensemble" else 1 / 0
    try:
        out = pathlib.Path(tempfile.mkdtemp())
        (out / "radar.json").write_text(json.dumps(j))
        for _ in range(2):                                                                 # the second build finds today's factors and leaves them
            ar.radar(out, now)
            got = json.loads((out / "radar.json").read_text())
            assert got["runs"]["European"][run]["CLN"] == [[0, 22, 80], [0, 0, 14]] and got["water"]["European"][run]["JHRV"] == [0, 18, 60]
            assert got["runs"]["American"] == j["runs"]["American"] and got["water"]["American"] == j["water"]["American"]
            assert got["raised"]["CLN"]["European"] == ar.WATER["CLN"]["European"] and got["trim"] == ar.TRIM
        # a file from before the bend, 10% off: each step takes the bend its own snow ratio points to, at Alta only; its water stays
        del j["bend"]
        j |= {"trim": {"CLN": .9, "JHRV": 1}, "raised": ar.WATER}
        warm, best = (round(.94 * k * 100) for k in ar.bend("CLN", np.array([-5, -14.5])))      # 100 tenths of Utah's inches after each: 10 inches of water of 1 to 1, then a ratio of 16.2
        j["runs"]["European"][run]["CLN"], j["water"]["European"][run]["CLN"] = [[0, 90, 180]] * 2, [0, 1000, 1062]
        (out / "radar.json").write_text(json.dumps(j))
        for _ in range(2):
            ar.radar(out, now)
            got = json.loads((out / "radar.json").read_text())
            assert got["runs"]["European"][run]["JHRV"] == [[0, 11, 40], [0, 0, 7]] and got["water"] == {n: j["water"][n] for n in got["water"]} and got["bend"] == ar.bent()
            (_, one, two), other = got["runs"]["European"][run]["CLN"]
            assert other == [0, one, two] and abs(one - warm) <= 1 and abs(two - one - best) <= 2, (one, two, warm, best)
        # a changed trim leaves the bent first 84 hours alone
        was_trim, ar.TRIM = ar.TRIM, {"CLN": .45, "JHRV": 1}
        flat = {n: {run: {c: [[*range(0, 610, 10)]] for c in ar.PLACES}} for n in ("European",)}
        got = ar.restate({"trim": was_trim, "bend": ar.bent(), "raised": ar.WATER, "runs": flat, "water": {"European": {run: {c: [*range(61)] for c in ar.PLACES}}}})[0]["European"][run]
        ar.TRIM = was_trim
        assert got["CLN"][0][14] == 140 and got["CLN"][0][60] == 140 + 230 and got["JHRV"] == flat["European"][run]["JHRV"]
        # a file with some other bend can't be restated: its runs are read again, not mixed in
        (out / "radar.json").write_text(json.dumps(j | {"bend": {"CLN": [[-20, -10, -5], [1, 1.1, 1]]}}))
        ar.newest = lambda k: 1 / 0
        ar.radar(out, now)
        assert json.loads((out / "radar.json").read_text())["runs"] == {}
    finally:
        ar.newest = was


def test_a_storms_temperature_is_read_back_at_alta():
    run = am.iso(RUN)
    for c in (-5, -9, -13):                                                               # one steady temperature, in the bend's hours and after them
        utah = (c - ar.FIT[0]) / ar.FIT[1]
        times = np.where(np.arange(1, 61) * ar.EVERY <= ar.NEAR["CLN"][0], ar.NEAR["CLN"][1] * float(ar.bend("CLN", c)), ar.TRIM["CLN"])
        water = np.arange(61) * 10                                                          # hundredths: a tenth of an inch a step
        inches = np.concatenate([[0], np.cumsum(times * utah * .1)]) * 10
        at = {"CLN": [inches.tolist()] * 3, "JHRV": [inches.tolist()] * 3}
        got = ar.warm({n: {run: at} for n in ar.MODELS.values()}, {n: {run: {k: water.tolist() for k in at}} for n in ar.MODELS.values()}, {"American": {run: {"CLN": [-61] * 60}}})
        assert got["American"].pop(run) == {"CLN": [-6.1] * 60} and got.pop("American") == {}           # the model's own, where the run has it
        got["American"] = {run: ar.warm({"American": {run: at}}, {"American": {run: {k: water.tolist() for k in at}}}, {})["American"][run]}
        assert set(got) == set(ar.TESTED) and set(got["European"][run]) == {"CLN"} and len(got["American"][run]["CLN"]) == 60
        assert all(abs(x - c) < .3 for x in got["European"][run]["CLN"]), (c, got["European"][run]["CLN"])


def test_the_single_run_comes_from_the_total_snow_map():
    out = pathlib.Path(tempfile.mkdtemp())
    assert ar.single(out) is None
    j = {"run": "2026-12-24T12:00Z", "frames": [{"h": h} for h in range(6, 361, 6)], "sites": {c: [[h / 10, 1, h / 130] for h in range(6, 361, 6)] for c in ar.PLACES}}
    (out / "total.json").write_text(json.dumps(j))
    got = ar.single(out)
    assert got["run"] == j["run"] and all(len(x) == 61 and x[0] == 0 and x[40] == round(ar.ONE[c] * (.6 * 14 * .94 * ar.bend(c, np.array(ar.FIT[0] + ar.FIT[1] * 13)) + .6 * 26 * .9 if c == "CLN" else 24)) for c, x in got["sum"].items())
    j["frames"] = []
    (out / "total.json").write_text(json.dumps(j))
    assert ar.single(out) is None


def page(runs, single=None, then="", water=None, wide=1200):
    """app.js farOut(), run by node on a made-up radar.json: the section's HTML, or None while it stays hidden. then: script run on it first."""
    js = (ROOT / "app/app.js").read_text(encoding="utf-8")
    a = js.index("  async function farOut() {")
    body = js[a:js.index("\n  }\n", a) + 5]
    j = {"places": {c: {"usual": p["usual"]} for c, p in ar.PLACES.items()}, "members": ar.MEMBERS, "runs": runs, "single": single}
    j["water"] = water or {n: {t: {c: [10 * i for i in range(61)] for c in ar.PLACES} for t in held} for n, held in runs.items()}
    code = """let chips; const D = { overview: {} }, draws = [], innerWidth = 1200, mt = (d) => d.toISOString(), getComputedStyle = () => ({ paddingLeft: "16px", paddingRight: "16px" }), el = { hidden: true, innerHTML: "", clientWidth: 1100, isConnected: true, querySelectorAll: () => [] }, $ = () => el,
      getJSON = async () => JSON.parse(require("fs").readFileSync(0)), day = (s) => new Date(s + "T12:00Z"), wd = (s) => "Day", md = (s) => s.slice(5), num = (s) => String(+s.slice(8)), g = (x) => String(+(+x).toFixed(1)),
      esc = (s) => s, zrun = (t) => t, runChips = (el, list, on, pick) => (chips = { list, on, pick }),
      mtDay = (t) => new Date(t).toLocaleDateString("en-CA", { timeZone: "America/Denver" }),
      mtHour = (t) => +new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", hour: "numeric", hourCycle: "h23" });
    """.replace("innerWidth = 1200", f"innerWidth = {wide}") + body + f"\nfarOut().then(() => {{ {then}; console.log(JSON.stringify(el.hidden ? null : el.innerHTML)); }});"
    return json.loads(subprocess.run(["node", "-e", code], input=json.dumps(j), capture_output=True, text=True, check=True).stdout)


def test_the_page():
    if not shutil.which("node"):
        return
    now, was = "2026-12-24T12:00Z", "2026-12-24T00:00Z"
    storm = lambda size, at: [0 if i < at else size * 10 for i in range(61)]               # all of it in the step that ends at `at`
    kept = lambda at, scale=1: {n: {c: [storm(scale * (k % 5 + 1) * 10, at) for k in range(m)] for c in ar.PLACES} for n, m in ar.MEMBERS.items()}
    runs = lambda new, old: {n: {now: new[n]} | ({was: old[n]} if old else {}) for n in ar.MEMBERS}
    assert page({}) is None and page({"European": {now: kept(30)["European"]}}) is None    # none yet, or not all three
    got = page(runs(kept(30), None))
    # sizes 10 to 50 in turn: 51 members average 29.6, 31 average 29.4
    assert got.count("Likely <b>20 to 40\"</b> by Day 01-08, average 30\"") == 2 and got.count("Starts with the next run.") == 2 and "NaN" not in got and "undefined" not in got
    assert got.count("<dd>20–40\"</dd>") == 6                                             # each model's own likely range, two places
    # step 30 ends at 00z Jan 1, 5 pm on Dec 31: all of it in that day's box
    assert got.count('Day 31<b>30"</b><small>10–50"</small>') == 2 and got.count("Day 30<b>–</b>") == 2 and got.count("Day 1<b>–</b>") == 2
    # 30" on 3" of water that day is 10 to 1; on 2" it is 15, on 2.3" 13, and dry days get no ratio
    wet = lambda x: {n: {now: {c: [0 if i < 30 else x for i in range(61)] for c in ar.PLACES}} for n in ar.MEMBERS}
    for x, says in ((300, "dense <span>10:1"), (200, "light <span>15:1"), (230, "<em><span>13:1")):
        its = page(runs(kept(30), None), water=wet(x))
        assert its.count(says) == 2 and its.count("<em><span>") + its.count("dense <") + its.count("light <") == 2 and "Infinity" not in its and "NaN" not in its, says
    # a trace of snow on a trace of water, and water that rounds to none or below: no ratio
    thin = {n: {now: {c: [[0 if i < 30 else 4 + (i >= 34) * 4 for i in range(61)]] * ar.MEMBERS[n] for c in ar.PLACES}} for n in ar.MEMBERS}
    for x in (0, 1, -1):
        its = page(thin, water=wet(x))
        assert its.count("<em><span>") + its.count("dense <") + its.count("light <") == 0 and "Infinity" not in its and "NaN" not in its, x
    # a dot a member at both places, and every member's snow by day in a table an ensemble: one day of it here, under the average's
    assert got.split('class="two"')[1].count('<i class="dot') == 2 * sum(ar.MEMBERS.values())
    sixes = lambda html, where: [len(re.findall(f'<{where.format(k)}', html)) for k in range(1, 7)]  # noqa: E731
    assert sixes(got, 'rect class="s{}" x="7.03"') == [0, 0, 0, sum(2 * len(range(0, m, 5)) for m in ar.MEMBERS.values()), 0, sum(2 * (m - len(range(0, m, 5))) for m in ar.MEMBERS.values())]  # 10", and 20" up
    assert sixes(got, 'b class="s{}">') == [0, 0, 0, 0, 0, 6] and got.count('<b class="s0"></b>') == 6 * 15  # the averages: 30" on one day, nothing on the others
    assert got.count("<b>51</b>") == 4 and got.count("<b>31</b>") == 2 + 4                # all of them have 3" or more that day; Dec 31 is in the dates four times
    # the same day in all three: none stands apart. All of one ensemble's members a day later: it says so on both days, that ensemble only
    assert 'class="apart"' not in got
    alone = {**runs(kept(30), None), "American": runs(kept(34), None)["American"]}
    odd = page(alone)
    assert odd.count('<i class="apart"') == 4 and odd.count(">Snowier than the other models<") == odd.count(">Drier than the other models<") == 2
    # Alta alone has notes, two lines of them: Jackson leaves the same room beside it, and none on a phone
    here = {n: {t: {c: (m if c == "CLN" else runs(kept(30), None)[n][t][c]) for c, m in p.items()} for t, p in alone[n].items()} for n in alone}
    assert page(here).count('<s style="--up:2"></s>') == 2 and page(here, wide=800).count('<s style="--up:2"></s>') == 1
    # the biggest cluster is counted, and a second only across a gap: 40 members at 20", then 11 at 80"
    assert its.count('class="most"') == 6                                                  # all in one spot
    two = {n: {now: {c: [[0] * 30 + [200 if k < m - 11 else 800] * 31 for k in range(m)] for c in ar.PLACES}} for n, m in ar.MEMBERS.items()}
    split = page(two)
    assert split.count('class="most"') == 12 and split.count("<b>40 of 51</b>") == split.count("<b>11 of 51</b>") == 4 and split.count("<b>11 of 31</b>") == 2
    # 3.0" on top of 1.1" is 3", not a hair under it
    inch = page({n: {now: {c: [[0] * 30 + [11] * 4 + [41] * 27] * m for c in ar.PLACES}} for n, m in ar.MEMBERS.items()})
    assert inch.count("<b>51</b>") == 4
    # an average of just 3" takes the 3" color: members in pairs around it, eight draws
    rng = np.random.default_rng(3)
    for _ in range(8):
        half = [int(x) for x in rng.integers(0, 30, 25)]
        even = half + [60 - x for x in half] + [30]
        its = page({n: {now: {c: [[0] * 30 + [x] * 31 for x in (even if m == 51 else even[10:25] + even[35:])] for c in ar.PLACES}} for n, m in ar.MEMBERS.items()})
        assert its.count('<b class="s2">3"</b>') == 6
    # snow in every step: the boxes add up to the total, the first and last hours included, in winter and in summer time
    steady = {n: {c: [[round(i * (5 + k % 7)) for i in range(61)] for k in range(m)] for c in ar.PLACES} for n, m in ar.MEMBERS.items()}
    for run in ("2026-12-24T00:00Z", "2026-12-24T12:00Z", "2027-03-05T12:00Z", "2027-03-14T12:00Z", "2027-03-20T00:00Z", "2027-04-10T12:00Z"):
        html = page({n: {run: steady[n]} for n in ar.MEMBERS})
        for part in html.split('class="boxes"')[1:]:
            day = [int(x) for x in re.findall(r'<b>(\d+)"</b><small>', part.split("</svg>")[0])]
            assert len(day) == 16 and sum(day) == int(re.search(r"Adds up to (\d+)", html)[1]), (run, day)
    # the run 12 hours before had the same storm (its step 32) at half the size
    both = runs(kept(30), kept(32, .5))
    row = lambda *v: "".join(f'<td class="n">{x}"</td>' for x in v)
    new = page(both)
    assert new.count(row(15, 30) + '<td class="n"><b>↑ Up 15"</b>') == 4 and new.count(row(15, 29) + '<td class="n"><b>↑ Up 14"</b>') == 2
    old = page(both, then="chips.pick(1)")
    assert old.count("Likely <b>10 to 20\"") == 2 and old.count("This is the oldest run kept.") == 2
    dry = page(runs(kept(61), None))
    assert dry.count("Likely <b>0 to 0\"") == 2 and "NaN" not in dry
    one = lambda run, n=61: page(runs(kept(30), None), {"run": run, "sum": {c: list(range(n)) for c in ar.PLACES}})
    ring = lambda html, v: html.count(f'<dt class="r">Deterministic</dt><dd>{v}"</dd>') == 2 and html.count('<i class="r" style="left:') == 2
    note = lambda html: re.findall(r"<small>Deterministic: ([^<]*)</small>", html)
    assert ring(one(now), 60) and note(one(now)) == []                                     # the ensemble's own run: its time stands beside the members
    late = one("2026-12-25T00:00Z")                                                        # a newer run: its first 14.5 days
    assert ring(late, 58) and len(note(late)) == 2 and all(x.startswith("2026-12-25T00:00Z, from ") for x in note(late))
    # step 7 ends the first whole day, Dec 25: hour 42 of this run, hour 30 (5 steps) of the newer one
    assert late.count('European deterministic: 5"') == 2 and one(now).count('European deterministic: 7"') == 2
    assert ring(one(was), 58) and note(one(was)) == [f"{was}, through Day 01-07"] * 2         # an older one, from this run's start
    far = one("2026-12-22T12:00Z")                                                         # too old to set beside it
    assert "total snow map" in one(now) and "control run" in one(now) and "total snow map" not in far and "eterministic" not in far
    assert note(one(now, 41)) == [f"{now}, through Day 01-03"] * 2                        # it stops early


def test_two_camps_need_more_than_a_dip():
    rng = np.random.default_rng(7)
    two, chance = ar.camps(np.concatenate([rng.normal(30, 4, 26), rng.normal(70, 4, 25)]))
    assert chance < 5 and abs(two[0] - 30) < 4 and abs(two[1] - 70) < 4 and two[2:] == (26, 25), (two, chance)
    # one bell of 51 members, forty times: rarely called a split
    assert sum(ar.camps(rng.normal(60, 20, 51))[1] < 5 for _ in range(40)) <= 4
    assert ar.camps([0] * 51) == (None, 100)
    assert ar.camps(np.append(rng.normal(30, 4, 50), 75)) == (None, 100)                     # one wild member is no camp


def test_the_report_has_the_charts_numbers():
    now, was = "2026-12-24T12:00Z", "2026-12-24T00:00Z"
    storm = lambda size, at: [0 if i < at else size * 10 for i in range(61)]
    held = lambda m, at, scale: {c: [storm(scale * (k % 5 + 1) * 10, at) for k in range(m)] for c in ar.PLACES}  # noqa: E731
    runs = {n: {now: held(m, 30, 1), was: held(m, 32, .5)} for n, m in ar.MEMBERS.items()}
    j = {"places": {c: {"usual": p["usual"]} for c, p in ar.PLACES.items()}, "members": ar.MEMBERS, "runs": runs, "water": {n: {now: {c: [0 if i < 30 else 300 for i in range(61)] for c in ar.PLACES}} for n in ar.MEMBERS}, "single": {"run": now, "sum": {c: list(range(61)) for c in ar.PLACES}}}
    got = ar.report(j)
    assert "Heading: run 2026-12-24T12:00Z, that is 12z 12/24." in got and got.count("European deterministic, 12z 12/24: 60\"") == 2
    assert got.count("likely 20-40  possible 10-50  lowest 10, highest 50") == 6 and got.count("European     00z 12/24 15\", 12z 12/24 30\"") == 2
    assert re.search(r"Thu 12/31 +European 29.6 \(100%\)", got) and re.search(r"Fri 1/1 +European  0.0", got)
    assert got.count("no day of 9 to 13 stands out") == 2 and got.count("1/2-1/4 0% of members, 1/4-1/6 0% of members") == 2     # its storm falls on day 7
    late = {n: {now: held(m, 38, 1 if n in ar.TESTED else 0)} for n, m in ar.MEMBERS.items()}       # an AI ensemble with nothing moves neither line
    far = ar.report(j | {"runs": late})
    assert far.count("Sat 1/2 stands out, 5.0 times the average of days 9 to 13") == 2
    assert f"18\" or more in three days: 1/2-1/4 {50 * (40 / 51 + 24 / 31):.0f}% of members, 1/4-1/6 0%" in far and "12\" or more in three days: 1/2-1/4" in far, far
    # a deterministic run that began 12 h later, and one that stops early, say what they miss
    late = ar.report(j | {"single": {"run": "2026-12-25T00:00Z", "sum": {c: list(range(61)) for c in ar.PLACES}}})
    assert late.count('58", without the 12 h before it began') == 2 and re.search(r"Thu 12/24 .*  1 \(part of the day\)", late), late[:900]
    short = ar.report(j | {"single": {"run": now, "sum": {c: list(range(41)) for c in ar.PLACES}}})
    assert short.count('40", without the last 120 h') == 2 and short.count("not covered") >= 8
    assert "No run" in ar.report(j | {"runs": {"European": runs["European"]}})
    # its days are the chart's, in summer time too
    for run in ("2026-12-24T00:00Z", "2026-12-24T12:00Z", "2027-03-14T00:00Z", "2027-04-10T12:00Z"):
        days = ar.day_steps(run)
        assert len(days) == 16 and [b for _, _, b in days][:-1] == [a for _, a, _ in days][1:] and len({d for d, _, _ in days}) == 16, run


for k, f in list(globals().items()):
    if k.startswith("test_"):
        f()
        print("ok", k)
