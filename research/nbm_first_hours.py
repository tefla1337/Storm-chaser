#!/usr/bin/env python3
"""Do NBM's first hours hold too little snow, and does that pull the evening's number for tomorrow down? Rules: research/PLAN.md section 101. One-off.

Usage:
    nbm_first_hours.py counts OLD NEW              runs, hours and blanks held; no amount
    nbm_first_hours.py score OLD NEW --reviewed    tests 1 and 2, forecast against forecast -> NEW/first-result.md
    nbm_first_hours.py reports NEW --reviewed      beside this fall's reports in live/reported.csv, a description -> NEW/reports-result.md

OLD holds research-data's blend/asnow and blend/asnow1h (the replaced NBM, four winters). NEW holds this fall's pull by pipeline/blend_archive_fetch.py, product asnow1h:
the 00, 06, 12 and 18z runs to hour 30, and hour 1 of the 20 runs between them. Needs numpy, pandas. No key. Nothing here touches a live forecast.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "research"), str(ROOT / "pipeline")]
import hrrr_first_hours as hf  # noqa: E402

COLORADO = ("STORM", "CABTP", "SCEC2", "CO070", "SMASS")
PLACES = {"Colorado, the five": COLORADO, "Steamboat": ("STORM",), "Winter Park (Berthoud Pass)": ("CABTP",), "A-Basin (the tunnel)": ("SCEC2",),
          "Copper (Vail Pass)": ("CO070",), "Snowmass": ("SMASS",), "Alta": ("CLN",), "Jackson": ("JHRV",)}
RESORTS = {"R-STEAMBOAT": "steamboat-summit", "R-WINTERPARK": "winterpark", "R-ABASIN": "arapahoebasin", "R-COPPER": "copper", "R-SNOWMASS": "snowmass"}
WINTERS = ("2022-23", "2023-24", "2024-25", "2025-26")
FALL = pd.Timestamp("2026-10-01"), pd.Timestamp("2026-12-29")
M_IN = 39.3701
REDRAWS, SEED = 2000, 101
H = pd.Timedelta(hours=1)


# ---------- reading ----------
def table(files, codes, hours):
    """(runs, snow [run, site, hour 1 to hours], inches) from the fetcher's csv files, one-hour periods only. A run and hour not stored is blank."""
    parts = []
    for f in files:
        d = pd.read_csv(f, dtype={"cycle_utc": str})
        parts.append(d[(d.period_h == 1) & (d.lead_end_h <= hours) & d.site.isin(codes)])
    d = pd.concat(parts)
    if set(d.units) != {"m"}:
        raise ValueError(f"units {set(d.units)}")
    d["run"] = pd.to_datetime(d.run_date) + pd.to_timedelta(d.cycle_utc.astype(int), unit="h")
    if d.duplicated(["run", "site", "lead_end_h"]).any():
        raise ValueError("a run's hour is stored twice")
    runs = pd.DatetimeIndex(sorted(d.run.unique()))
    out = np.full((len(runs), len(codes), hours), np.nan)
    out[runs.get_indexer(d.run), d.site.map({c: i for i, c in enumerate(codes)}), d.lead_end_h - 1] = d.asnow * M_IN
    return runs, out


def old_winter(old, w, codes):
    return table([old / "blend" / "asnow" / f"{w}.csv", *(old / "blend" / "asnow1h" / f"{c}z" / f"{w}.csv" for c in ("00", "12", "18"))], codes, 24)


def fall_files(new, chain):
    return sorted(p for p in new.glob("*/blend/asnow1h/*z/*.csv") if p.stem.count("-") == 1 and p.parts[-5].startswith("chain") == chain)


# ---------- test 1 ----------
def by_lead_days(runs, snow, days):
    """[day, lead 1 to 24, site]: the day's snow (08z to 08z) that fell in hours forecast at that lead by the four long runs; a day short of any hour is blank."""
    x = hf.by_lead(snow[:, :, :24], list(runs), days)
    whole = np.isfinite(x).sum((1, 2)) == 4 * 24
    return np.where(whole[:, None], np.nansum(x, 1), np.nan)


