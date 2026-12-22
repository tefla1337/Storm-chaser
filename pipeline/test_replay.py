#!/usr/bin/env python3
"""Checks for replay.py (research/PLAN.md section 7): picker, packet rules, baseline clocks, the ASNOW record choice
and the scorer. Synthetic inputs and the made-up fixture pipeline/fixtures/replay/resort_record.csv only; no
network, no real result. Run: python3 pipeline/test_replay.py   (exits 1 on the first failure)"""
import builtins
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
import replay as r  # noqa: E402

D1 = dt.timedelta(days=1)
UTC = dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------------------------------------------------------------- labels and year hiding
D = dt.date(2024, 12, 14)
check(r.day_label(dt.date(2024, 12, 16), D) == "Dec 16 (day 2)", "day label: month, day and offset, no year")
check(r.time_label(dt.datetime(2024, 12, 14, 12, tzinfo=UTC), D) == "Dec 14 (day 0) 5 am MT", "time label in MT")
check(r.time_label(r.issue_utc(D), D) == "Dec 14 (day 0) 9:30 am MT", "issue at 09:30 MT")
check(r.issue_utc(dt.date(2025, 3, 20)).hour == 15 and r.issue_utc(D).hour == 16, "09:30 MT is 16:30Z in MST, 15:30Z in MDT")

afd = ("405 AM MST Sat Dec 14 2024\nSnow levels near 2000 ft. Tonight through Monday, then SUNDAY? "
       "The 2017-18 winter. Valid 12/16/2024 and 2024-12-17. Sun night clears; sun and clouds.\n2024\nIssued")
s = r.scrub_afd(afd, D, D)
check("2024" not in s and "2017" not in s and "12/16/" not in s.replace("12/16 ", "") and "2024-12-17" not in s,
      "AFD scrub removes 4-digit years, m/d/yyyy and ISO dates (a year at a line end too)")
check("2000 ft" in s, "AFD scrub keeps a number followed by a unit (2000 ft)")
check("[day 2]" in s and "Monday" not in s and "[day 1]" in s and "Sat" not in s,
      "weekday names become [day N] from the issue day (Monday = day 2, SUNDAY = day 1)")
check("sun and clouds" in s and "MT" in s and "MST" not in s, "the sun stays; MST becomes MT")
check(not r.leaks(s) and r.leaks("in 2019 we"), "leaks() finds a year-like string, none after scrubbing")
check(r.check_packet("ok", {"a": "Dec 14 (day 0)"}, D) == [] and r.check_packet("x 2024 y", {}, D)
      and r.check_packet("ok", {"d": "2025-01-02"}, D), "check_packet refuses a season year or an ISO date")

# ---------------------------------------------------------------- strata, leads, clocks
check([r.stratum_of(x) for x in (0.0999, 0.10, 0.4999, 0.50)] == ["dry", "light", "light", "storm"],
      "strata edges: <0.10 dry, 0.10-<0.50 light, >=0.50 storm")
check([r.qmd_lead(r.run_start(D, "06"), r.z(D + k * D1, 12)) for k in (1, 2, 3)] == [30, 54, 78],
      "qmd periods ending 12Z on D+1..D+3 from the 06z run: leads 30, 54, 78")
check([r.snotel_day_lead("06", D, D + k * D1) for k in (1, 2, 3)] == [(48, -2), (72, -2), (102, 4)]
      and [r.snotel_day_lead("00", D, D + k * D1) for k in (1, 2, 3)] == [(54, -2), (78, -2), (108, 4)],
      "SNOTEL day S: qmd period ending 06Z S+1 to f090, else 12Z S+1")
e = r.report_end_utc("04:00 MST", dt.date(2025, 3, 20))
e2 = r.report_end_utc("05:00", dt.date(2025, 3, 20))
e3 = r.report_end_utc("07:00", dt.date(2025, 1, 5))
check(e.hour == 11 and e2.hour == 11 and e3.hour == 14 and r.report_end_utc(None, dt.date(2025, 1, 5)) is None,
      "report clocks: Alta 04:00 MST = 11Z all year, 05:00 MDT = 11Z, Targhee 07:00 MST = 14Z, no report_mt = none")
check(r.morning_hours(D)[0] == dt.datetime(2024, 12, 13, 13, tzinfo=UTC) and r.morning_hours(D)[-1] == dt.datetime(2024, 12, 14, 12, tzinfo=UTC),
      "model ski morning M = hours ending 13Z M-1 .. 12Z M")
check(r.hrrr_window({12: (1.0, 5.0), 36: (0.95, 4.8)}, 12, 36) == (0.0, 0.0)
      and r.hrrr_window({12: (1.0, 5.0), 36: (0.5, 5.0)}, 12, 36) is None
      and r.hrrr_window({12: (1.0, 5.0)}, 0, 12) == (1.0, 5.0), "HRRR window: T(b)-T(a), T(0)=0, small dips 0, big refused")

# ---------------------------------------------------------------- NBM snow baseline: one 06z run, report-hour periods
J = dt.date(2025, 1, 14)     # standard time
M_ = dt.date(2025, 3, 20)    # daylight time
ps, why = r.snow_window(J, "06", "05:00", J + D1)
check(why is None and ps[0] == (6, 12) and ps[-1] == (24, 30) and len(ps) == 4,
      "05:00 MST stake, morning D+1: 12Z D .. 12Z D+1 = four 6 h periods f006-f030 of the 06z run")
