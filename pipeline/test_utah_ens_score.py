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
never graded, leads, statistics from SLICE_THIN rows, the source label); nothing without utah/ runs; and the posting
check (Dec 22): in time, late, on the instant, blank Last-Modified, bounds only, no information, unreadable log or
bounds, daylight time, a ledgered row invalidated and restored, a rerun quiet, and the obs job passing the log; a log
that lost a scored run's row withholds it (never invalidates); and main() handing its 5th argument to both lanes."""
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
check(sf.utah_run_for(iss) == Z(2026, 12, 20, 0), "lead 1 for Dec 21: the 00z run of Dec 20")
check(sf.utah_run_for(sf.utah_issue(D(2026, 12, 27), 7)) == Z(2026, 12, 20, 0), "lead 7 for Dec 27: the same 00z run")
check(sf.utah_run_for(sf.utah_issue(D(2027, 3, 21), 1)) == Z(2027, 3, 20, 0),
      "daylight time: 10:00 MDT is 16Z, exactly 00z + 16 h, still the 00z run")
check(sf.utah_run_for(Z(2027, 3, 20, 15, 59)) == Z(2027, 3, 19, 12),
      "a minute before 00z + 16 h the 00z run is not yet the one named")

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

# ------------------------------------------------------------------ the posting check: which runs were up by the issue time
ISS = Z(2026, 12, 20, 17)                    # 10:00 MST
RUN = "2026122000"
HEAD = "product,run,first_last_modified,first_fetched,sites_at_first_seen\n"


def verdict(lm=None, fetched=None, bound=None, issue=ISS, run=RUN):
    row = lm is not None or fetched is not None
    return sf.utah_unposted(run, issue, {"log": {run: (lm, fetched)} if row else {},
                                         "bounds": {run: bound} if bound else {}, "checks": {}, "problems": []})


late_f = Z(2026, 12, 20, 18, 41)
check(verdict(Z(2026, 12, 20, 13), late_f) is None, "Last-Modified before the issue time: counted, though we fetched later")
check(verdict(Z(2026, 12, 20, 17, 1), late_f) == sf.UTAH_LATE, "Last-Modified a minute after the issue time: posted late")
check(verdict(ISS, late_f) is None, "Last-Modified exactly on the instant: counted")
check(verdict(None, ISS) is None, "blank Last-Modified, first fetched exactly on the instant: counted")
check(verdict(None, Z(2026, 12, 20, 17, 1)) == sf.UTAH_UNSHOWN,
      "blank Last-Modified, first fetched after: not shown (not 'late')")
check(verdict(Z(2026, 12, 20, 17, 30), Z(2026, 12, 20, 16)) is None,
      "fetched before the instant is proof, whatever the Last-Modified says")
check(verdict(Z(2026, 12, 19, 12), late_f) == sf.UTAH_UNSHOWN, "a Last-Modified before the run's own start is ignored")
check(verdict(bound=ISS) is None, "bounds only: latest possible posting on the instant: counted")
check(verdict(bound=Z(2026, 12, 20, 17, 12)) == sf.UTAH_UNSHOWN,
      "bounds only: a bound after the instant decides nothing: not shown")
