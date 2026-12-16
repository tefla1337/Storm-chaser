#!/usr/bin/env python3
"""Regression checks for the RRFS rows in score_forecasts.py (Dec 16 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_rrfs_score.py   (exits 1 on the first failure)

Covers: row building for rrfs, rrfs-model and rrfs-utah from a small stored-data fixture; a missing member
gives no row; windows for the station day and the report morning at every stored hour, in standard and
daylight time, and a day the stored hours cannot cover; the two-run rule at its boundaries; unverified and
refused charts left out and counted; an RRFS-only storm still in the "no forecast logged" list; the Snowmass
point rule; a rerun adds nothing to the ledger, a water score outlives its SNOTEL snapshot and a stake that loses
its report time keeps no scored snow row; pairing distances and labels (PR 25 review); and every
existing output unchanged by the RRFS rows."""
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
COLS = ["run_utc", "site", "part", "member", "var", "lead_h", "valid_utc", "value_in", "file_value",
        "file_units", "point_lat", "point_lon", "point_km", "status", "note"]
LOGC = ["run_utc", "site", "part", "status", "detail"]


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


# ------------------------------------------------------------------ stored-data fixture (rrfs_save.py's format)
def a_rows(run, site, member, var, totals, lat="40.45", lon="-106.75"):
    t0 = dt.datetime.strptime(run, "%Y%m%d%H")
    return [{"run_utc": run, "site": site, "part": "A", "member": member, "var": var, "lead_h": h,
             "valid_utc": f"{t0 + dt.timedelta(hours=h):%Y-%m-%dT%HZ}", "value_in": f"{v:.4f}", "file_value": "",
             "file_units": "kg m-2", "point_lat": lat, "point_lon": lon, "point_km": "1.0", "status": "ok", "note": ""}
            for h, v in totals.items()]


def b_rows(run, site, var, readings, status="verified"):
    t0 = dt.datetime.strptime(run, "%Y%m%d%H")
    return [{"run_utc": run, "site": site, "part": "B", "member": "mean", "var": var, "lead_h": h,
             "valid_utc": f"{t0 + dt.timedelta(hours=h):%Y-%m-%dT%HZ}", "value_in": f"{v:.4f}", "file_value": "",
             "file_units": "px", "point_lat": "40.4", "point_lon": "-106.7", "point_km": "1.0", "status": status,
             "note": ""} for h, v in readings.items()]


MEMBERS = ["control", "m001", "m002"]
LOG_MEMBERS = "n=2 listed besides the control: m001 m002"


def ensemble(run, site, var, per_member, skip=()):
    """per_member: {member: {lead: total}}"""
    out = []
    for m, tot in per_member.items():
        if m not in skip:
            out += a_rows(run, site, m, var, tot)
    return out


