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
e, c = r.report_end_utc("04:00 MST", dt.date(2025, 3, 20))
e2, _ = r.report_end_utc("05:00", dt.date(2025, 3, 20))
e3, _ = r.report_end_utc("07:00", dt.date(2025, 1, 5))
e4, c4 = r.report_end_utc(None, dt.date(2025, 1, 5))
check(e.hour == 11 and e2.hour == 11 and e3.hour == 14 and e4.hour == 12 and c == "stated" and c4 == "assumed",
      "report clocks: Alta 04:00 MST = 11Z all year, 05:00 MDT = 11Z, Targhee 07:00 MST = 14Z, none = 05:00 assumed")
check(r.morning_hours(D)[0] == dt.datetime(2024, 12, 13, 13, tzinfo=UTC) and r.morning_hours(D)[-1] == dt.datetime(2024, 12, 14, 12, tzinfo=UTC),
      "model ski morning M = hours ending 13Z M-1 .. 12Z M")
check(r.hrrr_window({12: (1.0, 5.0), 36: (0.95, 4.8)}, 12, 36) == (0.0, 0.0)
      and r.hrrr_window({12: (1.0, 5.0), 36: (0.5, 5.0)}, 12, 36) is None
      and r.hrrr_window({12: (1.0, 5.0)}, 0, 12) == (1.0, 5.0), "HRRR window: T(b)-T(a), T(0)=0, small dips 0, big refused")

# ---------------------------------------------------------------- ASNOW record choice
idx = "\n".join([
    "1:0:d=2025011507:ASNOW:surface:28-29 hour acc fcst:",
    "2:10:d=2025011507:ASNOW:surface:5-29 hour acc@(fcst,dt=24 hour),missing=0:5% level",
    "3:20:d=2025011507:ASNOW:surface:5-29 hour acc@(fcst,dt=24 hour),missing=0:10% level",
    "4:30:d=2025011507:ASNOW:surface:5-29 hour acc@(fcst,dt=24 hour),missing=0:50% level",
    "5:40:d=2025011507:ASNOW:surface:5-29 hour acc@(fcst,dt=24 hour),missing=0:90% level",
    "6:50:d=2025011507:ASNOW:surface:5-29 hour acc fcst:",
    "7:60:d=2025011507:ASNOW:surface:5-29 hour acc fcst:prob >0.0254:prob fcst 255/255",
    "8:70:d=2025011507:APCP:surface:5-29 hour acc fcst:"])
import blend_archive_fetch as baf  # noqa: E402
recs = r.asnow_records(baf.parse_idx(idx), 29)
check(sorted(recs) == ["bare", "p10", "p50", "p90"] and recs["bare"]["n"] == 6 and recs["p50"]["n"] == 4,
      "ASNOW: the 24 h deterministic record and its 10/50/90% levels; 1 h, 5%, probability and APCP skipped")
for bad, what in ((idx.replace("6:50:d=2025011507:ASNOW:surface:5-29 hour acc fcst:", "6:50:d=2025011507:X:surface:a:"), "absent"),
                  (idx + "\n9:80:d=2025011507:ASNOW:surface:5-29 hour acc fcst:", "twice")):
    try:
        r.asnow_records(baf.parse_idx(bad), 29)
        ok = False
    except ValueError:
        ok = True
    check(ok, f"ASNOW: deterministic record {what} raises")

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
core = {D: {"cycle": "07", "vals": {}}}
series = {k: {h: 0.1 for h in [dt.datetime(2024, 12, 10, tzinfo=UTC) + i * dt.timedelta(hours=1) for i in range(24 * 9)]}
          for k in range(2, 8)}
models = {m: {"CLN": series} for m in (r.IFS, r.GEM)}
old = r.REGIONS
r.REGIONS = {"Utah": ["CLN"]}
try:
    el, why = r.eligibility(q, core, models, {"2024-25": [D, D + D1]})
    el2, why2 = r.eligibility(q, {}, models, {"2024-25": [D]})
finally:
    r.REGIONS = old