check(all(r.snow_window(J, "06", "05:00", J + k * D1)[1] is None for k in (1, 2, 3)), "05:00 MST: all three mornings kept")
ps, why = r.snow_window(J, "06", "04:00 MST", J + D1)
check(why is None and ps[0] == (5, 6) and ps[-1] == (28, 29) and sum(b_ - a_ for a_, b_ in ps) == 24,
      "Alta 04:00 MST morning D+1 (11Z..11Z): tiled from the run's 1 h periods at both ends")
check([r.snow_window(J, "06", "04:00 MST", J + k * D1)[1] for k in (2, 3)] == [r.OFF_HOUR] * 2,
      "Alta mornings D+2, D+3 end at 11Z past f036 (6 h periods only): no snow baseline row")
check(r.snow_window(J, "06", "07:00", J + D1)[1] is None and r.snow_window(J, "06", "07:00", J + 2 * D1)[1] == r.OFF_HOUR,
      "Targhee 07:00 MST (14Z): D+1 kept from hourly periods, D+2 left out")
check(r.snow_window(M_, "06", "05:00", M_ + D1)[1] is None and r.snow_window(M_, "06", "05:00", M_ + 2 * D1)[1] == r.OFF_HOUR,
      "05:00 MDT = 11Z: only D+1 can be tiled")
check(r.snow_window(J, "06", None, J + D1) == (None, r.NO_CLOCK), "no report_mt (Winter Park, Snowmass): no snow row, no 05:00 assumed")
check(r.tile(29, 53, r.run_periods()) is None and r.tile(30, 54, r.run_periods()) == [(30, 36), (36, 42), (42, 48), (48, 54)],
      "tile: exact cover only; a window ending off a period boundary is refused")
idx = "\n".join([
    "1:0:d=2025011506:ASNOW:surface:28-29 hour acc@(fcst,dt=1 hour),missing=0:10% level",
    "2:10:d=2025011506:ASNOW:surface:28-29 hour acc fcst:",
    "3:20:d=2025011506:ASNOW:surface:28-29 hour acc fcst:prob >0.0254:prob fcst 255/255",
    "4:30:d=2025011506:ASNOW:surface:24-30 hour acc fcst:",
    "5:40:d=2025011506:APCP:surface:28-29 hour acc fcst:"])
import blend_archive_fetch as baf  # noqa: E402
rec = r.asnow_record(baf.parse_idx(idx), 28, 29)
check(rec["n"] == 2 and r.asnow_record(baf.parse_idx(idx), 24, 30)["n"] == 4 and r.asnow_record(baf.parse_idx(idx), 23, 29) is None,
      "ASNOW: the deterministic record of exactly that period; percentile, probability and APCP skipped; absent = None")
try:
    r.asnow_record(baf.parse_idx(idx + "\n6:50:d=2025011506:ASNOW:surface:28-29 hour acc fcst:"), 28, 29)
    ok = False
except ValueError:
    ok = True
check(ok, "ASNOW: a record listed twice raises")
qq = {"cycle": "06", "vals": {("CLN", 48): (1.0, 2.0, 3.0), ("CLN", 72): (1.0, 2.0, 3.0), ("CLN", 102): (1.0, 2.0, 3.0)}}
wr = r.water_rows({"day": J}, qq, "CLN")
check([(w[1], w[2]) for w in wr] == [(48, -2), (72, -2), (102, 4)] and wr[0][0] == J + D1,
      "NBM water per SNOTEL day from the 06z qmd run: 06Z-06Z (-2 h) to f090, then ending 12Z (+4 h)")

# ---------------------------------------------------------------- picker on synthetic data
SEAS = {"2023-24": [dt.date(2024, 2, 1) + k * D1 for k in range(40)],
        "2024-25": [dt.date(2024, 12, 1) + k * D1 for k in range(60)],
        "2025-26": [dt.date(2025, 12, 1) + k * D1 for k in range(60)]}


def fake_elig():
    out = []
    for reg in r.REGIONS:
        for s, days in SEAS.items():
            for i, d in enumerate(days):
                x = [0.0, 0.2, 0.9][i % 3]
                out.append({"region": reg, "day": d, "season": s, "x_in": x, "site_max": r.REGIONS[reg][0],
                            "stratum": r.stratum_of(x)})
    return out


elig = fake_elig()
real_open = builtins.open


def no_open(*a, **k):
    raise AssertionError("pick_main opened a file")


builtins.open = no_open
try:
    main1, short = r.pick_main(elig)
finally:
    builtins.open = real_open
main2, _ = r.pick_main(elig)
check(main1 == main2, "pick is deterministic for the seed, and pick_main opens no file (reads no observation)")
check(len(main1) == 36 and not short, "36 main replays, quotas met")
for reg in r.REGIONS:
    ds = sorted(e["day"] for e in main1 if e["region"] == reg)
    check(all((b - a).days >= r.MIN_GAP for a, b in zip(ds, ds[1:])), f"{reg}: picks at least {r.MIN_GAP} days apart")
    for st, q in r.STRATA:
        es = [e for e in main1 if e["region"] == reg and e["stratum"] == st]
        check(len(es) == q and {e["season"] for e in es} == set(SEAS), f"{reg} {st}: {q} picks, every season present")