def write_runs(root, rows, logs):
    by_day = {}
    for r in rows:
        by_day.setdefault(r["run_utc"][:8], []).append(r)
    (root / "rrfs").mkdir(parents=True, exist_ok=True)
    for day, rs in by_day.items():
        with (root / "rrfs" / f"{day}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows(rs)
    lby = {}
    for lg in logs:
        lby.setdefault(lg[0][:8], []).append(dict(zip(LOGC, lg)))
    for day, ls in lby.items():
        with (root / "rrfs" / f"{day}-log.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOGC)
            w.writeheader()
            w.writerows(ls)


# Steamboat (STORM, 05:00 report): report morning Dec 15 -> 12z Dec 14 (snow's one label, latest-covering).
# Station day Dec 15 (08Z Dec 15 to 08Z Dec 16): night-before 18z Dec 14 (leads 14..38), morning-of 06z Dec 15 (2..26).
R12, R00, R06 = "2026121412", "2026121418", "2026121506"
WAT12 = {"control": {24: 0.30}, "m001": {24: 0.40}, "m002": {24: 0.50}}     # report-morning water (Utah bias check)
SNO12 = {"control": {24: 3.0}, "m001": {24: 4.0}, "m002": {24: 8.0}}        # model snow: mean 5.0
WAT00 = {"control": {14: 0.1, 38: 0.5}, "m001": {14: 0.1, 38: 0.7}, "m002": {14: 0.0, 38: 0.6}}   # mean 0.5333
WAT06 = {"control": {2: 0.0, 26: 0.4}, "m001": {2: 0.0, 26: 0.6}, "m002": {2: 0.1, 26: 0.4}}   # mean 0.4333


def base_rows(skip_member_00=()):
    rows = (ensemble(R12, "STORM", "apcp", WAT12) + ensemble(R12, "STORM", "asnow", SNO12)
            + ensemble(R00, "STORM", "apcp", WAT00, skip=skip_member_00) + ensemble(R06, "STORM", "apcp", WAT06)
            + b_rows(R12, "STORM", "snow_utah", {0: 0.0129, 24: 4.2129}))
    logs = [(r, "*", "A", "members", LOG_MEMBERS) for r in (R12, R00, R06)] + [
        (R12, "STORM", "B", "verified", "24 hours, worst 0.004 in")]
    return rows, logs


def store_of(rows, logs):
    with tempfile.TemporaryDirectory() as tmp:
        write_runs(pathlib.Path(tmp), rows, logs)
        return sf.load_rrfs(tmp)


def build(store, clocks=None, sites_water=("STORM",), sites_snow=("STORM",), first=dt.date(2026, 12, 15),
          wl=dt.date(2026, 12, 15), sl=dt.date(2026, 12, 15)):
    return sf.build_rrfs_rows(store, list(sites_water), list(sites_snow), clocks or {"STORM": "05:00"}, first, wl, sl)


def one(rows, source, label, day=dt.date(2026, 12, 15)):
    xs = [r for r in rows if r["source"] == source and r["label"] == label and r["day"] == day]
    return xs[0] if len(xs) == 1 else None


# ------------------------------------------------------------------ 1. row building, each source
rows, notes, charts = build(store_of(*base_rows()))
r = one(rows, "rrfs", "night-before")
check(r and r["run"] == R00 and abs(r["value"] - 0.5333) < 1e-4 and r["members"] == 3
      and (r["s"], r["e"]) == (Z(2026, 12, 15, 8), Z(2026, 12, 16, 8)),
      "rrfs night-before: 18z run the day before, mean of control + 2 members over 08Z-08Z = 0.5333")
r = one(rows, "rrfs", "morning-of")
check(r and r["run"] == R06 and abs(r["value"] - 0.4333) < 1e-4, "rrfs morning-of: 06z run, mean 0.4333")
SNOW = sf.RRFS_SNOW_LABEL
r = one(rows, "rrfs-model", SNOW)
check(r and r["run"] == R12 and r["value"] == 5.0 and (r["s"], r["e"]) == (Z(2026, 12, 14, 12), Z(2026, 12, 15, 12)),
      "rrfs-model: 12z the day before, ASNOW mean 5.0 over 05:00 MST to 05:00 MST (lead 0 = 0)")
check(SNOW == "latest-covering" and {r["label"] for r in rows if r["source"] != "rrfs"} == {SNOW}
      and len([r for r in rows if r["source"] == "rrfs-model"]) == 1,
      "snow: one row per morning, labelled latest-covering (not night-before / morning-of printed twice)")
r = one(rows, "rrfs-utah", SNOW)
check(r and r["value"] == 4.2 and r["run"] == R12, "rrfs-utah: picture mean at lead 24 minus its own lead-0 reading (clipped offset cancels) = 4.2")

# ------------------------------------------------------------------ 2. a missing member gives no row
rows, notes, _ = build(store_of(*base_rows(skip_member_00=("m002",))))
check(one(rows, "rrfs", "night-before") is None and one(rows, "rrfs", "morning-of") is not None
      and any(n[0] == "rrfs" and n[3] == "night-before" and "m002 has no stored apcp" in n[4] for n in notes),
      "18z without m002: no night-before row, a note naming m002; the 06z row is unaffected")
rr, ll = base_rows()
ll = [x for x in ll if not (x[0] == R12 and x[3] == "members")]
rows, notes, _ = build(store_of(rr, ll))
check(one(rows, "rrfs-model", SNOW) is None and any("no members line" in n[4] for n in notes),
      "no members line in the log: no row (the member set is never guessed)")
rr, ll = base_rows()
rr = [x for x in rr if not (x["run_utc"] == R00 and x["member"] == "m001" and x["lead_h"] == 38)]
rows, notes, _ = build(store_of(rr, ll))
check(one(rows, "rrfs", "night-before") is None, "a member missing one end of the window: no row")

# ------------------------------------------------------------------ 3. windows
for day in (dt.date(2026, 12, 15), dt.date(2027, 7, 15)):
    s, e = sf.station_day_window(day)
    check(s == dt.datetime.combine(day, dt.time(8), UTC) and e - s == dt.timedelta(hours=24) and sf.stored_hours_reason(s, e) is None,
          f"station day {day}: 08Z to 08Z (midnight PST all year), an exact stored hour")
# Each stored hour as a report clock, in standard time: 23:00, 00:00, 01:00, 04:00, 05:00, 06:00 MST.
for hz, mt in ((6, "23:00"), (7, "00:00"), (8, "01:00"), (11, "04:00"), (12, "05:00"), (13, "06:00")):
    s, e, why = sf.report_window(dt.date(2026, 12, 15), mt)
    check(why is None and e.hour == hz and s.hour == hz and e - s == dt.timedelta(hours=24)
          and sf.stored_hours_reason(s, e) is None, f"report clock {mt} MST ends at {hz:02d}Z, a stored hour")
# Daylight time: 05:00 MDT = 11Z (stored), 04:00 MDT = 10Z (not stored: no rrfs-model row, never moved to 11Z).
s, e, _ = sf.report_window(dt.date(2027, 4, 1), "05:00")
check(e == Z(2027, 4, 1, 11) and sf.stored_hours_reason(s, e) is None, "05:00 MDT = 11Z, stored")
s, e, _ = sf.report_window(dt.date(2027, 4, 1), "04:00")
check(e == Z(2027, 4, 1, 10) and "10:00Z is not a stored hour" in sf.stored_hours_reason(s, e),
      "04:00 MDT (Alta in spring) = 10Z: refused, not nudged")
s, e, _ = sf.report_window(dt.date(2026, 12, 15), "04:30")
check("11:30Z is not a stored hour" in sf.stored_hours_reason(s, e), "a 04:30 report (11:30Z) cannot be matched exactly")
check(sf.report_window(dt.date(2026, 12, 15), None)[2].startswith("no report time"), "no report_mt: no window, a reason")
s, e, _ = sf.report_window(dt.date(2027, 3, 14), "05:00")   # spring forward: 23 h between the two 05:00s
check(e - s == dt.timedelta(hours=23) and (s.hour, e.hour) == (12, 11), "the clock-change morning is the stake's 23 h, both ends stored")
# A day the stored hours cannot cover, end to end: Copper-like 04:30 and Alta in daylight time.
rows, notes, _ = build(store_of(*base_rows()), clocks={"STORM": "04:30"})
check(not [r for r in rows if r["source"] == "rrfs-model"]
      and any(n[0] == "rrfs-model" and "11:30Z is not a stored hour" in n[4] for n in notes)
      and any(n[0] == "rrfs-utah" and "off the whole hour" in n[4] for n in notes),
      "a 04:30 stake: no rrfs-model or rrfs-utah row, and the output says why")
rows, notes, _ = build(store_of(*base_rows()), clocks={"STORM": None})
check(not [r for r in rows if r["source"] != "rrfs"] and any("no report time" in n[4] for n in notes),
      "a stake with no report time (Targhee, Snowmass; Copper-like before Dec 16): no snow rows, said so")

# ------------------------------------------------------------------ 4. the two-run rule at its boundaries
d = dt.date(2026, 12, 15)
s, e = sf.station_day_window(d)
cut = sf.rrfs_cutoffs(d)
check(cut["night-before"] == Z(2026, 12, 15, 3) and cut["morning-of"] == Z(2026, 12, 15, 13),
      "cutoffs: 20:00 MST the day before = 03Z; 06:00 MST that day = 13Z")
check(sf.pick_run(s, e, cut["night-before"]) == Z(2026, 12, 14, 18), "station day, night-before: 18z the day before (posts 23Z = 16:00 MST)")
check(sf.pick_run(s, e, Z(2026, 12, 15, 5)) == Z(2026, 12, 15, 0) and sf.pick_run(s, e, Z(2026, 12, 15, 4, 59)) == Z(2026, 12, 14, 18),
      "00z counts once it has posted (05Z), not a minute before")
check(sf.pick_run(s, e, Z(2026, 12, 13, 5)) is None,
      "a cutoff so early that only runs ending before 08Z the next day had posted: no run")
check(sf.pick_run(s, e, cut["morning-of"]) == Z(2026, 12, 15, 6), "station day, morning-of: 06z (posts 11Z = 04:00 MST)")
check(sf.pick_run(s, e, Z(2026, 12, 15, 11)) == Z(2026, 12, 15, 6) and sf.pick_run(s, e, Z(2026, 12, 15, 10, 59)) == Z(2026, 12, 15, 0),
      "06z counts from 11Z on, not a minute before")
check(sf.pick_run(Z(2026, 12, 15, 6), Z(2026, 12, 16, 6), Z(2026, 12, 16, 0)) == Z(2026, 12, 15, 6),
      "a run starting exactly at the window's start covers it")
check(sf.pick_run(Z(2026, 12, 15, 5), Z(2026, 12, 16, 5), Z(2026, 12, 16, 0)) == Z(2026, 12, 15, 0),
      "a run starting an hour after the window's start does not; the earlier one does")
check(sf.pick_run(Z(2026, 12, 16, 13), Z(2026, 12, 17, 12), Z(2026, 12, 15, 5)) == Z(2026, 12, 15, 0)
      and sf.pick_run(Z(2026, 12, 16, 13), Z(2026, 12, 17, 13), Z(2026, 12, 15, 5)) is None,
      "a run ending exactly at the window's end covers it; a run that posted in time but ends short gives none")
s, e, _ = sf.report_window(dt.date(2026, 12, 15), "05:00")
c2 = sf.rrfs_cutoffs(dt.date(2026, 12, 15))
check(sf.pick_run(s, e, e) == sf.pick_run(s, e, c2["night-before"]) == sf.pick_run(s, e, c2["morning-of"]) == Z(2026, 12, 14, 12),
      "report morning at 05:00 MST: the latest covering run is 12z the day before (what both old labels named)")
s, e, _ = sf.report_window(dt.date(2026, 12, 15), "04:00 MST")
check(sf.pick_run(s, e, e) == Z(2026, 12, 14, 6), "Alta's 04:00 MST: 06z the day before")
# Daylight time (PR 25 review): 05:00 MDT = 11Z, so the latest covering run is 06z the day before, not 12z.
s, e, _ = sf.report_window(dt.date(2027, 4, 1), "05:00")
check((s, e) == (Z(2027, 3, 31, 11), Z(2027, 4, 1, 11)) and sf.pick_run(s, e, e) == Z(2027, 3, 31, 6),
      "daylight-time report morning at 05:00 MDT: window 11Z-11Z, run 06z the day before")
R3106 = "2027033106"
rr = (ensemble(R3106, "STORM", "asnow", {m: {5: 1.0, 29: 4.0} for m in MEMBERS})
      + b_rows(R3106, "STORM", "snow_utah", {5: 0.5, 29: 2.5}))
ll = [(R3106, "*", "A", "members", LOG_MEMBERS), (R3106, "STORM", "B", "verified", "")]
rows, notes, _ = build(store_of(rr, ll), sites_water=(), first=dt.date(2027, 4, 1), wl=None, sl=dt.date(2027, 4, 1))
check(one(rows, "rrfs-model", SNOW, dt.date(2027, 4, 1)) and one(rows, "rrfs-model", SNOW, dt.date(2027, 4, 1))["run"] == R3106
      and one(rows, "rrfs-model", SNOW, dt.date(2027, 4, 1))["value"] == 3.0
      and one(rows, "rrfs-utah", SNOW, dt.date(2027, 4, 1))["value"] == 2.0,
      "a daylight-time morning builds both snow rows from 06z the day before (leads 5-29)")
# Alta in daylight time: the record is in LST (Hive readme), so "04:00 MST" stays 11Z all year, a stored hour.
s, e, why = sf.report_window(dt.date(2027, 4, 1), "04:00 MST")
check(why is None and (s, e) == (Z(2027, 3, 31, 11), Z(2027, 4, 1, 11)) and sf.stored_hours_reason(s, e) is None
      and sf.pick_run(s, e, e) == Z(2027, 3, 31, 6),
      "Alta '04:00 MST' in daylight time: 11Z-11Z (05:00 MDT), stored, run 06z the day before")
s, e, _ = sf.report_window(dt.date(2027, 3, 14), "04:00 MST")
check(e - s == dt.timedelta(hours=24), "Alta on the spring-forward morning: still 24 h (standard time has no clock change)")
check(json.loads((HERE / "obs.json").read_text())["reports"]["CLN"][0]["report_mt"] == "04:00 MST"
      and not [r for r in json.loads((HERE / "obs.json").read_text())["reports"]["CABTP"] if r.get("report_mt")],
      "obs.json: Alta's report clock is standard time all year; Winter Park has no report time (4 pm clearing, hours unstated)")
rr, ll = base_rows()
rr = [x for x in rr if x["run_utc"] != R00]
rows, notes, _ = build(store_of(rr, ll))
check(one(rows, "rrfs", "night-before") is None and any("not in the save" in n[4] for n in notes),
      "the chosen run missing from the save: no row, and no older run put in its place")

# ------------------------------------------------------------------ 5. unverified and refused charts
rr, ll = base_rows()
day16 = dt.date(2026, 12, 16)   # report morning Dec 16 -> 12z Dec 15 (refused), Dec 17 -> 12z Dec 16 (unverified)
R1512, R1612 = "2026121512", "2026121612"
rr += (ensemble(R1512, "STORM", "apcp", {"control": {24: 0.9}, "m001": {24: 1.1}, "m002": {24: 1.0}})
       + ensemble(R1612, "STORM", "apcp", {"control": {24: 0.7}, "m001": {24: 0.8}, "m002": {24: 0.9}})
       + b_rows(R1612, "STORM", "snow_utah", {0: 0.0, 24: 9.0}, status="unverified"))
ll += [(R1512, "*", "A", "members", LOG_MEMBERS), (R1612, "*", "A", "members", LOG_MEMBERS),
       (R1512, "STORM", "B", "refused", "x tick labels unreadable"),
       (R1612, "STORM", "B", "unverified", "visible member ending 0.479 matches no NOAA member")]
rows, notes, charts = build(store_of(rr, ll), sl=dt.date(2026, 12, 17))
ut = [r for r in rows if r["source"] == "rrfs-utah"]
check(len(ut) == 1 and {r["day"] for r in ut} == {dt.date(2026, 12, 15)}, "only the verified chart gives an rrfs-utah row (none invented for the others)")
st_ = {k[0]: v for k, v in charts.items()}
check(st_[R12] == ("verified", 0.4) and st_[R1512] == ("refused", 1.0) and abs(st_[R1612][1] - 0.8) < 1e-9 and st_[R1612][0] == "unverified",
      "each chart-day keeps its status and NOAA's water mean for the same run and hours")
sc = [{"source": r["source"], "site": r["site"], "day": r["day"].isoformat(), "label": r["label"], "run": r["run"],
       "window_utc": "", "forecast": r["value"], "obs": 1.0, "err": r["value"] - 1, "counted": True} for r in rows]
txt = "\n".join(sf.rrfs_notes(sc, rows, notes, charts, store_of(rr, ll)))
check("kept 1 (verified 1; NOAA water mean 0.40\" (n=1))" in txt and "left out 2 (refused 1, unverified 1; NOAA water mean 0.90\" (n=2))" in txt,
      "the scorecard counts the left-out chart-days and sets their NOAA water beside the kept ones")
check("chart refused" in txt and "chart unverified" in txt, "and lists them among the rows not made")

# ------------------------------------------------------------------ end-to-end fixture for main()
OLD_HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note"
HEAD = OLD_HEAD + ",snow_lo,snow_hi,snow_from,snow_to\n"
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat-summit", "primary": True, "report_mt": "05:00"}]}})
EARLY = "2026-12-01,STORM,2026-12-02,2026-12-02,0.10,0.05,0.20,1,low,system,t,,,,\n"   # starts the logging clock
ROW = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,t,3,8,2026-12-16,2026-12-16\n"
DAYS = {"2026-12-14": 0.0, "2026-12-15": 0.4, "2026-12-16": 0.3, "2026-12-17": 0.0}
T18 = dt.datetime(2026, 12, 18, 18, tzinfo=UTC)


class FakeNow(dt.datetime):
    at = T18

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow


def setup(t, rows=EARLY + ROW, reported="", obs_days=DAYS, runs=True, extra_runs=()):
    write(t / "main/live/forecasts.csv", HEAD + rows)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + reported)
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "obs/daily/2026-12-17.json", json.dumps({"stations": {"825:CO:SNTL": {"site": "STORM", "daily_water": obs_days, "daily_depth": {}}}}))
    (t / "flow").mkdir(parents=True, exist_ok=True)
    if runs:
        rr, ll = base_rows()
        # A storm the RRFS called: station day Dec 16 too (00z and 06z Dec 16).
        rr += (ensemble("2026121518", "STORM", "apcp", {m: {14: 0.0, 38: 0.4} for m in MEMBERS})
               + ensemble("2026121606", "STORM", "apcp", {m: {2: 0.0, 26: 0.3} for m in MEMBERS}))
        ll += [("2026121518", "*", "A", "members", LOG_MEMBERS), ("2026121606", "*", "A", "members", LOG_MEMBERS)]
        write_runs(t / "runs", rr + list(extra_runs), ll)