check(len(el) == 1 and abs(el[0]["x_in"] - 15 / 25.4) < 1e-3 and el[0]["stratum"] == "storm"
      and why == {("Utah", "no stored Blend qmd run"): 1} and why2 == {("Utah", "no stored Blend core run"): 1},
      "eligibility: p50 summed over the three morning periods; a day without qmd or core run is named and dropped")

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
        base.append({"replay_id": rid, "site": site, "kind": "morning", "date": m, "asnow_in": f"{snow[k - 1]}",
                     "asnow_p10_in": "0", "asnow_p90_in": "20"})
        base.append({"replay_id": rid, "site": site, "kind": "snotel_day", "date": m, "qmd_p10_in": "0.1",
                     "qmd_p50_in": "0.3", "qmd_p90_in": "0.55"})
water = {"1308:UT:SNTL": {dt.date(2025, 1, 2): 0.5, dt.date(2025, 1, 3): 0.2, dt.date(2025, 1, 4): 0.0},
         "766:UT:SNTL": {dt.date(2025, 1, 2): 0.7, dt.date(2025, 1, 3): 0.2, dt.date(2025, 1, 4): 0.0}}
rows = [
    {"replay_id": "R01", "issued": "day 0", "site": "CLN", "start": "day 1", "end": "day 1", "water_ml": "0.5",
     "water_lo": "0.3", "water_hi": "0.8", "snow_ml": "7", "snow_lo": "4", "snow_hi": "12", "snow_from": "day 1", "snow_to": "day 1"},
    {"replay_id": "R01", "issued": "day 0", "site": "CLN", "start": "day 2", "end": "day 3", "water_ml": "0.1",
     "water_lo": "0.0", "water_hi": "0.15", "snow_ml": "1", "snow_lo": "0", "snow_hi": "2", "snow_from": "day 2", "snow_to": "day 3"},
    {"replay_id": "R02", "issued": "day 0", "site": "STORM", "start": "day 1", "end": "day 1", "water_ml": "0.3",
     "water_lo": "0.1", "water_hi": "0.5", "snow_ml": "4", "snow_lo": "2", "snow_hi": "6", "snow_from": "day 2", "snow_to": "day 2"},
    {"replay_id": "R03", "issued": "2025-01-11", "site": "CLN", "start": "2025-01-12", "end": "2025-01-12", "water_ml": "0.1",
     "water_lo": "0.0", "water_hi": "0.2", "snow_ml": "1", "snow_lo": "0", "snow_hi": "3", "snow_from": "2025-01-12", "snow_to": "2025-01-13"},
]
obs_cfg = json.loads((HERE / "obs.json").read_text())
resort = r.read_resort([HERE / "fixtures" / "replay" / "resort_record.csv"])
check(resort[("Alta", dt.date(2025, 1, 13))] is None and resort[("Steamboat Summit", dt.date(2025, 1, 3))] is None
      and resort[("Alta", dt.date(2025, 1, 2))] == 8, "resort record: a missing or estimated morning reads as no report")
sc = r.score_rows(rows, r.read_picks(picks_csv), base, resort, water, obs_cfg)
a, b, c_, d_ = sc
check(a["counted"] and a["hit"] and a["err"] == -1 and a["blend_err"] == -3 and a["closer"] is True and a["lead"] == 1,
      "row hit: 8\" reported in 4-12; ours 1\" off, the Blend 3\" off: closer")
check(abs(a["obs_water"] - 0.6) < 1e-9 and a["water_hit"] and a["blend_water_hit"] is False,
      "water: mean of the site's stations; the Blend's p10-p90 (0.1-0.55) scored beside ours")
check(b["counted"] and b["obs_snow"] == 3 and not b["hit"] and b["lead"] == 2 and b["closer"] is False,
      "lead-2 row sums mornings D+2 and D+3 (3+0); a miss; Blend (2) closer")
check(not c_["counted"] and c_["reason"] == "a morning not reported", "an estimated morning makes the row unscorable")
check(not d_["counted"] and d_["set"] == "surprise", "a missing morning makes the row unscorable; ISO dates accepted")
check(r.membership(a, 6) == "both" and r.membership(b, 1) == "both" and r.membership(b, 6) == "",
      "6\"+ and 1\"+ membership on forecast snow_ml or reported")