def starts(eras, sites):
    """{what: (value, low, high)} at those site columns. eras: [(days, x [day, lead, site])], blocks redrawn within each."""
    rng, sums = np.random.default_rng(SEED), []
    for days, x in eras:
        use = np.isfinite(x[:, 0])
        v = np.where(use[:, None], x, 0)[:, :, sites].sum(2)
        sums.append(hf.in_blocks(v, hf.blocks(days)))

    def read(t):
        return {"start": t[..., :6].sum(-1) / t[..., 6:12].sum(-1), "later": t[..., 12:18].sum(-1) / t[..., 6:12].sum(-1), "curve": hf.curve(t)}
    whole, many = read(sum(v.sum(0) for v in sums)), read(hf.redraw(sums, rng))
    return {k: (whole[k], *hf.ends(many[k])) for k in whole}


def label_start(v, low, high):
    return "Dry start" if v <= .85 and high < .95 else "Wet start" if v >= 1.15 and low > 1.05 else "Neither" if low > .85 and high < 1.15 else "Unclear"


# ---------- test 2 ----------
ENOUGH = 85                                                     # whole days of the fall's 90, or nothing is read
WAYS = ("whole morning run", "12z run", "by the 18z run", "evening page", "late page", "all first hours", "evening page, mended")


def tomorrow(runs, snow, cruns, first, days):
    """[day, way, site] the 24 hours from 12z of the day to 12z of the next, as each way would have had them. runs: the long ones, to hour 30; first [run, site] hour 1 of the runs between."""
    at, one = {t: i for i, t in enumerate(runs)}, {t: first[i] for i, t in enumerate(cruns)}
    one.update({t: snow[i, :, 0] for t, i in at.items()})
    blank = np.full(snow.shape[1], np.nan)

    def part(run, a, b):                                       # hours a+1 to b of a run
        return snow[at[run], :, a:b].sum(1) if run in at else blank

    def chain(t0, n):                                          # n hours from t0, each from the run that began as the hour did
        return sum(one.get(t0 + k * H, blank) for k in range(n))
    out = []
    for d in days:
        r6, r12, r18, r24, r30 = (d + k * H for k in (6, 12, 18, 24, 30))
        out.append([part(r6, 6, 30), part(r12, 0, 24), part(r12, 0, 6) + part(r18, 0, 18), chain(r12, 12) + part(r24, 0, 12), chain(r12, 18) + part(r30, 0, 6),
                    chain(r12, 24), part(r6, 6, 12) + part(r12, 6, 12) + part(r18, 6, 12) + part(r24, 6, 12)])
    out = np.array(out)
    return np.where(np.isfinite(out).all(1, keepdims=True), out, np.nan)


def without_biggest(days, v):
    """[day] False in the ten-day block with the most of v [day]."""
    b = hf.blocks(days)
    return b != np.argmax(hf.in_blocks(v, b))


def against(days, w, sites, over=0):
    """[way] (total over the way `over`'s, low, high); 0 is the whole morning run."""
    v = np.nan_to_num(w)[:, :, sites].sum(2)
    b = hf.in_blocks(v, hf.blocks(days))
    whole, many = b.sum(0), hf.redraw([b], np.random.default_rng(SEED))
    return whole / whole[over], *hf.ends(many / many[:, over:over + 1])


def label_evening(v, low, high):
    return "Pulled down" if v <= .9 and high < 1 else "Pushed up" if v >= 1.1 and low > 1 else "Neither" if low > .9 and high < 1.1 else "Unclear"


def from_first_hours(v, low, high):
    """The evening page over the mended one: do the first hours themselves carry the move?"""
    return "the first hours carry it" if (v <= .95 and high < 1) or (v >= 1.05 and low > 1) else "not shown to come from the first hours"


# ---------- beside the reports ----------
def closer(miss_a, miss_b, blocks):
    """Percent smaller b's average miss is than a's, with its range. Blanks are left out of both."""
    ok = np.isfinite(miss_a) & np.isfinite(miss_b)
    b = hf.in_blocks(np.stack([np.where(ok, m, 0).sum(1) for m in (miss_a, miss_b)], 1), blocks)
    t, many = b.sum(0), hf.redraw([b], np.random.default_rng(SEED))
    return (1 - t[1] / t[0]) * 100, *hf.ends((1 - many[:, 1] / many[:, 0]) * 100), int(ok.sum())


