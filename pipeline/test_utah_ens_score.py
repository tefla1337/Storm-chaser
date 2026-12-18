#!/usr/bin/env python3
"""Regression checks for the Utah Snow Ensemble rows in score_forecasts.py (Dec 17 2026). No network, no pytest.
Run from anywhere: python3 pipeline/test_utah_ens_score.py   (exits 1 on the first failure)

Covers each rule in the header's "Utah Snow Ensemble rows": which run counts for a lead (the 16 h posting rule, in
standard and daylight time, at its boundary); the window moved to the nearest stored step and refused past 2 h; the
24 h amount as differences of cumulative P10/P50/P90 (and zero at the run's start); crossed outer differences keep the
row (dP50 only is scored; Dec 18 revision), a falling or missing P50 gives no row; no range hit, width or interval
score anywhere; a missing run is never replaced by an older one; the NBM pair (newest snapshot by the
issue time, on the issue date, the cutoff minute); counted only on verified reports; the ledger (a rerun adds
nothing, a corrected report invalidates, a withdrawn report time invalidates); the slices (median or report, 12"+
never graded, leads, statistics from SLICE_THIN rows, the source label); and nothing without utah/ runs."""
import csv
import datetime as dt
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

UTC = dt.timezone.utc
D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def Z(y, m, d, h, mi=0):
    return dt.datetime(y, m, d, h, mi, tzinfo=UTC)


def run_json(run, cum):
    """A fetch_utah_text.py run file. cum(t, k) -> cumulative snow for statistic k at valid time t (UTC)."""
    t0 = dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=UTC)
    times = [t0 + dt.timedelta(hours=6 * (i + 1)) for i in range(40)]
    rows = {k: [cum(t, k) for t in times] for k in sf.UTAH_STATS}
    full = {"Min": rows["P10"], "P10": rows["P10"], "P25": rows["P50"], "P50": rows["P50"], "P75": rows["P90"],
            "P90": rows["P90"], "Max": rows["P90"]}
    tabs = {name: {"times": [f"{t:%Y-%m-%dT%H:%MZ}" for t in times], "rows": full}
            for name in ("water_total", "snow_total", "water_6h", "snow_6h", "slr", "wetbulb_ft")}
    return json.dumps({"run": run, "point": "40.579 N 111.654 W 9416 ft AMSL", "tables": tabs})


def daily(amounts, scale=None):
    """cum(t, k) from {report morning M: (p10, p50, p90)} falling in the ensemble's window 12Z M-1 .. 12Z M:
    cumulative at t = sum over mornings whose window ends at or before t."""
    def cum(t, k):
        i = sf.UTAH_STATS.index(k)
        return round(sum(v[i] for m, v in amounts.items() if Z(m.year, m.month, m.day, 12) <= t), 1)
    return cum


OBS_JSON = json.dumps({"sites": [], "reports": {"CLN": [{"slug": "alta", "primary": True, "report_mt": "04:00 MST"}]}})
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"


# ------------------------------------------------------------------ which run counts for a lead
iss = sf.utah_issue(D(2026, 12, 21), 1)
check(iss == Z(2026, 12, 20, 17), "issue time: 10:00 MST on the issue date (M - L)")
check(sf.utah_run_for(iss) == Z(2026, 12, 20, 0), "lead 1 for Dec 21: the 00z run of Dec 20 (posted by 16 h)")
check(sf.utah_run_for(sf.utah_issue(D(2026, 12, 27), 7)) == Z(2026, 12, 20, 0), "lead 7 for Dec 27: the same 00z run")
check(sf.utah_run_for(sf.utah_issue(D(2027, 3, 21), 1)) == Z(2027, 3, 20, 0),
      "daylight time: 10:00 MDT is 16Z, exactly 00z + 16 h, still the 00z run")
check(sf.utah_run_for(Z(2027, 3, 20, 15, 59)) == Z(2027, 3, 19, 12),
      "a minute before 00z + 16 h the 00z run is not yet counted (the posting rule binds)")

# ------------------------------------------------------------------ the window
s, e, sh, why = sf.utah_window(D(2026, 12, 21), "04:00 MST")
check((s, e, sh, why) == (Z(2026, 12, 20, 12), Z(2026, 12, 21, 12), 1.0, None),
      "Alta 04:00 MST (11Z): the ensemble window is 12Z to 12Z, 1 h after the stake's")
s, e, sh, why = sf.utah_window(D(2027, 4, 1), "04:00 MST")
check((s, e, sh) == (Z(2027, 3, 31, 12), Z(2027, 4, 1, 12), 1.0), "Alta in daylight time: still 11Z, still +1 h")
s, e, sh, why = sf.utah_window(D(2027, 4, 1), "05:00")
check((e, sh) == (Z(2027, 4, 1, 12), 1.0), "a 05:00 MT stake in daylight time (11Z) moves to 12Z")
s, e, sh, why = sf.utah_window(D(2026, 12, 21), "08:30")
check(s is None and "not moved" in why, "an end 2.5 h from any stored step gives no row")
check(sf.utah_window(D(2026, 12, 21), None)[3].startswith("no report time"), "a stake with no report time gives no row")

