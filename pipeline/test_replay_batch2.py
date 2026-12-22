#!/usr/bin/env python3
"""Checks for replay.py's batch 2 (research/PLAN.md §7 "Batch 2", §8): eligibility, the draw, packet replay-v2 and its
scrubs, formula rows, the leak form, the cluster statistic, union slices and the result rules. Synthetic inputs only;
no network, no real data, no result. Several checks also run the code with its rule switched off and show the check
would fail then. Run: python3 pipeline/test_replay_batch2.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import random
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay as r  # noqa: E402
import formula_fit as ff  # noqa: E402

D1 = dt.timedelta(days=1)
UTC = dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def raises(f, exc=SystemExit):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except exc:
        return True
    return False


# ---------------------------------------------------------------- scrubs (batch 2 only)
D = dt.date(2024, 12, 14)
afd = ("405 AM MST Sun Dec 15 2024\n.SHORT TERM /THROUGH MONDAY/\nSnow this weekend, then drier early next week. "
       "Midweek a weak wave; another by the end of the week and into the work week. Week 2 outlook is wet. "
       "The winter solstice is at 2:21 AM MST Saturday. Near the solstice sun angles are low.\nFRI 12/20 and Sat Dec 21\n")
s2 = r.scrub_afd(afd, D, D, batch2=True)
s1 = r.scrub_afd(afd, D, D)
check(all(w not in s2.lower() for w in ("weekend", "next week", "midweek", "end of the week", "work week"))
      and "Week 2 outlook" in s2, "batch 2 scrub: weekend, next week and other week-position phrases go; 'Week 2' stays")
check("Sun Dec" not in s2 and "Sat Dec" not in s2 and "[day" not in s2.splitlines()[0] and "Dec 15" in s2,
      "batch 2 scrub: a weekday abbreviation in a date header ('Sun Dec 15') is removed")
check("2:21" not in s2 and "[solstice/equinox time removed]" in s2 and "Near the solstice sun angles are low" in s2,
      "batch 2 scrub: a solstice or equinox time is removed; a mention without a time stays")
check("weekend" in s1 and "Sun Dec 15" in s1 and "2:21" in s1, "batch 1 scrub unchanged (batch2=False keeps all three)")
check(not r.leaks(s2), "no year-like string after the batch 2 scrub")
# Year ranges (batch 2 packets B15 and B36, Dec 20): a season range is scrubbed whole, a height range is kept whole.
yr = {"coldest high since the 2022-2023 winter": "coldest high since the [year] winter",
      "the 2022-23 season": "the [year] season", "the 2022\u20132023 winter": "the [year] winter",
      "the 2023/24 winter": "the [year] winter", "lower clouds (2000-4000 feet)": "lower clouds (2000-4000 feet)",
      "bases 5500-6000ft": "bases 5500-6000ft", "since 1998.": "since [year].", "near 2000 ft": "near 2000 ft",
      "snow levels 2000-4000": "snow levels [year]-4000", "the 2022-23 in Utah": "the [year] in Utah",
      "since 2021-2023 in Utah": "since [year] in Utah", "from 2010-2020 in Denver": "from [year] in Denver",
      "record from 2016-18 in Alta": "record from [year] in Alta", "since 2023 in Utah": "since [year] in Utah",
      "Blizzard of 1978 in Massachusetts": "Blizzard of [year] in Massachusetts", "by 2000-2030Z": "by 2000-2030Z",
      "2000-2045 UTC": "2000-2045 UTC", "near 2000 inches": "near 2000 inches", "2000-4000 in": "2000-4000 in"}
check(r.leaks("since 2021-2023 in Utah") and r.leaks("Blizzard of 1978 in Massachusetts")
      and r.check_packet("from 2010-2020 in Denver", {}, dt.date(2025, 12, 14)),
      "leaks() and check_packet refuse a year left before the bare word 'in'")
for k, v in yr.items():
    sy = r.scrub_afd(k, D, D, batch2=True)
    check(sy == v and not r.leaks(sy), f"year scrub: {k!r} -> {v!r}, no leak left")
check(r.leaks("since the [year]-2023 winter") == ["[year]-2023"] and r.leaks("the [year]/24 season")
      and r.check_packet("since the [year]-2023 winter", {}, dt.date(2020, 12, 14)),
      "leaks() and check_packet refuse a range scrubbed only in part ('[year]-2023')")
old_year = __import__("re").compile(r"(?<![\d/.-])(?:19[5-9]\d|20[0-4]\d)(?!\d)" + r.UNIT_AFTER, __import__("re").I)
check(old_year.sub("[year]", "the 2022-2023 winter") == "the [year]-2023 winter"
      and not old_year.findall("the [year]-2023 winter")
      and old_year.sub("[year]", "(2000-4000 feet)") == "([year]-4000 feet)",
      "the year rule this replaces leaks '2023', its check passes it, and it scrubs a height (this check would fail "
      "without the fix)")
# Synthetic copies shaped like two real hard-wrapped discussions (PR 81's review: Riverton, Mar 2026; Grand Junction,
# Dec 2023) and a time before the word after "a.m.": the time sits on the line before the word, or ahead of it.
wrapped = ("Snow ends by evening. The sun crosses the equator for the first time on Friday 8:46am\n"
           "Mountain Time (the Vernal Equinox), and highs climb by Sunday.\n\n"
           "Today marks the Winter Solstice which\nofficially begins at 827 PM MST this evening. Lows near 10.\n\n"
           "At 2:21 a.m. MST the winter solstice occurs. Near the equinox the days\nlengthen fast.\n")
sw = r.scrub_batch2(wrapped)
check(all(t not in sw for t in ("8:46", "827", "2:21")) and sw.count("[solstice/equinox time removed]") == 3
      and "Snow ends by evening." in sw and "Lows near 10." in sw and "Near the equinox the days\nlengthen fast." in sw,
      "batch 2 scrub: a solstice or equinox time on the line before the word (hard-wrapped) or ahead of it after "
      "'a.m.' is removed with its sentence; the sentences around it, and a mention with no digit, stay")
old_re = __import__("re").compile(r"[^.\n]*\b(?:solstice|equinox)\b[^.\n]*", __import__("re").I)
check(all(t in old_re.sub(lambda m: "X" if __import__("re").search(r"\d", m.group(0)) else m.group(0), wrapped)
          for t in ("8:46", "827", "2:21")), "the one-line scrub this replaces keeps all three times (this check would "
      "fail without the fix)")

# ---------------------------------------------------------------- eligibility
SITES_UT = r.REGIONS["Utah"]


def asnow_day(cycle="06", drop=None):
    vals = {(s, a, b): 0.01 for s in sum(r.REGIONS.values(), []) for k in r.SNOW_MORNINGS for a, b in r.snowfall_periods(k)}
    if drop:
        vals.pop(drop)
    return {"cycles": {cycle}, "vals": vals}


check(r.snowfall_periods(1) == [(6, 12), (12, 18), (18, 24), (24, 30)] and r.snowfall_periods(3)[-1] == (72, 78),
      "packet snowfall: four 6 h periods per morning from the 06z run (12Z to 12Z), f006-f078")
e1 = [{"region": "Utah", "day": d, "season": r.season_of(d), "x_in": 0.6, "site_max": "CLN", "stratum": "storm"}
      for d in (dt.date(2025, 1, 10), dt.date(2025, 1, 20), dt.date(2024, 2, 25), dt.date(2024, 3, 2), dt.date(2024, 3, 8),
                dt.date(2025, 2, 1), dt.date(2025, 2, 10))]
asn = {e["day"]: asnow_day() for e in e1}
asn[dt.date(2025, 2, 1)] = asnow_day("00")
asn[dt.date(2025, 2, 10)] = asnow_day(drop=("CLN", 54, 60))
b1 = {"Utah": [dt.date(2025, 1, 16)], "Jackson": [dt.date(2025, 1, 10)]}
el, why = r.eligibility2(e1, asn, b1)
check([e["day"] for e in el] == [dt.date(2025, 1, 10), dt.date(2024, 3, 8)],
      "batch 2 eligibility keeps a day 6 days from the region's batch 1 pick (another region's pick does not count)")
check(why == {("Utah", "within 4 days of a batch 1 pick of the region"): 1, ("Utah", "packet dates D-2..D+7 hold Feb 29"): 2,
              ("Utah", "06z NBM snowfall not stored for mornings D+1..D+3"): 2},
      "batch 2 eligibility drops: a batch 1 pick 4 days away; Feb 29 in D-2..D+7 (Feb 25 and Mar 2 2024, not Mar 8); a "
      "00z snowfall run; a missing snowfall period")
check(r.feb29_in_packet(dt.date(2024, 3, 2)) and not r.feb29_in_packet(dt.date(2024, 3, 3))
      and r.feb29_in_packet(dt.date(2024, 2, 22)) and not r.feb29_in_packet(dt.date(2024, 2, 21)),
      "Feb 29 rule edges: D-2 = Feb 29 (Mar 2) and D+7 = Feb 29 (Feb 22) are out, one day further is in")

# ---------------------------------------------------------------- the draw
def fixture_elig(seed=7):
    rng = random.Random(seed)
    out = []
    for region in r.REGIONS:
        for season in r.SEASONS:
            for d in r.season_days(season):
                if season == "2023-24" and d < dt.date(2024, 2, 3):
                    continue
                if region == "Utah" and season == "2023-24" and d < dt.date(2024, 3, 18):
                    continue        # as the real list: Utah's batch 2 days in 2023-24 are Mar 18-31, 3 fit 5 days apart
                u = rng.random()
                st = "storm" if u < 0.45 else "light" if u < 0.65 else "dry"
                out.append({"region": region, "day": d, "season": season, "x_in": 0.3, "site_max": r.REGIONS[region][0],
                            "stratum": st})
    return out


EL = fixture_elig()
p1, short1 = r.pick_batch2(EL)
p2, _ = r.pick_batch2(EL)
check(p1 == p2 and r.pick_batch2(EL, seed=1)[0] != p1, "the draw is deterministic for seed 20261220 and the seed is used")
check(r.SEED2 == 20261220 and len(p1) == 60 and not short1, "60 replays, no shortfall")
for region in r.REGIONS:
    ps = [p for p in p1 if p["region"] == region]
    ds = sorted(p["day"] for p in ps)
    check(len(ps) == 20 and [sum(1 for p in ps if p["stratum"] == st) for st, _ in r.STRATA2] == [11, 6, 3],
          f"{region}: 20 replays, 11 storm / 6 light / 3 dry")
    check(all((b - a).days >= r.MIN_GAP for a, b in zip(ds, ds[1:])), f"{region}: every batch 2 pick 5+ days from the others")
    check(sum(1 for p in ps if p["season"] == "2023-24") >= r.FLOOR_N[region],
          f"{region}: at least {r.FLOOR_N[region]} of 20 from 2023-24")
check(r.FLOOR_N == {"Utah": 3, "Jackson": 4, "Colorado": 4} and r.FLOOR_MAX == 4,
      "floor per region: 4, or as many as fit 5 days apart (Utah 3; PLAN amended Dec 20 2026)")
check(r.max_spaced([dt.date(2024, 3, 18) + k * D1 for k in range(14)]) == 3
      and r.max_spaced([dt.date(2024, 3, 18) + k * D1 for k in range(16)]) == 4,
      "as many as fit 5 days apart: Mar 18-31 holds 3, Mar 18-Apr 2 holds 4")
check(all(p["set"] == r.SET2 for p in p1), "no surprise set: every pick is a batch 2 draw")
def floor_gap(seed, **k):
    """min over regions of (2023-24 picks - the region's floor): below 0 = a region missed its floor."""
    ps = r.pick_batch2(EL, seed=seed, **k)[0]
    return min(sum(1 for p in ps if p["region"] == g and p["season"] == "2023-24") - r.FLOOR_N[g] for g in r.REGIONS)


check(min(floor_gap(s, floor_n=0) for s in range(1, 13)) < 0 <= min(floor_gap(s) for s in range(1, 13)),
      "the 2023-24 floor bites: without it some draw holds under the floor (this check would fail without the rule)")
gaps_off = [floor_gap(s, guard=False) for s in range(1, 61)]
gaps_on = [floor_gap(s) for s in range(1, 61)]
check(min(gaps_off) < 0 <= min(gaps_on), f"the floor step refuses a day that strands the floor: Utah reaches 3 on all 60 "
      f"seeds (without the guard {sum(1 for g in gaps_off if g < 0)} of 60 miss it; this check would fail without it)")
el4 = EL + [{"region": "Utah", "day": dt.date(2024, 3, 13), "season": "2023-24", "x_in": 0.3, "site_max": "CLN",
             "stratum": "storm"}]
check(any("Utah: floor 3 from 2023-24, but this list fits 4" in x for x in r.pick_batch2(el4)[1]),
      "a list where 4 fit in Utah is reported (the floor is 4, or as many as fit; 3 is this list's number)")
ids = r.assign_ids2(p1)
check(sorted(i for i, _ in ids) == [f"B{n:02d}" for n in range(1, 61)]
      and [p["day"] for _, p in ids] != sorted(p["day"] for p in p1), "ids B01..B60, a seeded shuffle (not in date order)")
tmp = pathlib.Path(tempfile.mkdtemp())


class A:
    pass


a_ = A()
a_.out, a_.rd, a_.main = str(tmp / "nodraw"), str(tmp), str(HERE.parent)
check(raises(lambda: r.cmd_pick2(a_)), "pick2 refuses to draw without a committed batch 2 eligible list")

# ---------------------------------------------------------------- packet replay-v2
obs_cfg = json.loads((HERE / "obs.json").read_text())
cut = r.issue_utc(D)
qp = {D: {"cycle": "06", "vals": {("CLN", l): (1.0, 2.0, 3.0) for l in range(24, 169, 6)}}}
cp = {D: {"cycle": "07", "vals": {("CLN", l): 1.0 for l in range(11, 264, 6)}}}
asp = {D: {"cycles": {"06"}, "vals": {("CLN", a, b): 0.0254 for k in r.SNOW_MORNINGS for a, b in r.snowfall_periods(k)}}}


def pub(kind, day, cyc, lead):
    late = kind == "core" and cyc == "06" and lead == 78
    return cut + dt.timedelta(minutes=1) if late or (kind == "hrrr" and cyc == "12") else cut - dt.timedelta(minutes=1)


ctx = {"obs": obs_cfg, "qmd": qp, "core": cp, "asnow": asp, "models": {m: {"CLN": {}} for m in (r.IFS, r.GEM, r.GFS)},
       "refused": {}, "hrrr": lambda season, day: {}, "l0": lambda c: {}, "snotel": lambda t, d: {},
       "afd": lambda o, d: (r.issue_utc(D) - r.H, afd), "pub": pub}
real_mm = r.model_morning
r.model_morning = lambda m, series, day, lead: {"mm": 2.54, "approximate": False}
try:
    pick = {"day": D, "region": "Utah", "replay_id": "B07", "cases_excluded": [], "set": "batch2", "stratum": "storm"}
    md2, pj2 = r.build_packet(pick, ctx, v2=True)
    md1, pj1 = r.build_packet(pick, ctx)
finally:
    r.model_morning = real_mm
sn = pj2["nbm_snowfall"]["CLN"]
check(pj2["inputs"] == "replay-v2" and "## NBM snowfall" in md2 and len(sn) == 3 and sn[0]["six_hourly_in"] == [1.0] * 4
      and sn[2]["six_hourly_in"][3] is None and any("NBM snowfall period" in m for m in pj2["missing"]),
      "packet v2: NBM's own snowfall (06z run) for mornings D+1..D+3; a period whose file is not shown published "
      "before issue is left out and named")
check("the NBM's own snowfall" not in pj2["missing"] and "the NBM's own snowfall" in pj1["missing"]
      and pj1["inputs"] == "replay-v1" and "nbm_snowfall" not in pj1 and "## NBM snowfall" not in md1,
      "batch 1's packet is unchanged (replay-v1, no snowfall, names it missing)")
check("weekend" not in md2 and "weekend" in md1, "packet v2 runs the batch 2 AFD scrubs; batch 1's does not")
check(r.check_packet2(md2, pj2, D) == [] and ff.PACKET_BLOCK_KEY not in pj2 and not r.FORBIDDEN2.search(md2),
      "the forecaster's packet (md and json) holds no formula, range table, §8 or block")
check(r.check_packet2(md2 + "\nthe formula says 6\n", pj2, D) and r.check_packet2(md2, dict(pj2, x="F0 range table"), D)
      and r.check_packet2(md2, dict(pj2, **{ff.PACKET_BLOCK_KEY: {}}), D) and r.check_packet2(md1, pj1, D),
      "check_packet2 refuses the formula, its range table, the block, or a v1 packet")

# ---------------------------------------------------------------- formula rows from the frozen block
def blockrow(rid, site, lead, n, exact=True, off=0):
    return {"replay_id": rid, "site": site, "lead": lead, "clock": "05:00", "clock_status": "confirmed", "n_in": n,
            "n_exact": exact, "n_offset_h": off, "n_periods": 4 * lead if lead == 2 else 4, "w_in": 0.5, "w_offset_h": 0,
            "members_in": {"ifs": None, "gem": None, "gfs": None, "hrrr": None}}


pairs = [(p_, p_ * f, lead, i) for i, (p_, f) in enumerate([(x / 4, y) for x in range(1, 120) for y in (0.5, 1.0, 1.5)])
         for lead in (1, 2)]
table = json.loads(ff.dump(ff.range_table(pairs)))


def coef_set(name):
    return {"version": ff.SET_VERSION, "label": "formula-test", "set": name, "seasons": list(dict(ff.SETS)[name]),
            "rung": "F1", "coef": {"k": {s: {"1": 2.0, "2": 2.0} for s in ff.SITES}}, "range": table, "range_f0": table}


sets = {n: coef_set(n) for n, _ in ff.SETS}
fpicks = [{"replay_id": "B01", "season": "2024-25"}, {"replay_id": "B02", "season": "2023-24"}]
blocks = {"B01": {ff.PACKET_BLOCK_KEY: {"version": ff.PACKET_BLOCK_VERSION, "rows": [blockrow("B01", "CLN", 1, 3.0),
                                                                                     blockrow("B01", "CLN", 2, 4.0, False, 1)]}},
          "B02": {ff.PACKET_BLOCK_KEY: {"version": ff.PACKET_BLOCK_VERSION, "rows": [blockrow("B02", "CLN", 1, 1.0)]}}}
fr = r.formula_rows(blocks, sets, fpicks)
F = {c: i for i, c in enumerate(r.FORMULA_COLS)}
form = [x for x in fr if x[F["source"]] == r.FORMULA_SOURCE]
check(len(fr) == 6 and {x[F["set"]] for x in fr if x[0] == "B01"} == {"minus-2024-25"}
      and {x[F["set"]] for x in fr if x[0] == "B02"} == {"minus-2023-24"},
      "formula rows use the set lacking each replay's season (B01 2024-25, B02 2023-24)")
check(form[0][F["snow_ml"]] == "6.00" and [x[F["snow_ml"]] for x in fr if x[F["source"]] == r.F0_SOURCE][0] == "3.00"
      and form[1][F["snow_from"]] == "day 2" and form[1][F["snow_to"]] == "day 3" and form[1][F["nbm_pair"]] == "no",
      "source replay-formula (k x N) and replay-f0 (N with the range table); lead 2 = day 2..day 3; offset N is no pair")
check(raises(lambda: r.formula_rows(blocks, {n: s_ for n, s_ in sets.items() if n != "minus-2023-24"}, fpicks))
      and raises(lambda: r.formula_rows(blocks, dict(sets, **{"minus-2024-25": sets["all"]}), fpicks)),
      "formula rows refuse a missing set, and a set that saw the row's season")
ps_, off_, ex_ = ff.n_plan(dt.date(2025, 1, 10), 2, "04:00 MST")
check(len(ps_) == 8 and not ex_ and off_ == 1, "a lead-2 offset row (Alta 04:00 MST) uses eight periods and is not exact")

# ---------------------------------------------------------------- the scorer: fixtures
def P(rid, region, day, stratum="storm", season=None, in_sample="no", site=None):
    return {"replay_id": rid, "set": "batch2", "region": region, "issue_date": day.isoformat(), "day": day,
            "season": season or r.season_of(day), "stratum": stratum, "blend_p50_in": "0.6",
            "blend_site": site or r.REGIONS[region][0], "in_sample": in_sample, "cases_excluded": []}


def frow(rid, site, lead, ml, lo=None, hi=None, src=None, set_=None, pair="yes"):
    a_, b_ = r.ROW_MORNINGS[lead][0], r.ROW_MORNINGS[lead][-1]
    return {"replay_id": rid, "site": site, "snow_from": f"day {a_}", "snow_to": f"day {b_}", "snow_ml": str(ml),
            "snow_lo": "" if lo is None else str(lo), "snow_hi": "" if hi is None else str(hi), "source": src or "replay",
            "set": set_ or "", "nbm_pair": pair}


def brow(rid, site, day, v):
    return {"replay_id": rid, "site": site, "kind": "snow_morning", "date": day.isoformat(), "asnow_in": f"{v:.2f}"}


# ---------------------------------------------------------------- weights: a ten-row and a two-row replay of one cell
picks_w = [P("B01", "Colorado", dt.date(2025, 1, 10)), P("B02", "Colorado", dt.date(2025, 2, 10))]
shares_w = [{"region": "Colorado", "season": "all", "stratum": "storm", "eligible_days": "100"}]
w = r.replay_weights(picks_w, shares_w)
cl = r.storm_clusters(picks_w)
xs = [{"replay_id": "B01", "v": 1.0}] * 10 + [{"replay_id": "B02", "v": -1.0}] * 2
st_ = r.stat(xs, lambda x: x["v"], w, cl)
check(w == {"B01": 50.0, "B02": 50.0} and abs(st_["T"]) < 1e-12 and st_["rows"] == 12 and st_["replays"] == 2,
      "a ten-row and a two-row replay of one cell weigh the same (T = 0, not the row mean 0.67)")
w2 = r.replay_weights(picks_w + [P("B03", "Utah", dt.date(2025, 3, 10), "dry")],
                      shares_w + [{"region": "Utah", "season": "all", "stratum": "dry", "eligible_days": "30"}])
check(w2["B03"] == 30.0 and w2["B01"] == 50.0, "weight = the cell's eligible region-days over the replays drawn there")

# ---------------------------------------------------------------- clusters and the bootstrap
pc = [P("B01", "Utah", dt.date(2025, 1, 10)), P("B02", "Colorado", dt.date(2025, 1, 12)),
      P("B03", "Jackson", dt.date(2025, 1, 14)), P("B04", "Utah", dt.date(2025, 1, 17)),
      P("B05", "Jackson", dt.date(2025, 2, 1))]
clc = r.storm_clusters(pc)
check(clc["B01"] == clc["B02"] == clc["B03"] != clc["B04"] != clc["B05"],
      "replays two days apart in two regions are one cluster, chained (Jan 10, 12, 14); 3 days on starts another")
per = {"B01": [5.0], "B02": [-5.0], "B03": [0.0], "B04": [1.0], "B05": [-1.0]}
wc = {k: 1.0 for k in per}
apart = {k: i for i, k in enumerate(per)}
lo_t, hi_t = r.boot(per, wc, clc, n=2000)
lo_a, hi_a = r.boot(per, wc, apart, n=2000)
check(hi_a - lo_a > hi_t - lo_t, "the resample draws a cluster whole (B01 and B02 cancel inside theirs: a narrower "
      "interval than resampling them apart)")
rv = random.Random(3)
perv = {f"X{i}": [rv.uniform(-3, 3) for _ in range(rv.randint(1, 4))] for i in range(30)}
wv, clv = {k: rv.uniform(1, 5) for k in perv}, {k: i // 2 for i, k in enumerate(perv)}
check(r.boot(perv, wv, clv) == r.boot(perv, wv, clv) and r.boot(perv, wv, clv, seed=1) != r.boot(perv, wv, clv)
      and r.BOOT_N == 10000, "one seed, one interval: 10,000 resamples seeded 20261220 give the same interval each time")

# ---------------------------------------------------------------- union slices, T1, NBM pairs
pk = [P("B01", "Utah", dt.date(2025, 1, 10)), P("B02", "Jackson", dt.date(2025, 2, 10))]
res = {}
for m in range(1, 4):
    res[("Alta", dt.date(2025, 1, 10) + m * D1)] = 0.0
    for s_ in ("Jackson Hole", "Grand Targhee"):
        res[(s_, dt.date(2025, 2, 10) + m * D1)] = 2.0
base = ([brow("B01", "CLN", dt.date(2025, 1, 11), 1.0)]
        + [brow("B02", s_, dt.date(2025, 2, 10) + m * D1, 1.0) for s_ in ("JHRV", "GTFM") for m in (1, 2, 3)]
        + [brow("B01", "CLN", dt.date(2025, 1, 10) + m * D1, 1.0) for m in (2, 3)])
fc = [frow("B01", "CLN", 1, 10.0, 5, 15), frow("B01", "CLN", 2, 0.0, 0, 1),
      frow("B02", "JHRV", 1, 1.0, 0, 3), frow("B02", "GTFM", 1, 2.0, 0, 3), frow("B02", "JHRV", 2, 0, 0, 2)]
fo = [frow("B01", "CLN", 1, 3.5, 1, 6, r.FORMULA_SOURCE, "minus-2024-25"),
      frow("B01", "CLN", 2, 4.0, 1, 7, r.FORMULA_SOURCE, "minus-2024-25", pair="no"),
      frow("B02", "JHRV", 1, 1.0, 0, 3, r.FORMULA_SOURCE, "minus-2024-25"),
      frow("B02", "GTFM", 1, 2.5, 0, 4, r.FORMULA_SOURCE, "minus-2024-25"),
      frow("B02", "JHRV", 2, 1.0, 0, 3, r.FORMULA_SOURCE, "minus-2024-25"),
      frow("B01", "CLN", 1, 1.0, 0, 3, r.F0_SOURCE, "minus-2024-25")]
rows = r.assemble2(pk, fc, fo, base, res)
x11, x12, j21 = rows[("B01", "CLN", 1)], rows[("B01", "CLN", 2)], rows[("B02", "GTFM", 1)]
check(x11["obs"] == 0.0 and x11["nbm"] == 1.0 and x11[r.FC]["ml"] == 10.0 and x11[r.FORMULA]["ml"] == 3.5
      and x11[r.F0]["ml"] == 1.0 and j21["obs"] == 2.0 and rows[("B02", "JHRV", 2)]["obs"] == 4.0,
      "assemble2: report summed over the row's mornings, NBM from §7's baseline, three forecasts by (replay, site, lead)")
t1 = r.union_rows(rows, (r.FORMULA, r.NBM), 3.0)
check([x["key"] for x in t1] == [("B01", "CLN", 1), ("B02", "JHRV", 2)],
      "a row enters a union slice on any one number: formula 3.5 (report 0, NBM 1) and report 4 (both 1)")
check(r.union_rows(rows, (r.FORMULA, r.NBM), 3.0, sites=("GTFM",)) == [] and
      [x["key"] for x in r.union_rows(rows, (r.FORMULA, r.FC), 3.0)] == [("B01", "CLN", 1), ("B01", "CLN", 2),
                                                                         ("B02", "JHRV", 2)],
      "below the bar on every number: out of the slice (Targhee: report 2, formula 2.5, NBM 1); T2's slice needs no "
      "NBM pair (Alta lead 2 enters on the formula's 4\")")
check(x12["nbm"] == 2.0 and r.point(x12, r.NBM) is None and ("B01", "CLN", 2) not in [x["key"] for x in t1]
      and r.union_rows(rows, (r.FORMULA, r.NBM), 0.0, sites=("CLN",))[0]["key"] == ("B01", "CLN", 1),
      "a lead-2 offset row is no NBM pair, even where a baseline value exists (out of T1 at any bar)")
fc_moved = [dict(x, snow_ml="50.0", snow_lo="0", snow_hi="60") for x in fc]     # every forecaster number at 50"
rows_m = r.assemble2(pk, fc_moved, fo, base, res)
check([x["key"] for x in r.union_rows(rows_m, (r.FORMULA, r.NBM), 3.0)] == [x["key"] for x in t1]
      and r.union_rows(rows, (r.FC, r.NBM), 3.0) != r.union_rows(rows_m, (r.FC, r.NBM), 3.0),
      "T1's slice ignores the forecaster's number (moving every one to 50\" changes a forecaster slice, not T1's)")
check(abs(r.pair_d(x11, r.FORMULA, r.NBM) - 2.5) < 1e-12 and r.pair_d(rows[("B02", "JHRV", 1)], r.FORMULA, r.NBM) == 0,
      "d = A's absolute error minus B's, inches; a tie is 0")
check(raises(lambda: r.assemble2(pk, fc, fo + [frow("B02", "GTFM", 2, 1, 0, 2, r.FORMULA_SOURCE, "minus-2023-24")], base, res))
      and raises(lambda: r.assemble2(pk, fc, [dict(fo[0], set="all")], base, res))
      and not raises(lambda: r.assemble2(pk, fc, fo, base, res)),
      "a formula row made with a set that saw its own season (minus-2023-24 or all for a 2024-25 replay) is refused")
check(raises(lambda: r.assemble2(pk, fc + [frow("R05", "CLN", 1, 1, 0, 2)], fo, base, res))
      and raises(lambda: r.assemble2(pk + [dict(P("R01", "Utah", dt.date(2025, 3, 1)), set="main")], fc, fo, base, res))
      and raises(lambda: r.assemble2(pk, fc + [fc[0]], fo, base, res)),
      "no batch 1 row or pick is pooled in; a duplicate row is refused")
check(rows[("B01", "CLN", 2)][r.FC]["ml"] == 0.0 and r.assemble2(pk, [dict(fc[0], snow_lo="")], [], base, res)[
      ("B01", "CLN", 1)][r.FC] is None, "a forecaster row with no explicit range is not counted (§7)")

# ---------------------------------------------------------------- leak form
lk = r.read_leak2([{"replay_id": "B01", "season_guess": "2024-25", "recall": "character", "snow_guess_in": "3"},
                   {"replay_id": "B02", "season_guess": "", "recall": "", "snow_guess_in": "5"}], pk)
check(lk["B01"] == {"joined": True, "recognized": True, "season_named": True, "guess": 3.0}
      and lk["B02"]["joined"] is False and lk["B02"]["recognized"] is None and lk["B02"]["guess"] is None,
      "leak form: character from memory = recognized; season_named logged; a form with no recall answer is not joined")
check(r.read_leak2([{"replay_id": "B01", "season_guess": "2023-24", "recall": "nothing"}], pk)["B01"]["recognized"] is False
      and r.read_leak2([{"replay_id": "B01", "season_guess": "2024-25", "recall": "nothing"}], pk)["B01"]["season_named"]
      and raises(lambda: r.read_leak2([{"replay_id": "B01", "recall": "maybe"}], pk)),
      "recognized decides on recall only (naming the season is not recognizing); an unknown recall answer is refused")
ll = "\n".join(r.leak_lines(pk, rows, lk, res))
check("(B02): not joined" in ll and "B01" not in ll.split("joined")[1], "an unfilled leak form prints \"not joined\"")
ll0 = "\n".join(r.leak_lines(pk, rows, r.read_leak2([], pk), {}))
check("leak session not computed; forecaster not computed" in ll0, "no computable guess: \"not computed\", side by side")
check("leak session 0 of 1; forecaster 0 of 2" in ll, "guess shares side by side: B01 guess 3 and forecaster 10+0 "
      "against a 0\" report (B02's form not joined; Jackson's three mornings 6\" against forecaster 1+0)")

# ---------------------------------------------------------------- the result rules
def S(T, lo, hi, n=30, c=25):
    return {"T": T, "lo": lo, "hi": hi, "rows": n, "replays": n, "clusters": c}


good = dict(t1=S(-1.0, -1.8, -0.3), t2=S(-0.2, -0.9, 0.4), t1_6=S(-1.5, -3, 0.1), t2_6=S(0.1, -0.8, 1.2), season_ok=True)
check(r.result_label(**good, sens=S(-0.1, -1, 1))[0] == 1, "result 1: T1 wholly below 0, T2 not wholly above, 6\"+ "
      "holds, season check passes, sensitivity T2 not above 0")
check(r.result_label(**dict(good, season_ok=False), sens=S(-0.1, -1, 1))[0] == 3
      and r.result_label(**dict(good, t2=S(0.8, 0.1, 1.5)), sens=S(-0.1, -1, 1))[0] == 3
      and r.result_label(**dict(good, t1_6=S(0.2, -1, 1)), sens=S(-0.1, -1, 1))[0] == 3
      and r.result_label(**good, sens=S(0.3, -1, 1))[0] == 3,
      "no result 1 when the season check fails, T2 is wholly above 0, T1's 6\"+ estimate is not below 0, or the "
      "sensitivity T2 (20+ clusters) is above 0")
n_, words = r.result_label(**good, sens="not separable")
check(n_ == 1 and "not separable" in words and "PENDING" in r.result_label(**good, sens="pending")[1],
      "under 20 clusters the sensitivity prints \"not separable\" and result 1 says so; unfilled forms: pending")
check(r.result_label(**dict(good, t1=S(0.1, -0.4, 0.6)), sens="pending")[0] == 2
      and r.result_label(**dict(good, t1=S(0.1, -0.6, 0.6)), sens="pending")[0] == 3
      and r.result_label(**dict(good, t1=S(0.6, 0.2, 1.0)), sens="pending")[0] == 2,
      "result 2: T1's interval holds 0 or lies above it and lies wholly above -0.5\"; else not decided")
bys = {s: [{"replay_id": f"{s}-{i}", "v": -1.0} for i in range(10)] for s in r.SEASONS}
wb = {x["replay_id"]: 1.0 for v in bys.values() for x in v}
clb = {k: i for i, k in enumerate(wb)}
ok_, _ = r.season_rule(bys, lambda x: x["v"], wb, clb)
ok9, _ = r.season_rule(dict(bys, **{"2023-24": bys["2023-24"][:9]}), lambda x: x["v"], wb, clb)
okp, _ = r.season_rule(dict(bys, **{"2024-25": [dict(x, v=0.5) for x in bys["2024-25"]]}), lambda x: x["v"], wb, clb)
clu = dict(clb, **{f"2025-26-{i}": 99 if i < 8 else 100 for i in range(10)})
ok2c, _ = r.season_rule(bys, lambda x: x["v"], wb, clu)
check(ok_ and not ok9 and not okp and not ok2c, "season check: every season needs 10+ rows from 3+ clusters and none "
      "above 0")

# ---------------------------------------------------------------- rules near a verdict (PR 81 review: mutations no check caught)
def boot_ref(per, w, cl, seed, n):
    cells = {}
    for k, v in per.items():
        a, b = cells.get(cl[k], (0.0, 0.0))
        cells[cl[k]] = (a + w[k] * sum(v) / len(v), b + w[k])
    keys, rng, vals = sorted(cells), random.Random(seed), []
    for _ in range(n):
        pick = [cells[keys[rng.randrange(len(keys))]] for _ in keys]
        vals.append(sum(a for a, _ in pick) / sum(b for _, b in pick))
    return sorted(vals)


ref = boot_ref(perv, wv, clv, r.SEED2, 2000)
lo_b, hi_b = r.boot(perv, wv, clv, n=2000)
check(r.BOOT_TAIL == 0.05 and abs(lo_b - ref[99]) < 1e-12 and abs(hi_b - ref[1899]) < 1e-12,
      "the interval is 90%: the 5th and 95th percentiles, nearest rank (100th and 1900th of 2,000 resamples)")
check(r.too_narrow(S(0.75, 0.6, 0.79)) and not r.too_narrow(S(0.70, 0.55, 0.82)) and not r.too_narrow(S(0.7, None, None)),
      "too narrow = the coverage interval wholly below 80%, read on the interval's upper end, not the estimate")
ks = r.sens_keep({"B01": {"recognized": False}, "B02": {"recognized": True}, "B03": {"recognized": None}})
check(ks({"replay_id": "B01", "in_sample": False}) and not ks({"replay_id": "B01", "in_sample": True})
      and not ks({"replay_id": "B02", "in_sample": False}) and not ks({"replay_id": "B03", "in_sample": False}),
      "the sensitivity rows leave out recognized replays, in_sample replays and unjoined forms")
xm = lambda f: {r.FC: {"ml": f}, r.FORMULA: None, "nbm": 10.0}  # noqa: E731
check(r.moved_off_nbm(xm(9.5), "under") and not r.moved_off_nbm(xm(9.6), "under")
      and r.moved_off_nbm(xm(10.5), "over") and not r.moved_off_nbm(xm(10.4), "over") and r.HALF_INCH == 0.5,
      "cut (c): the forecaster 0.5\"+ under or over NBM (9.5 and 10.5 against 10 are in; 9.6 and 10.4 are not)")
check(not r.within20(10.0, 8.2) and r.within20(8.2, 10.0),
      "within 20% is of the report: a guess of 10 against 8.2 is out (it would be in on the guess's base)")
check(r.season_norm("2024-2025") == r.season_norm("2024/25") == r.season_norm("winter 2024-25") == r.season_norm("24-25")
      == "2024-25" and r.season_norm("") == r.season_norm("unknown") == ""
      and raises(lambda: r.season_norm("winter 2025")) and raises(lambda: r.season_norm("2024-26")),
      "season_guess is normalised (2024-2025, 2024/25, winter 2024-25 name 2024-25); a single year is refused")
check(r.read_leak2([{"replay_id": "B01", "season_guess": "2024-2025", "recall": "nothing"}], pk)["B01"]["season_named"],
      "a guess written 2024-2025 counts as naming 2024-25")

# ---------------------------------------------------------------- score2 end to end (synthetic files)
def wcsv(path, rows_):
    with open(path, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows_[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows_)


pf = tmp / "picks.csv"
with open(pf, "w", newline="") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(r.PICK_COLS)
    for p in pk:
        wr.writerow([p["replay_id"], "batch2", p["region"], p["issue_date"], p["season"], p["stratum"], "0.60",
                     p["blend_site"], "06", "07", "no", "", ""])
rf = tmp / "resort_record.csv"
wcsv(rf, [{"resort": k[0], "date": k[1].isoformat(), "snow_in": v, "status": "reported"} for k, v in res.items()])
wcsv(tmp / "rows.csv", fc)
wcsv(tmp / "formula.csv", fo)
wcsv(tmp / "base.csv", base)
wcsv(tmp / "shares.csv", [{"region": g, "season": "all", "stratum": "storm", "eligible_days": "100"} for g in r.REGIONS])
wcsv(tmp / "leak.csv", [{"replay_id": "B01", "season_guess": "", "recall": "nothing", "snow_guess_in": "1"}])
argv = ["score2", "--rows", str(tmp / "rows.csv"), "--formula", str(tmp / "formula.csv"), "--picks", str(pf),
        "--baseline", str(tmp / "base.csv"), "--shares", str(tmp / "shares.csv"), "--main", str(HERE.parent),
        "--resort", str(rf), "--leak", str(tmp / "leak.csv"), "--private", str(tmp / "priv.csv"),
        "--public", str(tmp / "pub.csv"), "--summary", str(tmp / "sum.md")]
with contextlib.redirect_stdout(io.StringIO()):
    r.main(argv)
sm = (tmp / "sum.md").read_text()
pub_ = list(csv.DictReader(open(tmp / "pub.csv")))
check("**T1**" in sm and "**Result " in sm and "supports taking" not in sm and "Sensitivity" in sm and "PENDING" in sm and "not joined" in sm
      and "Beside: Winter Park, Snowmass, Copper" in sm and "Cut (c)" in sm, "score2 writes the summary: T1, T2, a "
      "result label, cuts, the sensitivity table (pending while a form is not joined), the leak lines")
check(len(pub_) == 6 and set(pub_[0]) == set(r.PUBLIC2_COLS) and not any("." in v for x in pub_ for v in x.values()
                                                                        if v not in ("",)),
      "public rows carry no amount (no decimal anywhere)")
check(not any(k in c for c in r.PUBLIC2_COLS for k in ("hit", "closer", "union")), "nor any flag built from the reported amount")
check("T is weighted to batch 2's eligible days" in sm and "2023-24 counts for the season check: no" in sm
      and "every Alta and Grand Targhee lead-2 row" in sm,
      "the summary says T is weighted to batch 2's eligible days, whether 2023-24 counts, and which rows cut (b) cannot hold")
wcsv(tmp / "leak.csv", [{"replay_id": rid, "season_guess": "", "recall": "nothing", "snow_guess_in": "1"}
                        for rid in ("B01", "B02")])
with contextlib.redirect_stdout(io.StringIO()):
    r.main(argv)
sens_part = (tmp / "sum.md").read_text().split("## Sensitivity")[1].split("## Leak check")[0]
check("PENDING" not in sens_part and "cut (a) interval score, formula against forecaster" in sens_part
      and "cut (a) interval score, F0 against forecaster" in sens_part and "cut (c) 0.5\"+ under NBM" in sens_part
      and "cut (c) 0.5\"+ over NBM" in sens_part,
      "every form joined: the sensitivity table re-reads T2, coverage, cut (a)'s paired interval scores (formula and F0) "
      "and cut (c) under and over")
check(raises(lambda: r.main([x if x != str(tmp / "priv.csv") else str(HERE / "p2.csv") for x in argv]))
      and not (HERE / "p2.csv").exists(), "score2 refuses a private path inside the repo")
print("all checks passed")