check(r.pick_main(elig, seed=1)[0] != main1, "another seed gives another pick (the seed is used)")

stakes = {"Alta": {d + D1: 8.0 for d in SEAS["2024-25"][::7]} | {d + 2 * D1: 9.0 for d in SEAS["2023-24"][::5]}
          | {d + D1: 7.0 for d in SEAS["2025-26"][::4]}}
sur = r.pick_surprise(elig, main1, stakes)
utah = [e for e in sur if e["region"] == "Utah"]
check(len(utah) == 4 and all(e["x_in"] < 0.5 for e in utah) and all("Alta" in e["trigger"] for e in utah),
      "surprise set: 4 Utah days, Blend under 0.50\", each with a 6\"+ report morning D+1..D+3")
md = [e["day"] for e in main1 if e["region"] == "Utah"]
check(all(r.spaced(e["day"], md) for e in utah), "surprise days keep the spacing from the main pick")
check(not [e for e in sur if e["region"] != "Utah"], "no 6\"+ report at a region's resorts, no surprise pick there")
sh = {(x[0], x[1], x[2]): x for x in r.shares(elig)}
check(sh[("all", "all", "storm")][3] == sum(1 for e in elig if e["stratum"] == "storm")
      and abs(sum(float(sh[("Utah", "all", s)][5]) for s, _ in r.STRATA) - 1) < 1e-3, "strata shares count all eligible days")

# eligibility on tiny synthetic stored data
q = {D: {"cycle": "06", "vals": {(s, l): (0.0, 5.0, 9.0) for s in ["CLN"] for l in (30, 54, 78)}}}
series = {k: {h: 0.1 for h in [dt.datetime(2024, 12, 10, tzinfo=UTC) + i * dt.timedelta(hours=1) for i in range(24 * 9)]}
          for k in range(2, 8)}
models = {m: {"CLN": series} for m in (r.IFS, r.GEM, r.GFS)}
no_gfs = dict(models, **{r.GFS: {"CLN": {}}})
q00 = {D: dict(q[D], cycle="00")}
old = r.REGIONS
r.REGIONS = {"Utah": ["CLN"]}
try:
    el, why = r.eligibility(q, models, {"2024-25": [D, D + D1]})
    el2, why2 = r.eligibility(q, no_gfs, {"2024-25": [D]})
    el3, why3 = r.eligibility(q00, models, {"2024-25": [D]})
    counts = r.eligible_counts(el)
finally:
    r.REGIONS = old
check(len(el) == 1 and abs(el[0]["x_in"] - 15 / 25.4) < 1e-3 and el[0]["stratum"] == "storm"
      and why == {("Utah", "no stored 06z NBM qmd run"): 1},
      "eligibility: p50 summed over the three morning periods; a day without the 06z qmd run is named and dropped "
      "(no NBM core run, HRRR or AFD is asked for)")
check(not el2 and why2 == {("Utah", "GFS lead 1-2 missing"): 1}, "eligibility: GFS leads 1-2 must be stored too")
check(not el3 and why3 == {("Utah", "no stored 06z NBM qmd run"): 1}, "eligibility: the 00z qmd fallback run does not count")
check(["Utah", "2024-25", 1, 121] in counts and ["all", "all", 1, 364] in counts,
      "eligible counts per region and season, with the calendar days beside them")
ef = pathlib.Path(tempfile.mkdtemp()) / "eligible.csv"
r.write_csv(ef, r.ELIG_COLS, r.eligible_rows(elig))
check(r.read_eligible(ef) == [dict(e, x_in=round(e["x_in"], 3)) for e in elig] and r.pick_main(r.read_eligible(ef))[0] == main1,
      "the committed eligible list reads back as the picker's input and gives the same draw")
try:
    r.main(["pick", "--rd", str(ef.parent), "--main", str(HERE.parent), "--out", str(pathlib.Path(tempfile.mkdtemp()))])
    refused = False
except SystemExit as e:
    refused = "eligible.csv is missing" in str(e)
check(refused, "pick refuses to draw without a committed eligible list")
ids = r.assign_ids(main1 + sur)
sur_ids = sorted(int(i[1:]) for i, e in ids if e["set"] == "surprise")
check(sorted(i for i, _ in ids) == [f"R{n:02d}" for n in range(1, len(ids) + 1)] and sur_ids != list(range(len(main1) + 1, len(ids) + 1))
      and min(sur_ids) < len(main1), "replay ids: a seeded shuffle over both sets, so the surprise set is not R37 on")

# cases near D
spans = {"utah-2024-12-20": ("utah", dt.date(2024, 12, 20), dt.date(2024, 12, 22)),
         "utah-2025-01-20": ("utah", dt.date(2025, 1, 20), dt.date(2025, 1, 21)),
         "colorado-2024-12-14": ("colorado", dt.date(2024, 12, 14), dt.date(2024, 12, 15))}