check(verdict() == sf.UTAH_UNSHOWN, "no log row and no bound: not shown")
MAR = Z(2027, 3, 20, 16, 30)                 # 16.5 h after 00z
check(verdict(MAR, MAR, issue=sf.utah_issue(D(2027, 3, 21), 1), run="2027032000") == sf.UTAH_LATE
      and verdict(Z(2027, 3, 13, 16, 30), MAR, issue=sf.utah_issue(D(2027, 3, 14), 1), run="2027031300") is None,
      "a 00z run posted 16.5 h after its start: in time at 10:00 MST, late at 10:00 MDT")

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    log = t / "log.csv"
    write(log, HEAD + "ens,2026122000,2026-12-20T11:00Z,2026-12-20T11:11+00:00,9\n"
          "alta-text,2026122000,2026-12-20T12:50Z,2026-12-20T13:11+00:00,1\nalta-text,2026122000,2026-12-20T09:00Z,,1\n"
          "alta-text,2026122100,,2026-12-21T13:11+00:00,1\nalta-text,2026122200,garbage,,1\nalta-text,2026122300\n")
    P = sf.load_posts(log)
    check(P["log"] == {"2026122000": (Z(2026, 12, 20, 12, 50), Z(2026, 12, 20, 13, 11)),
                       "2026122100": (None, Z(2026, 12, 21, 13, 11)), "2026122200": (None, None),
                       "2026122300": (None, None)} and not P["problems"],
          "log: only alta-text rows, the first per run; a blank, broken or short cell is no time")
    check(len(P["bounds"]) == 16 and all(b and 0 < (b - sf.rrfs_run_time(r)).total_seconds() < 86400
                                         for r, b in P["bounds"].items()),
          "the committed bounds file reads: 16 runs, each bound within a day after its run")
    (t / "dir").mkdir()
    (t / "bin").write_bytes(b"\xff\xfe\x00")
    write(t / "other.csv", "a,b\n1,2\n")
    for bad in (None, t / "none.csv", t / "dir", t / "bin", t / "other.csv"):
        P = sf.load_posts(bad)
        check(P["problems"] and sf.utah_unposted("2026122200", Z(2026, 12, 22, 17), P) == sf.UTAH_UNREAD
              and sf.utah_unposted("2026122000", ISS, P) is None,
              f"log {bad and bad.name}: no crash; a run it leaves undecided is 'log unreadable', a bound still counts")
    P = sf.load_posts(log, t / "none.csv")
    check(sf.utah_unposted("2026121900", Z(2026, 12, 19, 17), P) == sf.UTAH_UNREAD
          and sf.utah_unposted(RUN, ISS, P) is None, "bounds file missing: said, and a logged run is still decided")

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
POSTED = {"2026122000": "2026-12-20T12:50Z", "2026122100": "2026-12-21T12:50Z", "2026122112": "2026-12-22T01:00Z"}


def posts(t, times):
    """t/posts.csv from {run: Last-Modified}; the first fetch is late, so only the Last-Modified can count a run."""
    write(t / "posts.csv", HEAD + "".join(f"alta-text,{r},{x},2026-12-24T00:00+00:00,1\n" for r, x in times.items()))
    return t / "posts.csv"


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    # 00z Dec 20 and 00z Dec 21 archived; 00z Dec 22 missing but 12z Dec 21 present (must never stand in for it)
    setup(t, {"2026122000": A, "2026122100": A, "2026122112": A}, REP,
          nbm={"202612201600": {D(2026, 12, 21): 4.0, D(2026, 12, 22): 6.0}})
    lp = posts(t, POSTED)
    u = sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp)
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
    sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp)
    check(len(ledger(t)) == n0, "a rerun adds nothing to the ledger")
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP + "2026-12-21,alta,7,estimated,,,,2026-12-24,,report,\n")
    u2 = sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp)
    inv = [e for e in ledger(t)[n0:] if e["day"] == "2026-12-21"]
    check(inv and all(e["reason"].startswith("invalidated") for e in inv)
          and not any(x["day"] == "2026-12-21" for x in u2["scored"]),
          "a report corrected to an estimate appends an invalidation and drops the row")
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP)
    n1 = len(ledger(t))
    sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp)
    check(any(e["reason"] == "restored" for e in ledger(t)[n1:]), "a valid report restores it")
    write(t / "main/pipeline/obs.json", json.dumps({"sites": [], "reports": {"CLN": [{"slug": "alta", "primary": True}]}}))
    u3 = sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp)
    check(not u3["scored"] and any("report_mt" in e["reason"] for e in ledger(t)),
          "a stake whose report time is withdrawn keeps no scored row")
    lines = sf.utah_section(u)
    check(any("model: Utah Snow Ensemble" in x for x in lines), "the scorecard labels the source")
    check(any("description only (never graded)" in x and "12\"+" in x for x in lines), "12\"+ is never graded")
    check(any("+1 h" in x for x in lines), "the 1 h offset is printed")
    check(any("proxy" in x and "withheld" in x and "shown to have been posted" in x for x in lines),
          "the card says proxy median, range grades withheld, runs shown to have been posted")
    check(any("Dropped by the posting check" in x and "0 posted late; 0 not shown" in x and "COULD NOT" not in x
              for x in lines), "nothing dropped: the card says 0 of each")
    check(not any("Range hit" in x or "Interval score" in x for x in lines), "no range columns on the card")

