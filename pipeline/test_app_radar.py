"""python3 pipeline/test_app_radar.py: the storm radar's arithmetic and what it keeps. No network."""
import datetime as dt
import json
import pathlib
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


def test_a_storm_counts_for_the_mornings_whose_three_days_hold_it():
    fell = ar.snow(answer(), RUN, "CLN", "European")
    ground = am.STAKE["CLN"] * .3048
    at = lambda v, h: np.interp(h, (3050, 4250, 5600, 7200), v)
    ratio = am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at((265.15, 258.15, 248.15, 237.15), ground + 400), at((265.15, 258.15, 248.15, 237.15), ground + 2400), 10, 10)))
    want = 24 / 25.4 * ar.WATER["CLN"]["European"] * ratio
    assert abs(fell[0].sum() - want) < 1e-6 and fell[-1].sum() == 0, (fell[0].sum(), want)
    got = ar.reduce(fell, RUN, 18)
    assert want > 18 and got["halves"] == [[0, 0, 0], [0, 0, round(want)]]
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
        down, asked[:] = False, []
        assert ar.radar(out, now) == [] and set(asked) == {"ncep_gefs05"}                  # the other two are held
        run["t"] = RUN + dt.timedelta(hours=6)                                             # an 18z run is no row
        asked[:] = []
        assert ar.radar(out, now + dt.timedelta(hours=6)) == [] and asked == [] and set(map(len, held().values())) == {1}
        run["t"] = RUN + dt.timedelta(hours=12)
        assert ar.radar(out, now + dt.timedelta(hours=12)) == [] and held()["American"] == ["2026-12-25T00:00Z", "2026-12-24T12:00Z"]
        ar.newest = lambda k: 1 / 0
        assert len(ar.radar(out, now + dt.timedelta(hours=13))) == 3 and set(map(len, held().values())) == {2}
    finally:
        ar.newest, ar.read = was


def test_the_single_run_comes_from_the_total_snow_map():
    out = pathlib.Path(tempfile.mkdtemp())
    assert ar.single(out) is None
    j = {"run": "2026-12-24T12:00Z", "frames": [{"h": h} for h in range(6, 361, 6)], "sites": {c: [[h / 10, 1, 1] for h in range(6, 361, 6)] for c in ar.PLACES}}
    (out / "total.json").write_text(json.dumps(j))
    got = ar.single(out)
    assert got["run"] == j["run"] and all(len(x) == 31 and x[0] == 0 and x[20] == 24 and x[30] == 36 for x in got["sum"].values())
    j["frames"] = []
    (out / "total.json").write_text(json.dumps(j))
    assert ar.single(out) is None


def page(runs, single=None, today="2026-12-24"):
    """app.js farOut(), run by node on a made-up radar.json: the section's HTML, or None while it stays hidden."""
    js = (ROOT / "app/app.js").read_text(encoding="utf-8")
    a = js.index("  async function farOut() {")
    body = js[a:js.index("\n  }\n", a) + 5]
    j = {"places": {c: {k: p[k] for k in ("big", "usual")} for c, p in ar.PLACES.items()}, "members": ar.MEMBERS, "runs": runs, "single": single}
    code = """const el = { hidden: true, innerHTML: "" }, $ = () => el, D = { today: process.argv[2] }, getJSON = async () => JSON.parse(process.argv[1]),
      day = (s) => new Date(s + "T12:00Z"), wd = (s) => "", md = (s) => s.slice(5), num = (s) => String(+s.slice(8)), ramp = (p) => "", esc = (s) => s,
      zrun = (t) => t, mtDay = (t) => new Date(t).toISOString().slice(0, 10);
    """ + body + "\nfarOut().then(() => console.log(JSON.stringify(el.hidden ? null : el.innerHTML)));"
    return json.loads(subprocess.run(["node", "-e", code, json.dumps(j), today], capture_output=True, text=True, check=True).stdout)


def test_the_page():
    if not shutil.which("node"):
        return
    now, was = "2026-12-24T12:00Z", "2026-12-23T12:00Z"
    kept = lambda p: {c: {"chance": {f"2027-01-0{d}": p if d == 3 else 0 for d in range(1, 9)}, "halves": [[1, 5, 9], [2, 7, 30]]} for c in ar.PLACES}
    runs = lambda a, b: {n: {now: kept(a), was: kept(b)} for n in ar.MEMBERS}
    assert page({}) is None and page({"European": {now: kept(5)}}) is None                 # none yet, or not all three
    assert "<b>60%</b>" in page(runs(60, 30)) and "it has grown" in page(runs(60, 30))
    assert "it has faded" in page(runs(30, 60)) and "it is holding" in page(runs(60, 58))
    none = page(runs(0, 0))
    assert "No sign of 18" in none and "holding" not in none and "Single" not in none
    low = page(runs(8, 12))
    assert "up to  01-03" in low and "12%" in low and "holding" not in low
    one = lambda run: page(runs(60, 60), {"run": run, "sum": {c: list(range(0, 62, 2)) for c in ar.PLACES}})
    for run in (now, "2026-12-25T00:00Z"):                                                 # 2" every 12 h: 20 in each half, also from a newer run
        assert one(run).count('<b>20"</b>') == 4, run
    assert one("2026-12-24T00:00Z").count("<b>–</b>") == 2                                 # an older one ends before the second half does


for k, f in list(globals().items()):
    if k.startswith("test_"):
        f()
        print("ok", k)