# ---------- pages ----------
def fall(new, codes):
    runs, snow = table(fall_files(new, False), codes, 30)
    cruns, first = table(fall_files(new, True), codes, 1)
    return runs, snow, cruns, first[:, :, 0]


def fall_days(last=FALL[1]):
    return pd.date_range(FALL[0], last)


def cell(t, i=None):
    v, a, b = (x if i is None else x[i] for x in t)
    return f"{v:.2f} ({a:.2f} to {b:.2f})"


def evening_over_mended(days, w, sites):
    r = against(days, w, sites, over=6)
    return cell(r, 3), from_first_hours(*(v[3] for v in r))


def counts(old, new):
    codes = sorted({c for p in PLACES.values() for c in p})
    for w in WINTERS:
        runs, s = old_winter(old, w, codes)
        days = pd.date_range(runs[0].normalize(), runs[-1].normalize())
        x = by_lead_days(runs, s, days)
        print(w, len(runs), "runs, blank share", round(float(np.isnan(s).mean()), 4), "whole days", int(np.isfinite(x[:, 0, 0]).sum()), "of", len(days))
    runs, s, cruns, first = fall(new, codes)
    w = tomorrow(runs, s, cruns, first, fall_days())
    x = by_lead_days(runs, s, fall_days())
    print("fall", len(runs), "long runs, blank share", round(float(np.isnan(s).mean()), 4), "and", len(cruns), "between, blank", round(float(np.isnan(first).mean()), 4),
          "whole days, test 1:", int(np.isfinite(x[:, 0, 0]).sum()), "test 2:", int(np.isfinite(w[:, 0, 0]).sum()), "of", len(fall_days()))