pub = r.public_row(a)
pub_b = r.public_row(b)
check(pub[r.PUBLIC_COLS.index("obs_snow_if_6in_plus")] == "8" and pub_b[r.PUBLIC_COLS.index("obs_snow_if_6in_plus")] == ""
      and "3" not in pub_b[8:], "public row: observed amount only when 6\"+; no exact number under 6\"")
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

check(r.binom_p(0, 5, 0.5) == 0.0625 and r.binom_p(5, 5, 0.5) == 0.0625 and abs(r.binom_p(10, 10, 0.8) - 0.8 ** 10 - sum(
    __import__("math").comb(10, i) * 0.8 ** i * 0.2 ** (10 - i) for i in range(0, 7))) < 1e-12 and r.binom_p(0, 0, 0.5) is None,
    "exact two-sided binomial")
xs = [{"key": i, "v": v} for i, v in enumerate([True, True, False, True, False, None])]
unit = {0: "s1", 1: "s1", 2: "s1", 3: "s2", 4: "s2", 5: "s3"}
check(r.votes(xs, unit, lambda x: x["v"]) == (1, 0), "storm votes: majority per storm, an even split dropped, None no vote")
check(r.status(19, 40) == "thin: counts only" and r.status(30, 29) == "description" and r.status(30, 30) == "reading size",
      "status labels: thin under 20 rows, reading size at 30 rows and 30 storms")

ss = [{"key": i, "season": s, "v": True} for i, s in enumerate([x for x in r.SEASONS for _ in range(10)])]
u = {x["key"]: (x["season"], x["key"] % 3) for x in ss}
lines, ok = r.season_check(ss, u, lambda x: x["v"], 0.5)
ss2 = [dict(x, v=x["season"] != "2025-26") for x in ss]
_, ok2 = r.season_check(ss2, u, lambda x: x["v"], 0.5)
_, ok3 = r.season_check(ss[:25], u, lambda x: x["v"], 0.5)
check(ok and not ok2 and not ok3, "season check: passes with three counting seasons the same way; fails if one points "
      "the other way or a season does not count")

srows = [{"key": i, "site": "CLN", "snow_ml": 2.0, "obs_snow": 0.0, "snow_from": dt.date(2025, 1, d), "snow_to": dt.date(2025, 1, d)}
         for i, d in enumerate((2, 3, 5))] + [{"key": 9, "site": "CLN", "snow_ml": 0.0, "obs_snow": 0.5,
                                                "snow_from": dt.date(2025, 1, 4), "snow_to": dt.date(2025, 1, 4)}]
ids = r.storm_ids(srows)
check(ids[0] == ids[1] != ids[2] and 9 not in ids, "storms: runs of consecutive 1\"+ mornings per region; under 1\" both ways none")
import score_forecasts as sf  # noqa: E402
if hasattr(sf, "storm_ids"):
    check(sf.storm_ids(srows) == ids and sf.SLICE_LEADS == r.SLICE_LEADS and sf.SLICE_REGION == r.SLICE_REGION,
          "mirror agrees with score_forecasts.py's PR 51 slices")
else:
    check(r.SLICES_FROM == "mirror of PR 51" and r.SLICE_REGION == r.bs.REGION and r.lead_slice(1) == "lead 1"
          and r.lead_slice(2) == "lead 2-3" and r.lead_slice(0) is None, "PR 51 not merged here: the mirror is used")

md_ = r.summary_md(sc, [{"region": "all", "season": "all", "stratum": "storm", "share": "0.4"}])
check("Surprise set" in md_ and "Main set" in md_ and "without recognized and in_sample" in md_ and "thin: counts only" in md_,
      "summary: main and surprise apart, all vs without recognized/in_sample, thin slices counts only")
check(r.resolve_day("day 2", D) == D + 2 * D1 and r.resolve_day("2024-12-20", D) == dt.date(2024, 12, 20), "day N tokens")

print("all checks passed")
