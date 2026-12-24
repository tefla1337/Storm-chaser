"""Snow for the next 15 days on the web app: running snow totals at Alta/Snowbird and Jackson, every member of three ensembles.

Used by app_data.py. Needs numpy. Writes DIR/radar.json, which is also its own memory: the last KEEP 00z and 12z runs of each ensemble, so the
page can show whether a storm holds from run to run. A run already held is not read again. keep_runs.py --snow15 saves every run for good.

THE SNOW. Every member of the regular European, the European AI and the American ensemble gets its own, hour by hour: its water, times WATER,
times Utah's snow ratio (app_maps.UTAH) from its own temperature and wind above the resort's stake.

WATER. The ensembles' 25 km cells smooth the mountains out and hold too little water. WATER is what the gauge caught divided by what the ensemble
gave there, days 6 to 8, winters 2023-24 to 2025-26 (research-data `ensembles/` and `backtest/obs/`, read with ens_score.py; 451 issue days a place).
Alta: the Collins stake. Jackson: Phillips Bench on Teton Pass, the nearest gauge with a record, so the water is read at its cell. Days 1 to 2 and
3 to 5 give nearly the same factors (within 7%), so one is used for all 15 days; nothing past day 8 was checked. The AI ensemble has no such
record here and takes the regular European's.
ONE is the same for the European single run's 9 km grid at the resorts' points: gauge over model, December to March of those three winters, from
Open-Meteo's stitched record of it (the first hours of each run; by winter 2.22, 2.16, 2.04 at Alta, 1.21, 1.21, 1.31 at Jackson). Longer leads were not
checked. The total snow map shows that run as it comes, so the two differ.
How it did at days 6 to 8, on the winters the factors come from (both ensembles averaged, gauge water at 13.5 to 1): when this many members had
  18"+ in three days at Alta      3, 16, 33, 50, 76%    it came 3, 19, 46, 49, 78% of the time (measured snow is softer: 64% at the top, 10% at 16)
  12"+ in three days at Jackson   3, 17, 32, 48, 71%    it came 7, 20, 34, 48, 84%
USUAL is an average 15 days from December to March: Alta's stake, winters 2019-20 to 2025-26 (51"); Phillips Bench since 1995 (water at 13.5 to 1, 35").
Beside the Utah Snow Ensemble at Alta it reads higher for the European (Dec 24 2026: 32" by Jan 2, theirs 24" from an earlier run; American 40" and 37").

LIMITS. The European single run's amount comes from total.json (9 km, raised by ONE). A run read while Open-Meteo swaps it for the next one is
dropped and read at the next build. 06z and 18z runs are skipped: the regular European ends at hour 144 there.
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402
import fetch_flow as ff  # noqa: E402

MODELS = {"ecmwf_ifs025_ensemble": "European", "ecmwf_aifs025_ensemble": "European AI", "ncep_gefs05": "American"}
MEMBERS = {"European": 51, "European AI": 51, "American": 31}
PLACES = {"CLN": {"lat": 40.577, "lon": -111.638, "usual": 50},
          "JHRV": {"lat": 43.51687, "lon": -110.91258, "usual": 35}}
WATER = {"CLN": {"European": 2.76, "European AI": 2.76, "American": 2.35}, "JHRV": {"European": 1.36, "European AI": 1.36, "American": 1.18}}
ONE = {"CLN": 2.15, "JHRV": 1.24}  # the European single run, at the resorts' own points
LEVELS = (700, 600, 500, 400)
END, STEP, EVERY = 360, 3, 6
KEEP = 5                            # runs a model: the newest and two days of older ones


def ask(url):
    """JSON from Open-Meteo. Gives up soon: this runs in a step with five minutes, and an outage must not hold up a forecast."""
    for left in (1, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ff.UA}), timeout=20) as r:
                return json.load(r)
        except (OSError, ValueError):
            if not left:
                raise


def newest(model):
    return dt.datetime.fromtimestamp(ask(f"{ff.API}/data/{model}/static/meta.json")["last_run_initialisation_time"], am.UTC)


def read(model, place):
    """One ensemble at one place, hourly: {"time": [...], variable: [member, hour]}."""
    import numpy as np
    names = ["precipitation", *(f"{v}_{p}hPa" for v in ("temperature", "wind_speed", "geopotential_height") for p in LEVELS)]
    q = {"latitude": place["lat"], "longitude": place["lon"], "cell_selection": "nearest", "models": model, "hourly": ",".join(names),
         "forecast_days": 16, "past_days": 1, "timezone": "GMT", "wind_speed_unit": "ms"}
    h = ask(f"{ff.API}/v1/ensemble?{urllib.parse.urlencode(q)}")["hourly"]
    return {"time": h["time"]} | {n: np.array(ff.member_series(h, n, ""), dtype=float) for n in names}


def snow(got, run, code, name):
    """[member, hour] inches of snow in each of the run's 360 hours, or an error when the run isn't all there."""
    import numpy as np
    i0 = got["time"].index(f"{run:%Y-%m-%dT%H:%M}")
    part = lambda n: got[n][:, i0:i0 + END + 1]
    water = part("precipitation")[:, 1:] / 25.4 * WATER[code][name]
    t, wind, z = (np.stack([part(f"{v}_{p}hPa")[:, ::STEP] for p in LEVELS]) for v in ("temperature", "wind_speed", "geopotential_height"))
    if water.shape != (MEMBERS[name], END) or any(np.isnan(x).any() for x in (water, t, wind, z)):
        raise ValueError(f"the run is not whole: {water.shape[0]} members, {int(np.isnan(water).any(0).sum())} hours with a gap in the water")
    ground = am.STAKE[code] * .3048
    at = [am.at_height(v, z, ground + up) for v in (t + 273.15, wind) for up in (400, 2400)]
    ratio = np.clip(am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], at)), 2, 35)
    return water * np.repeat((ratio[:, :-1] + ratio[:, 1:]) / 2, STEP, axis=1)


def reduce(fell):
    """Each member's running total in tenths of an inch, every EVERY hours from the run's start."""
    import numpy as np
    total = np.concatenate([np.zeros((len(fell), 1)), fell.cumsum(1)], 1)[:, ::EVERY]
    return np.round(total * 10).astype(int).tolist()


def one(model, name, held):
    """The newest 00z or 12z run of a model: (run, {place: what is kept}); None when it is held or the newest one is an 06z or 18z."""
    run = newest(model)
    if run.hour % 12 or am.iso(run) in held:
        return None
    out = {c: reduce(snow(read(model, p), run, c, name)) for c, p in PLACES.items()}
    if newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), out


def single(maps):
    """The European single run's running total every EVERY hours from its start, from the total snow map's file, or None."""
    try:
        j = json.loads((maps / "total.json").read_text())
        at = {f["h"]: i for i, f in enumerate(j["frames"])}
        return {"run": j["run"], "sum": {c: [round(j["sites"][c][at[h]][0] * ONE[c]) if h else 0 for h in range(0, max(at) + 1, EVERY)] for c in PLACES}}
    except (OSError, ValueError, KeyError):
        return None


def radar(maps, now):
    """Reads what is new and writes radar.json. Returns what went wrong, for the page's list."""
    f = maps / "radar.json"
    try:
        runs = json.loads(f.read_text())["runs"]
    except (OSError, ValueError, KeyError):
        runs = {}
    bad = []
    with cf.ThreadPoolExecutor(len(MODELS)) as pool:
        for name, job in {n: pool.submit(one, k, n, runs.get(n, {})) for k, n in MODELS.items()}.items():
            try:
                got = job.result()
                if got:
                    runs.setdefault(name, {})[got[0]] = got[1]
            except Exception as e:  # noqa: BLE001  one ensemble down must not take the others' rows
                bad.append(f"{name}: {type(e).__name__}: {e}"[:200])
    runs = {n: {r: v for r, v in sorted(runs[n].items(), reverse=True)[:KEEP] if now - am.when(r) <= dt.timedelta(days=8)} for n in MODELS.values() if n in runs}
    f.write_text(json.dumps({"made": am.iso(now), "places": {c: {k: p[k] for k in ("usual",)} for c, p in PLACES.items()},
                             "raised": {c: WATER[c] | {"European deterministic": ONE[c]} for c in PLACES}, "members": MEMBERS, "runs": runs, "single": single(maps)}, separators=(",", ":")))
    return bad