check(r.cases_near(spans, "Utah", D) == ["utah-2024-12-20"] and r.cases_near(spans, "Utah", dt.date(2025, 1, 6)) == ["utah-2025-01-20"]
      and r.cases_near(spans, "Utah", dt.date(2025, 1, 5)) == ["utah-2024-12-20"]
      and r.cases_near(spans, "Utah", dt.date(2024, 12, 5)) == [], "cases of the region within 14 days of D (either end), not other regions")

# ---------------------------------------------------------------- before-issue fetches
fake = json.dumps([{"stationTriplet": "1:UT:SNTL", "data": [
    {"stationElement": {"elementCode": "PREC"}, "values": [{"date": str(D - k * D1), "value": 10 - k * 0.1} for k in range(0, 12)]},
    {"stationElement": {"elementCode": "SNWD"}, "values": [{"date": str(D - k * D1), "value": 50} for k in range(0, 12)]}]}]).encode()
sn = r.snotel_before(["1:UT:SNTL"], D, get=lambda url: fake)["1:UT:SNTL"]
check(sn and max(x[0] for x in sn) == D - D1 and len(sn) == 10 and abs(sn[-1][1] - 0.1) < 1e-9,
      "SNOTEL in a packet: dates D-10..D-1 only, never D (the issue day's own value is after issue)")
lists = {str(D - D1): [{"entered": "2024-12-13T22:00:00Z", "product_id": "A"}],
         str(D): [{"entered": "2024-12-14T10:50:00Z", "product_id": "B"}, {"entered": "2024-12-14T16:40:00Z", "product_id": "C"}]}


def afd_get(url):
    if "list.json" in url:
        return json.dumps({"data": lists[url.split("date=")[1]]}).encode()
    return url.rsplit("/", 1)[1].encode()


t, txt = r.last_afd("SLC", D, get=afd_get)
check(txt == "B" and t.hour == 10, "AFD: the one entered last before 09:30 MT (16:30Z), not the 16:40Z one")

# ---------------------------------------------------------------- packet: cutoff, publication times, wording
obs_cfg = json.loads((HERE / "obs.json").read_text())
cut = r.issue_utc(D)
l0 = {r.z(D, 0) - 2 * D1 + k * 3 * r.H: (-8.0, 20.0, 270.0) for k in range(30)}
sites_ut = r.region_sites(obs_cfg, "Utah")
trip = [t["triplet"] for x in sites_ut for t in x["stations"]]
hr = {(f"{D:%Y%m%d}{cy:02d}", t): {lead: (1.0, 10.0) for lead in (12, 24, 36, 48)} for cy in (0, 12) for t in trip}
qp = {D: {"cycle": "06", "vals": {("CLN", l): (1.0, 2.0, 3.0) for l in range(24, 169, 6)}}}
cp = {D: {"cycle": "07", "vals": {("CLN", l): 1.0 for l in range(11, 264, 6)}}}


def fake_model(m, series, day, lead):
    return {"mm": 2.54, "approximate": lead == 6}


def pub_ok(kind, day, cyc, lead):
    return cut - dt.timedelta(minutes=1) if not (kind == "hrrr" and cyc == "12") else cut + dt.timedelta(minutes=1)


ctx = {"obs": obs_cfg, "qmd": qp, "core": cp, "models": {m: {"CLN": {}} for m in (r.IFS, r.GEM, r.GFS)}, "refused": {},
       "hrrr": lambda season, day: hr, "l0": lambda c: l0, "snotel": lambda t, d: {}, "afd": lambda o, d: (None, None),
       "pub": pub_ok}
real_mm = r.model_morning
r.model_morning = fake_model
try:
    pmd, pj = r.build_packet({"day": D, "region": "Utah", "replay_id": "R07", "cases_excluded": [], "set": "surprise",
                              "stratum": "light"}, ctx)
    ctx2 = dict(ctx, pub=lambda *k: None)
    pmd2, pj2 = r.build_packet({"day": D, "region": "Utah", "replay_id": "R07", "cases_excluded": []}, ctx2)
finally:
    r.model_morning = real_mm
ifs = pj["models"]["CLN"]["IFS 0.25"]
mt = [ln for ln in pmd.splitlines() if ln.startswith("| CLN | IFS 0.25")]
check(ifs[5] is None and ifs[0] == {"in": 0.1} and mt and mt[0].endswith("| cutoff |") and "~" not in mt[0],
      "models: a lead holding hours newer than the issue cutoff (approximate) is left out, not shown with ~")
check(max(x["t"] for x in pj["l0_700"]["CLN"]) == r.time_label(r.z(D, 12), D)
      and all(r.L0_LAST(D) == r.z(D, 12) for _ in [0]), "700 hPa lead 0: nothing after 12Z on day 0")
check(all(h["run"] != r.time_label(r.z(D, 12), D) for h in pj["hrrr"]) and any(h["run"] == r.time_label(r.z(D, 0), D) for h in pj["hrrr"])
      and any("HRRR 12z" in m and "published" in m for m in pj["missing"]),
      "HRRR: a run whose bucket files are dated after 09:30 MT is left out and named; the 00z run stays")
