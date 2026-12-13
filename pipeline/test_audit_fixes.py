#!/usr/bin/env python3
"""Regression checks for the Tier 1 audit fixes (Dec 13 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_audit_fixes.py   (exits 1 on the first failure)

F-01 700 hPa vs terrain · F-04 Alta skew flag names no family · F-06 partial runs retried, nbm.md kept
F-11 missing members are not dry members (flow and NBM)."""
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
import fetch_utah_text as fu  # noqa: E402

CFG = json.loads((HERE / "flow.json").read_text())
SITES = {s["code"]: s for s in CFG["sites"]}
IFS = "ecmwf_ifs025_ensemble"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def hourly(n, t0=dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)):
    return [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)]


# ---------- F-11: missing members ----------
h = {"time": hourly(25)}
wet, null = [1.0] * 25, [None] * 25
d = ff.reduce_days(h, [wet, wet, wet, null, null], 0, 1.0)["2025-12-31"]
check(d["p_wet"] is None and d["water_in"] is None and d["n_valid"] == 3,
      "F-11 3 wet + 2 missing: no share below 90% coverage, 3/5 counted")
d = ff.reduce_days(h, [wet, wet, wet, null, null], 0, 1.0, cover=0.5)["2025-12-31"]
check(d["p_wet"] == 1.0 and d["water_in"] == [0.28, 0.28, 0.28],
      "F-11 same members, coverage 50%: 100% wet, 0.28/0.28/0.28 (was 60%, 0.00/0.28/0.28)")
d = ff.reduce_days(h, [[0.0] * 25] * 5, 0, 1.0)["2025-12-31"]
check(d["p_wet"] == 0.0, "F-11 five measured-dry members: 0% wet")
check(ff.reduce_days(h, [null] * 5, 0, 1.0) == {}, "F-11 five missing members: no value at all")
half = [None if i % 2 else 1.0 for i in range(25)]
d = ff.reduce_days(h, [wet] * 9 + [half], 0, 1.0)["2025-12-31"]
check(d["water_in"] == [0.28, 0.28, 0.28] and d["n_valid"] == 9,
      "F-11 one member missing every other hour: left out, not summed short")

mt = fn.MT
t0 = dt.datetime(2026, 12, 13, 0, tzinfo=mt)
times = [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(72)]
pr = [0.02] * 72
pr[20] = None
nbm = fn.reduce({"hourly": {"time": times, "precipitation": pr, "snowfall": [0.2] * 72,
                            "temperature_2m": [20] * 72}}, dt.datetime(2026, 12, 13, 12, tzinfo=mt), 2)
check(nbm["days"][0]["water_in"] is None and nbm["days"][0]["snow_in"] == 4.8 and nbm["days"][1]["water_in"] == 0.48,
      "F-11 NBM: a missing hour blanks that morning's water, not the next one's")

# ---------- F-04: skew flag ----------
t = {"rows": {"P25": [0.0], "P50": [0.1], "P75": [0.4]}}
r = fu.split_at(t, 0)
check(r is not None and "GEFS" not in r[1] and "ECMWF" not in r[1], f"F-04 split_at says '{r[1]}', no family")
zero = [0.0] * 3
tab = {"times": ["2026-12-14T00:00Z", "2026-12-14T06:00Z", "2026-12-14T12:00Z"],
       "rows": {"Min": zero, "P10": zero, "P25": [0, 0, 0.0], "P50": [0, 0, 0.1], "P75": [0, 0, 0.4],
                "P90": [0, 0, 0.6], "Max": [0, 0, 0.9]}}
cur = {"run": "2026121400", "point": "test", "tables": {k: tab for k in fu.TABLES}}
page = fu.render_alta(cur, [cur])
flag = next(line for line in page.splitlines() if line.startswith("**SKEW"))
check("GEFS" not in flag.split("name a family")[0] and "P50 is roughly" not in page,
      "F-04 rendered flag names no family and drops the P50 = ECMWF line")

# ---------- F-01: terrain ----------
check(ff.terrain_class(SITES["CABTP"], IFS, 3011) == "ground", "F-01 CABTP 700 hPa at 3,011 m: under model ground")
check(ff.terrain_class(SITES["SCEC2"], IFS, 3023) == "ground", "F-01 SCEC2 3,023 m: under model ground")
check(ff.terrain_class(SITES["CO070"], IFS, 3024) == "ground", "F-01 CO070 3,024 m: under model ground")
check(ff.terrain_class(SITES["JHRV"], IFS, 3005) == "below", "F-01 JHRV 3,005 m: regional flow below the summit")
check(ff.terrain_class(SITES["STORM"], IFS, 3019) == "below", "F-01 STORM 3,019 m: regional flow below the summit")
check(ff.terrain_class(SITES["CLN"], IFS, 3049) == "ok", "F-01 CLN 3,049 m: above grid and target")
check(ff.terrain_class(SITES["SMASS"], IFS, 3032) == "ok", "F-01 SMASS 3,032 m: above grid and target")
check(ff.terrain_class(SITES["JHRV"], IFS, None) is None, "F-01 no height: no class (old stored runs)")


