"""python3 pipeline/test_app_radar.py: the storm radar's arithmetic and what it keeps. No network."""
import datetime as dt
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

RUN = dt.datetime(2026, 12, 24, 12, tzinfo=am.UTC)
N = 384


def answer(run=RUN, members=51, wet=(300, 324)):
    """An ensemble's hours from 00z of the run's day: every member dry but for `wet`, run hours in which half of them get 1 mm an hour."""
    zero = run.replace(hour=0)
    got = {"time": [f"{zero + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(N)], "precipitation": np.zeros((members, N))}
    got["precipitation"][: members // 2, run.hour + wet[0] + 1:run.hour + wet[1] + 1] = 1
    for p, t, z in ((700, -8, 3050), (600, -15, 4250), (500, -25, 5600), (400, -36, 7200)):
        got |= {f"temperature_{p}hPa": np.full((members, N), float(t)), f"wind_speed_{p}hPa": np.full((members, N), 10.0), f"geopotential_height_{p}hPa": np.full((members, N), float(z))}
    return got


def test_a_storm_counts_for_the_mornings_whose_three_days_hold_it():
    fell = ar.snow(answer(), RUN, "CLN", "European")
    ground = am.STAKE["CLN"] * .3048
    at = lambda v, h: np.interp(h, (3050, 4250, 5600, 7200), v)
    ratio = am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at((265.15, 258.15, 248.15, 237.15), ground + 400), at((265.15, 258.15, 248.15, 237.15), ground + 2400), 10, 10)))
    want = 24 / 25.4 * ar.WATER["CLN"]["European"] * ratio
    assert abs(fell[0].sum() - want) < 1e-6 and fell[-1].sum() == 0, (fell[0].sum(), want)
    got = ar.reduce(fell, RUN, 18)
    assert want > 18 and got["late"] == [0, 0, round(want)]
    # it falls from 00z Jan 6 to 00z Jan 7: whole in the three days to the mornings of Jan 7 and 8, half of it by Jan 6
    assert got["chance"] == {f"{RUN.date() + dt.timedelta(days=d)}": 49 if d in (14, 15) else 0 for d in range(6, 16)}
    assert max(ar.reduce(fell, RUN, want / 2 - .1)["chance"]) and ar.reduce(fell, RUN, want / 2 - .1)["chance"]["2027-01-06"] == 49


def test_a_run_from_midnight_stops_a_morning_earlier():
    run = RUN.replace(hour=0)
    assert max(ar.reduce(ar.snow(answer(run), run, "JHRV", "European"), run, 12)["chance"]) == "2027-01-07"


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
    was = ar.ff.model_run, ar.read
    asked, now, run = [], RUN + dt.timedelta(hours=9), {"t": RUN}
    names = {k: ar.MEMBERS[n] for k, n in ar.MODELS.items()}

    def read(model, place):
        asked.append(model)
        if model == "ncep_gefs05" and down:
            raise OSError("no answer")
        return answer(run["t"], names[model])
    ar.ff.model_run, ar.read = lambda k: run["t"], read
    try:
        out, down = pathlib.Path(tempfile.mkdtemp()), True
        held = lambda: {n: list(v) for n, v in json.loads((out / "radar.json").read_text())["runs"].items()}
        assert [x.split(":")[0] for x in ar.radar(out, now)] == ["American"]
        assert held() == {"European": ["2026-12-24T12:00Z"], "European AI": ["2026-12-24T12:00Z"]}
        down, asked[:] = False, []
        assert ar.radar(out, now) == [] and set(asked) == {"ncep_gefs05"}                  # the other two are held
        run["t"] = RUN + dt.timedelta(hours=6)                                             # an 18z run is no row
        asked[:] = []
        assert ar.radar(out, now + dt.timedelta(hours=6)) == [] and asked == [] and set(map(len, held().values())) == {1}
        run["t"] = RUN + dt.timedelta(hours=12)
        assert ar.radar(out, now + dt.timedelta(hours=12)) == [] and held()["American"] == ["2026-12-25T00:00Z", "2026-12-24T12:00Z"]
        ar.ff.model_run = lambda k: None
        assert len(ar.radar(out, now + dt.timedelta(hours=13))) == 3 and set(map(len, held().values())) == {2}
    finally:
        ar.ff.model_run, ar.read = was


def test_the_single_run_comes_from_the_total_snow_map():
    out = pathlib.Path(tempfile.mkdtemp())
    assert ar.single(out) is None
    j = {"run": "2026-12-24T12:00Z", "frames": [{"h": 240}, {"h": 360}], "sites": {c: [[10.2, 1, 1], [31.0, 1, 1]] for c in ar.PLACES}}
    (out / "total.json").write_text(json.dumps(j))
    assert ar.single(out) == {"run": j["run"], "late": {"CLN": 21, "JHRV": 21}}
    j["frames"].pop()                                                                      # an older map, to hour 240
    (out / "total.json").write_text(json.dumps(j))
    assert ar.single(out) is None


for k, f in list(globals().items()):
    if k.startswith("test_"):
        f()
        print("ok", k)
