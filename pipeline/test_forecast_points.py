#!/usr/bin/env python3
"""Checks for the point-forecast lanes' own points (flow.json `fcst_point`; Aybars, Dec 21 2026). No network, no pytest:
python3 pipeline/test_forecast_points.py   (exits 1 on the first failure)

1. Copper, A-Basin and Winter Park are asked for at the resort by the NBM and NWS lanes; the other five are unchanged.
2. The plume, flow and archive readers still get the plume site.
3. The pages name the point; a stored NWS grid from another point is never carried, compared or used for its cell.
4. A value stored at the old point is labelled on the scorecard and never averaged with the new point's.
5. Those three sites are also read at the plume site (`gauge_check`): NBM water is scored on that read, NBM snow on the
   resort's, a missing one is never replaced by the resort's, and a run without the key scores as before."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_flow as ff  # noqa: E402
import fetch_nbm as fn  # noqa: E402
import fetch_nws as fw  # noqa: E402
import nws_rows as nr  # noqa: E402
import score_forecasts as sf  # noqa: E402

UTC = dt.timezone.utc
CFG = json.loads((HERE / "flow.json").read_text())
SITES = {s["code"]: s for s in CFG["sites"]}
HP = {p["code"]: p for p in json.loads((HERE.parent / "research" / "hrrr_points.json").read_text())["points"]}
MOVED = {"CO070": ("R-COPPER", "7.3"), "SCEC2": ("R-ABASIN", "6.4"), "CABTP": ("R-WINTERPARK", "8.4")}
# the plume sites as they were before the change: every other lane reads these
PLUME = {"CLN": (40.577, -111.638, "Alta-Collins"), "JHRV": (43.595, -110.87, "JHMR-Rendezvous Bowl"),
         "GTFM": (43.787, -110.934, "Freds Mt"), "STORM": (40.455, -106.744, "Storm Peak Lab"),
         "CABTP": (39.798, -105.777, "Berthoud Pass"), "SCEC2": (39.68, -105.91, "E Eisenhower Tunnel"),
         "CO070": (39.531, -106.216, "Vail Pass"), "SMASS": (39.19, -106.95, "Snowmass Cirque")}
POINT = {c: (HP[MOVED[c][0]]["lat"], HP[MOVED[c][0]]["lon"]) if c in MOVED else PLUME[c][:2] for c in PLUME}


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- 1. the two point lanes ----------
asked = []


def nothing(url, *a, **k):
    asked.append(url)
    return None


real_nbm, real_nws, real_flow = fn.get_json, fw.get_json, ff.get_json
fn.get_json = fw.get_json = ff.get_json = nothing
for code, s in SITES.items():
    asked.clear()
    fn.fetch(s, dict(CFG["nbm"], forecast_days=[11]))
    q = urllib.parse.parse_qs(urllib.parse.urlparse(asked[0]).query)
    check((float(q["latitude"][0]), float(q["longitude"][0])) == POINT[code], f"NBM asks for {code} at {POINT[code]}")
    asked.clear()
    fw.fetch_site(s, CFG["nws"], dt.datetime(2026, 12, 22, tzinfo=UTC), None)
    check(asked == [f"{fw.API}/points/{POINT[code][0]},{POINT[code][1]}"], f"NWS asks for {code} at {POINT[code]}")
    if code in MOVED:
        p, row = s["fcst_point"], HP[MOVED[code][0]]
        check(all(p[k] == row[k] for k in ("lat", "lon", "name", "elev_m")) and p["source"].endswith(row["code"]),
              f"{code} fcst_point is the {row['code']} row of research/hrrr_points.json")

# ---------- 2. everyone else ----------
check({c: (s["lat"], s["lon"], s["name"]) for c, s in SITES.items()} == PLUME, "flow.json lat/lon/name are the plume sites")
for code, s in SITES.items():
    asked.clear()
    ff.fetch_site(s, CFG["models"], 16)
    ff.fetch_site({k: v for k, v in s.items() if k != "fcst_point"}, CFG["models"], 16)
    check(asked[0] == asked[1] and f"latitude={PLUME[code][0]}&longitude={PLUME[code][1]}&" in asked[0],
          f"the 700 hPa flow request for {code} is unchanged")
fn.get_json, fw.get_json, ff.get_json = real_nbm, real_nws, real_flow
users = {f.name for f in HERE.glob("*.py") if "fcst_point" in f.read_text() and not f.name.startswith("test_")}
# app_maps.py and app_data.py (the web app) put the resort on the map and read NOAA's NBM and ECMWF's snow there; their Utah and flow numbers don't use it.
# side_by_side.py asks the scorer which points moved (its fcst_points), only to leave out the rows read at the old ones; its Utah numbers don't use it.
# utah_snow_save.py asks Utah's point tool for any point, so it asks for the resort; it reads no plume.
check(users == {"avalanche.py", "fetch_nbm.py", "fetch_nws.py", "rrfs_save.py", "score_forecasts.py", "app_maps.py", "app_data.py", "side_by_side.py", "utah_snow_save.py"},
      "no plume, flow, archive or replay reader looks at fcst_point (rrfs_save.py adds it as a second point, test_rrfs_save.py)")

# ---------- 3. pages and stored runs ----------
NOW = dt.datetime(2026, 12, 23, 17, 0, tzinfo=UTC)
two = [SITES["CO070"], SITES["CLN"]]
nbm = {"grid_elev_ft": 11000, "days": [{"morning": "2026-12-24", "water_in": 0.1, "snow_in": 1.0, "snow_day_in": 0.0,
                                        "t_lo_f": 1, "t_hi_f": 9, "fzl_min_ft": None, "gust_max_mph": 20}]}
COPPER = "read at the resort (Copper Mountain 39.47859, -106.16511), 7.3 km from the plume site Vail Pass"
page = fn.render(CFG["nbm"], two, {"CO070": nbm, "CLN": nbm}, NOW, NOW)
check("## CO070 · Copper Mountain (Copper)" in page and COPPER in page, "nbm.md names Copper's point and its distance")
check("## CLN · Alta-Collins (Alta/Snowbird)\nCell 11,000 ft, read at the plume site" in page, "nbm.md says Alta is at the plume site")
for code, (_, km) in MOVED.items():
    check(f"{km} km from the plume site {PLUME[code][2]}" in fn.read_at(SITES[code]), f"{code} is {km} km from its plume site")

GRID = {"wfo": "BOU", "x": 1, "y": 2, "elev_ft": 11000, "update": "2026-12-23T12:00:00+00:00", "text_update": None,
        "fetched": "2026-12-23T16:00+00:00", "periods": [],
        "rows": [{"t": "2026-12-23T12:00Z", "sky": [1, 1], "t_lo_f": 1, "t_hi_f": 2, "wind_mph": 3, "wind_dir": "N",
                  "gust_mph": 4, "pop": 5, "qpf_in": 0, "snow_in": 0, "snow_level_ft": None, "wx": ""}]}
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "runs/nws").mkdir(parents=True)
    (root / "runs/nws/202612231600.json").write_text(json.dumps({"sites": {"CO070": GRID, "CLN": GRID}}))   # before the move
    got = {}

    def go(now, answer):
        def fetch(s, cfg, when, prev):
            got[s["code"]] = prev
            return dict(GRID, fetched=when.isoformat()) if answer(s["code"]) else None
        with contextlib.redirect_stdout(io.StringIO()):
            fw.run(dict(CFG, sites=two), root, now, fetch=fetch)
        return (root / "latest/nws.md").read_text(), sorted((root / "runs/nws").glob("*.json"))

    page, runs = go(NOW, lambda c: c == "CLN")
    check(got == {"CO070": None, "CLN": ("BOU", 1, 2)}, "NWS a cell stored at the old point is not used for the new one")
    check("never fetched at this point (read at the resort (Copper" in page and len(runs) == 1,
          "NWS an old-point grid is not carried onto the page as the resort's")
    page, runs = go(NOW + dt.timedelta(hours=1), lambda c: True)
    check(len(runs) == 2, "NWS the first grid at the new point is stored though its issue time is the old one's")
    saved = json.loads(runs[-1].read_text())["sites"]
    check(saved["CO070"]["point"] == {"lat": 39.47859, "lon": -106.16511, "name": "Copper Mountain"}
          and saved["CLN"]["point"]["name"] == "Alta-Collins", "NWS every stored site keeps its point")
    check(COPPER in page and "read at the plume site" in page.split("## CLN")[1] and "at the plume sites" not in page
          and "(site 11,266 ft)" in page, "nws.md names each site's point and the resort point's height")
    go(NOW + dt.timedelta(hours=2), lambda c: False)
    page, runs = go(NOW + dt.timedelta(hours=2), lambda c: c == "CLN")
    check(got["CO070"] == ("BOU", 1, 2) and "not refreshed this run" in page.split("## CLN")[0] and len(runs) == 2,
          "NWS a grid stored at the new point is carried as before")

    def answers(url, *a, **k):
        t0 = dt.datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=1)
        times = [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(72)]
        return {"elevation": 3000, "hourly": {"time": times, **{v: [0.0] * 72 for v in fn.VARS}}} if "forecast" in url else None
    run_at = dt.datetime.now(UTC).timestamp()     # one run throughout: a label that moves mid-fetch is not stored

    def counted(url, *a, **k):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        if "latitude" not in q:
            return {"last_run_initialisation_time": run_at}   # the model run's time
        at = (float(q["latitude"][0]), float(q["longitude"][0]))
        reads.append(at)
        d = answers(url)
        if at == dead[0]:
            return None
        d["hourly"]["precipitation"] = [0.02 if at in RESORTS else 0.01] * 72
        return d

    RESORTS, reads, dead = {POINT[c] for c in MOVED}, [], [None]
    fn.get_json, argv = counted, sys.argv
    sys.argv = ["fetch_nbm.py", str(HERE / "flow.json"), str(root)]
    with contextlib.redirect_stdout(io.StringIO()):
        fn.main()
    first = json.loads(next((root / "runs/nbm").glob("*.json")).read_text())["sites"]
    page, asked_at = (root / "latest/nbm.md").read_text(), list(reads)
    dead[0] = PLUME["CO070"][:2]
    with contextlib.redirect_stdout(io.StringIO()):
        fn.main()
    second = json.loads(sorted((root / "runs/nbm").glob("*.json"))[-1].read_text())["sites"]
    fn.get_json, sys.argv, saved = real_nbm, argv, first
    check(sorted(asked_at) == sorted([*POINT.values(), *(PLUME[c][:2] for c in MOVED)]) and set(asked_at[8:]) ==
          {PLUME[c][:2] for c in MOVED}, "NBM asks 11 times: the eight points, then the three plume sites")
    check({c for c, v in saved.items() if "gauge_check" in v} == set(MOVED), "NBM the three moved sites hold two reads, the other five one")
    check(all((g["point"]["lat"], g["point"]["lon"], g["point"]["name"]) == PLUME[c] and g["hourly_water"]["in"][0] == 0.01
              and saved[c]["hourly_water"]["in"][0] == 0.02 for c in MOVED for g in [saved[c]["gauge_check"]]),
          "NBM the second read is the plume site's, apart from the resort's")
    row = next(x for x in page.split("## CO070")[1].splitlines() if x.startswith("Gauge check only"))
    d0, g0 = saved["CO070"]["days"][0], saved["CO070"]["gauge_check"]["days"][0]
    check(page.count("Gauge check only") == 3 and "plume site Vail Pass (39.531, -106.216" in row and f"{g0['water_in']:.2f}/0.0" in row
          and d0["water_in"] == 2 * g0["water_in"] and f"| {d0['water_in']:.2f} |" in page.replace("*", ""), "nbm.md: one line per moved site; its table stays the resort's")
    check(second["CO070"]["gauge_check"] is None and second["SCEC2"]["gauge_check"]
          and "Vail Pass: no data this fetch" in (root / "latest/nbm.md").read_text(), "NBM a failed second read is stored as null and said")
    check({c: (v["point"]["lat"], v["point"]["lon"]) for c, v in saved.items()} == POINT, "NBM every stored site keeps its point")

# ---------- 4a. nws rows ----------
D24 = dt.date(2026, 12, 24)
NEW = {"lat": 39.47859, "lon": -106.16511, "name": "Copper Mountain"}


def grid(first, snow, **kw):
    t0 = dt.datetime(2026, 12, 23, first, tzinfo=UTC)
    return {"sites": {"CO070": {"wfo": "BOU", "elev_ft": 11000, "update": "2026-12-23T11:00:00+00:00", **kw, "rows": [
        {"t": (t0 + dt.timedelta(hours=6 * i)).strftime("%Y-%m-%dT%H:%MZ"), "snow_in": snow} for i in range(8)]}}}


at_noon = NOW.replace(hour=20)
old_note = nr.window([("202612231200", grid(12, 1.0))], "CO070", D24, D24, NOW)[1]
new_note = nr.window([("202612231200", grid(12, 1.0)), ("202612231300", grid(12, 2.0, point=NEW))], "CO070", D24, D24, NOW)[1]
check("point" not in old_note and "; point 39.47859 -106.16511; " in new_note, "nws row: the note names the grid's point")
try:
    nr.window([("202612231200", grid(12, 1.0)), ("202612231900", grid(18, 2.0, point=NEW))], "CO070", D24, D24, at_noon)
    check(False, "nws row: an older grid at another point is no fall-back")
except ValueError as e:
    check("no current grid" in str(e), "nws row: an older grid at another point is no fall-back")
# an unmoved site: an older grid with no `point` and a newer one that names the same plume site are one point
def cln(first, snow, **kw):
    return {"sites": {"CLN": grid(first, snow, **kw)["sites"]["CO070"]}}


CLN_AT = {"lat": 40.577, "lon": -111.638}
check(nr.window([("202612231200", cln(12, 1.0)), ("202612231900", cln(18, 2.0, point=CLN_AT))], "CLN", D24, D24, at_noon)[0] == "4.0",
      "nws row: at an unmoved site an older grid without a point is still the fall-back")

# ---------- 4b. the scorecard ----------
HEAD = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,"
        "pw_ml,pw_lo,pw_hi,method,writer")


def nbm_run(snow, point=None):
    hours = {"t0": "2026-12-18T00:00Z", "in": [0.01] * 240}
    return json.dumps({"sites": {"CO070": {"hourly_water": hours, **({"point": point} if point else {}),
                                           "days": [{"morning": f"2026-12-{x}", "snow_in": snow} for x in range(19, 28)]}}})


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    for sub in ("main/live/briefs", "main/pipeline", "obs/daily", "flow/runs/nbm"):
        (t / sub).mkdir(parents=True)
    for f in ("flow.json", "obs.json"):
        (t / "main/pipeline" / f).write_text((HERE / f).read_text())
    rows, reported = [HEAD], ["morning,resort,snow_24h,kind,captured,window"]
    for issued, day, snap, note in (("2026-12-18", "2026-12-19", nbm_run(9.0), old_note),
                                    ("2026-12-20", "2026-12-21", nbm_run(4.0, NEW), new_note)):
        stem = issued.replace("-", "") + "1500"
        (t / f"flow/runs/nbm/{stem}.json").write_text(snap)
        (t / f"main/live/briefs/{issued}.inputs.json").write_text(json.dumps(
            {"issued_utc": f"{issued}T16:00:00Z", "nbm": {"snapshot": stem}, "snotel": {"CO070": ["415:CO:SNTL"]}}))
        rows += [f"{issued},CO070,{day},{day},0.3,0.1,0.5,5,high,system,x,3,7,{day},{day},,,,m4,opus-5.6/scan",
                 f"{issued},CO070,{day},{day},,,,6,,nws,{note},,,{day},{day},,,,,"]
        reported.append(f"{day},copper,5,reported,{day},report")
    (t / "main/live/forecasts.csv").write_text("\n".join(rows) + "\n")
    (t / "main/live/reported.csv").write_text("\n".join(reported) + "\n")
    (t / "obs/daily/2026-12-23.json").write_text(json.dumps({"stations": {"415:CO:SNTL": {
        "site": "CO070", "daily_water": {f"2026-12-{x}": 0.2 for x in range(18, 24)}, "daily_depth": {}}}}))
    argv, sys.argv = sys.argv, ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
        sf.main()   # the point is frozen with the value: a second run reads the same
    sys.argv = argv
    card = (t / "obs/latest/scorecard.md").read_text()
    lines = card.splitlines()
    snow = next(x for x in lines if x.startswith("| Snow: every row"))
    check("0.0 vs NBM 1.0 (n=1, we're closer in 1); at the old NBM point: 0.0 vs NBM 4.0 (n=1, we're closer in 1) |" in snow,
          "scorecard: the snow NBM cell keeps the two points apart")
    water = next(x for x in lines if x.startswith("| All |"))
    check("(n=1," in water and "; at the old NBM point: " in water, "scorecard: so does the water NBM cell")
    check(sum("9.0 (old point)" in x for x in lines) == 1 and not any("4.0 (old point)" in x for x in lines)
          and "Old NBM point: " in card, "scorecard: the old-point value is marked, the new one is not")
    nws = card.split("**NWS point forecast")[1].split("**")[1]
    check("Read at the old point: 1 of the 2 counted" in nws and "| read at the old point | 1 |" in nws
          and "| CO070 (copper) | 1 |" in nws and "| CO070 (copper), old point | 1 |" in nws,
          "scorecard: an old-point nws row has its own lines")
    frozen = json.loads((t / "obs/scores/nbm_snow_frozen.json").read_text())
    check({k[:10]: v.get("point") for k, v in frozen.items() if "|system" in k}
          == {"2026-12-18": None, "2026-12-20": "39.47859 -106.16511"}, "the point is frozen with the NBM value")

    # frozen before the point moved and under the key without the report mornings (Dec 22): still found, still the old point
    led_p, froz_p, tail = t / "obs/scores/snow_ledger.csv", t / "obs/scores/nbm_snow_frozen.json", "|2026-12-19|2026-12-19"
    old = [p.read_text().replace(tail + "|system" + tail, tail + "|system").replace(tail + "|nws" + tail, tail + "|nws")
           for p in (led_p, froz_p)]
    check(all(o.count("|system" + tail) == 0 and p.read_text().count("|system" + tail) == 1 for o, p in zip(old, (led_p, froz_p))),
          "the fixture's Dec 18 rows are in the older form")
    led_p.write_text(old[0])
    froz_p.write_text(old[1])
    old_run = t / "flow/runs/nbm/202612181500.json"
    was = old_run.read_text()
    old_run.write_text(nbm_run(5.0, NEW))   # what a second freeze would read instead
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
        sf.main()
    sys.argv = argv
    old_run.write_text(was)
    check([led_p.read_text(), froz_p.read_text()] == old, "older key, no point: neither file changes, nothing is frozen again")
    stamp = lambda c: [x for x in c.splitlines() if "Updated" not in x]  # noqa: E731
    check(stamp((t / "obs/latest/scorecard.md").read_text()) == stamp(card), "older key, no point: still scored apart, at the old NBM point")

    # the same-day baseline's Blend rows, and the pairing's population
    water_rows, _ = sf.blend_rows(t / "flow", ["CO070"], dt.date(2026, 12, 19), dt.date(2026, 12, 21),
                                  sf.fcst_points(t / "main"))
    check({r["run"][:8]: r["point"] for r in water_rows} == {"20261218": "CO070", "20261220": "CO070 at 39.47859 -106.16511"},
          "Blend day rows say which point they were read at")
    plume, resort = ({"source": "blend", "site": "CO070", "day": day, "label": "night-before", "forecast": 0.1, "obs": 0.2,
                      "err": -0.1, "counted": True, "point": p} for day, p in
                     (("2026-12-19", "CO070"), ("2026-12-21", "CO070 at 39.47859 -106.16511")))
    other = [{**x, "source": s, "point": "CO070"} for x in (plume, resort) for s in ("rrfs", "hrrr")]
    out = "\n".join(sf.hrrr_notes(
        {"scored": [x for x in other if x["source"] == "hrrr"], "pairs": {}, "store": {}, "built": [], "notes": [],
         "bscored": [plume, resort], "bbuilt": [], "bnotes": []},
        ([x for x in other if x["source"] == "rrfs"], [], [], [], {}, {("rrfs", "CO070"): ("x", True)}), []))
    check("1 of them read at the resort" in out and "| water, night-before: rrfs + hrrr + blend | " in out
          and all("| 1 (1 day" in x for x in out.splitlines() if x.startswith("| water, night-before: rrfs + hrrr + blend |"))
          and all("| 2 (2 days" in x for x in out.splitlines() if x.startswith("| water, night-before: rrfs + hrrr |")),
          "the RRFS pairing takes only Blend rows read where RRFS is")

    # the Utah family means' NBM pair: the 00z run of Dec 18 and of Dec 20, each beside that day's snapshot
    recs = {}
    for run in ("2026121800", "2026122000"):
        t0 = sf.rrfs_run_time(run)
        recs[run] = {"t": [t0 + dt.timedelta(hours=6 * i) for i in range(1, 41)], "P50": [float(i) for i in range(40)],
                     "flag": [""] * 40, "why": [""] * 40}
    src = "utah-ens-gefs-mean"
    fam = sf.score_utah_stores([(src, {"CO070": recs}, sf.fam_value)], 0, t / "flow", t / "main", t / "obs",
                               dt.datetime(2026, 12, 23, 18, tzinfo=UTC), "utah_fam_ledger.csv", "fam.csv",
                               sf.UTAH_LEDGER + ["flag", "nbm_point"],
                               {"CO070": {"log": {r: (None, sf.rrfs_run_time(r)) for r in recs}, "bounds": {}, "checks": {},
                                          "problems": []}})
    got = {(x["run"], x["nbm_point"], x["nbm_old_point"]) for x in fam["scored"]}
    check(got == {("2026121800", "", True), ("2026122000", "39.47859 -106.16511", False)},
          "Utah family means: the NBM beside a row keeps its point in the ledger")

# ---------- 5. the gauge check on the scorecard ----------
PLUME_AT = {"lat": 39.531, "lon": -106.216, "name": "Vail Pass"}
HOURS = {"t0": "2026-12-18T00:00Z"}


def two_read_run(gauge):
    """Copper with 0.02 an hour and 4.0" at the resort, 0.01 an hour and 9.0" at the plume site; gauge: a block, or None."""
    run = json.loads(nbm_run(4.0, NEW))
    run["sites"]["CO070"]["hourly_water"] = {**HOURS, "in": [0.02] * 240}
    run["sites"]["CO070"]["gauge_check"] = gauge
    return json.dumps(run)


GAUGE = {"point": PLUME_AT, "hourly_water": {**HOURS, "in": [0.01] * 240},
         "days": [{"morning": f"2026-12-{x}", "snow_in": 9.0, "water_in": 0.24} for x in range(19, 28)]}
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    for sub in ("main/live/briefs", "main/pipeline", "obs/daily", "flow/runs/nbm"):
        (t / sub).mkdir(parents=True)
    for f in ("flow.json", "obs.json"):
        (t / "main/pipeline" / f).write_text((HERE / f).read_text())
    # one brief a day: before the move, resort read only, both reads, a failed second read
    runs = [("2026-12-18", nbm_run(9.0)), ("2026-12-19", nbm_run(4.0, NEW)), ("2026-12-20", two_read_run(GAUGE)),
            ("2026-12-21", two_read_run(None))]
    rows, reported = [HEAD], ["morning,resort,snow_24h,kind,captured,window"]
    for issued, snap in runs:
        day, stem = (dt.date.fromisoformat(issued) + dt.timedelta(1)).isoformat(), issued.replace("-", "") + "1500"
        (t / f"flow/runs/nbm/{stem}.json").write_text(snap)
        (t / f"main/live/briefs/{issued}.inputs.json").write_text(json.dumps(
            {"issued_utc": f"{issued}T16:00:00Z", "nbm": {"snapshot": stem}, "snotel": {"CO070": ["415:CO:SNTL"]}}))
        rows.append(f"{issued},CO070,{day},{day},0.3,0.1,0.5,5,high,system,x,3,7,{day},{day},,,,m4,opus-5.6/scan")
        reported.append(f"{day},copper,5,reported,{day},report")
    (t / "main/live/forecasts.csv").write_text("\n".join(rows) + "\n")
    (t / "main/live/reported.csv").write_text("\n".join(reported) + "\n")
    water = {"415:CO:SNTL": {f"2026-12-{x}": 0.2 for x in range(18, 24)}}
    (t / "obs/daily/2026-12-23.json").write_text(json.dumps({"stations": {"415:CO:SNTL": {
        "site": "CO070", "daily_water": water["415:CO:SNTL"], "daily_depth": {}}}}))
    argv, sys.argv = sys.argv, ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
        sf.main()
    sys.argv = argv
    frozen = {k[:10]: (v["value"], v.get("point")) for k, v in json.loads((t / "obs/scores/nbm_frozen.json").read_text()).items()}
    check(frozen == {"2026-12-18": (0.24, None), "2026-12-19": (0.24, "39.47859 -106.16511"), "2026-12-20": (0.24, "39.531 -106.216")},
          "water: the plume-site read is frozen with its point; older runs as before; a failed read freezes nothing")
    snow = {k[:10]: (v["value"], v.get("point")) for k, v in json.loads((t / "obs/scores/nbm_snow_frozen.json").read_text()).items()}
    check(snow == {"2026-12-18": (9.0, None), **{f"2026-12-{x}": (4.0, "39.47859 -106.16511") for x in (19, 20, 21)}},
          "snow: always the resort read")
    card = (t / "obs/latest/scorecard.md").read_text()
    cell = next(x for x in card.splitlines() if x.startswith("| All |")).split("|")[8]
    check(cell.count("(n=1,") == 3 and "; at the plume site (gauge check): " in cell and "; at the old NBM point: " in cell
          and card.count(" (plume site) |") == 1 and "Gauge check: 1 row(s) at CO070" in card,
          "scorecard: the three kinds of water read stand apart, labelled")

    # the same-day baseline: day D's night-before run is the newest by 20:00 MT the day before
    points = sf.fcst_points(t / "main")
    built, notes = sf.blend_rows(t / "flow", ["CO070"], dt.date(2026, 12, 19), dt.date(2026, 12, 22), points)
    got = {(r["day"].day, r["source"]): (r["value"], r["point"]) for r in built if r["label"] == "night-before"}
    at = "CO070 at 39.47859 -106.16511"
    check(got == {(19, "blend"): (0.24, "CO070"), (20, "blend"): (0.24, at), (21, "blend"): (0.24, "CO070"),
                  (21, "blend-resort"): (0.48, at), (22, "blend-resort"): (0.48, at)},
          "Blend day rows: both reads where the run has them, the only read where it has one, no stand-in for a failed one")
    check([n[:4] for n in notes if n[3] == "night-before"] == [("blend", "CO070", dt.date(2026, 12, 22), "night-before")],
          "Blend day rows: a failed second read is noted")
    now = dt.datetime(2026, 12, 23, 18, tzinfo=UTC)

    def ledger():
        return sf.ledger_day_rows(built, t / "blend.csv", t / "scored.csv", water, {"415:CO:SNTL": "CO070"},
                                  {"415:CO:SNTL": {k: "x" for k in water["415:CO:SNTL"]}}, t / "main", now, "x")
    ledger()
    bs, keys = ledger(), [x["key"] for x in sf.read_ledger(t / "blend.csv")]
    check(len(keys) == len(set(keys)) == len(built) and "blend-resort|CO070|2026-12-21|night-before" in keys,
          "the two reads have their own ledger keys, and a rerun adds nothing")
    base = [{**x, "source": s, "point": "CO070"} for x in bs if x["source"] == "blend" for s in ("rrfs", "hrrr")]
    out = "\n".join(sf.hrrr_notes(
        {"scored": [x for x in base if x["source"] == "hrrr"], "pairs": {}, "store": {}, "built": [], "notes": [],
         "bscored": bs, "bbuilt": built, "bnotes": notes, "reads": sf.read_points(t / "main")},
        ([x for x in base if x["source"] == "rrfs"], [], [], [], {}, {("rrfs", "CO070"): ("x", True)}), []))
    trio = [x for x in out.splitlines() if x.startswith("| water, night-before: rrfs + hrrr + blend |")]
    check(len(trio) == 3 and all("| 2 (2 days" in x for x in trio), "the pairing takes the plume-site rows (Dec 19 and 21), not the resort's")
    n = sum(1 for x in bs if x["source"] == "blend")
    check(n < len(bs) and f"- Blend (blend): rows built {n}, scored {n} (" in out, "scorecard: the Blend line does not count the resort reads")
    check("| CO070, night-before | plume site (Vail Pass) | Copper Mountain 6.0 km | 1 (1 day; no gauge within 2.5 km" in out
          and "| CO070, night-before | resort (Copper Mountain) | Copper Mountain 1.3 km | 1 (1 day; under 20" in out
          and "| 2026-12-21 | CO070 | 0.24 | 0.48 | 0.20 |" in out and "| 2026-12-22 | CO070 |" not in out,
          "scorecard: the two reads side by side, same station days, with each point's distance to the gauge")

print("forecast points: all tests pass")