def run(t, with_runs=True, when=T18):
    FakeNow.at = when
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")] + ([str(t / "runs")] if with_runs else [])
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    return (t / "obs/latest/scorecard.md").read_text()


def missed(card):
    return card.split("### Storms with no forecast logged")[1]


# ------------------------------------------------------------------ 6. coverage: RRFS never counts as a call
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, rows=EARLY)
    c = run(t)
    check("STORM: 2026-12-15..2026-12-16" in missed(c) and "| RRFS NOAA water mean (rrfs), night-before run" in c,
          "an RRFS-only storm (RRFS rows scored for both days) is still listed as having no forecast logged")
    setup(t, rows=EARLY + "2026-12-14,STORM,2026-12-15,2026-12-16,0.50,0.30,0.80,6,medium,rrfs,typed by hand,,,,\n")
    check("STORM: 2026-12-15..2026-12-16" in missed(run(t)), "a hand-typed row with source rrfs does not cover it either")
    setup(t, rows=EARLY + ROW)
    check("- none" in missed(run(t)), "the same storm with a system row is covered")

# ------------------------------------------------------------------ 7. Snowmass: which point each source reads
rr = (ensemble(R00, "SMASS", "apcp", {m: {14: 0.0, 38: 0.2} for m in MEMBERS})
      + ensemble(R00, "SMASS-plume", "apcp", {m: {14: 0.0, 38: 0.6} for m in MEMBERS})
      + ensemble(R12, "SMASS", "asnow", {m: {24: 2.0} for m in MEMBERS})
      + ensemble(R12, "SMASS-plume", "asnow", {m: {24: 7.0} for m in MEMBERS})
      + b_rows(R12, "SMASS", "snow_utah", {0: 0.0, 24: 3.0}))