# ------------------------------------------------------------------ the posting check in the lane, the ledger and the card
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    setup(t, {"2026122000": A, "2026122012": A, "2026122100": A}, REP)
    score = lambda lp, bp=None: sf.score_utah(t / "runs", t / "main", t / "obs", NOW, lp, bp)   # noqa: E731
    runs_of = lambda u: {x["run"] for x in u["scored"]}   # noqa: E731
    u = score(posts(t, POSTED))
    n0 = len(ledger(t))
    check(runs_of(u) == {"2026122000", "2026122100"}, "both 00z runs in time: both scored")
    # the log now says the Dec 21 run posted at 10:30 MST: its rows, already in the ledger, go; the others stay
    u = score(posts(t, {**POSTED, "2026122100": "2026-12-21T17:30Z"}))
    inv = ledger(t)[n0:]
    check(inv and len(inv) == sum(1 for x in ledger(t)[:n0] if x["run"] == "2026122100")
          and all(x["run"] == "2026122100" and x["reason"] == "invalidated: run 2026122100 posted late"
                  and x["obs"] == "" and x["revision"] == "1" for x in inv),
          "ledgered rows of a late run are invalidated by an appended revision, nothing deleted")
    check(runs_of(u) == {"2026122000"} and not any(x["run"] != "2026122000" for x in u["built"]),
          "a late run's pairs are dropped, never given the older 12z or 00z run")
    n_late = sum(1 for x in u["notes"] if x[3].endswith(sf.UTAH_LATE))
    card = sf.utah_section(u)
    check(n_late == 3 and any(f"{n_late} posted late; 0 not shown" in x for x in card)
          and not any(x.startswith("No row") and "posted late" in x for x in card), "the card counts them once, by reason")
    n1 = len(ledger(t))
    score(t / "posts.csv")
    check(len(ledger(t)) == n1, "a rerun adds nothing")
    # unreadable log: the Dec 20 rows (no bound given) leave the scored file with a note; the ledger is untouched
    write(t / "nobounds.csv", "run,latest_utc\n")
    u = score(None, t / "nobounds.csv")
    card = sf.utah_section(u)
    check(not u["scored"] and not u["built"] and len(ledger(t)) == n1
          and any("COULD NOT READ plumes publish-times.csv" in x and "posting log unreadable" in x for x in card)
          and any("Rows counted: 0 " in x for x in card),
          "log unreadable: nothing undecided is counted, the card says why, the ledger is not touched")
    u = score(posts(t, POSTED))
    check(runs_of(u) == {"2026122000", "2026122100"} and [x["reason"] for x in ledger(t)[n1:]] == ["restored"] * len(inv),
          "a log that shows the run in time again restores the rows")
    # a readable log that lost rows: only the header left, then only one run's row gone
    n2, live = len(ledger(t)), len(u["scored"])
    u = score(posts(t, {}), t / "nobounds.csv")
    check(not u["scored"] and not u["built"] and len(ledger(t)) == n2 and u["gone"] == live
          and any(f"LOST ROWS: {live} rows scored before" in x for x in sf.utah_section(u)),
          "only the header left in the log: scored rows withheld and counted on the card, the ledger not touched")
    u = score(posts(t, {"2026122000": POSTED["2026122000"]}), t / "nobounds.csv")
    check(runs_of(u) == {"2026122000"} and len(ledger(t)) == n2 and u["gone"] == len(inv),
          "one scored run gone from the log: its rows withheld, the other run's rows counted as before")
    u = score(posts(t, POSTED), t / "nobounds.csv")
    check(len(u["scored"]) == live and len(ledger(t)) == n2 and not u["gone"]
          and not any("LOST ROWS" in x for x in sf.utah_section(u)), "the rows back in the log: counted again, no ledger line")
    write(t / "tight.csv", "run,latest_utc\n2026122100,2026-12-21T17:30Z\n")
    u = score(posts(t, {"2026122000": POSTED["2026122000"]}), t / "tight.csv")
    check(len(ledger(t)) == n2 + len(inv) and not u["gone"] and all("not shown" in x["reason"] for x in ledger(t)[n2:]),
          "no log row but a bound after the instant: a time on file, so the rows are invalidated as not shown")
    score(posts(t, POSTED))
    (t / "runs/utah/alta/2026122000.json").write_text("{")      # its file breaks: no pair is built for it any more
    score(posts(t, {**POSTED, "2026122000": "2026-12-20T17:30Z"}))
    check({x["key"]: x for x in ledger(t)}["utah-ens|CLN|2026-12-21|lead 1"]["reason"]
          == "invalidated: run 2026122000 posted late", "the check covers every live ledger row, built this run or not")

