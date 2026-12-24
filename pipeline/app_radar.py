"""Storm radar for the web app: is a big storm showing 6 to 15 days out at Alta/Snowbird or Jackson, and does it hold from run to run?

Used by app_data.py. Needs numpy. Writes DIR/radar.json, which is also its own memory: the last KEEP 00z and 12z runs of each ensemble.
A run already held is not read again.

WHAT IT COUNTS. Every member of three ensembles (regular European, European AI, American) gets its own snow, hour by hour: its water, times
WATER, times Utah's snow ratio (app_maps.UTAH) from its own temperature and wind above the resort's stake. A member shows a storm when BIG
inches or more fall in the 72 hours up to 5 am MST of a morning. `chance` is the share of members that do, for each morning.
`halves` is each member's snow in hours 120 to 240 of its run and in hours 240 to 360: days 6 to 10, then 11 to 15. Both, because a storm that comes
half a day sooner would otherwise just vanish from the later days.

WATER. The ensembles' 25 km cells smooth the mountains out and hold too little water. WATER is what the gauge caught divided by what the ensemble
gave there, days 6 to 8, winters 2023-24 to 2025-26 (research-data `ensembles/` and `backtest/obs/`, read with ens_score.py; 451 issue days a place).
Alta: the Collins stake. Jackson: Phillips Bench on Teton Pass, the nearest gauge with a record, so the water is read at its cell. Days 1 to 2 and
3 to 5 give nearly the same factors (within 7%), which is the reason to carry them on to day 15; nothing past day 8 was checked. The AI ensemble
has no such record here and takes the regular European's.
With these factors the chances were honest at days 6 to 8, on the winters the factors come from (both ensembles averaged, gauge water at 13.5 to 1).
Against the snow measured at Alta's stake the ends are softer: said 16% came 10%, said 76% came 64%.
  Alta, 18"+       said 3, 16, 33, 50, 76% of the time: it came 3, 19, 46, 49, 78%
  Jackson, 12"+    said 3, 17, 32, 48, 71%: it came 7, 20, 34, 48, 84%
USUAL is how often any three days from December to March do it: Alta's stake, winters 2019-20 to 2025-26 (snow;
before that its record lists few dry days), Phillips Bench since 1979 (water at 13.5 to 1).

LIMITS. The European single run's amount comes from total.json (9 km, no WATER factor). A run read while Open-Meteo swaps it for the next one is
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
PLACES = {"CLN": {"lat": 40.577, "lon": -111.638, "big": 18, "usual": 23},
          "JHRV": {"lat": 43.51687, "lon": -110.91258, "big": 12, "usual": 20}}
WATER = {"CLN": {"European": 2.76, "European AI": 2.76, "American": 2.35}, "JHRV": {"European": 1.36, "European AI": 1.36, "American": 1.18}}
LEVELS = (700, 600, 500, 400)
SPAN, HALVES, END, STEP = 72, ((120, 240), (240, 360)), 360, 3
KEEP, FIRST, LAST = 14, 6, 15       # runs a model; days ahead a morning must be at the run's start to be kept
HOUR = dt.timedelta(hours=1)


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


def reduce(fell, run, big):
    """What is kept of a run at a place: {"chance": {morning: %}, "halves": [[25th, middle, 75th], the same]}."""
    import numpy as np
    total = np.concatenate([np.zeros((len(fell), 1)), fell.cumsum(1)], 1)
    chance = {}
    for d in range(FIRST, LAST + 1):
        m = run.date() + dt.timedelta(days=d)
        h = round((dt.datetime(m.year, m.month, m.day, 12, tzinfo=am.UTC) - run) / HOUR)
        if h <= END:
            chance[m.isoformat()] = round(100 * float((total[:, h] - total[:, h - SPAN] >= big).mean()))
    return {"chance": chance, "halves": [[round(float(x)) for x in np.percentile(total[:, b] - total[:, a], (25, 50, 75))] for a, b in HALVES]}


def one(model, name, held):
    """The newest 00z or 12z run of a model: (run, {place: what is kept}); None when it is held or the newest one is an 06z or 18z."""
    run = newest(model)
    if run.hour % 12 or am.iso(run) in held:
        return None
    out = {c: reduce(snow(read(model, p), run, c, name), run, p["big"]) for c, p in PLACES.items()}
    if newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), out


def single(maps):
    """The European single run's running total every 12 hours, from the total snow map's file, or None. The page takes the ensembles' own days out of it."""
    try:
        j = json.loads((maps / "total.json").read_text())
        at = {f["h"]: i for i, f in enumerate(j["frames"])}
        return {"run": j["run"], "sum": {c: [round(j["sites"][c][at[h]][0]) if h else 0 for h in range(0, max(at) + 1, 12)] for c in PLACES}}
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
    f.write_text(json.dumps({"made": am.iso(now), "places": {c: {k: p[k] for k in ("big", "usual")} for c, p in PLACES.items()},
                             "members": MEMBERS, "runs": runs, "single": single(maps)}, separators=(",", ":")))
    return bad