# ------------------------------------------------------------------ the 24 h amount
amts = {D(2026, 12, 21): (2.0, 5.0, 9.0), D(2026, 12, 22): (1.0, 4.0, 12.0)}
rec = json.loads(run_json("2026122000", daily(amts)))["tables"]["snow_total"]
rec = {"t": [dt.datetime.strptime(x, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC) for x in rec["times"]],
       **{k: rec["rows"][k] for k in sf.UTAH_STATS}, "point": ""}
v, why = sf.utah_value(rec, Z(2026, 12, 20, 0), Z(2026, 12, 21, 12), Z(2026, 12, 22, 12))
check(v == {"P10": 1.0, "P50": 4.0, "P90": 12.0}, "amount = cumulative statistic at E minus at S, per statistic")
v, why = sf.utah_value(rec, Z(2026, 12, 20, 0), Z(2026, 12, 20, 3), Z(2026, 12, 21, 3))
check(v is None and "no stored step" in why, "S off the run's stored steps (and not its start) gives no row")
# at the run's start the cumulative is 0 (a 12z run and a window starting at 12Z)
rec12 = json.loads(run_json("2026122012", daily(amts)))["tables"]["snow_total"]
rec12 = {"t": [dt.datetime.strptime(x, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC) for x in rec12["times"]],
         **{k: rec12["rows"][k] for k in sf.UTAH_STATS}, "point": ""}
v, why = sf.utah_value(rec12, Z(2026, 12, 20, 12), Z(2026, 12, 20, 12), Z(2026, 12, 21, 12))
check(v == {"P10": 2.0, "P50": 5.0, "P90": 9.0}, "a window starting at the run's start counts from 0")
check(sf.utah_value(rec, Z(2026, 12, 20, 0), Z(2026, 12, 19, 12), Z(2026, 12, 20, 12))[1] == "window starts before the run",
      "a window starting before the run gives no row")
i = rec["t"].index(Z(2026, 12, 22, 12))


def two_step(at_s, at_e):
    """A rec whose cumulative P10/P50/P90 are at_s at 12Z Dec 21 and at_e at 12Z Dec 22."""
    r = {"t": [Z(2026, 12, 21, 12), Z(2026, 12, 22, 12)], "point": ""}
    for j, k in enumerate(sf.UTAH_STATS):
        r[k] = [at_s[j], at_e[j]]
    return r


# ChatGPT's review (Dec 18), example 1: 41 members 0 -> 20", 41 at 10 -> 10". Every cumulative percentile moves 10",
# yet no member gained 10": dP50 is a proxy, and dP10-dP90 is no range.
v, why = sf.utah_value(two_step((0.0, 5.0, 10.0), (10.0, 15.0, 20.0)), Z(2026, 12, 20, 0), Z(2026, 12, 21, 12),
                       Z(2026, 12, 22, 12))
check(v == {"P10": 10.0, "P50": 10.0, "P90": 10.0}, "two-cluster example: all three differences are 10\" (proxy only)")
# example 2, the real Dec 12 00z Alta run for Dec 16: dP10 / dP50 / dP90 = 0.7 / 1.4 / 0.0 (crossed)
v, why = sf.utah_value(two_step((10.0, 14.0, 30.0), (10.7, 15.4, 30.0)), Z(2026, 12, 20, 0), Z(2026, 12, 21, 12),
                       Z(2026, 12, 22, 12))
check(v == {"P10": 0.7, "P50": 1.4, "P90": 0.0} and why is None,
      "crossed outer differences (Dec 12 00z for Dec 16): the row is kept, dP50 1.4\" scored")
fall = dict(rec, P50=list(rec["P50"]))
fall["P50"][i] = 0.0
check(sf.utah_value(fall, Z(2026, 12, 20, 0), Z(2026, 12, 21, 12), Z(2026, 12, 22, 12))[1] == "P50 falls over the window",
      "P50 that falls over the window: no row, never a repaired value")
hole = dict(rec, P90=list(rec["P90"]))
hole["P90"][i] = None
v, why = sf.utah_value(hole, Z(2026, 12, 20, 0), Z(2026, 12, 21, 12), Z(2026, 12, 22, 12))
check(v["P90"] is None and v["P50"] == 4.0, "a missing P90 is recorded as blank and never drops the row")
gap = dict(rec, P50=list(rec["P50"]))
gap["P50"][i] = None
check("no P50" in sf.utah_value(gap, Z(2026, 12, 20, 0), Z(2026, 12, 21, 12), Z(2026, 12, 22, 12))[1],
      "a missing statistic: no row")

