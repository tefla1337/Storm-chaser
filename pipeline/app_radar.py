"""Snow for the next 15 days on the web app: running snow totals at Alta/Snowbird and Jackson, every member of three ensembles.

Used by app_data.py. Needs numpy. Writes DIR/radar.json, which is also its own memory: the last KEEP 00z and 12z runs of each ensemble, so the
page can show whether a storm holds from run to run. A run already held is not read again. keep_runs.py --snow15 saves every run for good.
`python3 pipeline/app_radar.py radar.json` prints its numbers in words and tables, for the read written above the chart (SCAN.md, "Next 15 days").

THE SNOW. Every member of the regular European, the European AI and the American ensemble gets its own, hour by hour: its water, times WATER,
times Utah's snow ratio (app_maps.UTAH) from its own temperature and wind above the resort's stake, times BEND and TRIM.

WATER. The ensembles' 25 km cells smooth the mountains out and hold too little water. WATER is what the gauge caught divided by what the ensemble
gave there, days 6 to 8, winters 2023-24 to 2025-26 (research-data `ensembles/` and `backtest/obs/`, read with ens_score.py; 451 issue days a place).
"There" was the four points around the gauge, but the page gets the one nearest cell. The European's cell is drier than those points at Alta (0.91) and
wetter at Jackson (1.09), so since Dec 24 2026 its factors are divided by that: 2.76 is 3.05 and 1.36 is 1.25. The American's two agree within 2% and stand.
It is an average: by winter Alta's European needed 2.4 to 3.6. Held runs are restated when a factor changes (restate), so a trend is never a change of factor.
Alta: the Collins stake. Jackson: Phillips Bench on Teton Pass, the nearest gauge with a record, so the water is read at its cell.
JACKSON'S STEP UP (Dec 2026). That gauge is 1,400 ft under Rendezvous Bowl's stake, the one our calls are scored on, and in 31 winters the Bowl got 15.85" of snow for each inch of its water, where Utah's ratio makes 12.9". So every
Jackson factor, ONE's too, is the gauge's (1.25 and 1.18; 1.24) times 1.226. On six past winters that took whole runs from 0.78 to 0.95 of what fell and the reports over the "possible" top from 30% to 15% (research/PLAN.md section 45,
research/backtest.md, "The 15-day chart at Jackson, raised to Rendezvous Bowl"). It still runs about a fifth low in storms under -11 C 400 m above the stake, and a fifth high from -9 C up. It is in the water so that the snow ratio stays Utah's: which of the two was short isn't known.
The gauge factors: days 1 to 2 and
3 to 5 give nearly the same factors (within 7%), and so do days 9 to 13 (within 4%), so one is used for all 15 days. The AI ensemble has too short a
record and takes the regular European's: it put out 0.87 (Alta) and 0.95 (Jackson) of that one's water in 2025-26, 1.05 and 0.98 this fall.
PAST DAY 8, six winters (research/backtest.md, "The 15-day snow chart past day 8"): to day 13 the averages were neither high nor low, big three-day storms came about
as often as their share of members (at Jackson's raised level too: 36% at 32, 44% at 48, 71% at 65), and a day that stood out was a lean. TESTED is the two ensembles that was tried on; its lines in the report use only them.
ONE is the same for the European single run's 9 km grid at the resorts' points: gauge over model, December to March of those three winters, from
Open-Meteo's stitched record of it (the first hours of each run; by winter 2.22, 2.16, 2.04 at Alta, 1.21, 1.21, 1.31 at Jackson). At longer
leads, two winters (2024-25, 2025-26) of whole runs at the gauges gave 1.87, 2.09 and 2.33 at Alta and 1.28, 1.30 and 1.43 at Jackson for days 1 to 2, 3 to 4 and 6 to 8 (research/backtest.md, "Is the newest
European run closer"); by winter Alta ran 1.67 to 2.73. The total snow map shows that run as it comes, at Kuchera's ratio and with no resort numbers (research/PLAN.md section 39).
How it did at days 6 to 8, on the winters the factors come from (both ensembles averaged, gauge water at 13.5 to 1): when this many members had
  18"+ in three days at Alta      3, 16, 33, 50, 76%    it came 3, 19, 46, 49, 78% of the time (measured snow is softer: 64% at the top, 10% at 16)
  12"+ in three days at Jackson   3, 17, 32, 48, 71%    it came 7, 20, 34, 48, 84%
USUAL is an average 15 days from December to March: Alta's stake, winters 2019-20 to 2025-26 (51"); Rendezvous Bowl's since 1995 (41").
Beside the Utah Snow Ensemble at Alta it reads far higher for the European: by 5 pm Jan 2 2027 43" (12z 12/24), theirs 24" (00z 12/24); American 38" and 37".
Why: a wetter run, and water set to a gauge here and not there (research/backtest.md, "Why our European reads twice Utah's at Alta"). Its inches days ahead have not been graded.

RATIO. `water` is the average member's water, so a day's snow over its water is that day's snow ratio. The page calls 11 to 1 or less dense and 15 to 1 or
more light: two either side of Alta's usual 13.3, the median of 2004-2020 at the Collins stake, October to March, days of 4" or more (Tekoe, University of Utah, atmos.utah.edu a_tekoe.pdf).
No such record was found for Jackson, so it gets Alta's cut-offs.
CREST (Dec 2026) is the temperature the snow is made at: C 400 m above the stake for each 6 hours, tenths, the members' own weighed by their water. Alta's warm line is read from it (fam_total.py, "Alta's start"). Read back from a step's snow ratio instead, it came out about 1 C too cold
near the line on past forecasts, since the ratio carries the wind too (research/PLAN.md section 75). Jackson's is kept for the end of the season, when its snow is graded by temperature. Runs read before it was added have none, nor does our own early read (EARLY), which the season's archive never gets.
BEND and TRIM fit Utah's ratio to Alta's Collins stake, inches only, never the water. The formula is a straight line with temperature and Alta's snow is not: 400 m above the stake it makes too little
near -14.5 C and too much near -7 C and warmer, and near -20 C. BEND is that shape, from 13 winters of 12-hour boards; on seven it never saw, the average miss a storm fell from 2.83" to 2.31".
It needs the right temperature. On past ECMWF runs it beat a flat trim 3 days out (2.81" against 3.37") and not at 6 or 9, so it holds for a run's first 84 hours (NEAR, with the level left over on GFS weather)
and TRIM's flat 10% follows (106 storms, 2021-22 to 2025-26). A storm's inches can shift as it comes inside those hours, up to a quarter more near 6 F and about a tenth less when mild or near -4 F (research/PLAN.md sections 23 and 24, research/backtest.md).
Half days with an inch or more of water still come out about 15% too deep. Why is open: settling may be part of it, and Aybars is fine leaving settling out (Dec 24 2026). Jackson has no such record and keeps the formula as it is.

LIMITS. The European single run's amount comes from total.json (9 km, raised by ONE). A run read while Open-Meteo swaps it for the next one is
dropped and read at the next build. 06z and 18z runs are skipped: the regular European ends at hour 144 there.
EARLY. Open-Meteo has a new European ensemble about 11 hours after its start, ECMWF's own files after 8.4. Until Open-Meteo's copy is in, radar.json holds the run as early_ens.py read it from those files (its header: how close it is),
only if it is whole to day 15 and at today's factors; "early" names it. The page and the report say so, the next build after Open-Meteo has the run reads that copy over it, and keep_runs.py never saves it. Only one is held: if the next one comes before that copy was read, the old one goes,
or it would lose its mark and pass for Open-Meteo's, here and in the season's archive.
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
          "JHRV": {"lat": 43.51687, "lon": -110.91258, "usual": 41}}
WATER = {"CLN": {"European": 3.05, "European AI": 3.05, "American": 2.35}, "JHRV": {"European": 1.53, "European AI": 1.53, "American": 1.45}}
ONE = {"CLN": 2.15, "JHRV": 1.52}  # the European single run, at the resorts' own points
TRIM = {"CLN": .9, "JHRV": 1}       # inches only
BEND = {"CLN": [[-20, -14.5, -7], [.845, 1.192, .847]]}     # C 400 m above the stake, times Utah's ratio; between them the log runs straight, as fitted; flat outside
NEAR = {"CLN": [84, .94]}           # BEND holds for a run's first hours, with this level in place of TRIM
FIT = (6.1, -1.27)                  # that temperature from Utah's ratio, for runs already added up
WARM_AT = ("CLN",)                  # where a storm's temperature is written beside its snow: read back and tried on past storms only at Alta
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


def bent():
    """How radar.json records the bend: C, factors, hours, level."""
    return {c: [*BEND[c], *NEAR[c]] for c in BEND}


def bend(code, crest):
    """What Utah's ratio is multiplied by at this temperature 400 m above the stake, C."""
    import numpy as np
    if code not in BEND:
        return np.ones(np.shape(crest))
    at, times = BEND[code]
    return np.exp(np.interp(crest, at, np.log(times)))


