#!/usr/bin/env python3
"""Checks for the NBM column labels and the flow stale-run flag (Dec 21 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_flow_stale_nbm_labels.py   (exits 1 on the first failure)

1. latest/nbm.md prints Lo/Hi, frz lvl and Max gust on the day they happen; water and snow stay the 24 h ending 6 am, and so does the stored run.
2. fetch_flow asks for past data when a run started before 00 UTC today (AIGEFS stuck Dec 19-21 2026), and
   flags a model whose newest stored run is too old, in the manifest and on summary.md / trend.md.
3. A run whose numbers may belong to another run waits (ensembles) or is marked (NBM), never without saying so.
Dates are built from the real clock or a fixed `now` passed in, so nothing ages out."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_flow as ff  # noqa: E402
import fetch_nbm as fn  # noqa: E402

CFG = json.loads((HERE / "flow.json").read_text())
AIGEFS = "ncep_aigefs025"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def hourly(n, t0):
    return [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)]


# ---------- 1. NBM labels ----------
now = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
t0 = now.replace(hour=0) - dt.timedelta(days=1)
times = hourly(24 * 5, t0)
# Gusts: 60 mph in the 24 h before the first morning, 10 mph after it, so a mislabelled day is visible.
nbm_now = now.astimezone(fn.MT)
first = fn.periods(nbm_now, 1)[0]
gust = [60.0 if dt.datetime.fromisoformat(t).replace(tzinfo=dt.timezone.utc) <= first else 10.0 for t in times]
d = {"hourly": {"time": times, "precipitation": [0.0] * len(times), "snowfall": [0.0] * len(times),
                "temperature_2m": [20.0] * len(times), "wind_gusts_10m": gust}, "elevation": 3000}
site = CFG["sites"][0]
red = fn.reduce(d, nbm_now, 2, now + dt.timedelta(days=9))
check(red["days"][0]["gust_max_mph"] == 60, "NBM the first morning's gust is the 24 h before it (period unchanged)")
page = fn.render(CFG["nbm"], [site], {site["code"]: red}, now, now)
header = next(x for x in page.splitlines() if x.startswith("| Morning"))
check("Max gust mph (that day 6a→6a)" in header and "Lo/Hi °F (that day 6a→6a)" in header and "Snow (prev 6a→6a)" in header,
      "NBM gust and Lo/Hi headers name that day, snow the 24 h before")
table = [x for x in page.splitlines() if x.startswith("| ")][1:]
check(f"{first - dt.timedelta(days=1):%a %m/%d} itself (6a→6a): Lo/Hi 20/20 °F, max gust 60 mph" in page and table[0].endswith("| 10 |") and table[1].endswith("| – |"),
      "NBM the 60 mph is on the day it blows, the next day has its own 10, and a day past the last has none")
check([x["gust_max_mph"] for x in red["days"]] == [60, 10], "NBM the stored rows keep the 24 h before (the app and the archive read those)")
check("Lift-hrs snow (6a-4p)" in header, "NBM lift-hours column names its own window")
check("Never shift them" in page, "NBM page header says the shift is done")

# ---------- 2a. past_days for a run that started before 00 UTC today ----------
fixed = dt.datetime(2030, 2, 3, 4, 30, tzinfo=dt.timezone.utc)
check(ff.past_days_for([fixed.replace(hour=0)], fixed) == 0, "flow a run from 00 UTC today needs no past days")
check(ff.past_days_for([fixed - dt.timedelta(hours=10)], fixed) == 1, "flow yesterday's 18z run needs 1 past day")
check(ff.past_days_for([], fixed) == 0, "flow no runs: no past days")

# ---------- 2b. stale flag on/off ----------
models = CFG["models"]


def runs_at(hours_old):
    return {m["id"]: {"run": (fixed - dt.timedelta(hours=h)).strftime("%Y%m%d%H")}
            for m, h in zip(models, hours_old)}


fresh = runs_at([12] * len(models))
check(ff.stale_runs(fresh, models, fixed) == [] and ff.stale_line([]) == "", "flow all runs 12 h old: no stale flag")
old = runs_at([12, 12, 12, ff.STALE_HOURS + 6, 12])
st = ff.stale_runs(old, models, fixed)
check([x["model"] for x in st] == [AIGEFS] and st[0]["age_h"] == ff.STALE_HOURS + 6,
      "flow AIGEFS past the limit: flagged with its run and age")
check(ff.stale_runs(runs_at([ff.STALE_HOURS] * len(models)), models, fixed) == [],
      "flow a run exactly at the limit is not flagged")
wn2 = runs_at([12, 12, 12, 12, ff.STALE_HOURS + 2])
check(ff.stale_runs(wn2, models, fixed) == [], "flow WeatherNext 2 (00z/12z only) has the longer limit")
none = dict(fresh, **{AIGEFS: None})
check([x["model"] for x in ff.stale_runs(none, models, fixed)] == [AIGEFS], "flow a model with no stored run is flagged")
line = ff.stale_line(st)
check(line.startswith("**Stale run: AIGEFS ") and "limit 30 h" in line, "flow warning line names the model and limit")

# ---------- 2c. end to end: a run that landed after midnight UTC is stored; manifest and pages flag stale ----------
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    real_now = dt.datetime.now(dt.timezone.utc)
    today0 = real_now.replace(hour=0, minute=0, second=0, microsecond=0)
    late = today0 - dt.timedelta(hours=6)          # yesterday's 18z: lands after 00 UTC, like AIGEFS
    fresh_ifs = today0                              # today's 00z
    inits = {"ecmwf_ifs025_ensemble": fresh_ifs, "ecmwf_aifs025_ensemble": fresh_ifs, AIGEFS: late}
    # An old GEFS run already on disk, nothing newer published: must be flagged stale.
    gefs_old = (real_now - dt.timedelta(hours=ff.STALE_HOURS + 20)).replace(minute=0, second=0, microsecond=0)
    gefs_old = gefs_old.replace(hour=gefs_old.hour - gefs_old.hour % 6)
    (root / "runs" / "ncep_gefs05").mkdir(parents=True)
    (root / "runs" / "ncep_gefs05" / f"{gefs_old:%Y%m%d%H}.json").write_text(json.dumps(
        {"model": "ncep_gefs05", "run": f"{gefs_old:%Y%m%d%H}", "sites": {}}))

    def meta(mid):
        t = inits.get(mid)
        return (t, t + dt.timedelta(days=15)) if t else (None, None)

    asked = []

    def site_data(site, ms, days, past_days=0):
        asked.append(past_days)
        start = today0 - dt.timedelta(days=past_days)   # what Open-Meteo does: 00 UTC today, minus past_days
        n = 24 * (days + past_days)
        hh = {"time": hourly(n, start)}
        for m in ms:
            suf = f"_{m['id']}" if len(ms) > 1 else ""
            for v, val in (("wind_speed_700hPa", 30.0), ("wind_direction_700hPa", 250.0),
                           ("temperature_700hPa", -10.0), ("precipitation", 0.5),
                           ("geopotential_height_700hPa", 3000.0)):
                for k in range(0, 31):
                    hh[f"{v}{'_member%02d' % k if k else ''}{suf}"] = [val] * n
        return {"latitude": site["lat"], "longitude": site["lon"], "elevation": site.get("target_m"), "hourly": hh}

    ff.model_meta, ff.model_run, ff.fetch_site = meta, (lambda mid: meta(mid)[0]), site_data
    ff.time.sleep = lambda s: None
    sys.argv = ["fetch_flow.py", str(HERE / "flow.json"), str(root)]
    with contextlib.redirect_stdout(io.StringIO()):
        ff.main()
    check(set(asked) == {1}, "flow the request asks for 1 past day when a run started yesterday")
    check((root / "runs" / AIGEFS / f"{late:%Y%m%d%H}.json").exists(),
          "flow AIGEFS run from before 00 UTC is stored (was dropped: run time not in response)")
    man = json.loads((root / "manifest.json").read_text())
    flagged = {x["model"]: x for x in man["stale_runs"]}
    check("ncep_gefs05" in flagged and flagged["ncep_gefs05"]["run"] == f"{gefs_old:%Y%m%d%H}"
          and flagged["ncep_gefs05"]["limit_h"] == ff.STALE_HOURS,
          "flow manifest stale_runs lists the old GEFS run with its run time")
    check(AIGEFS not in flagged and "ecmwf_ifs025_ensemble" not in flagged, "flow current runs are not flagged")
    check("google_weathernext2_ensemble" in flagged and flagged["google_weathernext2_ensemble"]["run"] is None,
          "flow a model with nothing stored is flagged with run null")
    for page in ("summary.md", "trend.md"):
        text = (root / "latest" / page).read_text()
        check("**Stale run: " in text and "GEFS " + ff.run_label(f"{gefs_old:%Y%m%d%H}") in text,
              f"flow {page} shows the stale-run warning line")

    # Flag off: once every model is current, the manifest list is empty and the pages carry no warning.
    inits.update({"ncep_gefs05": fresh_ifs, "google_weathernext2_ensemble": fresh_ifs})
    with contextlib.redirect_stdout(io.StringIO()):
        ff.main()
    man = json.loads((root / "manifest.json").read_text())
    check(man["stale_runs"] == [], "flow every model current: stale_runs is empty")
    check("Stale run" not in (root / "latest" / "summary.md").read_text()
          and "Stale run" not in (root / "latest" / "trend.md").read_text(), "flow no warning line when current")

# ---------- 3. runs saved under a label their numbers don't belong to (Dec 26 2026) ----------
def day(hours, water, wet=0.5):
    return {"hours": hours, "water_in": water, "p_wet": wet}


cell = lambda h: ff.family_cell({"ecmwf_ifs025_ensemble": {"sites": {"CLN": {"days": {"d": day(24, [0.1, 0.3, 0.5])}}}},  # noqa: E731
                                 "ncep_gefs05": {"sites": {"CLN": {"days": {"d": day(h, [0.0, 0.1, 0.2])}}}}}, "CLN", "d")
check(cell(19) == "–" and "IFS wetter" in cell(24) and "IFS wetter" in cell(23), "flow family cell needs a whole day from both (23 h in March)")

with tempfile.TemporaryDirectory() as tmp:
    root, clock, says = pathlib.Path(tmp), [dt.datetime.now(dt.timezone.utc)], []
    base = clock[0].replace(hour=0, minute=0, second=0, microsecond=0)

    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return clock[0]

    def check_at(h, run_h, mm):
        """One flow check h hours after base, with Open-Meteo naming base + run_h and `mm` of water an hour."""
        clock[0], inits = base + dt.timedelta(hours=h), {AIGEFS: base + dt.timedelta(hours=run_h)}

        def water(site, ms, days, past_days=0):
            d = site_data(site, ms, days, past_days + 1)
            for k in d["hourly"]:
                if k.startswith("precipitation"):
                    d["hourly"][k] = [mm] * len(d["hourly"][k])
            return d
        ff.model_meta, ff.fetch_site = (lambda mid: (inits.get(mid), None)), water
        ff.model_run = inits.get
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ff.main()
        says.append(out.getvalue())
        return sorted(int((dt.datetime.strptime(f.stem + "+0000", "%Y%m%d%H%z") - base).total_seconds() // 3600)
                      for f in (root / "runs" / AIGEFS).glob("*.json"))

    real, ff.dt.datetime = ff.dt.datetime, Clock
    sys.argv = ["fetch_flow.py", str(HERE / "flow.json"), str(root)]
    try:
        check(check_at(6, 0, 0.5) == [0], "flow the first run is stored")
        check(check_at(12, 6, 0.5) == [0] and "not stored yet: water is the same" in says[-1], "flow a new run with the old run's water waits, and says so")
        check(json.loads((root / "manifest.json").read_text())["flow_waiting"][AIGEFS]["run"] == f"{base + dt.timedelta(hours=6):%Y%m%d%H}", "flow the wait is in the manifest")
        check(check_at(13, 6, 0.7) == [0, 6], "flow it is stored once its water is new")
        check(check_at(18, 12, 0.7) == [0, 6] and check_at(20, 12, 0.7) == [0, 6, 12] and "waited 2 h" in says[-1], "flow a repeat is stored anyway after 2 h")
        check(check_at(24, 18, 0.0) == [0, 6, 12, 18] and check_at(30, 24, 0.0) == [0, 6, 12, 18, 24], "flow a dry pattern never waits")
        (root / "runs" / AIGEFS / f"{base + dt.timedelta(hours=6):%Y%m%d%H}.json").unlink()
        check(check_at(31, 6, 0.9) == [0, 12, 18, 24] and "is already stored; retry next check" in says[-1], "flow a run older than the newest stored is not stored")
    finally:
        ff.dt.datetime = real

    # NBM: a label not yet settled before the fetch, or changed after it, is said
    fn.time.sleep = lambda s: None
    sys.argv = ["fetch_nbm.py", str(HERE / "flow.json"), str(root)]
    now = dt.datetime.now(dt.timezone.utc)
    hour = now.replace(minute=0, second=0, microsecond=0)

    def nbm(ages):
        """One NBM check; ages: (run hours ago, available minutes ago) at each look at the metadata."""
        looks = iter(ages)

        def answer(url, *a, **k):
            if "meta.json" in url:
                h, m = next(looks)
                return {"last_run_initialisation_time": (hour - dt.timedelta(hours=h)).timestamp(),
                        "last_run_availability_time": (now - dt.timedelta(minutes=m)).timestamp()}
            return {"elevation": 3000, "hourly": {"time": times, **{v: [0.0] * len(times) for v in fn.VARS}}}
        fn.get_json, out = answer, io.StringIO()
        with contextlib.redirect_stdout(out):
            fn.main()
        return sorted((root / "runs" / "nbm").glob("*.json")), out.getvalue()

    for name, ages, why in (("a run made available 3 min ago", [(1, 3), (1, 3)], "under 10 min before"), ("a run that changed during the fetch", [(2, 65), (1, 0)], "changed from")):
        files, said = nbm(ages)
        check(len(files) == 1 and why in said and why in json.loads(files[0].read_text())["run_doubt"]
              and "may be from the run before or after" in (root / "latest/nbm.md").read_text(), f"NBM {name} is stored, and the doubt is in the file and on the page")
    files, said = nbm([(1, 20), (1, 20)])
    check("run_doubt" not in json.loads(files[-1].read_text()) and "may be from" not in (root / "latest/nbm.md").read_text(), "NBM a settled run is stored with no doubt")

print("all checks passed")