# ------------------------------------------------------------------ the NBM pair
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    nb = t / "runs/nbm"

    def snap(stem, snow, fetched=None):
        write(nb / f"{stem}.json", json.dumps({"fetched": fetched or "", "sites": {"CLN": {"days": [
            {"morning": "2026-12-21", "snow_in": snow}]}}}))
    snap("202612191650", 1.0)     # 09:50 MST Dec 19: the day before the issue date
    snap("202612201600", 3.0)     # 09:00 MST Dec 20: the one
    snap("202612201700", 9.0, "2026-12-20T17:00:30+00:00")   # in the cutoff's minute but fetched after it
    snap("202612201730", 7.0)     # after the issue time
    snaps = [(dt.datetime.strptime(f.stem, "%Y%m%d%H%M").replace(tzinfo=UTC), f) for f in sorted(nb.glob("*.json"))]
    rd = lambda f: json.loads(f.read_text())   # noqa: E731
    v, stem, why = sf.utah_nbm(snaps, rd, "CLN", D(2026, 12, 21), sf.utah_issue(D(2026, 12, 21), 1))
    check((v, stem) == (3.0, "202612201600"), "NBM: newest snapshot fetched by the issue time; the cutoff minute "
                                              "is decided by the full fetch time")
    v, stem, why = sf.utah_nbm(snaps[:1], rd, "CLN", D(2026, 12, 21), sf.utah_issue(D(2026, 12, 21), 1))
    check(v is None and "issue date" in why, "NBM: a snapshot from the day before the issue date is not paired")

# ------------------------------------------------------------------ the whole lane on a fixture
NOW = Z(2026, 12, 24, 18)


def setup(t, runs, reported, nbm=None, obs_json=OBS_JSON):
    for run, amounts in runs.items():
        write(t / f"runs/utah/alta/{run}.json", run_json(run, daily(amounts)))
    for stem, days in (nbm or {}).items():
        write(t / f"runs/runs/nbm/{stem}.json", json.dumps({"sites": {"CLN": {"days": [
            {"morning": m.isoformat(), "snow_in": v} for m, v in days.items()]}}}))
    write(t / "main/pipeline/obs.json", obs_json)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + reported)
    (t / "obs/scores").mkdir(parents=True, exist_ok=True)


def ledger(t):
    p = t / "obs/scores/utah_ens_ledger.csv"
    return list(csv.DictReader(p.open())) if p.exists() else []


