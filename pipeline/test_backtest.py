#!/usr/bin/env python3
"""Checks for the backtest's stitched fetch and scoring (research/PLAN.md section 1, "Tests for the stitched
fetch", the lines that apply to questions 1 and 3). Synthetic inputs only; no network, no pytest.
Run: python3 pipeline/test_backtest.py   (exits 1 on the first failure)

Not covered here (out of this job's scope): the stitched-against-whole HRES comparison and its two tests.
The reconstruction gate's own comparison is tested with synthetic API answers (no network)."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402

UTC = dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def series(a, b, value_for_k=lambda k: float(k)):
    """{K: {t: mm}} for every hour from a to b; previous_dayK holds K mm (so the column read shows in the sum)."""
    out, t = {}, a
    while t <= b:
        for k in range(2, bs.MAX_K + 1):
            out.setdefault(k, {})[t] = value_for_k(k)
        t += bs.H
    return out


def utc(*a):
    return dt.datetime(*a, tzinfo=UTC)


S = series(utc(2024, 12, 1), utc(2025, 5, 5))
SIX_HOURLY = ("ecmwf_ifs025", "ecmwf_ifs", "gfs_global")

# --- a request for stitched lead 7 is refused
try:
    bs.stitched_columns(7)
    refused = False
except ValueError:
    refused = True
check(refused, "a request for stitched lead 7 is refused")
try:
    bs.assemble("gfs_global", S, bs.snotel_hours(dt.date(2025, 1, 20), -7), dt.date(2025, 1, 20), 7)
    refused = False
except ValueError:
    refused = True
check(refused, "assembling a lead-7 day is refused too")

# --- the cutoff: 13:00Z on a January date, 12:00Z on an April date
check(bs.cutoff_utc(dt.date(2025, 1, 15)) == utc(2025, 1, 15, 13), "cutoff is 13:00Z on a January date")
check(bs.cutoff_utc(dt.date(2025, 4, 10)) == utc(2025, 4, 10, 12), "cutoff is 12:00Z on an April date")
check(bs.cutoff_utc(dt.date(2025, 3, 9)) == utc(2025, 3, 9, 12) and bs.cutoff_utc(dt.date(2025, 3, 8)) == utc(2025, 3, 8, 13),
      "the daylight-time cutoff starts on the second Sunday of March")

# --- the stitching rule as the probe found it (A4: previous_day1 at 06z valid comes from the 06z run a day earlier)
check(bs.source_run("gfs_global", utc(2026, 11, 21, 6), 1) == utc(2026, 11, 20, 6)
      and bs.source_run("gfs_global", utc(2026, 11, 21, 5), 1) == utc(2026, 11, 20, 0),
      "source run: newest run at least 24*K h before the valid hour (probe A4)")
check(bs.source_run("ecmwf_ifs025", utc(2025, 1, 21, 6), 7) == utc(2025, 1, 14, 0),
      "a 6-day 06z IFS run is never the source past 144 h: the 00z run is")

# --- an hour sourced from the 06z run of day S-N is read from previous_day(N+2), January and April
for month in (1, 4):
    day = dt.date(2025, month, 10)
    lead = 2
    hours = bs.snotel_hours(day, -7)
    last = hours[-1]  # 07Z on S+1: previous_day3 takes it from the 06z run of S-N
    for m in SIX_HOURLY:
        k1, k2 = bs.stitched_columns(lead)
        r = bs.source_run(m, last, k1)
        check(r == dt.datetime(day.year, day.month, day.day - lead, 6, tzinfo=UTC) and not bs.readable(m, r, day - dt.timedelta(days=lead)),
              f"{bs.MODELS[m]['label']}, {day:%B}: the last hour's source is the unreadable 06z run of S-N")
        f = bs.assemble(m, S, hours, day, lead)
        # 06Z and 07Z of S+1 come from that run (IFS 0.25, 3-hourly steps: 04Z to 07Z), so 22 hours (20) are
        # read from previous_day3 (3 mm each) and 2 (4) from previous_day4 (4 mm each)
        n = 4 if bs.MODELS[m].get("step") == 3 else 2
        check(f["failed"] == n and f["replaced"] == n and abs(f["mm"] - ((24 - n) * 3 + n * 4)) < 1e-9 and not f["approximate"],
              f"{bs.MODELS[m]['label']}, {day:%B}: those hours are read from previous_day(N+2), the rest from previous_day(N+1)")
    f = bs.assemble("ncep_nbm_conus", S, hours, day, lead)
    check(f["failed"] == 0 and f["replaced"] == 0 and abs(f["mm"] - 24 * 3) < 1e-9,
          f"Blend, {day:%B}: the same hour is kept from previous_day(N+1)")

# --- failed and replaced counts: equal at leads 1-5 by model, both zero for the Blend (SNOTEL calendar day);
#     at lead 6 for IFS 0.25, HRES and GFS replaced is zero and failed is not, and the day is approximate
days = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(40)] + \
       [dt.date(2025, 3, 20) + dt.timedelta(days=i) for i in range(20)]
for m in bs.MODELS:
    for lead in range(1, 7):
        fs = [bs.assemble(m, S, bs.snotel_hours(d, -7), d, lead) for d in days]
        fail, rep = sum(f["failed"] for f in fs), sum(f["replaced"] for f in fs)
        if m == "ncep_nbm_conus" or m == "gem_global":
            ok = fail == 0 and rep == 0 and not any(f["approximate"] for f in fs)
            check(ok, f"{bs.MODELS[m]['label']} lead {lead}: no hour fails, none replaced")
        elif lead <= 5:
            # zero only where the 06z run is too short to feed previous_day(N+1) (IFS 0.25 at lead 5: 141 h < 144 h)
            reach = bs.MODELS[m]["length"][6] >= 24 * (lead + 1)
            check(fail == rep and (fail > 0) == reach and not any(f["approximate"] for f in fs),
                  f"{bs.MODELS[m]['label']} lead {lead}: failed = replaced ({fail})")
        elif m == "gfs_global":
            check(rep == 0 and fail > 0 and all(f["approximate"] for f in fs),
                  f"{bs.MODELS[m]['label']} lead 6: replaced 0, failed {fail}, every day approximate")
        else:
            # Deviation from the plan's test line: the plan expects failures at lead 6 for IFS 0.25 and HRES
            # too, but their 06z/18z runs are 6 days long (probe Bx, HRES), so previous_day7 (>= 168 h) never
            # comes from a 06z run. The reconstruction gate checks that length against whole runs.
            check(rep == 0 and fail == 0 and not any(f["approximate"] for f in fs),
                  f"{bs.MODELS[m]['label']} lead 6: no hour fails (6-day 06z/18z runs cannot reach 168 h)")

# --- the stake clock (24 h to 04 MT): IFS 0.25's 3-hourly steps put 10Z-11Z with the 12Z step, so at lead 6
#     those hours come from the 12z run of S-6, are newer than the cutoff and have no previous_day8: the day
#     is approximate (the plan's lead-6 test line, which the calendar day cannot show for IFS 0.25). The Blend
#     also fails hours on this clock (runs later than cutoff - 3 h): the plan's "all Blend hours pass" holds
#     for the calendar day only; the code applies the rule as written.
f = bs.assemble("ecmwf_ifs025", S, bs.stake_hours(dt.date(2025, 1, 20)), dt.date(2025, 1, 20), 6)
check(f["failed"] > 0 and f["replaced"] == 0 and f["approximate"],
      f"IFS 0.25 lead 6, stake clock: {f['failed']} hours failed, none replaced, day approximate")
f = bs.assemble("ncep_nbm_conus", S, bs.stake_hours(dt.date(2025, 1, 20)), dt.date(2025, 1, 20), 1)
check(f["failed"] == f["replaced"] == 1, "Blend lead 1, stake clock (January): the 11Z hour fails and is replaced")


# --- end to end on a synthetic backtest folder: lead 6 lands in "approximate", a model that fails the gate
#     is refused, score refuses to run without --reviewed, coverage prints counts only
def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "backtest"
    days = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(25)]
    t0, t1 = utc(2024, 12, 20), utc(2025, 1, 31)
    hrs = []
    t = t0
    while t <= t1:
        hrs.append(t)
        t += bs.H
    for m in bs.FETCHED:
        write_csv(root / "prev" / m / "CLN_2024.csv", ["time"] + [f"p{k}" for k in range(2, 8)],
                  [[x.strftime("%Y-%m-%dT%H:%M")] + [0.5] * 6 for x in hrs])
        (root / "gate").mkdir(parents=True, exist_ok=True)
        (root / "gate" / f"{m}.json").write_text(json.dumps({"result": {"pass": m != "gem_global", "version": 3}}))
    write_csv(root / "l0_700" / "CLN_2024.csv", ["time", "t", "ws", "wd"],
              [[x.strftime("%Y-%m-%dT%H:%M"), -12.0, 30.0, 300.0] for x in hrs])
    acc, rows = 10.0, []
    for i in range(-1, 26):
        d = dt.date(2025, 1, 1) + dt.timedelta(days=i)
        acc += 0.3 if i % 2 else 0.0
        rows += [["1308:UT:SNTL", d.isoformat(), round(acc, 1)], ["766:UT:SNTL", d.isoformat(), round(acc, 1)]]
    write_csv(root / "obs" / "snotel_daily.csv", ["triplet", "date", "prec"], rows)
    (root / "obs" / "snotel_meta.json").write_text(json.dumps({"1308:UT:SNTL": -7, "766:UT:SNTL": -7}))
    write_csv(root / "obs" / "alta_collins_daily.csv", ["date", "new_snow", "new_water", "density"],
              [[d.isoformat(), 4 if d.day % 2 else 0, 0.3 if d.day % 2 else 0, 7.5] for d in days])
    out = pathlib.Path(tmp) / "out"

    check(not bs.gate_passed(root, "gem_global") and bs.gate_passed(root, "gfs_global")
          and not bs.gate_passed(root, "no_such_model"),
          "gate: a failed or missing gate result is not a pass")
    (root / "gate" / "v1.json").write_text(json.dumps({"result": {"pass": True}}))
    check(not bs.gate_passed(root, "v1"), "gate: a pass from an older gate version is not accepted")
    buf = io.StringIO()
    try:
        with contextlib.redirect_stderr(buf):
            bs.main(["x", "score", str(root), str(out)])
        refused = False
    except SystemExit as e:
        refused = "refused" in str(e)
    check(refused and not (out / "q1_bias.md").exists(), "score refuses to run without --reviewed")

    bs.main(["x", "coverage", str(root), str(out)])
    cov = (out / "coverage.md").read_text()
    check("GEM (gate: refused)" in cov and "| IFS 0.25 | 6 | calendar day |" in cov,
          "coverage counts site-days and hours, and marks the refused model")

    bs.main(["x", "score", str(root), str(out), "--reviewed"])
    q1 = (out / "q1_bias.md").read_text()
    strict, approx = q1.split("## Approximate", 1)
    check("Refused by the reconstruction gate (in no table): GEM" in q1 and "| GEM |" not in q1,
          "a model whose stitched precipitation does not rebuild is refused: in no table")
    check("| GFS | Atwater (Alta) (SNOTEL) | 6 |" not in strict and "| GFS | Atwater (Alta) (SNOTEL) | 6 |" in approx,
          "GFS lead-6 site-days land in the approximate table, not the strict one")
    check("| Blend | Atwater (Alta) (SNOTEL) | 6 |" in strict,
          "Blend lead 6 on the SNOTEL clock stays strict (all hours pass)")
    hc = [l for l in strict.splitlines() if l.startswith("| IFS 0.25 | 3 |")]
    n_used, n_fail, n_rep = (int(x) for x in hc[0].strip("|").split("|")[2:5])
    check(n_fail == n_rep > 0, "the strict table reports failed = replaced hours for IFS 0.25 at lead 3")
    check("too few" in strict, "cells under 20 site-days print as \"too few\"")

    # 25 SNOTEL days with 0.5 mm x 24 h = 12 mm = 0.472" forecast; observed alternates 0.3 / 0.0
    r = bs.build_rows(["gfs_global"], {("gfs_global", "CLN"): bs.load_prev(root, "gfs_global", "CLN")},
                      bs.load_all(root, json.loads((HERE / "obs.json").read_text()), None)[0],
                      {"CLN": bs.load_l0(root, "CLN")}, leads=[1])
    sn = [x for x in r if x["series"].startswith("Atwater")]
    check(all(abs(x["fc_in"] - 12 / 25.4) < 1e-9 for x in sn) and {x["obs_in"] for x in sn} == {0.0, 0.3},
          "synthetic SNOTEL rows: forecast summed over the calendar day, water from consecutive-day differences")
    check(all(x["tbin"] == "cold" and x["dbin"] == "NW" for x in sn), "bins: -12 C is cold, 300 deg is NW")
    st = [x for x in r if x["clock"].startswith("stake")]
    check(st and all(x["hours"] == 24 for x in st) and all(x["snow_flag"] == (x["day"].day % 2 == 1) for x in st),
          "stake rows: 24 h to the 04 MT report, snow flag from the stake's own snow")
    q3 = (out / "q3_ratio.md").read_text()
    check("| cold |" in q3 and "| 20-40 kt |" in q3 and "| NW |" in q3, "question 3 tables by temperature, speed, direction")

# --- the reconstruction gate itself (synthetic API answers, no network): passes when the stitching rule
#     holds, fails when a run is shorter than MODELS assumes (an IFS 0.25 06z run stopping at 90 h)
import backtest_fetch as bf  # noqa: E402


def fake_api(model, true_len06):
    def val(run, t):
        return round(0.2 + 0.1 * ((run.day * 24 + run.hour + t.hour) % 9), 1)

    def true_source(t, k):
        r = bs.source_run(model, t, k)
        while r.hour % 12 == 6 and t - r > dt.timedelta(hours=true_len06):
            r -= dt.timedelta(hours=6)
        return r

    def get(url, params, tries=3):
        n = len(params["latitude"].split(","))
        if url == bf.PREV:
            a = dt.datetime.fromisoformat(params["start_date"]).replace(tzinfo=UTC)
            b = dt.datetime.fromisoformat(params["end_date"]).replace(tzinfo=UTC) + dt.timedelta(hours=23)
            ts = [a + bs.H * i for i in range(int((b - a) / bs.H) + 1)]
            h = {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in ts]}
            for k in range(2, bs.MAX_K + 1):
                h[f"precipitation_previous_day{k}"] = [val(true_source(t, k), t) for t in ts]
            return [{"hourly": h} for _ in range(n)]
        run = dt.datetime.fromisoformat(params["run"]).replace(tzinfo=UTC)
        length = true_len06 if run.hour % 12 == 6 else 360
        ts = [run + bs.H * i for i in range(1, 24 * params["forecast_days"])]
        h = {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in ts],
             "precipitation": [val(run, t) if t - run <= dt.timedelta(hours=length) else None for t in ts]}
        return [{"hourly": h} for _ in range(n)]
    return get


sites = [{"code": "A", "lat": 40.0, "lon": -111.0}, {"code": "B", "lat": 43.0, "lon": -110.0}]
real_get = bf.get
for true_len, want in ((bs.MODELS["ecmwf_ifs025"]["length"][6], True), (90, False)):
    with tempfile.TemporaryDirectory() as tmp:
        bf.get = fake_api("ecmwf_ifs025", true_len)
        log = []
        bf.gate("ecmwf_ifs025", sites, pathlib.Path(tmp), log)
        res = json.loads((pathlib.Path(tmp) / "gate" / "ecmwf_ifs025.json").read_text())["result"]
        check(res["pass"] is want and res["version"] == bf.GATE_VERSION,
              f"gate {'passes' if want else 'fails'} when the 06z runs are {true_len} h long "
              f"(06z-run hours rebuilt {res['run06_matched']}/{res['run06_checked']})")
bf.get = real_get

# --- bins (cases/_template.md: warm > 0, mild 0 to -5, cool -5 to -10, cold -10 to -15, very cold < -15)
check([bs.temp_bin(x) for x in (0.1, 0, -5, -5.1, -10, -15, -15.1)] == ["warm", "mild", "mild", "cool", "cool", "cold", "very cold"],
      "temperature bins and their edges")
check([bs.dir_bin(x) for x in (0, 22.4, 22.5, 225, 337.6, 359)] == ["N", "N", "NE", "SW", "N", "N"], "8-point direction bins")
check(bs.stake_hours(dt.date(2025, 1, 10))[0] == utc(2025, 1, 10, 12) and bs.stake_hours(dt.date(2025, 1, 10))[-1] == utc(2025, 1, 11, 11),
      "stake window: 04 MST to 04 MST, labelled by hour end")
check(bs.snotel_water({dt.date(2025, 1, 1): 5.0, dt.date(2025, 1, 2): 5.4, dt.date(2025, 1, 4): 6.0, dt.date(2025, 1, 5): 5.9})
      == {dt.date(2025, 1, 2): 0.4, dt.date(2025, 1, 5): 0.0},
      "SNOTEL water: consecutive dates only, small negative jitter to 0")
# regression (PR 14 review): the stake day that crosses the spring clock change is 24 h back from the report
sh = bs.stake_hours(dt.date(2025, 3, 8))
check(len(sh) == 24 and sh[0] == utc(2025, 3, 8, 11) and sh[-1] == utc(2025, 3, 9, 10),
      "stake window across the Mar 9 2025 clock change: 24 h ending 04 MDT")
# regression (PR 14 review): question 3 shows both storm-day tests, and the stress season apart from the rest
mk = lambda y, n, s, w: [{"season": y, "snow": s, "water": w, "tbin": "cold", "sbin": "<20 kt", "dbin": "NW"}] * n  # noqa: E731
q3 = bs.q3_md(mk(2024, 20, 4.0, 0.18) + mk(2024, 20, 2.0, 0.30) + mk(2025, 20, 6.0, 0.50))
hdr = next(l for l in q3.splitlines() if l.startswith("| bin |"))
row = [c.strip() for c in next(l for l in q3.splitlines() if l.startswith("| cold |")).strip("|").split("|")]
check([c.strip() for c in hdr.strip("|").split("|")][3:] == ['water >= 0.25", before 2025-26', 'stake >= 3", before 2025-26',
                                                              'water >= 0.25", stress test', 'stake >= 3", stress test'],
      "question 3 has a water and a stake storm-day column, each split at the stress season")
check(row[3].startswith("6.7 sum") and row[4].startswith("22.2 sum") and row[5] == row[6] and row[5].startswith("12.0 sum")
      and all("n=20" in c for c in row[3:]),
      "question 3: 4\" on 0.18\" counts under the stake test only; stress-season days stay out of the pooled columns")
# regression (PR 14 review 2): Alta's water clock is unconfirmed, so both reports say the stake numbers are provisional
check("Provisional" in q3 and "into no fit" in q3 and "same stake clock" not in q3 and "does not depend" not in q3,
      "question 3 is marked provisional and no longer claims a shared clock")
srow = lambda name, clock: {"model": "gfs_global", "site": "CLN", "series": name, "clock": clock, "day": dt.date(2025, 1, 10),  # noqa: E731
                            "season": 2024, "lead": 1, "fc_in": 0.5, "obs_in": 0.4, "hours": 24, "failed": 0, "replaced": 0,
                            "approximate": False, "water_flag": True, "snow_flag": True, "tbin": "cold", "dbin": "NW"}
stake_name = bs.obs_series({"sites": []}, {}, {}, {dt.date(2025, 1, 10): (4.0, 0.3)}, {})[0]
check("provisional" in stake_name["name"] and "Provisional" in bs.q1_md([srow(stake_name["name"], stake_name["clock"])], [])
      and "Provisional" not in bs.q1_md([srow("X (SNOTEL)", "calendar day")], []),
      "question 1 marks the stake rows provisional, and only when stake rows are present")
print("all checks passed")
