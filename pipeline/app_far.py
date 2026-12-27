#!/usr/bin/env python3
"""One word for the mornings past the end of NBM, for the new app: "snowier" than usual, "about usual" or "quieter" than usual, at the five Colorado mountains and at Alta and Jackson.

`python3 pipeline/app_far.py SITE` writes SITE/data/far-words.json, which is also its own memory. Needs numpy. Asks Open-Meteo for ten series when a 00z run is new, nothing otherwise.
{"made", "run": Colorado's, "last": the 14th report morning after its date, "chart": Alta's and Jackson's run, "places": {code: {first morning: {"word", "of", "to": the last morning it covers}}}, "morning": {code: inches}, "held": {ensemble: {run: {code: {first morning: inches}}}}}

THE WORD is the one tested in research/PLAN.md sections 67 (Colorado) and 69 (Alta, Jackson); findings: research/backtest.md, "Colorado past the end of NBM in words" and "Alta and Jackson ten to fourteen mornings out". Each ensemble's average snow
from the 10th or 11th report morning to the 14th (no factor), over what the same ensemble usually shows there on that date (far_usual.json, from `usual` in research/far_words.py and far_utah_wyoming.py), then the average of the two. "of" is that share.
The page takes the word that starts on its first morning without NBM. In Colorado it stands alone; at Alta and Jackson over the inches, which came closer to what fell than the word did (Aybars, Dec 27 2026).
"morning" is what a winter morning brings in Colorado on average, six winters of the resort's own reports.
THE SNOW. In Colorado: water in the one cell Open-Meteo answers with, times Utah's snow ratio at the resort's stake. Alta and Jackson: the 15-day chart's own members (radar.json, app_radar.py) with the water factor taken out again, so the word stands on the snow under it.
Those two have their own run, the newest 00z in the chart from both ensembles; for a few hours its European can be our own early read (app_radar.py, EARLY), about 6% high at Alta on the one day checked, which moves the share by about 0.03. Alta's usual holds the chart's 10% off (app_radar.TRIM): if that changes, make far_usual.json again.
THE DETAILS, Colorado only (section 70; findings: "More than one word in Colorado's box past the end of NBM"), from far_detail.json, made by research/far_detail.py `app` from the page of the one read against the resorts' reports:
"much": true at half the models' usual or less, "much quieter". "range": the inches, whole, that the middle half of past stretches after that word come to here, the five mountains' shares of usual times "usual", this one's for these dates; "held": how many in ten fell
inside it. "big" and "any": in ten, how often such a stretch had a morning of 6" or more, after that word and any time. "lean": the first and last morning of the half it leans toward (the early two, or the rest), only when it does. After "much quieter" the range and the
odds are those of any "quieter", so likely high.
LIMITS. The 00z runs only, as tested, with a run date from Nov 24 to Mar 23 (Mar 22 in a leap winter): no word outside. The test was on mornings 10 to 14 together; from the 11th on is the same word on one morning less, and at Alta and Jackson it held as well. It says nothing on which morning or how many inches.
Report mornings end at 5 am here; the test had Alta's at 4 am and Jackson's at 11 am (the same word on 97% of past runs).
A word moves with a model's own level: when a new version of either ensemble goes live, set its snow over the other's against the last winters' first (section 67).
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
MORNING = {"STORM": 2.1, "CABTP": 1.8, "CO070": 1.5, "SCEC2": 1.3, "SMASS": 1.8}   # Nov 24 to Apr 4, research-data colorado-chart/words.md, "Fell a morning"; Snowmass's stands in for Highlands
SNOWIER, QUIETER = 1.25, .75                                                      # far_words.py's
FIRST, LAST = (10, 11), 14                                                        # report mornings after the run's date; NBM ends on the 10th or the 11th
REPORT = 12                                                                       # UTC hour of the 5 am report (MST)
KEEP = dt.timedelta(days=2)                                                       # an older run says nothing any more
USUAL, DETAIL = (json.loads((pathlib.Path(__file__).resolve().parent / f"far_{x}.json").read_text()) for x in ("usual", "detail"))
MUCH, LEAN = .5, .4                                                               # far_detail.py's


def left(fell):
    """{first morning: the members' average inches from it to the 14th}, and the same from the 12th and 13th, the late part of the first two. fell: [member, hour] from a 00z run's start."""
    return {str(m): round(float(fell[:, 24 * (m - 1) + REPORT:24 * LAST + REPORT].sum(1).mean()), 3) for m in (*FIRST, *(m + 2 for m in FIRST))}


def one(model, name, held):
    """(run, {place: its inches}) of a model's newest 00z run, or None when it is held or the newest is another."""
    run = ar.newest(model)
    if run.hour or am.iso(run) in held:
        return None
    got = {c: left(ar.snow(ar.read(model, am.SITES[c]), run, c, name, 1)[0]) for c in MORNING}
    if ar.newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), got