check(not pj2["hrrr"] and not pj2["nbm_qmd"]["periods"] and all(all(v is None for v in d["six_hourly"]) for d in pj2["nbm_core"]["CLN"]),
      "an NBM or HRRR file with no known publication time is left out")
check(r.check_packet(pmd, pj, D) == [] and r.NBM_NAME in pmd and "Blend" not in pmd.replace(r.NBM_NAME, ""),
      "packet text says NBM (National Blend of Models), never the Blend; no set or stratum in a packet built from a "
      "pick that carries them")
check(r.check_packet(pmd + "\nthe Blend says\n", pj, D) and r.check_packet(pmd + "\nsurprise set\n", pj, D)
      and r.check_packet(pmd, dict(pj, stratum="x"), D) and not r.check_packet(pmd + "\n```\nthe Blend\n```\n", pj, D),
      "check_packet refuses Blend, a set or a stratum in our own text (an AFD's own words in a fence are left alone)")
check(r.published_by(cut, cut) and not r.published_by(None, cut) and not r.published_by(cut + r.H, cut),
      "published_by: known and not after 09:30 MT")
pt = r.PubTimes(head=lambda url: "Wed, 15 Jan 2025 13:46:02 GMT" if "t12z" in url else None)
check(pt("hrrr", dt.date(2025, 1, 15), "12", 48) == dt.datetime(2025, 1, 15, 13, 46, 2, tzinfo=UTC)
      and pt("hrrr", dt.date(2025, 1, 15), "00", 48) is None, "bucket Last-Modified parsed to UTC; no header = unknown")

# ---------------------------------------------------------------- scorer
tmp = pathlib.Path(tempfile.mkdtemp())
picks_csv = tmp / "picks.csv"
r.write_csv(picks_csv, r.PICK_COLS, [
    ["R01", "main", "Utah", "2025-01-01", "2024-25", "storm", "0.90", "CLN", "06", "07", "no", "", ""],
    ["R02", "main", "Colorado", "2025-01-01", "2024-25", "light", "0.30", "STORM", "06", "07", "yes", "x", ""],
    ["R03", "surprise", "Utah", "2025-01-11", "2024-25", "light", "0.20", "CLN", "06", "07", "no", "", "Alta"]])
base = []
for rid, site, d0, snow in (("R01", "CLN", dt.date(2025, 1, 1), [5.0, 1.0, 1.0]), ("R02", "STORM", dt.date(2025, 1, 1), [2.0, 2.0, 2.0]),
                            ("R03", "CLN", dt.date(2025, 1, 11), [0.5, 0.5, 0.5])):
    for k in (1, 2, 3):
        m = (d0 + k * D1).isoformat()
        base.append({"replay_id": rid, "site": site, "kind": "snow_morning", "date": m, "asnow_in": f"{snow[k - 1]}"})
        base.append({"replay_id": rid, "site": site, "kind": "snotel_day", "date": m, "qmd_p10_in": "0.1",
                     "qmd_p50_in": "0.3", "qmd_p90_in": "0.55",   # made-up contiguous 06Z-06Z days
                     "valid_start_utc": f"{d0 + k * D1}T06Z", "valid_end_utc": f"{d0 + (k + 1) * D1}T06Z"})
water = {"1308:UT:SNTL": {dt.date(2025, 1, 2): 0.5, dt.date(2025, 1, 3): 0.2, dt.date(2025, 1, 4): 0.0},
         "766:UT:SNTL": {dt.date(2025, 1, 2): 0.7, dt.date(2025, 1, 3): 0.2, dt.date(2025, 1, 4): 0.0}}
rows = [
    {"replay_id": "R01", "issued": "day 0", "site": "CLN", "start": "day 1", "end": "day 1", "water_ml": "0.5",
     "water_lo": "0.3", "water_hi": "0.8", "snow_ml": "7", "snow_lo": "4", "snow_hi": "12", "snow_from": "day 1", "snow_to": "day 1",
     "recognized": "yes", "leak_guess_within_20pct": "no"},
    {"replay_id": "R01", "issued": "day 0", "site": "CLN", "start": "day 2", "end": "day 3", "water_ml": "0.1",
     "water_lo": "0.0", "water_hi": "0.15", "snow_ml": "1", "snow_lo": "0", "snow_hi": "2", "snow_from": "day 2", "snow_to": "day 3"},
    {"replay_id": "R02", "issued": "day 0", "site": "STORM", "start": "day 1", "end": "day 1", "water_ml": "0.3",
     "water_lo": "0.1", "water_hi": "0.5", "snow_ml": "4", "snow_lo": "2", "snow_hi": "6", "snow_from": "day 2", "snow_to": "day 2"},
    {"replay_id": "R03", "issued": "2025-01-11", "site": "CLN", "start": "2025-01-12", "end": "2025-01-12", "water_ml": "0.1",
     "water_lo": "0.0", "water_hi": "0.2", "snow_ml": "1", "snow_lo": "0", "snow_hi": "3", "snow_from": "2025-01-12", "snow_to": "2025-01-13"},
]
resort = r.read_resort([HERE / "fixtures" / "replay" / "resort_record.csv"])
check(resort[("Alta", dt.date(2025, 1, 13))] is None and resort[("Steamboat", dt.date(2025, 1, 3))] is None
      and resort[("Alta", dt.date(2025, 1, 2))] == 8, "resort record: a missing or estimated morning reads as no report")
