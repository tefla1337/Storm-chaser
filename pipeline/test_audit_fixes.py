#!/usr/bin/env python3
"""Regression checks for the Tier 1 and Tier 2 audit fixes (Dec 13 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_audit_fixes.py   (exits 1 on the first failure)

F-01 700 hPa vs terrain · F-04 Alta skew flag names no family · F-06 partial runs retried, nbm.md kept
F-11 missing members are not dry members (flow and NBM). Tier 2: F-02 durable score ledger, F-08 matched
NBM baseline and fixed stations, F-13 consecutive-date water, F-12 DST-safe windows, F-05 stability,
F-03 coverage-based climatology."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_climo as bc  # noqa: E402
import fetch_flow as ff  # noqa: E402
import fetch_nbm as fn  # noqa: E402
import fetch_obs as fo  # noqa: E402
import fetch_utah_text as fu  # noqa: E402
import score_forecasts as sf  # noqa: E402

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
t0 = dt.datetime(2026, 12, 13, 7, tzinfo=dt.timezone.utc)  # NBM is requested in GMT (F-12): 00:00 MT
times = [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(72)]
pr = [0.02] * 72
pr[20] = None
nbm = fn.reduce({"hourly": {"time": times, "precipitation": pr, "snowfall": [0.2] * 72,
                            "temperature_2m": [20] * 72}}, dt.datetime(2026, 12, 13, 12, tzinfo=mt), 2, t0 + dt.timedelta(days=9))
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
    (root / "latest" / "nws.md").write_text("old NWS page\n")
    # A recent 12z run, not a fixed date: fetch_flow prunes runs older than keep_days (7) by the real clock,
    # so a fixed init deletes its own file once the date is a week old (failed on main Dec 20 2026, 13:19Z).
    init = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0)
    stamp = init.strftime("%Y%m%d%H")
    stored = {m["id"]: None for m in CFG["models"]}

    def meta(mid):
        return (init, init + dt.timedelta(days=15)) if mid in (IFS, "ecmwf_aifs025_ensemble") else (None, None)

    fail = {"JHRV"}
    calls = []

    def site_data(site, models, days, past_days=0):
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
    saved = json.loads((root / "runs" / IFS / f"{stamp}.json").read_text())
    check(saved.get("missing") == ["JHRV"], "F-06 a run with one failed site is stored with missing = JHRV")
    check((root / "latest" / "nbm.md").read_text() == "old NBM page\n", "F-06 the flow step leaves nbm.md alone")
    check((root / "latest" / "nws.md").exists() and (root / "latest" / "nws.md").read_text() == "old NWS page\n", "F-06 the flow step leaves nws.md alone")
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
    saved = json.loads((root / "runs" / IFS / f"{stamp}.json").read_text())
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


# ================= Tier 2 =================
def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note\n"
ROW = "2026-12-13,CLN,2026-12-14,2026-12-16,0.30,0.12,0.55,4,medium,system,test\n"


def snap(stations):
    return json.dumps({"fetched": "x", "stations": {t: {"site": "CLN", "daily_water": w, "daily_depth": {}}
                                                     for t, w in stations.items()}})


def score(main, obs, flow=""):
    sys.argv = ["score_forecasts.py", str(main), str(obs), str(flow)]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    with (obs / "scores" / "scored.csv").open() as f:
        return list(__import__("csv").DictReader(f))


DAYS = {"2026-12-14": 0.1, "2026-12-15": 0.1, "2026-12-16": 0.1}
with tempfile.TemporaryDirectory() as tmp:  # F-02: scores survive the snapshot window
    t = pathlib.Path(tmp)
    write(t / "main/live/forecasts.csv", HEAD + ROW)
    write(t / "obs/daily/2026-12-17.json", snap({"766:UT:SNTL": DAYS}))
    first = score(t / "main", t / "obs")
    (t / "obs/daily/2026-12-17.json").unlink()
    write(t / "obs/daily/2027-02-15.json", snap({"766:UT:SNTL": {"2027-02-15": 0.0}}))
    second = score(t / "main", t / "obs")
    ledger = (t / "obs/scores/ledger.csv").read_text().splitlines()
    check(len(first) == 1 and len(second) == 1 and second[0]["obs_water"] == "0.3" and len(ledger) == 2,
          "F-02 the scored row survives its snapshot's expiry (one ledger entry, obs 0.30)")
    entry = next(__import__("csv").DictReader(ledger))
    check(json.loads(entry["daily"])["766:UT:SNTL"]["2026-12-16"] == 0.1 and entry["snapshots"] == "2026-12-17..2026-12-17",
          "F-02 the ledger keeps the station-day values and the snapshot they came from")

with tempfile.TemporaryDirectory() as tmp:  # F-08: fixed station set, no mean of fewer stations
    t = pathlib.Path(tmp)
    write(t / "main/live/forecasts.csv", HEAD + ROW)
    write(t / "obs/daily/2026-12-17.json", snap({"766:UT:SNTL": DAYS, "1308:UT:SNTL": {"2026-12-14": 0.3}}))
    rows = score(t / "main", t / "obs")
    card = (t / "obs/latest/scorecard.md").read_text()
    check(rows == [] and "no water for 1308:UT:SNTL on 2026-12-15" in card,
          "F-08 a station missing a day makes the row unscorable, with the reason, not a mean of one station")
    check("conditional on that rule" in card, "F-09 the scorecard names its scored population")

with tempfile.TemporaryDirectory() as tmp:  # F-08: the Blend the brief saw, over the same days
    t = pathlib.Path(tmp)
    write(t / "main/live/forecasts.csv", HEAD + ROW)
    write(t / "main/live/briefs/2026-12-13.inputs.json", json.dumps({
        "issued_utc": "2026-12-13T17:18:12Z", "nbm": {"snapshot": "202612131715"},
        "snotel": {"CLN": ["766:UT:SNTL"]}}))
    hrs = 24 * 5
    t0 = "2026-12-13T07:00Z"  # 00:00 MT Dec 13; value at hour i covers the hour ending at t0 + i h
    water = [0.01] * hrs
    write(t / "flow/runs/nbm/202612131715.json", json.dumps({"sites": {"CLN": {
        "days": [], "hourly_water": {"t0": t0, "in": water}}}}))
    write(t / "flow/runs/nbm/202612131750.json", json.dumps({"sites": {"CLN": {
        "days": [], "hourly_water": {"t0": t0, "in": [0.05] * hrs}}}}))
    write(t / "obs/daily/2026-12-17.json", snap({"766:UT:SNTL": DAYS, "1308:UT:SNTL": {}}))
    rows = score(t / "main", t / "obs", t / "flow")
    fz = json.loads((t / "obs/scores/nbm_frozen.json").read_text())
    v = next(iter(fz.values()))
    check(v == {"value": 0.72, "method": "matched", "snapshot": "202612131715"},
          "F-08 baseline = the 17:15 snapshot the brief read, 72 h of the forecast's own days (0.72\"), not 17:50's")
    check(rows and rows[0]["nbm_method"] == "matched" and rows[0]["iscore"] == "0.43",
          "F-08 the row is scored on the issued station only, with an interval score (0.43)")
    check(sf.interval_score(0.12, 0.55, 0.80) == 0.43 + 10 * 0.25, "F-08 interval score adds 10x the miss beyond P90")

    check("vs NBM" in (t / "obs/latest/scorecard.md").read_text().split("| All |")[1].splitlines()[0],
          "F-08 an exact issue snapshot and complete hours enter the comparison")
    (t / "flow/runs/nbm/202612131715.json").unlink()
    cached = score(t / "main", t / "obs", t / "flow")
    check(cached == rows, "F-08 a valid frozen match survives source expiry")
    write(t / "main/live/briefs/2026-12-13.inputs.json", json.dumps({"nbm": {"snapshot": "202612131700"}}))
    cached = score(t / "main", t / "obs", t / "flow")
    check(cached[0]["nbm_method"] == "unverified" and "no matched NBM pairs" in
          (t / "obs/latest/scorecard.md").read_text(), "F-08 a mismatched ledger ID cannot enter the comparison")

# A plausible earlier run exists in every case. Only the issued snapshot is eligible.
old = {"hourly_water": {"t0": t0, "in": [0.02] * hrs}}
for case in ("missing file", "missing ID", "no record", "incomplete hours", "shifted"):
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        write(t / "main/live/forecasts.csv", HEAD + ROW)
        write(t / "obs/daily/2026-12-17.json", snap({"766:UT:SNTL": DAYS}))
        write(t / "flow/runs/nbm/202612131700.json", json.dumps({"sites": {"CLN": old}}))
        if case != "no record":
            rec = {"issued_utc": "2026-12-13T17:18:12Z", "nbm": {}}
            if case != "missing ID":
                rec["nbm"]["snapshot"] = "202612131715"
            write(t / "main/live/briefs/2026-12-13.inputs.json", json.dumps(rec))
        if case in ("shifted", "incomplete hours"):
            site = {"days": [{"morning": f"2026-12-{day}", "water_in": 0.1} for day in (15, 16, 17)]}
            if case == "incomplete hours":
                site["hourly_water"] = {"t0": t0, "in": [0.01] * 50 + [None] + [0.01] * 69}
            write(t / "flow/runs/nbm/202612131715.json", json.dumps({"sites": {"CLN": site}}))
        rows = score(t / "main", t / "obs", t / "flow")
        card = (t / "obs/latest/scorecard.md").read_text()
        frozen = json.loads((t / "obs/scores/nbm_frozen.json").read_text())
        check(len(rows) == 1 and rows[0]["obs_water"] == "0.3" and "no matched NBM pairs" in card
              and (rows[0]["nbm_method"] == "shifted" if case == "shifted" else not frozen),
              f"F-08 {case} keeps the forecast score without a matched comparison")

# An otherwise exact snapshot must cover every elapsed hour of the local day.
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    rec = {"nbm": {"snapshot": "202612131715"}}
    for day, start, hours, expected in (("2027-03-14", "07", 23, 0.23),
                                        ("2027-11-07", "06", 25, 0.25),
                                        ("2027-11-07", "06", 24, None)):
        site = {"hourly_water": {"t0": f"{day}T{start}:00Z", "in": [0.01] * (hours + 1)}}
        write(t / "runs/nbm/202612131715.json", json.dumps({"sites": {"CLN": site}}))
        result = sf.nbm_for({"site": "CLN", "start": day, "end": day}, t, rec)
        check((result[0] if result else None) == expected, f"F-08 {hours} hours available on {day}")

# ---------- F-13: daily water needs consecutive dates ----------
dw = fo.daily_water({"2026-12-10": 20.0, "2026-12-11": 20.3, "2026-12-13": 21.0})
check(dw == {"2026-12-11": 0.3}, "F-13 a missing date gives no daily value, not a two-day total on the 13th")

# ---------- F-12: DST-safe windows ----------
mdt = [f"2027-03-{d:02d}T{h:02d}:00Z" for d in (20, 21) for h in (0, 6, 12, 18)]
tabm = {"times": mdt, "rows": {k: [0.0] * 8 for k in fu.ROWS}}
pg = fu.render_alta({"run": "2027032000", "point": "t", "tables": {k: tabm for k in fu.TABLES}},
                    [{"run": "2027032000", "point": "t", "tables": {k: tabm for k in fu.TABLES}}])
check(pg.count("| Fri 03/19 18 |") == 1 and pg.count("| Sat 03/20 18 |") == 1,
      "F-12 Alta daily rows still appear after the DST change (18 MDT = 00 UTC)")
t0 = dt.datetime(2027, 3, 12, 7, tzinfo=dt.timezone.utc)
times = [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(96)]
nb = fn.reduce({"hourly": {"time": times, "precipitation": [0.01] * 96}}, dt.datetime(2027, 3, 13, 5, tzinfo=mt), 2, t0 + dt.timedelta(days=9))
check(nb["days"][0]["morning"] == "2027-03-13" and nb["days"][1]["water_in"] == 0.23,
      "F-12 NBM ski morning across spring-forward is a 23-hour day (0.23\"), and isn't dropped")

# ---------- F-05: stability ----------
day = "2026-12-20"
mk = lambda rc, p: {"run": rc, "sites": {"CLN": {"days": {day: {"hours": 24, "p_wet": p, "water_in": [0.1, 0.3, 0.6]}}}}}  # noqa: E731
hist = {"A": {"2026121300": mk("2026121300", .3), "2026121400": mk("2026121400", .7)},
        "B": {"2026121300": mk("2026121300", 1.0), "2026121400": mk("2026121400", .6)},
        "C": {"2026121300": mk("2026121300", .6), "2026121400": mk("2026121400", .6)}}
tc = {"models": [{"id": x, "label": x} for x in "ABC"], "sites": [{"code": "CLN", "name": "A", "for": "A"}], "trend_days": 10}
line = next(x for x in ff.render_trend(tc, hist).splitlines() if x.startswith("| Sun"))
check("+0 pts (27 typ)" in line and "| high" not in line and "(3)" in line,
      "F-05 +40/-40/0 reads 0 net, 27 typical, not high confidence, 3 models")

# ---------- F-03: climatology by coverage ----------
daily = {}
evs = {2021: [dt.date(2021, 12, 1), dt.date(2022, 1, 1), dt.date(2022, 2, 1), dt.date(2022, 3, 1)],
       2022: [dt.date(2023, 1, 15)], 2023: []}
for y, e in evs.items():
    x = dt.date(y, 11, 1)
    while x <= dt.date(y + 1, 4, 30):
        daily[x] = {"water": 1.0 if x in e else 0.0}
        x += dt.timedelta(1)
c = bc.climo(daily, "water", 3, 0.5)
check(c["seasons"] == 3 and abs(c["per_season"]["rare"] - 5 / 3) < 1e-9 and c["season_best_median"] == 1.0,
      "F-03 a quiet full season counts: 3 seasons, 5 events / 3 = 1.67 a season")
for x in [dt.date(2021, 12, 1) + dt.timedelta(i) for i in range(30)]:
    daily[x]["water"] = None
c = bc.climo(daily, "water", 3, 0.5)
check(c["seasons"] == 2 and c["left_out"] == 1, "F-03 a season with a 30-day gap is left out and counted")
sd = bc.snotel_daily({"PREC": {dt.date(2026, 1, 1): 10.0, dt.date(2026, 1, 2): 10.5},
                      "TAVG": {}, "SNWD": {dt.date(2026, 1, 1): 40, dt.date(2026, 1, 2): 45}})
check(sd[dt.date(2026, 1, 2)]["cold_snow"] is None and sd[dt.date(2026, 1, 2)]["water"] == 0.5,
      "F-13 no temperature = unknown cold snow, not zero; water still counts")

# ---------- Stale Utah ensemble (IMPROVE, Dec 14 2026) ----------
import issue_record as ir  # noqa: E402
now = dt.datetime(2026, 12, 14, 17, 20, tzinfo=dt.timezone.utc)
check(fu.stale_note("2026121300", now) and "STALE" in fu.stale_note("2026121300", now) and "41 h" in fu.stale_note("2026121300", now),
      "stale: a 41 h old run (00z Dec 13 at 17:20Z Dec 14, the real case) gets a STALE line")
check(fu.stale_note("2026121300", dt.datetime(2026, 12, 14, 4, 0, tzinfo=dt.timezone.utc)) is None,
      "stale: a 28 h old run (late 12z post still pending) is not flagged")
check(ir.alta_stale("# Alta-Collins (20261213 00z)\n", 41.3) and not ir.alta_stale("# Alta-Collins\n", 20.0),
      "stale: issue record flags by run age even with no notice on the page")
check(ir.alta_stale("# x\n\n**The fetch at Mon 12/14 10:00 MT failed (timeout); this is", 5.0),
      "stale: a failed-fetch notice still flags a young run")

t0 = dt.datetime(2026, 12, 13, 0, tzinfo=dt.timezone.utc)
check(fu.stale_note("2026121300", t0 + dt.timedelta(hours=30)) is None
      and not ir.alta_stale("# x\n", fu.run_age_h("2026121300", t0 + dt.timedelta(hours=30))),
      "stale: exactly 30:00 is fresh in both alta.md and the issue record")
pr = ir.plumes_record("# Alta-Collins: Utah Snow Ensemble numbers (20261213 00z)\n", {},
                      t0 + dt.timedelta(hours=30, minutes=1), None)
check(fu.stale_note("2026121300", t0 + dt.timedelta(hours=30, minutes=1)) and pr["alta_stale"]
      and pr["alta_age_h"] == 30.0,
      "stale: 30:01 is stale in both, though the stored age rounds to 30.0 (raw age compared, ChatGPT review)")
pr = ir.plumes_record("# Alta-Collins: Utah Snow Ensemble numbers (20261213 00z)\n", {}, t0 + dt.timedelta(hours=30), None)
check(not pr["alta_stale"] and pr["alta_age_h"] == 30.0, "stale: issue record at exactly 30:00 is fresh")
check("no newer run archived" in fu.stale_note("2026121300", now, failed=True)
      and "has posted" not in fu.stale_note("2026121300", now, failed=True),
      "stale: after a failed fetch the note says no newer run archived, not that none posted")

# --- The issue record's arguments (Dec 26 2026): `--help` once wrote live/briefs/--help.inputs.json
with tempfile.TemporaryDirectory() as td:
    keep, argv, ir.ROOT = ir.ROOT, sys.argv, pathlib.Path(td)          # no repo there: nothing is fetched, nothing real is written
    (ir.ROOT / "pipeline").mkdir()
    (ir.ROOT / "pipeline" / "obs.json").write_text('{"sites": []}')
    briefs = ir.ROOT / "live" / "briefs"
    briefs.mkdir(parents=True)
    (ir.ROOT / "live" / "forecasts.csv").write_text("issued,site,start,end,source\n")

    def record(*args):
        """(exit code, everything printed, the files it left)"""
        said, sys.argv = io.StringIO(), ["issue_record.py", *args]
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            try:
                ir.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, said.getvalue(), sorted(p.name for p in briefs.iterdir())
    try:
        for bad in (["--help"], ["-h"], ["today"], ["2026-13-40"], ["--dry-run"], ["--rep"], ["2026-12-26", "2026-12-27"], ["2026-12-26", "--dry-run"]):
            code, said, left = record(*bad)
            check(code == (0 if bad[0] in ("--help", "-h") else 2) and "usage:" in said and left == [], f"issue record: {' '.join(bad)} prints the usage and writes nothing")
        check(record("2026-12-26", "--replace")[::2] == (0, ["2026-12-26.inputs.json"]), "issue record: a date still writes that day's file")
        check(record()[0] == 0 and (briefs / f"{dt.datetime.now(ir.MT).date()}.inputs.json").exists(), "issue record: no argument still writes today's")
    finally:
        ir.ROOT, sys.argv = keep, argv

# --- Data-branch checkout guard (Dec 14 2026): a failed read must stop the job, never start an empty branch
import os  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

GUARD = str(HERE / "checkout_branch.sh")
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    g = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "init.defaultBranch=main"]
    src = td / "src"
    src.mkdir()
    subprocess.run(g + ["init", "-q", "-b", "obs", str(src)], check=True)
    (src / "scores").mkdir()
    (src / "scores" / "ledger.csv").write_text("kept\n")
    subprocess.run(g + ["-C", str(src), "add", "-A"], check=True)
    subprocess.run(g + ["-C", str(src), "commit", "-qm", "obs"], check=True)
    remote = td / "remote.git"
    subprocess.run(g + ["clone", "-q", "--bare", str(src), str(remote)], check=True)
    url = f"file://{remote}"
    env = dict(os.environ, CHECKOUT_RETRY_S="0")

    r = subprocess.run(["bash", GUARD, url, "obs", str(td / "a")], env=env, capture_output=True, text=True)
    check(r.returncode == 0 and (td / "a" / "scores" / "ledger.csv").read_text() == "kept\n",
          "guard: an existing branch is checked out with its files")

    r = subprocess.run(["bash", GUARD, url, "newlane", str(td / "b")], env=env, capture_output=True, text=True)
    head = subprocess.run(["git", "-C", str(td / "b"), "symbolic-ref", "--short", "HEAD"], capture_output=True, text=True)
    check(r.returncode == 0 and head.stdout.strip() == "newlane" and not any(x.name != ".git" for x in (td / "b").iterdir()),
          "guard: a branch the remote says doesn't exist starts empty (first run)")

    r = subprocess.run(["bash", GUARD, f"file://{td}/gone.git", "obs", str(td / "c")], env=env, capture_output=True, text=True)
    check(r.returncode != 0 and not (td / "c").exists(),
          "guard: an unreachable remote stops the job and leaves no folder to publish")

    # The branch exists but the clone itself fails twice: a stand-in git that refuses `clone`.
    fake = td / "bin"
    fake.mkdir()
    real = shutil.which("git")
    (fake / "git").write_text(f'#!/usr/bin/env bash\nfor a in "$@"; do [ "$a" = clone ] && exit 128; done\nexec {real} "$@"\n')
    (fake / "git").chmod(0o755)
    env2 = dict(env, PATH=f"{fake}:{os.environ['PATH']}")
    r = subprocess.run(["bash", GUARD, url, "obs", str(td / "d")], env=env2, capture_output=True, text=True)
    check(r.returncode != 0 and not (td / "d").exists(),
          "guard: a clone that fails twice on an existing branch stops the job (the old fallback started empty here)")

    # What the old one-liner did in that same situation, for the record: it produced an empty folder.
    old = f'git clone --depth 1 --branch obs "{url}" "{td}/e" || {{ mkdir "{td}/e" && cd "{td}/e" && git init -q -b obs; }}'
    r = subprocess.run(["bash", "-c", old], env=env2, capture_output=True, text=True)
    check(r.returncode == 0 and (td / "e").exists() and not (td / "e" / "scores").exists(),
          "guard: the old `clone || start empty` line reproduces the wipe (exit 0, empty folder)")

print("all checks passed")