yml = (HERE.parent / ".github/workflows/obs.yml").read_text()
check('main archive flow "${{ steps.rrfs.outputs.dir }}" "${{ steps.posts.outputs.file }}"' in yml
      and "file=posts/publish-times.csv" in yml and "--branch plumes" in yml, "the obs job hands the scorer the plumes posting log")

# main() end to end, by the clock: yesterday's report, the 00z run of the day before it, the log as 5th argument
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    M = dt.datetime.now(UTC).astimezone(sf.MT).date() - dt.timedelta(1)
    rt = dt.datetime.combine(M - dt.timedelta(1), dt.time(0), UTC)
    rid = f"{rt:%Y%m%d%H}"
    setup(t, {rid: {M: (2.0, 5.0, 9.0)}}, f"{M},alta,7,reported,,,,{M},,report,\n")
    fam_t = [f"{rt + dt.timedelta(hours=6 * i):%Y-%m-%dT%H:%MZ}" for i in range(1, 41)]
    write(t / f"runs/utah/alta-fam/{rid}.json", json.dumps({
        "run": rid, "status": "read", "in_per_px": 0.2, "times": fam_t, "gefs": [0.0] * 5 + [5.0] * 35, "ecmwf": [0.0] * 5 + [5.0] * 35,
        "flags": {"gefs": [""] * 40, "ecmwf": [""] * 40}}))
    (t / "flow").mkdir()
    write(t / "none.csv", "run,latest_utc,pictures_utc\n")
    real_bounds, sf.UTAH_BOUNDS = sf.UTAH_BOUNDS, t / "none.csv"      # the runs of Dec 11-21 2026 have a bound

    def run_main(name, *fifth):
        """{"ens": .., "fam": ..}: how many rows each ledger holds after main() with these arguments; and the card."""
        ob = t / name
        (ob / "daily").mkdir(parents=True)
        sys.argv = ["x", str(t / "main"), str(ob), str(t / "flow"), str(t / "runs"), *fifth]
        with contextlib.redirect_stdout(io.StringIO()):
            sf.main()
        n = {k: len(list(csv.DictReader(p.open()))) if (p := ob / f"scores/utah_{k}_ledger.csv").exists() else 0
             for k in ("ens", "fam")}
        return n, (ob / "latest/scorecard.md").read_text()

    log = HEAD + "".join(f"{p},{rid},{rt + dt.timedelta(hours=12):%Y-%m-%dT%H:%MZ},,1\n" for p in ("alta-text", "ens-CLN"))
    write(t / "log.csv", log)
    n, card = run_main("with", str(t / "log.csv"))
    check(n == {"ens": 1, "fam": 2} and "COULD NOT READ" not in card,
          "main(): the 5th argument reaches the pooled rows and both family means")
    for name, fifth in (("empty", [""]), ("absent", [])):
        n, card = run_main(name, *fifth)
        check(n == {"ens": 0, "fam": 0} and card.count("COULD NOT READ plumes publish-times.csv") == 3,
              f"main(): 5th argument {name}: nothing scored without a posting time, and all three cards say why")
    write(t / "log.csv", log.replace("ens-CLN", "ens-JHRV"))
    check(run_main("other", str(t / "log.csv"))[0] == {"ens": 1, "fam": 0}, "main(): each lane reads its own rows of the log")
    sf.UTAH_BOUNDS = real_bounds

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