def chart(site, now):
    """(run, {ensemble: {place: {first morning: inches}}}) of the newest 00z run that radar.json holds from both ensembles: its members' running totals, tenths of an inch, with the water factor taken out again."""
    j = json.loads((site / "data" / "radar.json").read_text())
    both = set.intersection(*(set(j["runs"].get(n, {})) for n in MODELS.values()))
    run = max((r for r in both if am.when(r).hour == 0 and now - am.when(r) <= KEEP), default=None)
    at = lambda m: (24 * m + REPORT) // ar.EVERY  # noqa: E731  the step that ends report morning m
    return run, {n: {c: {str(m): sum(v[at(LAST)] - v[at(m - 1)] for v in held) / len(held) / 10 / j["raised"][c][n] for m in FIRST} for c, held in j["runs"][n][run].items()} for n in MODELS.values()} if run else {}


def word(of):
    return "snowier" if of >= SNOWIER else "quieter" if of <= QUIETER else "about usual"


def near(x):
    return int(x + .5)


def detail(d, c, m, say, of, by, k):
    """What else the box can say of the stretch from morning m on (section 70). by: as words(); k: days since Nov 24."""
    n, u, late = DETAIL["from"][str(m)], DETAIL["usual"][c], str(m + 2)
    at = lambda j: min(max(((d - dt.date(d.year - (d.month < 7), 12, 1)).days + j) / 10, 0), 11.999)  # noqa: E731  the table goes from Dec 1 by ten days to Mar 31
    usual = sum(u[int(x)] + x % 1 * (u[int(x) + 1] - u[int(x)]) for x in map(at, range(m, LAST + 1)))
    out = {"much": of <= MUCH, "usual": near(usual), "range": [near(x * usual) for x in n["half"][say]], "held": near(10 * n["held"][say]), "big": near(10 * n["any"][c] * n["step"][say]), "any": near(10 * n["any"][c])}
    if all(late in v[c] for v in by.values()):                                    # a run held from before this was added has no late part
        lean = sum((v[c][str(m)] - v[c][late]) / (USUAL[f][c][str(m)][k] - USUAL[f][c][late][k]) - v[c][late] / USUAL[f][c][late][k] for f, v in by.items()) / len(by)
        if abs(lean) >= LEAN:
            out["lean"] = [(d + dt.timedelta(days=j)).isoformat() for j in ((m, m + 1) if lean > 0 else (m + 2, LAST))]
    return out


def words(run, by):
    """{place: {first morning: its word and share}}. by: {ensemble: {place: {first morning: inches}}}."""
    d = am.when(run).date()
    k = (d - dt.date(d.year - (d.month < 7), 10, 1)).days - 54                    # days since Nov 24, as in far_usual.json
    if not 0 <= k < 120:
        return {}
    out, day = {}, lambda m: (d + dt.timedelta(days=m)).isoformat()
    for c in next(iter(by.values())):
        out[c] = {}
        for m in FIRST:
            of = sum(by[n][c][str(m)] / USUAL[n][c][str(m)][k] for n in by) / len(by)
            out[c][day(m)] = {"word": word(of), "of": round(of, 2), "to": day(LAST)} | (detail(d, c, m, word(of), of, by, k) if c in DETAIL["usual"] else {})
    return out


def far(site, now):
    """Writes far-words.json from what is at hand, then reads what is new and writes it again: Alta and Jackson ask nobody, so they never wait for a slow answer. Returns what went wrong."""
    f, bad = site / "data" / "far-words.json", []
    try:
        held = json.loads(f.read_text())["held"]
    except (OSError, ValueError, KeyError):
        held = {}
    try:
        theirs, by = chart(site, now)
        two = words(theirs, by) if theirs else {}
    except (OSError, ValueError, KeyError, IndexError) as e:
        theirs, two = None, {}
        bad.append(f"Alta and Jackson, from radar.json: {type(e).__name__}: {e}"[:200])

    def save():
        kept = {n: {r: v for r, v in sorted(by.items(), reverse=True) if now - am.when(r) <= KEEP} for n, by in held.items()}
        both = set.intersection(*(set(kept.get(n, {})) for n in MODELS.values()))     # the newest run both ensembles have
        run = max(both) if both else None
        places = words(run, {n: kept[n][run] for n in MODELS.values()}) if run else {}
        out = {"made": am.iso(now), "run": run, "last": (am.when(run).date() + dt.timedelta(days=LAST)).isoformat() if run else None, "chart": theirs, "places": places | two, "morning": MORNING, "held": kept}
        f.write_text(json.dumps(out, separators=(",", ":")))
    save()
    with cf.ThreadPoolExecutor(len(MODELS)) as pool:
        for name, job in {n: pool.submit(one, k, n, held.get(n, {}).keys()) for k, n in MODELS.items()}.items():
            try:
                got = job.result()
                if got:
                    held.setdefault(name, {})[got[0]] = got[1]
            except Exception as e:  # noqa: BLE001  one ensemble down must not take the other's runs
                bad.append(f"{name}: {type(e).__name__}: {e}"[:200])
    save()
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    problems = far(pathlib.Path(sys.argv[1]), dt.datetime.now(am.UTC))
    for p in problems:
        print(f"::warning::the word past NBM: {p}")
    sys.exit(1 if problems else 0)
