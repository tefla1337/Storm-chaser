#!/usr/bin/env python3
"""Checks for the NBM column labels and the flow stale-run flag (Dec 21 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_flow_stale_nbm_labels.py   (exits 1 on the first failure)

1. latest/nbm.md says that Lo/Hi, Max gust (and water, snow, frz lvl) are the 24 h ending 6 am, not the named day.
2. fetch_flow asks for past data when a run started before 00 UTC today (AIGEFS stuck Dec 19-21 2026), and
   flags a model whose newest stored run is too old, in the manifest and on summary.md / trend.md.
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
check("Max gust mph (prev 6a→6a)" in header and "Lo/Hi °F (prev 6a→6a)" in header,
      "NBM gust and Lo/Hi headers name the 24 h ending 6 am")
check("Lift-hrs snow (6a-4p)" in header, "NBM lift-hours column names its own window")
check("Only Lift-hrs snow is the named day" in page and "Max gust cover the 24 h *before* that morning" in page,
      "NBM page header says which columns are the day before")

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

print("all checks passed")