ll = [(R00, "*", "A", "members", LOG_MEMBERS), (R12, "*", "A", "members", LOG_MEMBERS), (R12, "SMASS", "B", "verified", "")]
smass = store_of(rr, ll)
rows, _, _ = build(smass, clocks={"SMASS": "05:00"}, sites_water=("SMASS",), sites_snow=("SMASS",))
check(one(rows, "rrfs", "night-before")["value"] == 0.2 and one(rows, "rrfs", "night-before")["point"] == "SMASS"
      and one(rows, "rrfs-model", SNOW)["value"] == 2.0 and one(rows, "rrfs-utah", SNOW)["value"] == 3.0,
      "Snowmass default: rrfs and rrfs-model at the site point, rrfs-utah from the picture (the plume's point)")
sf.RRFS_POINT["rrfs"] = sf.RRFS_POINT["rrfs-model"] = "plume"
rows, _, _ = build(smass, clocks={"SMASS": "05:00"}, sites_water=("SMASS",), sites_snow=("SMASS",))
check(one(rows, "rrfs", "night-before")["value"] == 0.6 and one(rows, "rrfs-model", SNOW)["value"] == 7.0,
      "switching RRFS_POINT to the plume's point is the only change needed")
sf.RRFS_POINT["rrfs"] = sf.RRFS_POINT["rrfs-model"] = "site"
rows, _, _ = build(store_of(*base_rows()))
check(one(rows, "rrfs", "night-before")["point"] == "STORM", "a site with one saved point reads it whatever the setting")