def step(valid, z, wet=0.8, wind=45):
    return {"valid": valid, "dir": 250, "agree": 0.9, "wind": [wind - 10, wind, wind + 10],
            "temp": [-12, -10, -8], "wet": wet, "wet_n": 51, "n": 51, "z700": z}


tcfg = dict(CFG, models=[m for m in CFG["models"] if m.get("table", True)])
run_of = lambda code, z: {m["id"]: {"run": "2026121400", "sites": {code: {"grid": [39.75, -105.75],  # noqa: E731
                          "steps": [step("2026-12-14T18:00Z", z)]}}} for m in tcfg["models"]}
page = ff.render_site(SITES["CABTP"], run_of("CABTP", 3011), tcfg, [])
row = page.splitlines()[-1]
check("below ground" in row and "45/" not in row and "80%" in row,
      "F-01 CABTP page hides wind and temperature, keeps the wet share")
page = ff.render_site(SITES["JHRV"], run_of("JHRV", 3005), tcfg, [])
check("regional flow on 1/1 steps, 118–118 m below the target" in page and "**35/45/55**" in page,
      "F-01 JHRV page keeps the wind (and the P6 bold) and labels it regional flow")
summ = ff.render_summary(run_of("CABTP", 3011), dict(tcfg, sites=[SITES["CABTP"]]), {})
check("under the model's ground" in summ and "45/" not in summ, "F-01 summary hides CABTP wind")

# ---------- F-06: partial runs and the NBM page ----------
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "latest").mkdir()
    (root / "latest" / "nbm.md").write_text("old NBM page\n")
    init = dt.datetime(2026, 12, 13, 12, tzinfo=dt.timezone.utc)
    stored = {m["id"]: None for m in CFG["models"]}

    def meta(mid):
        return (init, init + dt.timedelta(days=15)) if mid in (IFS, "ecmwf_aifs025_ensemble") else (None, None)

    fail = {"JHRV"}
    calls = []

    def site_data(site, models, days):
        calls.append(site["code"])
        if site["code"] in fail:
            return None
        n = 24 * days
        hh = {"time": hourly(n, init.replace(hour=0))}
        for m in models:
            suf = f"_{m['id']}" if len(models) > 1 else ""
            for v, val in (("wind_speed_700hPa", 30.0), ("wind_direction_700hPa", 250.0),
                           ("temperature_700hPa", -10.0), ("precipitation", 0.5), ("geopotential_height_700hPa", 3000.0)):
                hh[f"{v}{suf}"] = [val] * n
                for k in range(1, 51):
                    hh[f"{v}_member{k:02d}{suf}"] = [val] * n
        return {"latitude": site["lat"], "longitude": site["lon"], "elevation": site.get("target_m"), "hourly": hh}

    ff.model_meta, ff.model_run, ff.fetch_site = meta, (lambda mid: meta(mid)[0]), site_data
    ff.time.sleep = lambda s: None
    sys.argv = ["fetch_flow.py", str(HERE / "flow.json"), str(root)]
    with contextlib.redirect_stdout(io.StringIO()):
        ff.main()
    saved = json.loads((root / "runs" / IFS / "2026121312.json").read_text())
    check(saved.get("missing") == ["JHRV"], "F-06 a run with one failed site is stored with missing = JHRV")
    check((root / "latest" / "nbm.md").read_text() == "old NBM page\n", "F-06 the flow step leaves nbm.md alone")
    page = (root / "latest" / "JHRV.md").read_text()
    check("No IFS or AIFS data for this site" in page, "F-06 the JHRV page says its ECMWF data is missing")
    check("No data for this site in the latest IFS, AIFS run" in (root / "latest" / "trend.md").read_text(),
          "F-06 trend.md says the JHRV columns use the other models only")
    man = json.loads((root / "manifest.json").read_text())
    check(man["flow_status"][IFS]["sites_missing"] == ["JHRV"], "F-06 manifest lists the missing site")
    fail.clear()
    calls.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        ff.main()
    saved = json.loads((root / "runs" / IFS / "2026121312.json").read_text())
    check(calls == ["JHRV"] and "missing" not in saved and saved["sites"]["JHRV"]["steps"],
          "F-06 the next check fetches only JHRV and completes the run")
    fn.get_json = lambda *a, **k: None
    fn.time.sleep = lambda s: None
    sys.argv = ["fetch_nbm.py", str(HERE / "flow.json"), str(root)]
    with contextlib.redirect_stdout(io.StringIO()):
        fn.main()
    man = json.loads((root / "manifest.json").read_text())
    check(man["nbm"]["status"] == "failed" and (root / "latest" / "nbm.md").exists(),
          "F-06 a failed NBM fetch is recorded and the previous page stays")

print("all checks passed")