def factor_added_up(code, inches, water):
    """What each step's Utah inches are multiplied by (BEND and its level in the first hours, TRIM after) in a run that is already added up, where only running totals of Utah's inches and of water are left. The ratio gives the temperature back to
    about 1.5 C (1,548 boards at Alta: C = FIT); a step with next to no water takes the whole run's ratio."""
    import numpy as np
    s, w = np.diff(inches), np.diff(water)
    whole = sum(s) / sum(w) if sum(w) > 0 else 13
    hours, level = NEAR.get(code, (0, 1))
    return np.where(np.arange(len(s)) < hours // EVERY, level * bend(code, FIT[0] + FIT[1] * np.where(w > .05, s / np.maximum(w, .05), whole)), TRIM[code])


def snow(got, run, code, name, factor=None):
    """Inches of snow and of water, as in made()."""
    return made(got, run, code, name, factor)[:2]


def made(got, run, code, name, factor=None):
    """Inches of snow and of water and C 400 m above the stake, [member, hour] each, in the run's 360 hours, or an error when the run isn't all there. factor: in place of WATER (app_far.py)."""
    import numpy as np
    i0 = got["time"].index(f"{run:%Y-%m-%dT%H:%M}")
    part = lambda n: got[n][:, i0:i0 + END + 1]
    water = part("precipitation")[:, 1:] / 25.4 * (factor or WATER[code][name])
    t, wind, z = (np.stack([part(f"{v}_{p}hPa")[:, ::STEP] for p in LEVELS]) for v in ("temperature", "wind_speed", "geopotential_height"))
    if water.shape != (MEMBERS[name], END) or any(np.isnan(x).any() for x in (water, t, wind, z)):
        raise ValueError(f"the run is not whole: {water.shape[0]} members, {int(np.isnan(water).any(0).sum())} hours with a gap in the water")
    ground = am.STAKE[code] * .3048
    at = [am.at_height(v, z, ground + up) for v in (t + 273.15, wind) for up in (400, 2400)]
    utah = np.clip(am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], at)), 2, 35)
    hours, level = NEAR.get(code, (0, 1))
    by_hour = lambda ratio: np.repeat((ratio[:, :-1] + ratio[:, 1:]) / 2, STEP, axis=1)  # noqa: E731
    near, far = by_hour(np.clip(utah * bend(code, at[0] - 273.15), 2, 35) * level), by_hour(utah * TRIM.get(code, 1))
    return water * np.concatenate([near[:, :hours], far[:, hours:]], 1), water, by_hour(at[0] - 273.15)