for real in ("resort_daily_snow.csv", "resort_daily_snow_wy_ut.csv"):
    c = r.resort_columns(tmp / real)  # set Dec 17 2026 to the files' real header: resort,date,snow_in,estimated
    check(c["snow"] == "snow_in" and c["status"] == "estimated" and c["ok"] == {"no"},
          f"the real private file {real} counts only mornings not marked estimated")
(tmp / "resort_daily_snow.csv").write_text("resort,date,snow_in,estimated\nAlta,2025-01-02,8,no\n"
                                         "Alta,2025-01-03,5,yes\nAlta,2025-01-04,4,unknown\n")
rr = r.read_resort([tmp / "resort_daily_snow.csv"])
check(rr[("Alta", dt.date(2025, 1, 2))] == 8 and rr[("Alta", dt.date(2025, 1, 3))] is None
      and rr[("Alta", dt.date(2025, 1, 4))] is None, "estimated yes or unknown is no report")
sc, days = r.score_rows(rows, r.read_picks(picks_csv), base, resort, water, obs_cfg)
a, b, c_, d_ = sc
check(a["counted"] and a["hit"] and a["err"] == -1 and a["blend_err"] == -3 and a["closer"] is True and a["lead"] == 1,
      "row hit: 8\" reported in 4-12; ours 1\" off, the NBM 3\" off: closer")
check(abs(a["obs_water"] - 0.6) < 1e-9 and a["water_hit"] and a["blend_water_hit"] is False,
      "water, single day: mean of the site's stations; the NBM's p10-p90 (0.1-0.55) scored beside ours")
check(b["counted"] and b["obs_snow"] == 3 and not b["hit"] and b["lead"] == 2 and b["closer"] is False,
      "lead-2 row sums mornings D+2 and D+3 (3+0); a miss; NBM (2) closer")
check(abs(b["blend_water"] - 0.6) < 1e-9 and b["blend_water_hit"] is None and b["water_counted"],
      "water lead 2: NBM = the two days' p50s added (0.3+0.3), and no NBM range beside it")
check(sorted((x["replay_id"], x["day"], x["hit"]) for x in days if x["replay_id"] == "R01")
      == [("R01", 1, False), ("R01", 2, True), ("R01", 3, False)],
      "NBM p10-p90 on single days D+1, D+2, D+3, each beside that day's SNOTEL")
check(not c_["counted"] and c_["reason"] == "a morning not reported" and r.RESORT_NAME["STORM"] == "Steamboat"
      and ("Steamboat", dt.date(2025, 1, 3)) in resort, "an estimated morning makes the row unscorable (the fixture names the resort as the scorer does)")
check(not d_["counted"] and d_["set"] == "surprise", "a missing morning makes the row unscorable; ISO dates accepted")
check(r.membership(a, 6) == "both" and r.membership(b, 3) == "reported_only" and r.membership(b, 6) == "" and r.membership(a, 12) == "",
      "6\"+, 3\"+ and 12\"+ membership on forecast snow_ml or reported")
check(a["recognized"] is True and a["leak_guess"] == "no" and b["recognized"] is None and c_["recognized"] is None
      and (r.tri("yes"), r.tri("No "), r.tri(""), r.tri(None)) == (True, False, None, None),
      "leak check: recognized = the year was named; a missing flag is not joined (None), never 'no'")
check(r.public_row(b)[r.PUBLIC_COLS.index("recognized")] == "", "public row: a replay with no leak check shows a blank, not 'no'")
stk = {"Alta": {dt.date(2025, 1, 2): 8.0}}
pub = r.public_row(a, stk)
b9 = dict(b, obs_snow=9.0)
check(pub[r.PUBLIC_COLS.index("obs_snow_single_morning_6in_plus")] == "8" and r.public_obs(b9, stk) == "" and r.public_obs(b, stk) == ""
      and "3" not in r.public_row(b, stk)[12:], "public row: an observed amount only for a single 6\"+ morning, never a 2-day sum")
check(r.public_obs(a) == "" and r.public_obs(a, {}) == "" and r.public_obs(a, {"Alta": {dt.date(2025, 1, 2): 7.0}}) == ""
      and r.public_obs(a, {"Alta": {dt.date(2025, 1, 3): 8.0}}) == "" and r.public_obs(a, {"Snowbird": {dt.date(2025, 1, 2): 8.0}}) == ""
      and r.public_row(a)[r.PUBLIC_COLS.index("obs_snow_single_morning_6in_plus")] == "",
      "public row: a 6\"+ morning is shown only on an exact resort, morning and amount match in the public stakes file")
check(pub[r.PUBLIC_COLS.index("recognized")] == "yes" and "leak_guess_within_20pct" not in r.PUBLIC_COLS,
      "public row carries recognized, not the guess column (built from the report)")
check(not any(k in c for c in r.PUBLIC_COLS for k in ("snow_hit", "slice_", "membership", "closer"))
      and r.public_row(dict(b, obs_snow=0.0, hit=False, closer=True), stk) == r.public_row(b, stk), "no public column changes with a private amount under 6\"")