# ------------------------------------------------------------------ 8. ledger
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-15,steamboat-summit,8,reported,,,,2026-12-15,,report,\n")
    run(t)
    led = list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))
    run(t)
    run(t)
    check(len(list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))) == len(led) > 0, "reruns add nothing to the RRFS ledger")
    got = {(x["source"], x["day"], x["label"]): x for x in led}
    x = got[("rrfs", "2026-12-15", "night-before")]
    check(x["run"] == R00 and x["forecast"] == "0.5333" and x["obs"] == "0.4" and x["window_utc"] == "2026-12-15T08Z..2026-12-16T08Z",
          "ledger row: run, window, forecast and SNOTEL water for the station day")
    x = got[("rrfs-model", "2026-12-15", SNOW)]
    check(x["forecast"] == "5.0" and x["obs"] == "8.0" and x["counted"] == "True", "rrfs-model scored on the summit stake's report")
    (t / "obs/daily/2026-12-17.json").unlink()
    c = run(t)
    check(len(list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))) == len(led)
          and "rrfs: rows built 0, scored 4" in c, "a water score outlives its SNOTEL snapshot (kept from the ledger)")
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + "2026-12-15,steamboat-summit,8,reported,,,,2026-12-15,,report,\n"
          + "2026-12-15,steamboat-summit,8,estimated,,,,2026-12-15,,report,\n")
    run(t)
    led2 = list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))
    check(len(led2) == len(led) + 2 and all(x["reason"].startswith("invalidated") for x in led2[len(led):]),
          "a report corrected to an estimate invalidates the rrfs-model and rrfs-utah rows")