def mild(crest, water):
    """The average member's C 400 m above the stake over each EVERY hours, tenths: every member's hours weighed by their water, or all alike where nobody has any.
    Open-Meteo gives a dry hour a hair under nothing now and then, and on Dec 28 2026 the water of six dry hours at Jackson all but cancelled: 1e16 C. Such an hour is dry here."""
    import numpy as np
    six = lambda v: v.reshape(len(v), -1, EVERY).sum((0, 2))  # noqa: E731
    water = np.maximum(water, 0)
    wet = six(water)
    return np.round(10 * np.where(wet > 0, six(water * crest) / np.where(wet > 0, wet, 1), six(crest) / (len(crest) * EVERY))).astype(int).tolist()


def reduce(fell):
    """Each member's running total in tenths of an inch, every EVERY hours from the run's start."""
    import numpy as np
    total = np.concatenate([np.zeros((len(fell), 1)), fell.cumsum(1)], 1)[:, ::EVERY]
    return np.round(total * 10).astype(int).tolist()


def one(model, name, held):
    """The newest 00z or 12z run of a model: (run, {place: every member's snow}, {place: the average member's water, hundredths of an inch}, {place: its temperature}); None when it is held or the newest one is an 06z or 18z."""
    run = newest(model)
    if run.hour % 12 or am.iso(run) in held:
        return None
    got = {c: made(read(model, p), run, c, name) for c, p in PLACES.items()}
    if newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), {c: reduce(s) for c, (s, *_) in got.items()}, {c: reduce(10 * w.mean(0, keepdims=True))[0] for c, (_, w, _) in got.items()}, {c: mild(t, w) for c, (_, w, t) in got.items()}