def score(old, new):
    codes = sorted({c for p in PLACES.values() for c in p})
    eras = {}
    winters = []
    for w in WINTERS:
        runs, s = old_winter(old, w, codes)
        days = pd.date_range(runs[0].normalize(), runs[-1].normalize())
        winters.append((days, by_lead_days(runs, s, days)))
        eras[w] = [winters[-1]]
    runs, s, cruns, first = fall(new, codes)
    days = fall_days()
    x = by_lead_days(runs, s, days)
    new5 = days >= pd.Timestamp("2026-11-04")
    main = {"This fall (version 5)": [(days, x)], "Four winters (version 4)": winters}
    side = {"Fall, version 5.0, to Nov 3": [(days[~new5], x[~new5])], "Fall, version 5.1": [(days[new5], x[new5])], **eras}
    out = ["# Test 1: hours 1 to 6 over the run before's hours 7 to 12, the same hours of weather", "", "| | Place | Start | Reading | Hours 13 to 18 over 7 to 12 |", "|---|---|---|---|---|"]
    for k, e in {**main, **side}.items():
        for p, cs in PLACES.items():
            if k in side and p != "Colorado, the five":
                continue
            r = starts(e, [codes.index(c) for c in cs])
            out.append(f"| {k} | {p} | {cell(r['start'])} | {label_start(*r['start'])} | {cell(r['later'])} |")
    out += ["", "Hour by hour, Colorado, over the same clock hours six hours further out", "", "| Hour | " + " | ".join(main) + " |", "|---|---|---|"]
    five = [codes.index(c) for c in COLORADO]
    cs = [starts(e, five)["curve"] for e in main.values()]
    out += [f"| {h + 1} | " + " | ".join(cell(c, h) for c in cs) + " |" for h in range(18)]
    w = tomorrow(runs, s, cruns, first, days)
    held = int(np.isfinite(x[:, 0, 0]).sum()), int(np.isfinite(w[:, 0, 0]).sum())
    if min(held) < ENOUGH:
        sys.exit(f"whole days held: test 1 {held[0]}, test 2 {held[1]}; {ENOUGH} needed")
    keep = without_biggest(days, np.nansum(x[:, 6:12][:, :, five], (1, 2)))
    r = starts([(days, np.where(keep[:, None, None], x, np.nan))], five)
    out += ["", f"This fall, Colorado, without its snowiest ten days (whole days held: {held[0]} of {len(days)}): {cell(r['start'])}, {label_start(*r['start'])}."]
    out += ["", "# Test 2: tomorrow's 24 hours, each way over the morning run's hours 7 to 30, this fall", "", "| Place | " + " | ".join(WAYS[1:]) + " | Reading, evening page | Evening page over mended |", "|" + "---|" * (len(WAYS) + 2)]
    for p, c in PLACES.items():
        r = against(days, w, [codes.index(k) for k in c])
        out.append(f"| {p} | " + " | ".join(cell(r, i) for i in range(1, len(WAYS))) + f" | {label_evening(*(v[3] for v in r))} | {(m := evening_over_mended(days, w, [codes.index(k) for k in c]))[0]}, {m[1]} |")
    keep = without_biggest(days, np.nansum(w[:, 0][:, five], 1))
    b = np.where(keep[:, None, None], w, np.nan)
    r, m = against(days, b, five), evening_over_mended(days, b, five)
    out += ["", f"Colorado without its snowiest ten days: evening page {cell(r, 3)}, {label_evening(*(v[3] for v in r))}; over mended {m[0]}, {m[1]}."]
    wet = np.nan_to_num(w)[:, 0][:, five]
    out += ["", f"Colorado: {int(np.isfinite(w[:, 0, 0]).sum())} whole days, {int((wet.sum(1) >= 5).sum())} with an inch a mountain or more in the morning run, {wet.sum() / 5:.1f} inches a mountain in all."]
    (new / "first-result.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def reports(new):
    import score_forecasts as sf
    if not (new / "first-result.md").exists():
        sys.exit("tests 1 and 2 are read first")
    codes = list(RESORTS)
    runs, s, cruns, first = fall(new, codes)
    days = pd.date_range("2026-11-01", FALL[1] - pd.Timedelta(days=1))
    w = tomorrow(runs, s, cruns, first, days)                  # a day's 24 hours end at 12z, 5 am MST, the next morning: that morning's report
    got = sf.load_reported(ROOT)
    truth = np.full((len(days), len(codes)), np.nan)
    for j, r in enumerate(RESORTS.values()):
        for i, d in enumerate(days):
            v = got.get((r, (d + pd.Timedelta(days=1)).date().isoformat()))
            if v and v["snow"] is not None and v["kind"] in ("reported", "history"):
                truth[i, j] = v["snow"]
    k = {n: WAYS.index(n) for n in ("whole morning run", "12z run", "evening page", "evening page, mended")}
    wet = (np.nanmax(np.nan_to_num(w[:, list(k.values())]), 1) >= 1) | (np.nan_to_num(truth) >= 1)
    truth = np.where(wet & np.isfinite(w[:, 0]), truth, np.nan)
    out = ["# Beside the resorts' reports, this fall (a description)", "", f"{int(np.isfinite(truth).sum())} resort mornings with an inch or more in a run or on the report.", "", "| Way | Its total over the reports' | Average miss | Closer than the evening page |", "|---|---|---|---|"]
    miss = {n: np.abs(w[:, i] - truth) for n, i in k.items()}
    for n, i in k.items():
        g = closer(miss["evening page"], miss[n], hf.blocks(days))
        ok = np.isfinite(truth)
        out.append(f"| {n} | {w[:, i][ok].sum() / truth[ok].sum():.2f} | {np.nanmean(miss[n]):.2f}\" | {g[0]:.1f}% ({g[1]:.1f} to {g[2]:.1f}) |")
    (new / "reports-result.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def main():
    what, *rest = [a for a in sys.argv[1:] if a != "--reviewed"]
    if what != "counts" and "--reviewed" not in sys.argv:
        sys.exit("rules and code first: --reviewed once another model has read them")
    {"counts": counts, "score": score, "reports": reports}[what](*map(pathlib.Path, rest))


if __name__ == "__main__":
    main()
