#!/usr/bin/env python3
"""Colorado's snow on the mornings past the end of NBM, for the web app: the average of the European and American ensembles, morning by morning.

`python3 pipeline/app_later.py SITE` writes SITE/data/later.json, which is also its own memory. Needs numpy. Asks Open-Meteo for eight series when a run is new, nothing otherwise.
{"made", "run", "places": {code: {report morning: {"v", "lo", "hi"}}}, "out": [codes], "held": {ensemble: {run: {code: [morning 2 to 14][member], tenths of an inch}}}}

THE NUMBER is the one tested in research/PLAN.md section 66 (findings: research/backtest.md, "Colorado on the 15-day chart"): each member's water in the one cell Open-Meteo answers with, times Utah's
snow ratio at the resort's stake (app_radar.snow), times FACTOR; then the average of the two ensembles. lo and hi hold the middle 80% of the members, each ensemble weighing the same.
FACTOR is what the resort reported over what the ensemble gave, mornings 2 to 14: the European's last three winters (its grid changed in 2023), the American's six.
OUT passed no test: ten to fourteen mornings out it wasn't shown to beat the usual snow for the date, so it gets no inches. Snowmass stands in for Highlands.
LIMITS. Ten to fourteen mornings out the gain over the usual snow for the date is small (squared miss 5 to 20% smaller). A whole winter can sit off its level: 1.4 to 1.5 times too much in 2025-26, 0.75 to 0.86 in 2023-24.
Tested on 00z runs; the 12z is read the same way. It ends at morning 14, as tested. The page uses it only where NBM has no number.
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

MODELS = {"ecmwf_ifs025_ensemble": "European", "ncep_gefs05": "American"}
FACTOR = {"STORM": {"European": 1.32, "American": 2.02}, "CO070": {"European": 1.53, "American": 1.55}, "SCEC2": {"European": 1.20, "American": 1.36}, "SMASS": {"European": 1.45, "American": 1.23}}
OUT = ["CABTP"]
MORNINGS = range(2, 15)             # report mornings after the run's date
REPORT = 12                         # UTC hour of the 5 am report (MST)
KEEP = 2                            # runs an ensemble: the two post hours apart, and the page needs one that both have


def mornings(fell, run):
    """Each member's inches on the report mornings 2 to 14 days after the run's date, [morning][member], tenths. fell: [member, hour] from the run's start."""
    ends = [24 * m + REPORT - run.hour for m in MORNINGS]
    return [[round(float(x) * 10) for x in fell[:, e - 24:e].sum(1)] for e in ends]


def one(model, name, held):
    """(run, {code: its mornings}) of a model's newest 00z or 12z run, or None when it is held or the newest is an 06z or 18z."""
    run = ar.newest(model)
    if run.hour % 12 or am.iso(run) in held:
        return None
    got = {c: mornings(ar.snow(ar.read(model, am.SITES[c]), run, c, name, by[name])[0], run) for c, by in FACTOR.items()}
    if ar.newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), got


def ends(sets):
    """The members' 10 and 90%, each ensemble weighing the same: an end is a member's own number, as the 15-day chart's (app/app.js, share())."""
    v = sorted((x, 1 / len(s) / len(sets)) for s in sets for x in s)
    out, so_far = [], 0
    for q in (.1, .9):
        so_far = 0
        for x, w in v:
            so_far += w
            if so_far >= q - 1e-9:
                out.append(x / 10)
                break
    return out


def days(held):
    """(run, {code: {morning: number and range}}) of the newest run both ensembles have, or (None, {})."""
    both = set.intersection(*(set(held.get(n, {})) for n in MODELS.values()))
    if not both:
        return None, {}
    run = max(both)
    out = {}
    for c in FACTOR:
        out[c] = {}
        for k, m in enumerate(MORNINGS):
            sets = [held[n][run][c][k] for n in MODELS.values()]
            lo, hi = ends(sets)
            out[c][(am.when(run).date() + dt.timedelta(days=m)).isoformat()] = {"v": round(sum(sum(s) / len(s) for s in sets) / len(sets) / 10, 2), "lo": lo, "hi": hi}
    return run, out


def later(site, now):
    """Reads what is new, writes later.json, and returns what went wrong."""
    f, bad = site / "data" / "later.json", []
    try:
        j = json.loads(f.read_text())
        held = j["held"] if j["factor"] == FACTOR else {}                         # a new factor starts over: held inches were made with the old one
    except (OSError, ValueError, KeyError):
        held = {}
    with cf.ThreadPoolExecutor(len(MODELS)) as pool:
        for name, job in {n: pool.submit(one, k, n, held.get(n, {}).keys()) for k, n in MODELS.items()}.items():
            try:
                got = job.result()
                if got:
                    held.setdefault(name, {})[got[0]] = got[1]
            except Exception as e:  # noqa: BLE001  one ensemble down must not take the other's rows
                bad.append(f"{name}: {type(e).__name__}: {e}"[:200])
    held = {n: {r: v for r, v in sorted(by.items(), reverse=True)[:KEEP] if now - am.when(r) <= dt.timedelta(days=3)} for n, by in held.items()}
    run, places = days(held)
    f.write_text(json.dumps({"made": am.iso(now), "run": run, "places": places, "out": OUT, "factor": FACTOR, "held": held}, separators=(",", ":")))
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    problems = later(pathlib.Path(sys.argv[1]), dt.datetime.now(am.UTC))
    for p in problems:
        print(f"::warning::Colorado's mornings past NBM: {p}")
    sys.exit(1 if problems else 0)
