#!/usr/bin/env python3
"""Checks for the HRRR rows and the same-day baseline (Dec 16 2026): the RRFS save's part H (rrfs_save.py) and
the scorer's HRRR, Blend and pairing rules (score_forecasts.py header). No network, no pygrib, no tesseract.
Run from anywhere: python3 pipeline/test_hrrr_rows.py   (exits 1 on the first failure)

Covers: the stored HRRR leads against the scorer's own run rule (every day of a season, every stored clock, both
ways); part H's fetch, pending, gap, skip and not-yet-posted rules on a fake bucket, and that the research pull's
default leads are unchanged; part H in the publish merge and consistency check; HRRR rows on the RRFS rows' runs
and windows, no substitute run, RRFS rows unchanged by part H; Blend rows (newest snapshot by the cutoff, never an
older one, all 24 hours); the system's single-day call; the pairing (a day missing a member leaves the set, one
observation, co-located only, counted snow only); and end to end: HRRR-only storms still listed as having no
forecast logged, a rerun adds nothing to the ledgers, and the RRFS section, ledger and every other output are
the same with and without HRRR and the Blend. The resort points (Dec 22 2026): part H's fill, and the *-resort rows,
their two-point block, and everything else unchanged beside them."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hrrr_archive_fetch as haf  # noqa: E402
import rrfs_save as rs  # noqa: E402
import score_forecasts as sf  # noqa: E402
from blend_archive_fetch import Client  # noqa: E402
from test_hrrr_archive import FakeBucket, fake_decoder  # noqa: E402

UTC = dt.timezone.utc
COLS, LOGC = rs.COLUMNS, rs.LOG_COLUMNS


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ------------------------------------------------------------------ 1. stored leads = what the scorer's rule needs
need = {}
day = dt.date(2026, 10, 1)
clocks = [f"{h:02d}:00" for h in range(24)] + [f"{h:02d}:00 MST" for h in range(24)]
while day <= dt.date(2027, 4, 30):
    s, e = sf.station_day_window(day)
    for label, cut in sf.rrfs_cutoffs(day).items():
        r = sf.pick_run(s, e, cut)
        if r is not None and not sf.stored_hours_reason(s, e):
            need.setdefault(r.hour, set()).update({h for h in sf._leads(sf.rrfs_run_id(r), s, e) if h})
    for c in clocks:
        s, e, _ = sf.report_window(day, c)
        r = sf.pick_run(s, e, e)
        if r is not None and not sf.stored_hours_reason(s, e):
            need.setdefault(r.hour, set()).update({h for h in sf._leads(sf.rrfs_run_id(r), s, e) if h})
    day += dt.timedelta(1)
check({k: tuple(sorted(v)) for k, v in need.items()} == rs.HRRR_LEADS,
      "HRRR_LEADS is exactly the leads the scorer's run rule can ask for (every day Oct-Apr, every whole-hour "
      "report clock in MT and MST, both water labels): none missing, none unused")
check(max(max(v) for v in rs.HRRR_LEADS.values()) <= 48, "every stored lead is inside HRRR's 48 h runs")


# ------------------------------------------------------------------ 2. part H on a fake bucket
class Bucket(FakeBucket):
    """test_hrrr_archive's bucket; `gone` = leads whose files 404 (changeable between calls). At f01 its synthetic
    .idx lists the hourly and the run-total APCP as two 0-1 h records that differ; NOAA's f01 lists one (checked on
    hrrr.t06z.wrfsfcf01 of Dec 15 2026), so here the copies are served byte-identical (the duplicate rule takes
    the first)."""

    def __init__(self, gone=()):
        super().__init__()
        self.gone, self.lock = set(gone), threading.Lock()

    def __call__(self, req):
        lead = int(req.full_url.rsplit("/", 1)[1].split(".grib2")[0].split("f")[-1])
        with self.lock:                        # two client threads: one must not see the other's lead
            self.missing = {lead} if lead in self.gone else set()
            self.dup = ("apcp", "equal") if lead == 1 else None
            return super().__call__(req)


PTS = [{"code": "STORM", "lat": 40.455, "lon": -106.744}, {"code": "CLN", "lat": 40.577, "lon": -111.638}]
fetch = lambda *a, **k: haf.fetch_run(*a, decoder=fake_decoder, **k)  # noqa: E731


def leads_called(b):
    return sorted({int(u.rsplit("f", 1)[1].split(".")[0]) for u in b.calls if u.endswith(".idx")})


with tempfile.TemporaryDirectory() as tmp:
    store, grid = rs.Store(tmp), haf.Grid([dict(p) for p in PTS])
    run, now = dt.datetime(2026, 12, 15, 18), dt.datetime(2026, 12, 16, 0)
    b = Bucket()
    check(rs.do_part_h(store, Client(threads=2, retries=1, opener=b), grid, run, now, fetch) == "done"
          and leads_called(b) == [14, 38], "an 18z run fetches f14 and f38 only and is done")
    rows = [r for r in store.rows("2026121518") if r["part"] == "H"]
    r = [x for x in rows if x["site"] == "CLN" and x["var"] == "apcp" and x["lead_h"] == "38"][0]
    check(len(rows) == 2 * 2 * 2 and r["member"] == "hrrr" and r["file_value"] == "39.00" and r["file_units"] == "mm"
          and r["value_in"] == f"{39.0 / 25.4:.4f}" and r["valid_utc"] == "2026-12-17T08Z",
          "part H rows: member hrrr, run totals in mm and inches, at every point")
    a = [x for x in rows if x["site"] == "CLN" and x["var"] == "asnow" and x["lead_h"] == "14"][0]
    check(a["file_value"] == "1140.0" and a["value_in"] == f"{1140.0 / 25.4:.4f}", "ASNOW: the file's m x 1000 = mm, then inches")
    done = [x for x in store.log("2026121518") if x["part"] == "H" and x["status"] == "done"]
    check(len(done) == 1 and "leads=14,38" in done[0]["detail"], "a done line names the leads")
    b2 = Bucket()
    check(rs.do_part_h(store, Client(threads=2, retries=1, opener=b2), grid, run, now, fetch) == "skipped" and not b2.calls,
          "a done run costs no request")
    check(rs.do_part_h(store, Client(threads=2, retries=1, opener=Bucket()), grid, dt.datetime(2026, 12, 15, 0), now, fetch)
          == "skipped", "00z runs are not read (the rule never picks one)")

    run2 = dt.datetime(2026, 12, 15, 6)
    b = Bucket(gone={29})
    st = rs.do_part_h(store, Client(threads=2, retries=1, opener=b), grid, run2, now, fetch)
    pend = [x for x in store.log("2026121506") if x["part"] == "H" and x["status"] == "pending"]
    check(st == "waiting" and {x["detail"] for x in pend} == {"f29 apcp missing", "f29 asnow missing"}
          and not any(x["lead_h"] == "29" for x in store.rows("2026121506")),
          "a young run with a file missing keeps what it has and logs the rest pending")
    b = Bucket()
    st = rs.do_part_h(store, Client(threads=2, retries=1, opener=b), grid, run2, now, fetch)
    check(st == "done" and leads_called(b) == [29] and len([x for x in store.rows("2026121506") if x["part"] == "H"]) == 8 * 2 * 2,
          "the next check fetches only the missing lead, then the run is done")

    run3 = dt.datetime(2026, 12, 12, 12)
    b = Bucket(gone={25})
    st = rs.do_part_h(store, Client(threads=2, retries=1, opener=b), grid, run3, now, fetch)
    gaps = [x["detail"] for x in store.log("2026121212") if x["part"] == "H" and x["status"] == "gap"]
    check(st == "done" and sorted(gaps) == ["f25 apcp missing", "f25 asnow missing"],
          "past 48 h a missing lead is a final gap (no zero, no row)")
    b = Bucket()
    check(rs.do_part_h(store, Client(threads=2, retries=1, opener=b), grid, run3, now, fetch, reopen=True) == "done"
          and leads_called(b) == [25] and not [x for x in store.log("2026121212") if x["part"] == "H" and x["status"] == "gap"],
          "reopen_gaps retries just the gap and clears it")

    run4 = dt.datetime(2026, 12, 15, 12)
    st = rs.do_part_h(store, Client(threads=2, retries=1, opener=Bucket(gone=set(rs.HRRR_LEADS[12]))), grid, run4, now, fetch)
    check(st == "waiting" and not store.log("2026121512"), "a run not posted yet writes nothing while young")

b = Bucket()
haf.fetch_run(Client(threads=2, retries=1, opener=b), "hrrr", dt.datetime(2024, 1, 15, 0), haf.Grid([dict(p) for p in PTS]),
              fake_decoder)
check(leads_called(b) == sorted(haf.HOURS[0]), "the research pull's default leads are unchanged")


# --- resort points (rrfs_save.py header, RESORT POINTS): part H's fill, and reopen without it
with tempfile.TemporaryDirectory() as tmp:
    run, now = dt.datetime(2026, 12, 12, 12), dt.datetime(2026, 12, 16, 0)
    store, more = rs.Store(tmp), PTS + [{"code": "STORM-resort", "lat": 40.46, "lon": -106.75}]
    rs.do_part_h(store, Client(threads=2, retries=1, opener=Bucket(gone={25})), haf.Grid([dict(p) for p in PTS]), run, now, fetch)
    old_rows, old_log = store.rows("2026121212"), store.log("2026121212")
    b = Bucket(gone={25})
    check(rs.do_fill(store, "H", Client(threads=2, retries=1, opener=b), haf.Grid([dict(p) for p in more]), run, fetch=fetch) == "filled"
          and leads_called(b) == [1, 23, 24], "a part H fill fetches the leads the run holds, not its gap")
    rows = store.rows("2026121212")
    check([x for x in rows if x in old_rows] == old_rows and [x for x in store.log("2026121212") if x["status"] != "fill"] == old_log
          and [x["site"] for x in rows if x not in old_rows] == ["STORM-resort"] * 6, "it adds the new site's rows and changes nothing stored")
    b = Bucket()
    check(rs.do_fill(store, "H", Client(threads=2, retries=1, opener=b), haf.Grid([dict(p) for p in more]), run, fetch=fetch) == "skipped"
          and not b.calls, "a second fill costs no request")
with tempfile.TemporaryDirectory() as tmp:
    store = rs.Store(tmp)
    rs.do_part_h(store, Client(threads=2, retries=1, opener=Bucket(gone={25})), haf.Grid([dict(p) for p in PTS]), run, now, fetch)
    b = Bucket()
    rs.do_part_h(store, Client(threads=2, retries=1, opener=b), haf.Grid([dict(p) for p in more]), run, now, fetch, reopen=True)
    check(leads_called(b) == [25] and not [x for x in store.log("2026121212") if x["status"] == "gap"],
          "reopen_gaps on a run without the resort point fetches its gap only and logs no gap for the point")


# ------------------------------------------------------------------ 3. part H in the publish merge and the consistency check
def day_file(root, rows, logs):
    (root / "rrfs").mkdir(parents=True, exist_ok=True)
    for name, cols, data in (("20261215.csv", COLS, rows), ("20261215-log.csv", LOGC, logs)):
        with (root / "rrfs" / name).open("w", newline="") as f:
            w = csv.DictWriter(f, cols, lineterminator="\n")
            w.writeheader()
            w.writerows(data)


def hrow(lead, var="apcp"):
    return {"run_utc": "2026121518", "site": "STORM", "part": "H", "member": "hrrr", "var": var, "lead_h": str(lead),
            "valid_utc": "", "value_in": "0.1", "file_value": "2.54", "file_units": "mm", "point_lat": "", "point_lon": "",
            "point_km": "", "status": "ok", "note": ""}


def hlog(status):
    return {"run_utc": "2026121518", "site": "*", "part": "H", "status": status, "detail": ""}


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    day_file(t / "bad", [hrow(14)], [hlog("pending"), hlog("done")])
    check(not rs.rrfs_consistent(t / "bad" / "rrfs"), "a part H unit both pending and done is inconsistent (as part A)")
    day_file(t / "ours", [hrow(14), hrow(38)], [hlog("done")])
    day_file(t / "theirs", [hrow(14)], [hlog("pending")])
    n = rs.merge_rrfs(t / "ours" / "rrfs", t / "theirs" / "rrfs", only={("2026121518", "H", "*")})
    got = list(csv.DictReader((t / "theirs" / "rrfs" / "20261215.csv").open()))
    check(n == 1 and len(got) == 2 and rs.rrfs_consistent(t / "theirs" / "rrfs"),
          "a concurrent publish takes the more final part H unit whole")


# ------------------------------------------------------------------ 4. scorer: HRRR rows on the RRFS rows' runs and windows
def a_rows(run, site, member, var, totals, part="A"):
    t0 = dt.datetime.strptime(run, "%Y%m%d%H")
    return [{"run_utc": run, "site": site, "part": part, "member": member, "var": var, "lead_h": h,
             "valid_utc": f"{t0 + dt.timedelta(hours=h):%Y-%m-%dT%HZ}", "value_in": f"{v:.4f}", "file_value": "",
             "file_units": "mm", "point_lat": "40.4646", "point_lon": "-106.7359", "point_km": "1.26", "status": "ok",
             "note": ""} for h, v in totals.items()]


def write_runs(root, rows, logs):
    (root / "rrfs").mkdir(parents=True, exist_ok=True)
    by, lby = {}, {}
    for r in rows:
        by.setdefault(r["run_utc"][:8], []).append(r)
    for lg in logs:
        lby.setdefault(lg[0][:8], []).append(dict(zip(LOGC, lg)))
    for d, xs in by.items():
        with (root / "rrfs" / f"{d}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows(xs)
    for d, xs in lby.items():
        with (root / "rrfs" / f"{d}-log.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOGC)
            w.writeheader()
            w.writerows(xs)


MEM = ["control", "m001"]
LOGM = "n=1 listed besides the control: m001"


def rrfs_part():
    rows = []
    for m, k in (("control", 0.0), ("m001", 0.2)):
        rows += (a_rows("2026121418", "STORM", m, "apcp", {14: 0.1, 38: 0.5 + k})
                 + a_rows("2026121506", "STORM", m, "apcp", {2: 0.0, 26: 0.4 + k})
                 + a_rows("2026121412", "STORM", m, "asnow", {24: 4.0 + k}))
    logs = [(r, "*", "A", "members", LOGM) for r in ("2026121418", "2026121506", "2026121412")]
    return rows, logs


def hrrr_part(drop=()):
    rows = (a_rows("2026121418", "STORM", "hrrr", "apcp", {14: 0.2, 38: 0.9}, "H")
            + a_rows("2026121506", "STORM", "hrrr", "apcp", {2: 0.05, 26: 0.65}, "H")
            + a_rows("2026121412", "STORM", "hrrr", "asnow", {24: 6.5}, "H")
            # a run the rule never picks for these windows, with numbers that would show if it were used
            + a_rows("2026121412", "STORM", "hrrr", "apcp", {20: 0.0, 44: 9.9}, "H"))
    rows = [r for r in rows if (r["run_utc"], r["lead_h"]) not in drop]
    return rows, [(r, "*", "H", "done", "") for r in ("2026121418", "2026121506", "2026121412")]


def load(rows, logs, loader):
    with tempfile.TemporaryDirectory() as tmp:
        write_runs(pathlib.Path(tmp), rows, logs)
        return loader(tmp)


D15 = dt.date(2026, 12, 15)
ra, la = rrfs_part()
hr, lh = hrrr_part()
args = (["STORM"], ["STORM"], {"STORM": "05:00"}, D15, D15, D15)
rrfs_rows = sf.build_rrfs_rows(load(ra, la, sf.load_rrfs), *args)[0]
both_rows = sf.build_rrfs_rows(load(ra + hr, la + lh, sf.load_rrfs), *args)[0]
check(rrfs_rows == both_rows and rrfs_rows, "RRFS rows are the same with part H in the same files (load_rrfs ignores it)")
hrows = sf.build_rrfs_rows(load(ra + hr, la + lh, sf.load_hrrr), *args)[0]
pairs = {(r["source"], r["label"]): r for r in rrfs_rows}
ok = True
for r in hrows:
    if r["source"] == "rrfs-utah":
        continue
    p = pairs[(r["source"], r["label"])]
    ok = ok and (r["run"], r["s"], r["e"], r["point"]) == (p["run"], p["s"], p["e"], p["point"])
check(ok and len([r for r in hrows if r["source"] != "rrfs-utah"]) == 3,
      "every HRRR row uses the same run, window and point as its RRFS row (night-before, morning-of, snow)")
v = {(r["source"], r["label"]): r["value"] for r in hrows}
check(abs(v[("rrfs", "night-before")] - 0.7) < 1e-9 and abs(v[("rrfs", "morning-of")] - 0.6) < 1e-9
      and abs(v[("rrfs-model", sf.RRFS_SNOW_LABEL)] - 6.5) < 1e-9, "HRRR values: T(E) - T(S) of the one run")
hr2, _ = hrrr_part(drop={("2026121418", 38)})
rows2, notes2, _ = sf.build_rrfs_rows(load(ra + hr2, la + lh, sf.load_hrrr), *args)
check(not [r for r in rows2 if r["source"] == "rrfs" and r["label"] == "night-before"]
      and any("hrrr has no stored apcp at lead 38" in n[4] for n in notes2),
      "a missing HRRR lead gives no row and a note, never another run")


# No resort row from a run before RESORT_FIRST_RUN (header, "RRFS and HRRR at the resort"): the cut is on the run's start.
def shifted(part, days):
    rows, logs = part()
    back = lambda run: f"{dt.datetime.strptime(run, '%Y%m%d%H') - dt.timedelta(days):%Y%m%d%H}"
    rows = [{**r, "run_utc": back(r["run_utc"])} for r in rows]
    return [{**r, "site": s} for r in rows for s in ("STORM", "STORM-resort")], [(back(g[0]), *g[1:]) for g in logs]


KINDS = [("night-before", "water"), ("morning-of", "water"), (sf.RRFS_SNOW_LABEL, "model")]
for name, part, loader in (("RRFS", rrfs_part, sf.load_rrfs), ("HRRR", hrrr_part, sf.load_hrrr)):
    # Dec 10: every run is too early. Dec 11: only the morning-of row's run (Dec 11 06z) is late enough. Dec 12: all are.
    for days, kept in ((5, []), (4, ["morning-of"]), (3, [k[0] for k in KINDS])):
        day = D15 - dt.timedelta(days)
        store = load(*shifted(part, days), loader)
        span = (["STORM"], {"STORM": "05:00"}, day, day, day)
        plume = sf.build_rrfs_rows(store, ["STORM"], *span)[0]
        resort = sf.resort_rows(store, {"g": "STORM"}, {"STORM"}, *span[1:])
        key = lambda xs: [(r["label"], "water" if r["source"].split("-")[1:] in ([], ["resort"]) else "model", r["run"], r["value"])
                          for r in xs if not r["source"].startswith("rrfs-utah")]
        check([k[:2] for k in key(plume)] == KINDS, f"{name} {day}: the plume site has its water and snow rows")
        check(key(resort) == [k for k in key(plume) if k[0] in kept] and all(r["run"] >= "2026121100" for r in resort),
              f"{name} {day}: resort rows only from runs of Dec 11 on ({', '.join(kept) or 'none'})")


# ------------------------------------------------------------------ 5. Blend rows
def snap(root, stamp, hourly=None, t0="2026-12-14T00:00Z", site="STORM"):
    s = {site: {"days": []}}
    if hourly is not None:
        s[site]["hourly_water"] = {"t0": t0, "in": hourly}
    write(root / "runs" / "nbm" / f"{stamp}.json", json.dumps({"run": None, "fetched": stamp, "sites": s}))


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    hours = [0.0] * 33 + [0.01] * 24 + [0.0] * 39     # from 00Z Dec 14: hours ending 09Z Dec 15 .. 08Z Dec 16 = 0.01
    snap(t, "202612150100", hours)                     # 18:00 MST Dec 14
    snap(t, "202612150230")                            # 19:30 MST Dec 14, newest by 20:00: no hourly water
    snap(t, "202612151200", hours[:56])                # 05:00 MST Dec 15: ends an hour short (07Z Dec 16)
    rows, notes = sf.blend_rows(t, ["STORM"], None, D15)
    check(not rows and sorted(n[4] for n in notes if n[2] == D15) == ["snapshot 202612150230: no hourly water for the site",
                                                       "snapshot 202612151200: 23 of 24 hours"],
          "the newest snapshot by the cutoff only: none with a gap, never an older one instead")
    snap(t, "202612150230", hours)
    snap(t, "202612151200", hours)
    rows, _ = sf.blend_rows(t, ["STORM"], None, D15)
    nb = {r["label"]: r for r in rows}
    check(nb["night-before"]["run"] == "202612150230" and nb["morning-of"]["run"] == "202612151200"
          and abs(nb["night-before"]["value"] - 0.24) < 1e-9 and (nb["night-before"]["s"], nb["night-before"]["e"])
          == sf.station_day_window(D15), "Blend water: SNOTEL's day, the 24 hours ending 09Z .. 08Z, summed")
    snap(t, "202612151301", hours)                     # 06:01 MST: after the morning-of cutoff
    check({r["run"] for r in sf.blend_rows(t, ["STORM"], None, D15)[0]} == {"202612150230", "202612151200"},
          "a snapshot fetched after the cutoff is not used")
    write(t / "runs" / "nbm" / "202612151300.json", json.dumps({"run": None, "fetched": "2026-12-15T13:00:45+00:00",
          "sites": {"STORM": {"hourly_water": {"t0": "2026-12-14T00:00Z", "in": [0.5] * 96}}}}))
    mo = [r for r in sf.blend_rows(t, ["STORM"], None, D15)[0] if r["label"] == "morning-of"]
    check([r["run"] for r in mo] == ["202612151200"],
          "a snapshot named in the cutoff's minute but fetched 45 s after it is not used; the earlier valid one is")
    write(t / "runs" / "nbm" / "202612151300.json", json.dumps({"run": None, "fetched": "2026-12-15T13:00:00+00:00",
          "sites": {"STORM": {"hourly_water": {"t0": "2026-12-14T00:00Z", "in": [0.5] * 96}}}}))
    check([r["run"] for r in sf.blend_rows(t, ["STORM"], None, D15)[0] if r["label"] == "morning-of"] == ["202612151300"],
          "a snapshot fetched exactly at the cutoff is used")


# ------------------------------------------------------------------ 6. the system's call and the pairing
logged = [{"issued": "2026-12-13", "site": "STORM", "start": "2026-12-15", "end": "2026-12-15", "water_ml": "0.3", "source": "system"},
          {"issued": "2026-12-14", "site": "STORM", "start": "2026-12-15", "end": "2026-12-15", "water_ml": "0.4", "source": "system"},
          {"issued": "2026-12-14", "site": "STORM", "start": "2026-12-15", "end": "2026-12-15", "water_ml": "0.5", "source": ""},
          {"issued": "2026-12-15", "site": "STORM", "start": "2026-12-15", "end": "2026-12-15", "water_ml": "0.9", "source": "system"},
          {"issued": "2026-12-14", "site": "STORM", "start": "2026-12-15", "end": "2026-12-16", "water_ml": "0.8", "source": "system"},
          {"issued": "2026-12-14", "site": "CLN", "start": "2026-12-15", "end": "2026-12-15", "water_ml": "0.2", "source": "blind"}]
check(sf.system_day_calls(logged) == {("STORM", "2026-12-15", "night-before"): 0.5},
      "system call: single day, issued before it, the later line of the latest issue date; storm windows, "
      "same-day issues and other sources are not used")


def sc(source, site, day, label, fc, ob, counted=True):
    return {"source": source, "site": site, "day": day, "label": label, "forecast": fc, "obs": ob, "counted": counted}


NB = "night-before"
by = {"rrfs": [sc("rrfs", "CLN", "2026-12-14", NB, 0.2, 0.5), sc("rrfs", "CLN", "2026-12-15", NB, 0.1, 0.3),
               sc("rrfs", "STORM", "2026-12-15", NB, 0.4, 0.6)],
      "hrrr": [sc("hrrr", "CLN", "2026-12-14", NB, 0.6, 0.5), sc("hrrr", "CLN", "2026-12-15", NB, 0.0, 0.31),
               sc("hrrr", "STORM", "2026-12-15", NB, 0.4, 0.6)],
      "blend": [sc("blend", "CLN", "2026-12-15", NB, 0.2, 0.3)],
      "rrfs-model": [sc("rrfs-model", "CLN", "2026-12-15", sf.RRFS_SNOW_LABEL, 2.0, 5.0),
                     sc("rrfs-model", "CLN", "2026-12-16", sf.RRFS_SNOW_LABEL, 1.0, 4.0, counted=False)],
      "hrrr-model": [sc("hrrr-model", "CLN", "2026-12-15", sf.RRFS_SNOW_LABEL, 6.0, 5.0),
                     sc("hrrr-model", "CLN", "2026-12-16", sf.RRFS_SNOW_LABEL, 1.0, 4.0, counted=False)]}
co = {("rrfs", "CLN"): ("", True), ("rrfs", "STORM"): ("", False), ("rrfs-model", "CLN"): ("", True)}
res = {(k, l, s): e for k, l, s, e in sf.paired(sf.PAIR_SETS, by, {("CLN", "2026-12-15", NB): 0.25}, co)}
e2 = res[("water", NB, ("rrfs", "hrrr"))]
check([x["day"] for x in e2["rrfs"]] == ["2026-12-14", "2026-12-15"] and [x["err"] for x in e2["hrrr"]] == [0.1, -0.3],
      "pairing: co-located site-days only (STORM's far pair is out); HRRR's error against the RRFS row's observation")
e3 = res[("water", NB, ("rrfs", "hrrr", "blend"))]
check([x["day"] for x in e3["rrfs"]] == ["2026-12-15"] and [x["err"] for x in e3["blend"]] == [-0.1]
      and [x["err"] for x in e3["rrfs"]] == [-0.2], "a day missing the Blend is dropped from the whole set")
e4 = res[("water", NB, ("rrfs", "hrrr", "blend", "system"))]
check([x["err"] for x in e4["system"]] == [-0.05] and len(e4["hrrr"]) == 1, "the system's call joins on the same site-day")
check(res[("water", "morning-of", ("rrfs", "hrrr"))]["rrfs"] == [], "labels are never mixed")
es = res[("snow", sf.RRFS_SNOW_LABEL, ("rrfs-model", "hrrr-model"))]
check([x["day"] for x in es["hrrr-model"]] == ["2026-12-15"] and [x["err"] for x in es["hrrr-model"]] == [1.0],
      "snow pairs on counted reports only")


# ------------------------------------------------------------------ 7. end to end through main()
HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to\n"
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat-summit", "primary": True, "report_mt": "05:00"}]}})
EARLY = "2026-12-01,STORM,2026-12-02,2026-12-02,0.10,0.05,0.20,1,low,system,t,,,,\n"
DAYS = {"2026-12-14": 0.0, "2026-12-15": 0.4, "2026-12-16": 0.3, "2026-12-17": 0.0}
T18 = dt.datetime(2026, 12, 18, 18, tzinfo=UTC)


class FakeNow(dt.datetime):
    at = T18

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow


def setup(t, with_h=True):
    write(t / "main/live/forecasts.csv", HEAD + EARLY)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + "2026-12-15,steamboat-summit,8,reported,,,,2026-12-15,,report,\n")
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "main/pipeline/plumes.json", json.dumps({"rrfs_sites": ["STORM"]}))
    write(t / "obs/daily/2026-12-17.json", json.dumps({"stations": {"825:CO:SNTL": {"site": "STORM", "daily_water": DAYS, "daily_depth": {}}}}))
    (t / "flow").mkdir(parents=True, exist_ok=True)
    ra, la = rrfs_part()
    ra += sum((a_rows("2026121518", "STORM", m, "apcp", {14: 0.0, 38: 0.4}) + a_rows("2026121606", "STORM", m, "apcp", {2: 0.0, 26: 0.3})
               for m in MEM), [])
    la += [("2026121518", "*", "A", "members", LOGM), ("2026121606", "*", "A", "members", LOGM)]
    hr, lh = hrrr_part()
    hr += (a_rows("2026121518", "STORM", "hrrr", "apcp", {14: 0.0, 38: 0.5}, "H")
           + a_rows("2026121606", "STORM", "hrrr", "apcp", {2: 0.0, 26: 0.2}, "H"))
    write_runs(t / "runs", ra + (hr if with_h else []), la + (lh if with_h else []))
    if with_h:
        hours = [0.0] * 33 + [0.02] * 24 + [0.01] * 24 + [0.0] * 39
        for stamp in ("202612150230", "202612151200", "202612160230", "202612161200"):
            snap(t / "runs", stamp, hours)


def run(t):
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow"), str(t / "runs")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    return (t / "obs/latest/scorecard.md").read_text()


def without_hrrr_section(card):
    if "### HRRR rows and the same-day baseline" not in card:
        return card
    a = card.split("### HRRR rows and the same-day baseline")[0]
    return a + "### Storms with no forecast logged" + card.split("### Storms with no forecast logged")[1]


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t / "a", with_h=False)
    setup(t / "b", with_h=True)
    ca, cb = run(t / "a"), run(t / "b")
    check("### HRRR rows and the same-day baseline" not in ca and "### HRRR rows and the same-day baseline" in cb and "| HRRR water (hrrr), night-before run, every station day" in cb
          and "| water, night-before: rrfs + hrrr + blend | Blend water |" in cb, "the scorecard has the HRRR table and the pairing")
    check(without_hrrr_section(ca) == without_hrrr_section(cb),
          "every other line of the scorecard, the RRFS section included, is the same with and without HRRR and the Blend")
    files = sorted(p.name for p in (t / "a/obs/scores").iterdir())
    same = all((t / "a/obs/scores" / f).read_bytes() == (t / "b/obs/scores" / f).read_bytes() for f in files)
    check("rrfs_ledger.csv" in files and same and set(files) | {"hrrr_ledger.csv", "scored_hrrr.csv", "blend_day_ledger.csv",
          "scored_blend_day.csv"} == {p.name for p in (t / "b/obs/scores").iterdir()},
          "every file the scorer wrote without HRRR (RRFS ledger included) is byte for byte the same with it; "
          "HRRR adds only its own four")
    check("STORM: 2026-12-15..2026-12-16" in cb.split("### Storms with no forecast logged")[1],
          "a storm only HRRR, the Blend and RRFS called is still listed as having no forecast logged")
    hl = list(csv.DictReader((t / "b/obs/scores/hrrr_ledger.csv").open()))
    bl = list(csv.DictReader((t / "b/obs/scores/blend_day_ledger.csv").open()))
    nbh = [x for x in hl if x["key"] == "hrrr|STORM|2026-12-15|night-before"]
    check(len(nbh) == 1 and nbh[0]["run"] == "2026121418" and abs(float(nbh[0]["forecast"]) - 0.7) < 1e-9
          and nbh[0]["obs"] == "0.4", "HRRR ledger row: same run as RRFS, observed SNOTEL day")
    check(any(x["key"] == "hrrr-model|STORM|2026-12-15|latest-covering" and x["obs"] == "8.0" for x in hl)
          and any(x["key"] == "blend|STORM|2026-12-15|night-before" and abs(float(x["forecast"]) - 0.48) < 1e-9 for x in bl),
          "HRRR snow against the report; Blend water summed over the station day")
    n1, n2 = len(hl), len(bl)
    run(t / "b")
    check(len(list(csv.DictReader((t / "b/obs/scores/hrrr_ledger.csv").open()))) == n1
          and len(list(csv.DictReader((t / "b/obs/scores/blend_day_ledger.csv").open()))) == n2, "a rerun adds nothing to either ledger")


# ------------------------------------------------------------------ 8. a Blend score superseded by a later-archived snapshot
def blend_ledger(t):
    return [x for x in csv.DictReader((t / "obs/scores/blend_day_ledger.csv").open()) if x["key"] == KEY]


def blend_scored(t):   # the latest scores: what the pairing reads (STORM's own pair is not co-located, so not the card)
    return [x for x in csv.DictReader((t / "obs/scores/scored_blend_day.csv").open()) if x["key"] == KEY]


KEY = "blend|STORM|2026-12-15|night-before"
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t)
    good = (t / "runs/runs/nbm/202612150230.json").read_text()
    (t / "runs/runs/nbm/202612150230.json").unlink()
    snap(t / "runs", "202612150100", [0.0] * 33 + [0.02] * 24 + [0.01] * 24 + [0.0] * 39)
    run(t)
    e = blend_ledger(t)
    check(len(e) == 1 and e[0]["run"] == "202612150100" and e[0]["obs"] == "0.4" and len(blend_scored(t)) == 1,
          "pass 1: the newest archived snapshot by the cutoff is scored and paired")
    snap(t / "runs", "202612150230")                   # archived later, eligible, no hourly water
    run(t)
    e = blend_ledger(t)
    check(len(e) == 2 and e[1]["obs"] == "" and e[1]["reason"].startswith("invalidated: snapshot 202612150230")
          and not blend_scored(t),
          "pass 2: a newer eligible snapshot without hourly water invalidates the older one's score, so it cannot pair")
    run(t)
    check(len(blend_ledger(t)) == 2, "a rerun does not invalidate twice")
    write(t / "runs/runs/nbm/202612150230.json", good)
    run(t)
    e = blend_ledger(t)
    check(len(e) == 3 and e[2]["reason"] == "restored" and e[2]["run"] == "202612150230" and e[2]["obs"] == "0.4"
          and len(blend_scored(t)) == 1, "pass 4: the row is restored once the chosen snapshot has the hours")
    for f in (t / "runs/runs/nbm").glob("*.json"):
        f.unlink()
    run(t)
    check(len(blend_ledger(t)) == 3 and blend_ledger(t)[-1]["obs"] == "0.4",
          "snapshots no longer on hand: the score is kept, not invalidated")

# ------------------------------------------------------------------ 9. RRFS and HRRR at the resort (scorer header)
# CO070 has a report clock, CABTP none; each is saved at <CODE> and, with other numbers, at <CODE>-resort.
def two_points(t, resort=True, kind="reported", skip=()):
    write(t / "main/live/forecasts.csv", HEAD + EARLY)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + f"2026-12-15,copper,8,{kind},,,,2026-12-15,,report,\n"
          "2026-12-15,winterpark,5,reported,,,,2026-12-15,,report,\n")
    write(t / "main/pipeline/obs.json", json.dumps({
        "sites": [{"code": c, "stations": [{"triplet": f"{i}:CO:SNTL", "name": f"Gauge {c}", "lat": 40.4646, "lon": -106.7359}]}
                  for i, c in ((1, "CO070"), (2, "CABTP"))],
        "reports": {"CO070": [{"slug": "copper", "primary": True, "report_mt": "05:00"}], "CABTP": [{"slug": "winterpark", "primary": True}]}}))
    write(t / "main/pipeline/flow.json", json.dumps({"sites": [
        {"code": c, "name": n, "lat": 40.0, "lon": -106.0, "fcst_point": {"lat": 40.1, "lon": -106.0, "name": f}}
        for c, n, f in (("CO070", "Vail Pass", "Copper Mountain"), ("CABTP", "Berthoud Pass", "Winter Park"))]}))
    write(t / "main/pipeline/plumes.json", json.dumps({"rrfs_sites": ["CO070", "CABTP"]}))
    write(t / "obs/daily/2026-12-17.json", json.dumps({"stations": {
        f"{i}:CO:SNTL": {"site": c, "daily_water": DAYS, "daily_depth": {}} for i, c in ((1, "CO070"), (2, "CABTP"))}}))
    (t / "flow").mkdir(parents=True, exist_ok=True)
    rows, logs = [], []
    for part, base in (("A", rrfs_part()), ("H", hrrr_part())):
        logs += base[1]
        for c in ("CO070", "CABTP"):
            rows += [{**r, "site": c} for r in base[0]]
            if resort:
                rows += [{**r, "site": f"{c}-resort", "value_in": f"{2 * float(r['value_in']):.4f}", "point_lat": "40.5"} for r in base[0]
                         if (r["part"], r["member"], r["run_utc"]) not in skip]
    write_runs(t / "runs", rows, logs)


def led(t, name):
    return list(csv.DictReader((t / f"obs/scores/{name}.csv").open()))


BLOCK = "### RRFS and HRRR at two points"
with tempfile.TemporaryDirectory() as tmp:
    a, b = pathlib.Path(tmp) / "a", pathlib.Path(tmp) / "b"
    two_points(a, resort=False)
    two_points(b)
    ca, cb = run(a), run(b)
    check(BLOCK not in ca and cb.count(BLOCK) == 1, "the two-point block prints only once the save holds a resort point")
    i, j = cb.index("\n" + BLOCK), cb.index("\n### Storms with no forecast logged")
    check(cb[:i] + cb[j:] == ca, "every other line of the scorecard is the same with and without the resort points")
    for f in ("rrfs_ledger", "scored_rrfs", "hrrr_ledger", "scored_hrrr"):
        x, y = ((t / f"obs/scores/{f}.csv").read_text().splitlines() for t in (a, b))
        check([z for z in y if "-resort" not in z] == x and len(y) > len(x), f"{f}.csv: existing rows byte-identical and in order")
    others = [p.name for p in (a / "obs/scores").iterdir() if p.stem not in ("rrfs_ledger", "scored_rrfs", "hrrr_ledger", "scored_hrrr")]
    check(others and all((a / "obs/scores" / n).read_bytes() == (b / "obs/scores" / n).read_bytes() for n in others), "every other score file too")
    ok = True
    for f, srcs in (("rrfs_ledger", ("rrfs", "rrfs-model")), ("hrrr_ledger", ("hrrr", "hrrr-model"))):
        got = {x["key"]: x for x in led(b, f)}
        old = {k: x for k, x in got.items() if x["source"] in srcs}
        new = {k: x for k, x in got.items() if x["source"].endswith("-resort")}
        ok = ok and {k.replace("-resort|", "|") for k in new} == set(old) and len(new) == 5   # 2 sites x 2 water labels + 1 snow
        for k, x in new.items():
            o = old[k.replace("-resort|", "|")]
            ok = ok and x["point"] == f"{x['site']}-resort" and abs(float(x["forecast"]) - 2 * float(o["forecast"])) < 2e-4 \
                and all(x[c] == o[c] for c in ("run", "window_utc", "members", "obs", "obs_detail", "counted"))
    check(ok, "resort rows: own keys, same run, window, members and observation as the site's row, read at <CODE>-resort; no "
          "snow row without a report clock (CABTP)")
    lines = cb[i:j].splitlines()
    check(len([x for x in lines if x.startswith(("| RRFS ", "| HRRR "))]) == 2 * 2 * 5
          and any(x.startswith("| RRFS water, CO070, night-before | plume site (Vail Pass) | Gauge CO070 0.0 km | 1 (1 day; under 20") for x in lines)
          and any(x.startswith("| HRRR water, CABTP, morning-of | resort (Winter Park) | Gauge CABTP 3.9 km | 1 (1 day; no gauge within 2.5 km: no statistic) |") for x in lines)
          and any(x.startswith("| HRRR snow, CO070, latest-covering | resort (Copper Mountain) | stake distance not measured | 1 (1 day;") for x in lines)
          and any("No snow rows at CABTP" in x for x in lines) and not any("snow, CABTP" in x for x in lines),
          "the block: each model, site and label at both points, distances to the gauge, thin cells n only, none near said so")
    n = len(led(b, "rrfs_ledger")), len(led(b, "hrrr_ledger"))
    (b / "obs/daily/2026-12-17.json").unlink()
    run(b)
    check((len(led(b, "rrfs_ledger")), len(led(b, "hrrr_ledger"))) == n, "a rerun adds nothing, and a resort water score outlives its "
          "SNOTEL snapshot, at a site with no report clock too")
    two_points(b, kind="estimated")
    run(b)
    for f, k in (("rrfs_ledger", "rrfs-model-resort"), ("hrrr_ledger", "hrrr-model-resort")):
        check([x["reason"][:11] for x in led(b, f) if x["source"] == k][1:] == ["invalidated"], f"a withdrawn report invalidates the {k} row")

with tempfile.TemporaryDirectory() as tmp:   # one member not filled at the resort: no row there, so no pair
    t = pathlib.Path(tmp)
    two_points(t, skip={("A", "m001", "2026121418"), ("H", "hrrr", "2026121418")})
    card = run(t)
    check(BLOCK in card and not [x for x in card.split(BLOCK)[1].splitlines() if "night-before" in x and x.startswith(("| RRFS", "| HRRR"))]
          and not [x for x in led(t, "rrfs_ledger") if x["source"] == "rrfs-resort" and x["label"] == "night-before"],
          "a member missing at the resort gives no resort row (never fewer members), and the site-day leaves the block")

x = {"source": "rrfs", "site": "CO070", "day": "2026-12-15", "label": "night-before", "run": "2026121418", "counted": True, "err": 0.1,
     "obs": 0.0, "forecast": 0.1}
y = {**x, "source": "rrfs-resort"}
sno = {**x, "source": "rrfs-model", "label": sf.RRFS_SNOW_LABEL, "counted": False}
check(sf.own_sites({"a": {("r", c, "control", "apcp"): {} for c in ("CO070", "CO070-resort", "SMASS", "SMASS-plume")}}) == {"CO070", "SMASS"},
      "a save's sites leave out its second points")
none = pathlib.Path("/nonexistent")
pt_store = {"points": {}}
check(sf.resort_point_lines(([x, y], [], [], {}, pt_store, {}), None, none)
      and not sf.resort_point_lines(([x, {**y, "run": "2026121412"}], [], [], {}, pt_store, {}), None, none)
      and not sf.resort_point_lines(([sno, {**sno, "source": "rrfs-model-resort"}], [], [], {}, pt_store, {}), None, none)
      and not sf.resort_point_lines(None, None, none), "only the same run at both points, and counted reports, make a pair")


# "With snow or rain" (header): observed days only. Each case: (day, observed, plume forecast, resort forecast, counted report).
def fell_column(src, label, cases):
    rows = [{**x, "source": src + tail, "label": label, "day": day, "obs": obs, "forecast": fc, "err": fc - obs, "counted": counted}
            for day, obs, *fcs, counted in cases for tail, fc in zip(("", "-resort"), fcs)]
    out = sf.resort_point_lines((rows, [], [], {}, pt_store, {}), None, none)
    head = next(z for z in out if z.startswith("| Model, site, run"))
    cells = [[c.strip() for c in z.split("|")] for z in out if z.startswith("| RRFS ")]
    i = [c.strip() for c in head.split("|")].index("With snow or rain")
    return [(c[i - 1].split(" (")[0], c[i]) for c in cells], out


got, out = fell_column("rrfs-model", sf.RRFS_SNOW_LABEL, [
    ("2026-12-15", 1.0, 0.0, 0.0, True), ("2026-12-16", 0.0, 0.0, 0.0, True), ("2026-12-17", 0.5, 2.0, 2.0, True),
    ("2026-12-18", 0.0, 9.0, 12.0, True), ("2026-12-19", 8.0, 8.0, 8.0, False)])
check(got == [("4", "1"), ("4", "1")], "snow count: a 1\" report counts; 0\", a trace below 1 and a big forecast on a 0\" morning don't; "
      "an uncounted report stays out; both lines show one count")
check(any("an average over mostly dry days says little about snow days" in z for z in out), "the block's text says so")
got, _ = fell_column("rrfs", "night-before", [
    ("2026-12-15", sf.WET_DAY, 0.0, 0.0, True), ("2026-12-16", 0.09, 0.5, 0.0, True), ("2026-12-17", 0.0, 0.0, 0.9, True),
    ("2026-12-18", 0.4, 0.0, 0.0, True)])
check(got == [("4", "2"), ("4", "2")], "water count: exactly 0.1 observed counts, less doesn't, whatever either point forecast")
got, _ = fell_column("rrfs", "night-before", [(f"2027-01-{n:02d}", 0.2 if n <= 3 else 0.0, 0.1, 0.1, True) for n in range(1, 21)])
check(got == [("20", "3"), ("20", "3")], "the count prints at 20 rows too")

# Water by gauge (header): A-Basin's and Winter Park's real gauges and points. Grizzly read 0.2 every day, Loveland 0.6 on the
# first day and 0 after, so their mean differs from both; the site mean stays in obs.
with tempfile.TemporaryDirectory() as tmp:
    m = pathlib.Path(tmp)
    for f in ("flow.json", "obs.json"):
        write(m / "pipeline" / f, (HERE / f).read_text())
    G, L, B = "505:CO:SNTL", "602:CO:SNTL", "335:CO:SNTL"
    flow = {z["code"]: z for z in json.loads((HERE / "flow.json").read_text())["sites"]}
    pts = {"points": {c + tail: (q["lat"], q["lon"]) for c in ("SCEC2", "CABTP") for tail, q in (("", flow[c]), ("-resort", flow[c]["fcst_point"]))}}
    rows = []
    for n in range(20):
        day = f"2027-01-{n + 1:02d}"
        for site, det in (("SCEC2", {G: 0.2, L: 0.6 if n == 0 else 0.0}), ("CABTP", {B: 0.2})):
            obs = round(sum(det.values()) / len(det), 2)
            for src in ("rrfs", "rrfs-resort"):
                rows.append({"source": src, "site": site, "day": day, "label": "night-before", "run": "r", "counted": True, "forecast": 0.5,
                             "obs": obs, "err": round(0.5 - obs, 4), "obs_detail": json.dumps({t: {day: v} for t, v in det.items()})})
    keep = json.dumps(rows)
    lines = [[c.strip() for c in z.split("|")[2:-1]] for z in sf.resort_point_lines((rows, [], [], {}, pts, {}), None, m) if z.startswith("| RRFS ")]
    check(lines[2:] == [["plume site (E Eisenhower Tunnel)", "Grizzly Peak 5.1 km, Loveland Basin 0.9 km", "20 (20 days)", "1", "0.48", "+0.47"],
                        ["resort (Arapahoe Basin)", "Grizzly Peak 2.0 km, Loveland Basin 5.6 km", "20 (20 days)", "20", "0.30", "+0.30"]],
          "A-Basin: the plume line is graded at Loveland Basin, the resort line at Grizzly Peak, never at their mean; so is the count of wet days")
    check(lines[0][2:] == ["20 (20 days)", "20", "0.30", "+0.30"] and lines[1] == [
        "resort (Winter Park)", "Berthoud Summit 7.7 km", "20 (20 days; no gauge within 2.5 km: no statistic)", "20", "—", "—"],
          "Winter Park's resort line, its only gauge 7.7 km off, prints distance and count and no statistic at 20 rows")
    check(json.dumps(rows) == keep, "the scored rows themselves are untouched")
    reads = sf.read_points(m)
    nbm = [{**z, "source": "blend" + z["source"][4:], "point": z["site"]} for z in rows if z["site"] == "SCEC2"]
    lines = [z for z in sf.two_point_lines(nbm, reads) if z.startswith("| SCEC2, ")]
    check([z.split(" | ")[-3:] for z in lines] == [["20 (20 days)", "0.48", "+0.47 |"], ["20 (20 days)", "0.30", "+0.30 |"]],
          "NBM water at two points: by the same rule")
    lost = [{**z, "obs_detail": json.dumps({L: {z["day"]: 0.0}})} if z["day"] == "2027-01-02" else z for z in rows]
    check([len(sf.at_gauges([z for z in lost if z["site"] == "SCEC2" and z["source"] == "rrfs"], near)) for near in ([L], [G], [G, L])] == [20, 19, 19]
          and sf.at_gauges([rows[0]], [G, L])[0]["obs"] == 0.4,
          "two near gauges: their mean; a day without a near gauge's reading leaves the line, never filled")
    here = (40.0, -106.0)
    check(sf.near_gauges(here, [{"name": "a", "triplet": "a", "lat": 40.0 + km / 111.195, "lon": -106.0} for km in (2.49, 2.51)]
                         + [{"name": "nowhere", "triplet": "n"}])[1] == ["a"] and sf.near_gauges(None, [{"name": "a", "triplet": "a", "lat": 40, "lon": -106}])
          == ("not measured", []), "near means within 2.5 km; an unknown position is never near")

# Observer in town (header). Invented readings and runs; town_store: one 12z run a day whose water is fc(morning) from 13Z to 13Z.
TOWN_HEAD = "date,water_in,water_hour,snow_in,snow_hour\n"
with tempfile.TemporaryDirectory() as tmp:
    m = pathlib.Path(tmp)
    write(m / "t.csv", TOWN_HEAD + "2026-12-12,0.08,8,1,8\n2026-12-13,T,7,T,7\n2026-12-14,M,-1,M,-1\n2026-12-15,0.40A,8,4A,8\n2026-12-16,0.10,17,1,17\n"
          "2026-12-17,0.00,9,0,9\n2026-12-18,0.2,,1,\n2026-12-19,S,8,S,8\n2026-12-20,1.25,6,9,6\n")
    check(sf.town_readings(m / "t.csv") == {"2026-12-12": 0.08, "2026-12-13": 0.0, "2026-12-17": 0.0, "2026-12-20": 1.25} and sf.town_readings(m / "no.csv") == {},
          "town readings: T is 0; M, a several-day total, an evening reading and one with no hour are dropped, never filled")
check(sf.rank_corr([1, 2, 3], [1, 5, 90]) == 1 and abs(sf.rank_corr([0, 0, 1, 2], [0, 1, 1, 3]) - 0.8333) < 1e-3
      and sf.rank_corr([0, 0, 0], [1, 2, 3]) is None, "rank correlation: ranks only, ties at their mean, none where one side never changes")


def town_store(names, fc, days, skip=()):
    a = {}
    for i, day in enumerate(days):
        run_ = f"{day - dt.timedelta(1):%Y%m%d}12"
        for name in names if day not in skip else names[1:]:
            a[(run_, "CABTP-resort", name, "apcp")] = {1: 0.3, 20: 5.0, 25: 0.3 + fc(i)}
    return {"a": a, "members": {k[0]: list(names) for k in a}, "runs": {k[0] for k in a}, "points": {"CABTP-resort": ("39.8843", "-105.7771", "1.5")}}


with tempfile.TemporaryDirectory() as tmp:
    m = pathlib.Path(tmp)
    write(m / "pipeline/obs.json", (HERE / "obs.json").read_text())
    days = [dt.date(2026, 12, 11) + dt.timedelta(n) for n in range(22)]   # Dec 11 is a run from before RESORT_FIRST_RUN
    lost = days[5]
    rr = ([], [], [], {}, town_store(("control", "m001"), lambda i: i / 50, days, {lost}), {})
    hh = {"store": town_store(("hrrr",), lambda i: 0.0 if i % 2 else 0.5, days)}

    def table(n):
        write(m / "latest/town-observer.csv", TOWN_HEAD + "".join(f"{z},{i / 100:.2f},8,0,8\n" for i, z in enumerate(days[:n])))
        return [[c.strip() for c in z.split("|")[1:-1]] for z in sf.town_lines(rr, hh, m, m) if z.startswith(("| RRFS", "| HRRR"))]
    check(table(21) == [[k, "1.4 km", "19 (under 20: no statistic)", "11", "—", "—"] for k in ("RRFS", "HRRR")],
          "observer in town: a morning before the first run, or missing one member of one model, leaves both lines; under 20 mornings counts only")
    got = table(22)
    check(got[0] == ["RRFS", "1.4 km", "20", "12", "1.00", "12 / 4 / 0"] and got[1][:4] == ["HRRR", "1.4 km", "20", "12"] and got[1][5] == "6 / 4 / 6",
          "at 20 mornings: rank correlation, and 0.1\"+ as both / forecast only / town only; the water is 13Z to 13Z of the 12z run")
    text = "\n".join(sf.town_lines(rr, hh, m, m))
    check("about 1,200 ft below" in text and "never says whether an amount is right" in text and "abs err" not in text and "Bias" not in text,
          "the table says it can't judge amounts and gives no error")
    check(not sf.town_lines(rr, None, m, m) and not sf.town_lines(None, hh, m, m) and not sf.town_lines(rr, hh, m, none), "nothing without both models or a reading")

# It is one block and nothing else: with readings on file, every score file and every other line of the scorecard is the same.
with tempfile.TemporaryDirectory() as tmp:
    a, b = pathlib.Path(tmp) / "a", pathlib.Path(tmp) / "b"
    orig = sf.town_pairs
    for t in (a, b):
        two_points(t)
    for t in (a, b):
        cfg = json.loads((t / "main/pipeline/obs.json").read_text())
        cfg["town_observer"] = json.loads((HERE / "obs.json").read_text())["town_observer"]
        cfg.setdefault("reports", {}).setdefault("CABTP", [{}])[0].update(primary=True, stake_ft=10350)
        write(t / "main/pipeline/obs.json", json.dumps(cfg))
    write(b / "obs/latest/town-observer.csv", TOWN_HEAD + "2026-12-15,0.30,8,3,8\n")
    sf.town_pairs = lambda stores, site, readings: [(z, o, {k: 0.2 for k in stores}) for z, o in readings.items()]
    ca, cb = run(a), run(b)
    sf.town_pairs = orig
    i = cb.index("\nWinter Park's water against the observer in town")
    j = cb.index("\n### Storms with no forecast logged")
    check("observer in town" not in ca and cb[:i] + cb[j:] == ca and all(
        (a / "obs/scores" / p.name).read_bytes() == p.read_bytes() for p in (b / "obs/scores").iterdir()),
        "the observer adds one block; every other line and every score file is byte for byte the same")
    sf.town_pairs = lambda *z: 1 / 0
    check(run(b) == ca, "if it breaks, the rest of the scorecard is published as it was")
    sf.town_pairs = orig
check(json.loads((HERE / "obs.json").read_text())["town_observer"]["sid"] not in json.dumps(json.loads((HERE / "obs.json").read_text())["sites"]),
      "the observer is not among the gauges any site mean or pooled number reads")
print("all checks passed")