with tempfile.TemporaryDirectory() as tmp:   # a stake that loses its report time keeps no scored snow row (PR 25 review)
    t = pathlib.Path(tmp)
    setup(t, reported="2026-12-15,steamboat-summit,8,reported,,,,2026-12-15,,report,\n")
    run(t)
    n0 = len(list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open())))
    write(t / "main/pipeline/obs.json", json.dumps({"sites": [], "reports": {}}))   # obs.json without the stake: no change
    run(t)
    check(len(list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))) == n0, "a stake missing from obs.json altogether withdraws nothing")
    write(t / "main/pipeline/obs.json", json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat-summit", "primary": True}]}}))
    run(t)
    led3 = list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))
    sc3 = list(csv.DictReader((t / "obs/scores/scored_rrfs.csv").open()))
    check(len(led3) == n0 + 2 and all("no report time" in x["reason"] for x in led3[n0:])
          and not [x for x in sc3 if x["source"] != "rrfs"] and [x for x in sc3 if x["source"] == "rrfs"],
          "report_mt removed: its rrfs-model and rrfs-utah rows are invalidated, water rows kept")
    run(t)
    check(len(list(csv.DictReader((t / "obs/scores/rrfs_ledger.csv").open()))) == len(led3), "and a rerun adds nothing")