check(len(pub) == len(r.PUBLIC_COLS) and len(r.private_row(a)) == len(r.PRIVATE_COLS), "row widths match headers")

check(r.inside_repo(HERE / "x.csv") and not r.inside_repo(tmp / "private.csv"), "private output inside a checkout is refused")
err = io.StringIO()
try:
    with contextlib.redirect_stderr(err):
        r.main(["score", "--rows", "x", "--picks", "x", "--baseline", "x", "--snotel", "x", "--main", str(HERE.parent),
                "--private", str(HERE / "p.csv"), "--public", "x", "--summary", "x", "--resort", "x"])
    refused = False
except SystemExit as e:
    refused = "refused" in str(e)
check(refused and not (HERE / "p.csv").exists(), "score refuses a private path in the repo and writes nothing")

check(not hasattr(r, "binom_p") and not hasattr(r, "season_check") and not hasattr(r, "votes"),
      "no significance test in this batch: no binomial, vote test or season-by-season finding gate")
xs = [{"key": i, "v": v} for i, v in enumerate([True, True, False, True, False, None])]
unit = {0: "s1", 1: "s1", 2: "s1", 3: "s2", 4: "s2", 5: "s3"}
check(r.per_storm(xs, unit, lambda x: x["v"]) == ((1, 0, 1), (3, 2)),
      "per-storm counts (closer / not / split) and row counts, as a description; None says nothing")
check(r.status(19, 40) == "thin: counts only" and r.status(30, 29) == "description" and r.status(30, 30).startswith("reading size"),
      "status labels: thin under 20 rows, reading size at 30 rows and 30 storms (still a description)")

srows = [{"key": i, "site": "CLN", "snow_ml": 4.0, "obs_snow": 0.0, "snow_from": dt.date(2025, 1, d), "snow_to": dt.date(2025, 1, d)}
         for i, d in enumerate((2, 3, 5))] + [{"key": 9, "site": "CLN", "snow_ml": 2.0, "obs_snow": 2.5,
                                                "snow_from": dt.date(2025, 1, 4), "snow_to": dt.date(2025, 1, 4)}]
ids = r.storm_ids(srows)
check(ids[0] == ids[1] != ids[2] and 9 not in ids, "storms: runs of consecutive 3\"+ mornings per region; under 3\" both ways none")
check((r.SLICE_BIG, r.SLICE_WET, r.SLICE_HUGE) == (6.0, 3.0, 12.0) and r.SLICE_LEADS == (("lead 1", 1, 1), ("lead 2-3", 2, 3), ("lead 4-7", 4, 7))
      and (r.SLICE_THIN, r.READING_ROWS, r.READING_STORMS) == (20, 30, 30), "grades mirror scorecard/slices bbbe98b: 6\", 3\", 12\" (description only)")
import score_forecasts as sf  # noqa: E402
if hasattr(sf, "storm_ids"):
    check(sf.storm_ids(srows) == ids and sf.SLICE_LEADS == r.SLICE_LEADS and sf.SLICE_REGION == r.SLICE_REGION
          and (sf.SLICE_BIG, sf.SLICE_WET, getattr(sf, "SLICE_HUGE", None)) == (r.SLICE_BIG, r.SLICE_WET, r.SLICE_HUGE),
          "mirror agrees with score_forecasts.py's PR 51 slices")
else:
    check(r.SLICES_FROM.startswith("mirror of PR 51") and r.SLICE_REGION == r.bs.REGION and r.lead_slice(1) == "lead 1"
          and r.lead_slice(2) == "lead 2-3" and r.lead_slice(0) is None, "PR 51 not merged here: the mirror is used")

# ---- review of PR 63 (Dec 17 2026): five errors, each with its check
# 1. no snow baseline row for a stake whose report clock is not confirmed (Copper), in `baseline` and in `score`
check(r.snow_window(J, "06", "05:00", J + D1, "CO070") == (None, r.UNCONFIRMED) and r.snow_window(J, "06", "05:00", J + D1, "SCEC2")[1] is None
      and "not confirmed at the resort" in next(x for x in obs_cfg["reports"]["CO070"] if x.get("primary"))["confidence"],
      "Copper: obs.json still says its report time is not confirmed, so no NBM snow row is built (re-read CLOCK_UNCONFIRMED if this fails)")
cu = dt.date(2025, 1, 2).isoformat()
cbase = base + [{"replay_id": "R02", "site": "CO070", "kind": "snow_morning", "date": cu, "asnow_in": "2.0"}]
kept, ndrop = r.confirmed_clock_only(cbase)
crow = dict(rows[2], site="CO070", snow_from="day 1", snow_to="day 1")
cres = {**resort, ("Copper Mountain", dt.date(2025, 1, 2)): 4.0}
cs = r.score_rows([crow], r.read_picks(picks_csv), cbase, cres, water, obs_cfg)[0][0]
check(ndrop == 1 and len(kept) == len(base) and cs["counted"] and cs["hit"] and cs["blend_snow"] is None and cs.get("closer") is None,
      "score: a Copper snow row in an older baseline file is dropped and counted; the row is scored, with no NBM beside it")