A = {D(2026, 12, 21): (2.0, 5.0, 9.0), D(2026, 12, 22): (1.0, 4.0, 12.0), D(2026, 12, 23): (0.0, 0.5, 2.0)}
REP = ("2026-12-21,alta,7,reported,,,,2026-12-21,,report,\n"
       "2026-12-22,alta,13,reported,,,,2026-12-22,,report,\n"
       "2026-12-23,alta,1,history,,,,2026-12-24,,report,\n")
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    # 00z Dec 20 and 00z Dec 21 archived; 00z Dec 22 missing but 12z Dec 21 present (must never stand in for it)
    setup(t, {"2026122000": A, "2026122100": A, "2026122112": A}, REP,
          nbm={"202612201600": {D(2026, 12, 21): 4.0, D(2026, 12, 22): 6.0}})
    u = sf.score_utah(t / "runs", t / "main", t / "obs", NOW)
    got = {(x["day"].isoformat(), x["lead"]): x for x in u["built"]}
    check(got[("2026-12-21", 1)]["run"] == "2026122000" and got[("2026-12-22", 2)]["run"] == "2026122000"
          and got[("2026-12-22", 1)]["run"] == "2026122100", "each (morning, lead) uses the 00z run of M - L")
    check(("2026-12-23", 1) not in got and any(n[1] == D(2026, 12, 23) and n[2] == 1 and "2026122200: not archived" in n[3]
                                              for n in u["notes"]),
          "00z Dec 22 not archived: no lead-1 row for Dec 23, the 12z of Dec 21 is never used instead")
    r = got[("2026-12-22", 2)]
    check((r["lo"], r["ml"], r["hi"]) == (1.0, 4.0, 12.0) and r["shift"] == 1.0, "row: P10 / P50 / P90 over 12Z-12Z")
    check(r["nbm"] == 6.0 and r["nbm_snapshot"] == "202612201600", "NBM paired from the issue-time snapshot")
    check(got[("2026-12-22", 1)]["nbm"] is None, "no snapshot on the issue date: no NBM pair")
    sc = {(x["day"], x["lead"]): x for x in u["scored"]}
    check(sc[("2026-12-22", 2)]["err"] == -9.0 and sc[("2026-12-22", 2)]["nbm_err"] == -7.0
          and not any(k in x for x in u["scored"] for k in ("hit", "width", "iscore")),
          "error = dP50 minus report; NBM error beside it; no range hit, width or interval score")
    head = (t / "obs/scores/scored_utah_ens.csv").read_text().splitlines()[0]
    check("hit" not in head.split(",") and "iscore" not in head, "scored_utah_ens.csv carries no range grade")
    check(not sc[("2026-12-23", 2)]["counted"] and sc[("2026-12-21", 1)]["counted"],
          "a history-panel fill is scored but not counted; a verified report is counted")
    n0 = len(ledger(t))
    check(n0 == len(u["scored"]) and all(e["reason"] == "first score" for e in ledger(t)), "ledger: one first score per row")
    sf.score_utah(t / "runs", t / "main", t / "obs", NOW)
    check(len(ledger(t)) == n0, "a rerun adds nothing to the ledger")
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP + "2026-12-21,alta,7,estimated,,,,2026-12-24,,report,\n")
    u2 = sf.score_utah(t / "runs", t / "main", t / "obs", NOW)
    inv = [e for e in ledger(t)[n0:] if e["day"] == "2026-12-21"]
    check(inv and all(e["reason"].startswith("invalidated") for e in inv)
          and not any(x["day"] == "2026-12-21" for x in u2["scored"]),
          "a report corrected to an estimate appends an invalidation and drops the row")
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP)
    n1 = len(ledger(t))
    sf.score_utah(t / "runs", t / "main", t / "obs", NOW)
    check(any(e["reason"] == "restored" for e in ledger(t)[n1:]), "a valid report restores it")
    write(t / "main/pipeline/obs.json", json.dumps({"sites": [], "reports": {"CLN": [{"slug": "alta", "primary": True}]}}))
    u3 = sf.score_utah(t / "runs", t / "main", t / "obs", NOW)
    check(not u3["scored"] and any("report_mt" in e["reason"] for e in ledger(t)),
          "a stake whose report time is withdrawn keeps no scored row")
    lines = sf.utah_section(u)
    check(any("model: Utah Snow Ensemble" in x for x in lines), "the scorecard labels the source")
    check(any("description only (never graded)" in x and "12\"+" in x for x in lines), "12\"+ is never graded")
    check(any("+1 h" in x for x in lines), "the 1 h offset is printed")
    check(any("proxy" in x and "withheld" in x and "assumed" in x for x in lines),
          "the card says proxy median, range grades withheld, posting time assumed")
    check(not any("Range hit" in x or "Interval score" in x for x in lines), "no range columns on the card")

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    setup(t, {}, REP)
    check(sf.score_utah(t / "runs", t / "main", t / "obs", NOW) is None, "no utah/ runs: nothing is built or written")
    check(not (t / "obs/scores/utah_ens_ledger.csv").exists(), "and no ledger is started")

# ------------------------------------------------------------------ slices on scored rows
def row(day, lead, ml, lo, hi, obs, nbm=None, counted=True):
    return {"key": f"k{day}{lead}", "site": "CLN", "day": day.isoformat(), "snow_from": day, "snow_to": day,
            "lead": lead, "snow_ml": ml, "lo": lo, "hi": hi, "obs_snow": obs, "counted": counted,
            "hit": lo <= obs <= hi, "err": round(ml - obs, 1), "width": hi - lo,
            "iscore": sf.interval_score(lo, hi, obs), "nbm": nbm, "nbm_err": None if nbm is None else nbm - obs,
            "shift_h": "1.0"}


base = D(2027, 1, 1)
SL = sf.SLICE_THIN
xs = [row(base + dt.timedelta(i), 1 + i % 7, 7.0, 4.0, 10.0, 8.0, nbm=5.0) for i in range(SL)]
xs += [row(base + dt.timedelta(40), 2, 1.0, 0.0, 2.0, 6.5)]                 # reported only (median under 6)
xs += [row(base + dt.timedelta(41), 3, 6.0, 3.0, 9.0, 0.0)]                 # median only
xs += [row(base + dt.timedelta(42), 3, 1.0, 0.0, 2.0, 0.0)]                 # dry: in no slice
lines = sf.utah_section({"scored": xs, "built": [], "notes": [], "bad": 0, "waiting": 0, "runs": {"CLN": 3}})
six = next(x for x in lines if "median or reported 6\"+" in x)
check(f"| {SL + 2} |" in six and "the ensemble is closer" in six, "6\"+ slice: median or report at 6\"+, statistics "
                                                                  "from SLICE_THIN rows, worded for the model")
check(any("6\"+ slice membership: both 20, median only 1, reported only 1" in x for x in lines),
      "membership split on the median (as snow_ml) and the report")
lead1 = next(x for x in lines if "3\"+: lead 1 |" in x)
check("thin: counts only" in lead1, "a lead slice under SLICE_THIN rows prints counts only")
print("utah_ens_score: all tests pass")