def raised(j, code):
    """A total snow file's running total at a resort as this page works snow out, inches, every EVERY hours from the run's start."""
    import numpy as np
    at = {f["h"]: i for i, f in enumerate(j["frames"])}
    utah, _, water = np.array([[0, 0, 0], *(j["sites"][code][at[h]][:3] for h in range(EVERY, max(at) + 1, EVERY))], dtype=float).T
    return np.append(0, np.cumsum(np.diff(utah) * factor_added_up(code, utah, water))) * ONE[code]


def single(maps):
    """The European single run's running total every EVERY hours from its start, from the total snow map's file, or None."""
    try:
        j = json.loads((maps / "total.json").read_text())
        return {"run": j["run"], "sum": {c: [round(x) for x in raised(j, c)] for c in PLACES}}
    except (OSError, ValueError, KeyError):
        return None


def restate(j):
    """A held file's runs and water at today's WATER, TRIM and BEND, so a changed factor can't look like a trend. Its own are its "raised", "trim" and "bend" (none before Dec 25 2026), which the next save replaces."""
    import numpy as np
    def by(v, k):
        return v if k == 1 else [by(x, k) if isinstance(x, list) else round(x * k) for x in v]
    if j.get("bend", bent()) != bent():
        raise ValueError("held runs with another bend")
    wet = lambda n, c: WATER[c][n] / j["raised"][c][n]  # noqa: E731
    runs, water = ({n: {r: {c: by(v, wet(n, c)) for c, v in at.items()} for r, at in held.items()} for n, held in j[what].items()} for what in ("runs", "water"))
    for n, r, c in [(n, r, c) for n in runs for r in runs[n] for c in runs[n][r]]:
        v, was = np.array(runs[n][r][c], dtype=float), j.get("trim", {}).get(c, 1)
        if "bend" in j:                                     # its first hours have the bend and no trim
            times = np.where(np.arange(v.shape[1] - 1) < NEAR.get(c, [0])[0] // EVERY, 1, TRIM[c] / was)
        else:
            times = factor_added_up(c, v.mean(0) / 10 / was, np.array(water[n][r][c]) / 100) / was
        if (times != 1).any():
            runs[n][r][c] = np.round(np.concatenate([v[:, :1], v[:, :1] + (np.diff(v, axis=1) * times).cumsum(1)], 1)).astype(int).tolist()
    return runs, water


def warm(runs, water, crest):
    """{ensemble: {run: {place: C 400 m above the stake, a number each EVERY hours}}} for TESTED, so a page can say when a storm at WARM_AT is a warm one, where this chart ran high on past winters.
    The model's own temperature (`crest`), as fam_total.py takes it; a run without one is read back from the average member's snow over its water (fam_total.warmth(), good to about 1.5 C).
    A step with next to no water means nothing: average by water."""
    import fam_total as ft
    import numpy as np
    bends = bent()

    def at(n, r, c):
        own = crest.get(n, {}).get(r, {}).get(c)
        return [x / 10 for x in own] if own else [round(float(x), 1) for x in ft.warmth(np.mean(runs[n][r][c], 0) / 10, np.array(water[n][r][c]) / 100, TRIM[c], bends[c], EVERY)]
    return {n: {r: {c: at(n, r, c) for c in WARM_AT if c in runs[n][r]} for r in runs[n]} for n in TESTED if n in runs}


def at_hand(own):
    """(its run, {place: every member's snow}, {place: the average member's water}) of early_ens.py's newest run, or None when it isn't whole to day 15 or was made with other factors."""
    if own["hours"] != END or (own["raised"], own["trim"], own["bend"]) != ({c: WATER[c]["European"] for c in PLACES}, TRIM, bent()):
        return None
    if any(len(own["sum"][c]) != MEMBERS["European"] or {len(m) for m in (*own["sum"][c], own["water"][c])} != {END // EVERY + 1} for c in PLACES):
        raise ValueError("members or steps missing")
    return am.iso(dt.datetime.strptime(own["run"], "%Y%m%d%H").replace(tzinfo=am.UTC)), own["sum"], own["water"]


def radar(maps, now, own=lambda: None):
    """Reads what is new and writes radar.json. Returns what went wrong, for the page's list. own: gives early_ens.py's newest run (header, EARLY)."""
    f = maps / "radar.json"
    try:
        j = json.loads(f.read_text())
        (runs, water), crest, early = restate(j), j.get("crest", {}), j.get("early")
    except (OSError, ValueError, KeyError):
        runs, water, crest, early = {}, {}, {}, None
    bad = []
    with cf.ThreadPoolExecutor(len(MODELS)) as pool:
        for name, job in {n: pool.submit(one, k, n, runs.get(n, {}).keys() - ({early} if n == "European" else set())) for k, n in MODELS.items()}.items():
            try:
                got = job.result()
                if got:
                    runs.setdefault(name, {})[got[0]], water.setdefault(name, {})[got[0]], crest.setdefault(name, {})[got[0]] = got[1:]
                    if name == "European" and got[0] == early:
                        early = None
            except Exception as e:  # noqa: BLE001  one ensemble down must not take the others' rows
                bad.append(f"{name}: {type(e).__name__}: {e}"[:200])
    try:
        got = (got := own()) and at_hand(got)
        if got and got[0] > max(runs.get("European", {}), default=""):
            for held, new in zip((runs, water), got[1:]):
                held.setdefault("European", {}).pop(early, None)            # an older one of ours that Open-Meteo's copy never replaced (header, EARLY)
                held["European"][got[0]] = new
            early = got[0]
    except Exception as e:  # noqa: BLE001  a spare: the page is then what it always was
        print(f"::warning::our own early European read is not on the 15-day chart: {type(e).__name__}: {e}")
    runs = {n: {r: v for r, v in sorted(runs[n].items(), reverse=True)[:KEEP] if now - am.when(r) <= dt.timedelta(days=8)} for n in MODELS.values() if n in runs}
    water = {n: {r: water[n][r] for r in v} for n, v in runs.items()}
    crest = {n: {r: crest[n][r] for r in v if r in crest.get(n, {})} for n, v in runs.items()}
    f.write_text(json.dumps({"made": am.iso(now), "early": early if early in runs.get("European", {}) else None, "places": {c: {k: p[k] for k in ("usual",)} for c, p in PLACES.items()},
                             "raised": {c: WATER[c] | {"European deterministic": ONE[c]} for c in PLACES}, "trim": TRIM, "bend": bent(), "members": MEMBERS, "runs": runs, "water": water, "crest": crest, "warm": warm(runs, water, crest), "single": single(maps)}, separators=(",", ":")))
    return bad


def day_steps(run):
    """[(day, first step, last step)] of a run as the chart's boxes cut it: midnight to midnight in the mountains (11 pm to 11 pm in winter), with its first and last hours."""
    from zoneinfo import ZoneInfo
    local = [(am.when(run) + dt.timedelta(hours=EVERY * i)).astimezone(ZoneInfo("America/Denver")) for i in range(END // EVERY + 1)]
    cuts = [0, *(i for i, t in enumerate(local) if t.hour in (23, 0) and 0 < i < END // EVERY), END // EVERY]
    return [((local[a] + (local[b] - local[a]) / 2).date(), a, b) for a, b in zip(cuts, cuts[1:])]


TESTED = ("European", "American")     # research/PLAN.md section 21: the AI ensemble had one winter
STANDS = 1.5                         # a day past day 8 is named when it brings this many times the average of days 9 to 13
BIG = {"CLN": 18, "JHRV": 12}         # a big three-day storm, inches


def far_days(run):
    """{days after the run's date: (day, first step, last step)} for days 9 to 13, the ones tested."""
    return {k: (d, a, b) for d, a, b in day_steps(run) if 9 <= (k := (d - am.when(run).date()).days) <= 13}


def standout(run, average):
    """The day of 9 to 13 that stands out: (day, its snow over the average of the five), or None. average(first step, last step): inches."""
    far = [(d, average(a, b)) for d, a, b in far_days(run).values()]
    each = sum(v for _, v in far) / len(far)
    day, most = max(far, key=lambda x: x[1])
    return (day, most / each) if each > 0 and most >= STANDS * each else None


def camps(v):
    """Do an ensemble's members fall in two camps, or is the dip chance? Silverman's test (1981): the least smoothing that leaves one hump, and how often as many
    members drawn from that one hump would need as much. ((average of the low camp, of the high one, members in each), chance in percent); a camp has at least 5 members and a tenth of them all; the draws are fixed, so a run reads the same twice."""
    import numpy as np
    v, rng = np.sort(np.asarray(v, dtype=float)), np.random.default_rng(1)
    if v[-1] - v[0] < 1:
        return None, 100
    grid = np.linspace(v[0] - 5, v[-1] + 5, 400)

    def tops(x, w):
        y = np.exp(-.5 * ((grid[:, None] - x) / w) ** 2).sum(1)
        return grid[1:-1][(y[1:-1] > y[:-2]) & (y[1:-1] >= y[2:])], y
    lo, hi = .1, v[-1] - v[0]
    for _ in range(20):
        w = (lo + hi) / 2
        lo, hi = (w, hi) if len(tops(v, w)[0]) > 1 else (lo, w)
    draw = lambda: v.mean() + (rng.choice(v, len(v)) - v.mean() + hi * rng.standard_normal(len(v))) / np.sqrt(1 + hi ** 2 / v.var())  # noqa: E731
    chance = 100 * np.mean([len(tops(draw(), hi)[0]) > 1 for _ in range(400)])
    at, y = tops(v, lo)
    if len(at) < 2:
        return None, 100
    between = (grid > at[0]) & (grid < at[1])
    dip = grid[between][y[between].argmin()]
    if min((v < dip).sum(), (v >= dip).sum()) < max(5, len(v) / 10):
        return None, 100
    return (v[v < dip].mean(), v[v >= dip].mean(), int((v < dip).sum()), int((v >= dip).sum())), chance


def report(j):
    """radar.json in words and tables: what the chart shows and what it can't, such as how many members have the storm and which one is wild."""
    import numpy as np
    z = lambda t: f"{am.when(t):%Hz} {am.when(t).month}/{am.when(t).day}"  # noqa: E731
    names = list(j["members"])
    runs = sorted(set.intersection(*(set(j["runs"].get(n, {})) for n in names)), reverse=True)
    if not runs:
        return "No run that all three ensembles share: the chart is hidden, so leave the section as it is.\n"
    t, back, early = runs[0], runs[:3][::-1], j.get("early") or ""
    days = day_steps(t)
    out = [f"Heading: run {t}, that is {z(t)}. Inches of snow at the Utah ratio (at Alta corrected by temperature to hour 84, less 10% after, so a storm can shift as it comes inside that), water raised, at Alta to its gauge, at Jackson to Rendezvous Bowl's snow. Days in Mountain time."]
    if early == t:
        out.append(f"The European ensemble's {z(t)} run is our own early read from ECMWF's files, until Open-Meteo's copy is in. On the one day checked (from the 12z 12/26 run) it read about 6% above that copy at Alta and 1% at Jackson.")
    for c, name in (("CLN", "ALTA/SNOWBIRD"), ("JHRV", "JACKSON HOLE")):
        m = {n: np.array(j["runs"][n][t][c]) / 10 for n in names}
        out.append(f"\n{name}. A normal 15 days in winter: about {j['places'][c]['usual']}\"")
        for n in names:
            q = np.floor(np.percentile(m[n][:, -1], (0, 10, 25, 75, 90, 100), method="inverted_cdf") + .5)                     # halves up, as the page rounds
            out.append(f"  {n:12} average {m[n][:, -1].mean():3.0f}\"  likely {q[2]:.0f}-{q[3]:.0f}  possible {q[1]:.0f}-{q[4]:.0f}  lowest {q[0]:.0f}, highest {q[5]:.0f}")
            two, chance = camps(m[n][:, -1])
            if two and chance < 30:
                out.append(f"  {'':12} two camps, near {two[0]:.0f}\" ({two[2]} members) and {two[1]:.0f}\" ({two[3]}): {f'a dip that chance gives {chance:.0f}% of the time, no split' if chance >= 5 else f'a split (chance alone: {chance:.0f}%)'}")
        s = j.get("single")
        if s and abs(am.when(s["run"]) - am.when(t)) <= dt.timedelta(hours=12):
            shift, held = int((am.when(t) - am.when(s["run"])).total_seconds() // 3600 // EVERY), len(s["sum"][c]) - 1
            at = lambda i: s["sum"][c][min(max(i + shift, 0), held)]  # noqa: E731
            its = lambda a, b: f"{at(b) - at(a)}" if a + shift >= 0 and b + shift <= held else "not covered" if b + shift <= 0 or a + shift >= held else f"{at(b) - at(a)} (part of the day)"  # noqa: E731
            part = f", without the {-6 * shift} h before it began" if shift < 0 else "" if held - shift >= END // EVERY else f", without the last {6 * (END // EVERY + shift - held)} h"
            out.append(f"  European deterministic, {z(s['run'])}: {at(END // EVERY) - at(0)}\"{part}")
        else:
            at = None
        out.append("  By day, average (share of members with 3\" or more), then the snow ratio of all three:" + ("  the deterministic run last" if at else ""))
        for d, a, b in days:
            row = [f"{n} {(m[n][:, b] - m[n][:, a]).mean():4.1f} ({100 * ((m[n][:, b] - m[n][:, a]) >= 3).mean():3.0f}%)" for n in names]
            fell, rain = (sum(x) for x in zip(*(((m[n][:, b] - m[n][:, a]).mean(), (j["water"][n][t][c][b] - j["water"][n][t][c][a]) / 100) for n in names)))
            row.append(f"{fell / rain:.0f}:1" if fell >= 1.5 and rain > 0 else "-")
            out.append(f"    {d:%a} {d.month}/{d.day:<3} " + "  ".join(row) + (f"  {its(a, b)}" if at else ""))
        if early > t:
            new, k = np.array(j["runs"]["European"][early][c]) / 10, int((am.when(early) - am.when(t)).total_seconds() // 3600 // EVERY)
            out.append(f"  Not on the chart yet, the others aren't in: the European ensemble's {z(early)} run, our own early read, averages {new[:, END // EVERY - k].mean():.0f}\" for the days both hold, against {(m['European'][:, -1] - m['European'][:, k]).mean():.0f}\" in its {z(t)} run.")
        two = lambda what: float(np.mean([what(m[n]) for n in TESTED]))  # noqa: E731
        top, far = standout(t, lambda a, b: two(lambda v: (v[:, b] - v[:, a]).mean())), far_days(t)
        out.append("  Past day 8, European and American: " + (f"{top[0]:%a} {top[0].month}/{top[0].day} stands out, {top[1]:.1f} times the average of days 9 to 13" if top else "no day of 9 to 13 stands out"))
        big = [(far[i][0], far[k][0], 100 * two(lambda v, i=i, k=k: (v[:, far[k][2]] - v[:, far[i][1]] >= BIG[c]).mean())) for i, k in ((9, 11), (11, 13))]
        out.append(f"    a big storm, {BIG[c]}\" or more in three days: " + ", ".join(f"{a.month}/{a.day}-{b.month}/{b.day} {v:.0f}% of members" for a, b, v in big))
        out.append(f"  Trend, the same days in the last {len(back)} runs, average:" if len(back) > 1 else "  Trend: only one run held yet.")
        for n in names if len(back) > 1 else ():
            until = am.when(back[0]) + dt.timedelta(hours=END)
            step = lambda run, when: int((when - am.when(run)).total_seconds() // 3600 // EVERY)  # noqa: E731
            v = [np.array(j["runs"][n][r][c]) / 10 for r in back]
            out.append(f"    {n:12} " + ", ".join(f"{z(r)} {(x[:, step(r, until)] - x[:, step(r, am.when(t))]).mean():.0f}\"" for r, x in zip(back, v)))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(report(json.loads(pathlib.Path(sys.argv[1]).read_text())), end="")