# ------------------------------------------------------------------ 9. existing outputs unchanged
FILES = ["latest/scorecard.md", "scores/scored.csv", "scores/scored_snow.csv", "scores/ledger.csv",
         "scores/snow_ledger.csv", "scores/nbm_frozen.json", "scores/nbm_snow_frozen.json"]
with tempfile.TemporaryDirectory() as tmp:
    a, b = pathlib.Path(tmp) / "a", pathlib.Path(tmp) / "b"
    rep = "2026-12-15,steamboat-summit,8,reported,,,,2026-12-15,,report,\n2026-12-16,steamboat-summit,6,reported,,,,2026-12-16,,report,\n"
    setup(a, reported=rep)
    setup(b, reported=rep)
    run(a, with_runs=False)
    run(b, with_runs=True)
    same = [f for f in FILES[1:] if (a / "obs" / f).read_bytes() == (b / "obs" / f).read_bytes()]
    check(same == FILES[1:], "every score file is byte-identical with and without the RRFS rows")
    old, new = (a / "obs" / FILES[0]).read_text().splitlines(), (b / "obs" / FILES[0]).read_text().splitlines()
    i, added = 0, []
    for line in new:
        if i < len(old) and line == old[i]:
            i += 1
        else:
            added.append(line)
    check(i == len(old) and added and all(x == "" or "RRFS" in x or set(x) <= set("|-") for x in added),
          "the scorecard keeps every existing line, unchanged and in order; added lines are RRFS lines (or blank / table rules)")
    pre = new[:new.index("### RRFS rows (built by the scorer from the RRFS save; rule in score_forecasts.py's header)")]
    check(not [x for x in pre if "RRFS" in x], "no RRFS line in the System tables (single days kept out of storm windows)")
    check(any(x.startswith("| RRFS, single days, co-located pairs only (not storm windows") for x in added)
          and any(x.startswith("| RRFS model snow mean (rrfs-model), latest-covering run | 0 (0 days; under 20") for x in added)
          and any(x.startswith("  - RRFS rrfs-model STORM: latest-covering n=1 (1 day); model point to stake: distance not measured: not co-located") for x in added),
          "RRFS rows have their own table, pooled over co-located pairs only; a stake with no position is not co-located")
    check(any("water rows are SNOTEL gauges, not the resort: the resort's reported snow is what a chase is judged on" in x for x in added)
          and any("not the run on screen at 20:00 the night before" in x for x in added),
          "the section says the water rows are gauges, and which run a snow row is and when it was on screen")
    check(not (a / "obs/scores/rrfs_ledger.csv").exists() and not (a / "obs/scores/scored_rrfs.csv").exists()
          and (b / "obs/scores/rrfs_ledger.csv").exists(),
          "without the runs checkout nothing RRFS is written")
    sf.load_rrfs = lambda _: (_ for _ in ()).throw(RuntimeError("boom"))
    (b / "obs/latest/scorecard.md").unlink()
    run(b)
    check((b / "obs" / FILES[0]).read_text() == (a / "obs" / FILES[0]).read_text(),
          "if the RRFS pass crashes, the scorecard is exactly the one without it")