# 2. lead-2 NBM water: the 06z run's D+2 period ends 06Z, its D+3 period starts 12Z; that sum is not paired
gbase = [dict(x) for x in base]
for x in gbase:
    if x["kind"] == "snotel_day" and x["replay_id"] == "R01" and x["date"] == "2025-01-04":
        x["valid_start_utc"], x["valid_end_utc"] = "2025-01-04T12Z", "2025-01-05T12Z"
ga, gb = r.score_rows(rows[:2], r.read_picks(picks_csv), gbase, resort, water, obs_cfg)[0]
check(gb["blend_water"] is None and gb["blend_water_gap"] and gb.get("blend_water_err") is None and gb["water_counted"]
      and not ga["blend_water_gap"] and abs(ga["blend_water"] - 0.3) < 1e-9 and not b["blend_water_gap"]
      and r.contiguous([{"valid_end_utc": "a"}, {"valid_start_utc": "a"}]) and not r.contiguous([{}, {}]),
      "water lead 2: periods with a 6 h hole (or no stated times) are not added into the paired NBM bias; single days stay")
gmd = r.summary_md([ga, gb], [], [])
check("Left out of the NBM pairing: 1 multi-day rows" in gmd and "on 1 paired rows" in gmd, "summary counts the lead-2 sums left out")
# 4. water is filtered on its own; the sensitivity table covers water; a missing leak flag is pending, not "no"
wonly = [dict(x, counted=False) for x in sc]
wmd = r.summary_md(wonly, [], days)
check(wmd.split("## Surprise set")[0].count("### Water (SNOTEL)") == 1 and "No counted snow rows." in wmd and "Our range hit 1/2" in wmd,
      "summary: water is reported where no snow row counts")
md_ = r.summary_md(sc, [], days)
check("Sensitivity (decides nothing): PENDING" in md_ and "without recognized and in_sample" not in md_.split("## Main set")[1]
      and "no leak check joined 2" in md_, "summary: no leak check joined (the frozen rows have no `recognized`): sensitivity pending, not printed")
lk = {"R01": {"recognized": "yes", "leak_guess_within_20pct": "no"}, "R02": {"recognized": "no"}, "R03": {"recognized": "no"}}
scl, daysl = r.score_rows(rows, r.read_picks(picks_csv), base, resort, water, obs_cfg, lk)
mdl = r.summary_md(scl, [], daysl)
main_md = mdl.split("## Main set")[1].split("## Surprise set")[0]
sens = main_md.split("### Sensitivity (decides nothing): without recognized and in_sample replays")
check(all(x["recognized"] is True for x in scl[:2]) and scl[2]["recognized"] is False and "PENDING" not in mdl and len(sens) == 2
      and "Our range hit 1/2" in sens[0] and "### Water (SNOTEL)" in sens[1] and "No counted water rows." in sens[1]
      and "on day 1 alone" in sens[0] and "on day 1 alone" not in sens[1]
      and {d["recognized"] for d in daysl if d["replay_id"] == "R01"} == {True},
      "summary: with the leak check joined by replay, the sensitivity table drops recognized (R01) and in_sample (R02) replays from snow, water and the NBM day table")
# 5. reweighted: within a replay first, then region x stratum cells by eligible region-days
rw = [{"region": "Colorado", "stratum": "storm", "replay_id": "C1", "hit": False} for _ in range(5)] \
    + [{"region": "Utah", "stratum": "storm", "replay_id": "U1", "hit": True}]
shr = [{"region": reg, "season": "all", "stratum": "storm", "eligible_days": "100", "share": "0.5"} for reg in ("Colorado", "Utah")] \
    + [{"region": "all", "season": "all", "stratum": "storm", "eligible_days": "200", "share": "0.5"},
       {"region": "Utah", "season": "2024-25", "stratum": "storm", "eligible_days": "999", "share": "0.5"}]
check(r.reweighted(rw, shr).startswith("50% over 2 of 2") and r.reweighted(rw, [dict(x, eligible_days="300") if x["region"] == "Utah" else x for x in shr]).startswith("75%")
      and r.reweighted(rw + [{"region": "Utah", "stratum": "storm", "replay_id": "U2", "hit": False}], shr).startswith("25%")
      and r.reweighted(rw[:5] + [{"region": "Colorado", "stratum": "storm", "replay_id": "C2", "hit": True}], shr).startswith("50% over 1 of 2")
      and "no counted replay in: Utah storm" in r.reweighted(rw[:5], shr) and r.reweighted(rw, []) == "no rows",
      "reweighted: a five-site Colorado replay weighs as one replay; cells weighted by eligible region-days, not pooled rows")
md_ = r.summary_md(sc, shr, days, ["a note"])
check("- a note" in md_ and "Surprise set" in md_ and "Main set" in md_ and "Primary: all replays" in md_ and "Sensitivity (decides nothing)" in md_
      and "thin: counts only" in md_ and "No significance test" in md_ and "FINDING" not in md_ and "binomial" not in md_
      and "12\"+ slice" in md_ and "never graded" in md_, "summary: primary all replays, sensitivity table, no test, 12\"+ description only")
check(r.resolve_day("day 2", D) == D + 2 * D1 and r.resolve_day("2024-12-20", D) == dt.date(2024, 12, 20), "day N tokens")

print("all checks passed")