# ------------------------------------------------------------------ 10. pairing (PR 25 review)
import blend_score  # noqa: E402
check(sf.RRFS_CO_LOCATED_KM == blend_score.CO_LOCATED_KM and sf.RRFS_WIDER_KM == blend_score.WIDER_KM,
      "the pairing cuts mirror blend_score.py's")
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    # Gauges east of a point at 40.0, -106.0: 0.01 deg lon ~ 0.85 km at 40 N.
    write(t / "pipeline/obs.json", json.dumps({"sites": [
        {"code": "AA", "stations": [{"name": "Near", "lat": 40.0, "lon": -105.98}]},
        {"code": "BB", "stations": [{"name": "Mid", "lat": 40.0, "lon": -105.95}]},
        {"code": "CC", "stations": [{"name": "Near", "lat": 40.0, "lon": -105.98}, {"name": "Far", "lat": 40.0, "lon": -105.80}]},
        {"code": "CLN", "stations": [{"name": "Nopos"}]}]}))
    write(t / "pipeline/flow.json", json.dumps({"sites": [{"code": "CLN", "name": "Alta-Collins", "lat": 40.0, "lon": -105.99},
                                                        {"code": "AA", "name": "Somewhere", "lat": 40.0, "lon": -106.0}]}))
    pt = ("40.0", "-106.0", "0")
    store = {"points": {k: pt for k in ("AA", "BB", "CC", "CLN")}, "bpoints": {"CLN": pt}, "a": {}}
    pr = sf.rrfs_pairs(store, t, ["AA", "BB", "CC", "CLN"])
    check(pr[("rrfs", "AA")] == ("model point to Near 1.7 km: co-located", True), "a gauge 1.7 km away: co-located, distance printed")
    check(pr[("rrfs", "BB")] == ("model point to Mid 4.3 km: mismatched; within 5 km", False), "4.3 km: mismatched; within 5 km")
    check(pr[("rrfs", "CC")] == ("model point to Near 1.7 km, Far 17.0 km: mismatched", False),
          "a site mean over a near and a far gauge is not co-located")
    check(pr[("rrfs", "CLN")] == ("model point to Nopos: distance not measured: not co-located", False),
          "a gauge with no position: distance not measured, not co-located")
    check(pr[("rrfs-model", "AA")] == ("model point to stake: distance not measured: not co-located", False)
          and pr[("rrfs-utah", "CLN")] == ("model point to Alta-Collins plot (flow.json) 0.9 km: co-located", True),
          "stakes: only the Alta-Collins plot has a position (flow.json); others are not measured")
    sc = [{"source": "rrfs", "site": site, "day": f"2026-11-{d:02d}", "label": lab, "forecast": 0.5, "obs": 0.2,
           "err": e, "counted": True, "run": "", "window_utc": ""}
          for site, e in (("AA", 0.3), ("BB", -1.0)) for d in range(1, 22) for lab in sf.RRFS_LABELS]
    txt = "\n".join(sf.rrfs_notes(sc, [], [], {}, {}, pr))
    check("| RRFS NOAA water mean (rrfs), night-before run, every station day | 21 (21 days) | 0.30 | +0.30 |" in txt,
          "the pooled table uses co-located pairs only (the far site's -1.0 errors left out), n with distinct days")
    check("  - RRFS rrfs AA: night-before n=21 (21 days) abs err 0.30 bias +0.30" in txt
          and "  - RRFS rrfs BB: night-before n=21 (21 days), morning-of n=21 (21 days); model point to Mid 4.3 km" in txt,
          "per site: a co-located site prints its statistic; a far one prints n and its distance only")

print("all checks passed")
