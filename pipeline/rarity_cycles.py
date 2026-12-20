#!/usr/bin/env python3
"""Resort-snow cycle rarity table (pipeline/RARITY.md §5, details fixed Dec 20 2026 in "Fixed before the first run"
and "Changed after the first run").

Reads the private resort daily-snow files (columns resort, date, snow_in, estimated) and writes only per-resort
aggregates: never a daily row or any cycle's dates. Each published cut and season median is one cycle's total
(a median over an even number of seasons is the mean of two), with no date or other detail; on a small set the
very-rare cut is often the resort's largest cycle on record. Resort names are the one file value published.
Standard library only; runs on native Windows Python (pathlib, utf-8 with or without a BOM, no shell calls).

  python pipeline/rarity_cycles.py --check --inputs private/resort_daily_snow.csv private/resort_daily_snow_wy_ut.csv
  python pipeline/rarity_cycles.py --inputs private/resort_daily_snow.csv private/resort_daily_snow_wy_ut.csv --out rarity_out

--check prints a schema summary (aggregates only). The default run prints the unreadable-date and `estimated`
category counts to stdout, stops (nonzero, nothing written) when a file has no report morning, and otherwise
writes resort_cycles.md and resort_cycles.json to --out, which may not sit inside any directory named "private".
Length check: if any resort's median length of rare cycles (all seasons) exceeds LENGTH_MAX days, the md opens with
"Length check failed: not for publishing (RARITY.md §5)" naming the resorts, and the run exits 3 after writing.
--today YYYY-MM-DD sets the run date (tests).
rank(total, cycles) and label(total, cycles) are for the scan to use later; nothing calls them yet.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import statistics
import sys
from collections import Counter, defaultdict

COLUMNS = ("resort", "date", "snow_in", "estimated")
ACTIVE_MIN = 3.0          # inches: a storm (active) morning; = score_forecasts.SLICE_WET (Aybars, Dec 20)
RANK_MIN = 6.0            # inches: smallest cycle total in the ranked set
DRY_TO_CLOSE = 3          # dry (under 3.0") mornings since the last active day that close a cycle
LENGTH_MAX = 10           # days: largest median length of rare cycles (all seasons) a publishable table allows
LENGTH_FAIL_EXIT = 3      # exit code when the length check fails (files still written)
WINDOW = ((11, 15), (4, 15))   # first active day Nov 15 – Apr 15 inclusive
TIERS = (("notable", 75), ("rare", 90), ("very rare", 97))
EXCLUDE_SEASON = 2025     # "without 2025–26"
FLAG_DAYS = 3             # calendar days before the first and after the last active day read for the flag
PLAIN = re.compile(r"^(\d+(\.\d*)?|\.\d+)$")
DATE_LIKE = re.compile(r"\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}")
ACTIVE, DRY, GAP = "active", "dry", "gap"
DASH = "\u2013"


# ---------- reading ----------

def snow_value(raw):
    """Inches from a snow_in cell: a plain non-negative number, or T/trace = 0. None when blank or unreadable."""
    s = (raw or "").strip()
    if s.lower() in ("t", "trace"):
        return 0.0
    return float(s) if PLAIN.match(s) else None


def parse_date(raw):
    try:
        return dt.date.fromisoformat((raw or "").strip())
    except ValueError:
        return None


def read_rows(paths):
    """(rows, header per file name). rows: list of dicts with the four columns, header names trimmed."""
    rows, headers = [], {}
    for p in paths:
        p = pathlib.Path(p)
        with p.open("r", encoding="utf-8-sig", newline="") as fh:
            rd = csv.reader(fh)
            head = [h.strip() for h in next(rd, [])]
            headers[p.name] = head
            missing = [c for c in COLUMNS if c not in head]
            if missing:   # header cells are not echoed: a headerless file's first row is data (PR 77 review)
                unknown = sum(h not in COLUMNS for h in head)
                raise SystemExit(f"{p.name}: missing column(s) {', '.join(missing)}; expected "
                                 f"{', '.join(COLUMNS)}; {unknown} other column(s) found")
            idx = {c: head.index(c) for c in COLUMNS}
            bad_resort = 0
            for rec in rd:
                if not any(x.strip() for x in rec):
                    continue
                row = {c: (rec[i] if i < len(rec) else "") for c, i in idx.items()}
                bad_resort += bool(DATE_LIKE.search(row["resort"]))
                rows.append(row)
            if bad_resort:   # a date in resort would become a heading or JSON key; never echo it
                raise SystemExit(f"{p.name}: {bad_resort} row(s) with a date-like resort name; columns misplaced?")
    return rows, headers


def row_key(r):
    """What makes two rows for one resort and date identical: the trimmed estimated value (any case) and snow."""
    return (r["estimated"].strip().lower(), r["snow_in"].strip().lower())


def classify_row(r):
    """(kind, inches) for one row by RARITY.md §5 'Report morning' / 'Gap morning'."""
    v = snow_value(r["snow_in"])
    if r["estimated"].strip().lower() != "no" or v is None:
        return GAP, None
    return (ACTIVE if v >= ACTIVE_MIN else DRY), v


def build_days(rows):
    """{resort: {date: (kind, inches)}}; dates with no row are absent (read as gaps). Conflicting duplicates are
    gaps. Also returns (identical duplicate count, conflicting duplicate count, rows with an unreadable date)."""
    seen = defaultdict(dict)
    ident = confl = bad_date = 0
    conflicted = set()
    for r in rows:
        d = parse_date(r["date"])
        if d is None:
            bad_date += 1
            continue
        res = r["resort"].strip()
        prev = seen[res].get(d)
        if prev is None:
            seen[res][d] = r
        elif row_key(prev) == row_key(r):
            ident += 1
        else:
            confl += 1
            conflicted.add((res, d))
    days = {}
    for res, by_date in seen.items():
        days[res] = {d: ((GAP, None) if (res, d) in conflicted else classify_row(r)) for d, r in by_date.items()}
    return days, ident, confl, bad_date


# ---------- seasons and cycles ----------

def season_of(d):
    """Start year of the Jul 1 – Jun 30 season holding d."""
    return d.year if d.month >= 7 else d.year - 1


def season_name(y):
    return f"{y}{DASH}{(y + 1) % 100:02d}"


def kind_on(days, d):
    return days.get(d, (GAP, None))


def cycles_for(days):
    """Every cycle at one resort: list of dicts (season, first, last, total, length, gaps_inside, flag_gaps).
    Walked per season from its first to its last report morning. Total = every report morning from the first to
    the last active day, the dry (under 3") ones included; dry mornings after the last active day add nothing."""
    by_season = defaultdict(list)
    for d, (k, _) in days.items():
        if k != GAP:
            by_season[season_of(d)].append(d)
    out = []
    for season in sorted(by_season):
        start, end = min(by_season[season]), max(by_season[season])
        cur, dry, pending = None, 0, 0.0
        d = start
        while d <= end:
            k, v = kind_on(days, d)
            if k == ACTIVE:
                if cur is None:
                    cur = {"season": season, "first": d, "total": 0.0}
                cur["total"] += pending + v       # dry mornings since the last active day join the total now
                cur["last"] = d
                dry, pending = 0, 0.0
            elif k == DRY and cur is not None:
                dry += 1
                pending += v
                if dry >= DRY_TO_CLOSE:
                    out.append(cur)
                    cur, dry, pending = None, 0, 0.0
            d += dt.timedelta(days=1)
        if cur is not None:
            out.append(cur)
    one = dt.timedelta(days=1)
    for c in out:
        c["total"] = round(c["total"], 4)
        c["length"] = (c["last"] - c["first"]).days + 1
        inside = [c["first"] + one * i for i in range(1, c["length"] - 1)]
        c["gaps_inside"] = sum(kind_on(days, x)[0] == GAP for x in inside)
        around = [c["first"] - one * i for i in range(1, FLAG_DAYS + 1)] + \
                 [c["last"] + one * i for i in range(1, FLAG_DAYS + 1)]
        c["flag_gaps"] = sum(kind_on(days, x)[0] == GAP for x in around)
    return out


def in_window(d):
    (m1, d1), (m2, d2) = WINDOW
    return (d.month, d.day) >= (m1, d1) or (d.month, d.day) <= (m2, d2)


# ---------- ranking ----------

def rank(total, cycles):
    """Percentile of total against the ranked set's totals (RARITY.md §5): 100 × (below + ½ equal) / n."""
    s = list(cycles)
    if not s:
        return None
    below = sum(x < total for x in s)
    equal = sum(x == total for x in s)
    return 100.0 * (below + 0.5 * equal) / len(s)


def cut_for(p, cycles):
    """Smallest member of the set whose own percentile is p or more; None when no member reaches it."""
    hits = [x for x in sorted(set(cycles)) if rank(x, cycles) >= p]
    return hits[0] if hits else None


def cuts_for(cycles):
    return {name: cut_for(p, cycles) for name, p in TIERS}


def label(total, cycles):
    """The tier name ("very rare" / "rare" / "notable" / "common") from total's own percentile against the ranked
    set's totals, given only for a tier that has a cut in that set; "unavailable" for an empty set. A total that
    reaches a tier's percentile in a set with no cut for it (it sits above every member) gets the highest tier
    that has a cut, or "common" if none: n = 1 gives only "common"; 16 distinct totals give at most "rare"; 17
    give "very rare" (PR 77 review of 01219a8, error 4). Matches the cuts for a member of the set; between
    members the cuts are descriptive only (15" against 6..14 plus 20 ranks p90, though the rare cut is 20")."""
    p = rank(total, cycles)
    if p is None:
        return "unavailable"
    cuts = cuts_for(cycles)
    for name, thr in reversed(TIERS):
        if p >= thr and cuts[name] is not None:
            return name
    return "common"


def ranked_split(cycles, seasons):
    """(ranked, excluded for gaps): cycles of 6.0"+ starting Nov 15 – Apr 15 in the given seasons."""
    cand = [c for c in cycles if c["season"] in seasons and c["total"] >= RANK_MIN and in_window(c["first"])]
    return [c for c in cand if c["gaps_inside"] <= 1], [c for c in cand if c["gaps_inside"] > 1]


def summarise(cycles, seasons):
    """Aggregates for one resort over the given season start years."""
    ranked, excluded = ranked_split(cycles, seasons)
    totals = [c["total"] for c in ranked]
    cuts = cuts_for(totals)
    at_or_above = {n: (sum(t >= v for t in totals) if v is not None else 0) for n, v in cuts.items()}
    per_season = defaultdict(list)
    for c in ranked:
        per_season[c["season"]].append(c["total"])
    checked = sorted(s for s, ts in per_season.items() if len(ts) >= 3)
    best = [sorted(per_season[s], reverse=True)[0] for s in checked]
    third = [sorted(per_season[s], reverse=True)[2] for s in checked]
    rare = cuts["rare"]
    rare_len = [c["length"] for c in ranked if rare is not None and c["total"] >= rare]
    return {
        "seasons": [season_name(s) for s in sorted(seasons)],
        "n": len(ranked),
        "excluded_for_gaps": len(excluded),
        "flagged": sum(c["flag_gaps"] > 1 for c in ranked),
        "cuts": cuts,
        "at_or_above": at_or_above,
        "very_rare_rests_on": at_or_above["very rare"],
        "season_check_seasons": len(checked),
        "season_check_left_out": [season_name(s) for s in sorted(seasons) if s not in checked],
        "median_best": float(statistics.median(best)) if best else None,
        "median_third_best": float(statistics.median(third)) if third else None,
        "median_length_rare": float(statistics.median(rare_len)) if rare_len else None,
    }


def tier_changes(a, b):
    """Compare two ranked sets' totals (all seasons, without 2025–26) by tier (RARITY.md §5: "if they differ by a
    tier, say so"). {"label_differs": tiers whose cut in one set gets a different label() against the other set
    than against its own, "only_in_one": tiers with a cut in one set only}. Replaces the 1.0" cut-move rule
    (PR 77 review of 01219a8, error 1)."""
    ca, cb = cuts_for(a), cuts_for(b)
    out = {"label_differs": [], "only_in_one": []}
    for name, _ in TIERS:
        x, y = ca[name], cb[name]
        if (x is None) != (y is None):
            out["only_in_one"].append(name)
        elif x is not None and (label(x, a) != label(x, b) or label(y, b) != label(y, a)):
            out["label_differs"].append(name)
    return out


def length_failures(result):
    """Resorts whose all-seasons median length of cycles at or above the rare cut exceeds LENGTH_MAX days
    (RARITY.md §5, "Changed after the first run"). A resort with no rare cut has no value and does not fail."""
    return [res for res, r in result.items()
            if r["all"]["median_length_rare"] is not None and r["all"]["median_length_rare"] > LENGTH_MAX]


def build(paths, today):
    rows, _ = read_rows(paths)
    days, _, _, _ = build_days(rows)
    current = season_of(today)
    result = {}
    for res in sorted(days):
        cycles = cycles_for(days[res])
        complete = {season_of(d) for d, (k, _) in days[res].items() if k != GAP and season_of(d) < current}
        without = complete - {EXCLUDE_SEASON}
        all_s = summarise(cycles, complete)
        wo = summarise(cycles, without)
        diff = tier_changes([c["total"] for c in ranked_split(cycles, complete)[0]],
                            [c["total"] for c in ranked_split(cycles, without)[0]])
        result[res] = {"all": all_s, "without_2025_26": wo, "cuts_differ": diff}
    return result


# ---------- output ----------

def fmt(x, unit='"'):
    if x is None:
        return "n/a"
    return f"{x:.1f}{unit}"


def fmt_cut(x):
    return "none (no member reaches threshold)" if x is None else f'{x:.1f}"'


def write_md(result, names, today):
    failed = length_failures(result)
    L = ["# Resort-snow cycle rarity", ""]
    if failed:
        L += [f"**Length check failed: not for publishing (RARITY.md §5).** Median length of cycles at or above the "
              f"rare cut (all seasons) is over {LENGTH_MAX} days at: {', '.join(failed)}.", ""]
    else:
        L += [f"Length check passed: median length of cycles at or above the rare cut (all seasons) is {LENGTH_MAX} "
              f"days or less at every resort that has a rare cut.", ""]
    L += [
         "Definition: `pipeline/RARITY.md` §5, its \"Fixed before the first run\" and \"Changed after the first run\" "
         "(Dec 20 2026); a storm (active) day is 3.0\" or more. Aggregates only: "
         "no daily rows and no cycle's dates. Each cut and season median below is one cycle's total (a median over "
         "an even number of seasons is the mean of two), with no date or other detail; on a small set the very-rare "
         "cut is often the resort's largest cycle on record.", "",
         f"Run date: {today.isoformat()}  ", f"Inputs: {', '.join(names)}", ""]
    for res, r in result.items():
        L.append(f"## {res}")
        if r["cuts_differ"]["label_differs"]:
            L.append(f"**A cut changes tier without 2025{DASH}26 (it gets a different label against the other set; "
                     f"both sets' cuts below):** {', '.join(r['cuts_differ']['label_differs'])}.")
        if r["cuts_differ"]["only_in_one"]:
            L.append(f"**Cut exists in only one of the two sets (all seasons / without 2025{DASH}26):** "
                     f"{', '.join(r['cuts_differ']['only_in_one'])}.")
        L.append("")
        for key, title in (("all", "All complete seasons"), ("without_2025_26", f"Without 2025{DASH}26")):
            s = r[key]
            L.append(f"### {title}")
            L.append(f"- Seasons: {', '.join(s['seasons']) or 'none'}")
            L.append(f"- Ranked set n = {s['n']}; excluded for gaps: {s['excluded_for_gaps']}; "
                     f"flagged (kept): {s['flagged']}")
            for name, p in TIERS:
                L.append(f"- {name.capitalize()} (p{p}) cut: {fmt_cut(s['cuts'][name])}; "
                         f"cycles at or above: {s['at_or_above'][name]}")
            vr = s["very_rare_rests_on"]
            L.append(f"- The very-rare tier rests on {vr} cycle{'s' if vr != 1 else ''}.")
            if vr < 3:
                L.append(f"- **Warning:** the very-rare tier rests on fewer than 3 cycles; treat it as a rough mark.")
            L.append(f"- Season check ({s['season_check_seasons']} seasons with 3+ ranked cycles): median best "
                     f"{fmt(s['median_best'])}, median third-best {fmt(s['median_third_best'])}")
            if s["season_check_left_out"]:
                L.append(f"- Left out of the season check (fewer than 3 ranked cycles): "
                         f"{', '.join(s['season_check_left_out'])}")
            L.append(f"- Median length of cycles at or above the rare cut: {fmt(s['median_length_rare'], ' days')}")
            L.append("")
    return "\n".join(L) + "\n"


def refuse_private(out):
    parts = [p.lower() for p in pathlib.Path(out).resolve().parts]
    if "private" in parts:
        raise SystemExit(f"refused: --out {out} is inside a directory named private")


def run_counts(paths):
    """Default-run stdout lines (the --check category counts for unreadable dates and `estimated` values) and the
    names of files with no report morning (every row a gap: unreadable date, not "no", or unreadable snow)."""
    rows, _ = read_rows(paths)
    bad_date = sum(parse_date(r["date"]) is None for r in rows)
    est = Counter(est_category(r["estimated"]) for r in rows)
    lines = ["estimated values by category: " + ", ".join(f"{c} {est[c]}" for c in EST_CATS),
             f"rows with an unreadable date: {bad_date}"]
    all_gap = []
    for p in paths:
        frows, _ = read_rows([p])
        if not any(parse_date(r["date"]) is not None and classify_row(r)[0] != GAP for r in frows):
            all_gap.append(pathlib.Path(p).name)
    return lines, all_gap


def run(paths, out, today):
    refuse_private(out)
    lines, all_gap = run_counts(paths)
    print("\n".join(lines))
    if all_gap:
        raise SystemExit(f"stopped: every row is a gap (no report morning) in {', '.join(all_gap)}; nothing written")
    result = build(paths, today)
    names = [pathlib.Path(p).name for p in paths]
    o = pathlib.Path(out)
    o.mkdir(parents=True, exist_ok=True)
    (o / "resort_cycles.md").write_text(write_md(result, names, today), encoding="utf-8")
    doc = {"definition": "pipeline/RARITY.md §5", "run_date": today.isoformat(), "inputs": names,
           "length_check": {"max_median_days": LENGTH_MAX, "failed": length_failures(result)}, "resorts": result}
    (o / "resort_cycles.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


EST_CATS = ("no", "yes", "unknown", "blank", "other")
SNOW_CATS = ("number", "trace", "blank", "negative", "date-like", "other")
NEG = re.compile(r"^-(\d+(\.\d*)?|\.\d+)$")


def est_category(raw):
    """--check category for an estimated cell; raw values are never printed (PR 77 review)."""
    s = (raw or "").strip().lower()
    return "blank" if not s else s if s in ("no", "yes", "unknown") else "other"


def snow_category(raw):
    """--check category for a snow_in cell; raw values are never printed, so a misplaced date cannot leak."""
    s = (raw or "").strip()
    if not s:
        return "blank"
    if s.lower() in ("t", "trace"):
        return "trace"
    if PLAIN.match(s):
        return "number"
    if NEG.match(s):
        return "negative"
    return "date-like" if DATE_LIKE.search(s) else "other"


def check(paths):
    """Schema summary lines (aggregates only; never a row)."""
    rows, headers = read_rows(paths)
    L = []
    for name, head in headers.items():
        extra = sum(h not in COLUMNS for h in head)   # header cells are never echoed (PR 77 review of 01219a8)
        L.append(f"columns {name}: {', '.join(COLUMNS)}; {extra} other column(s)")
    per_resort = Counter(r["resort"].strip() for r in rows)
    L.append("rows per resort:")
    L += [f"  {res}: {n}" for res, n in sorted(per_resort.items())]
    days, ident, confl, bad_date = build_days(rows)
    L.append("report mornings per resort and season:")
    for res in sorted(days):
        per = Counter(season_of(d) for d, (k, _) in days[res].items() if k != GAP)
        L.append(f"  {res}: " + (", ".join(f"{season_name(s)} {n}" for s, n in sorted(per.items())) or "none"))
    est = Counter(est_category(r["estimated"]) for r in rows)
    L.append("estimated values by category: " + ", ".join(f"{c} {est[c]}" for c in EST_CATS))
    snow = Counter(snow_category(r["snow_in"]) for r in rows)
    L.append("snow_in values by category: " + ", ".join(f"{c} {snow[c]}" for c in SNOW_CATS))
    L.append(f"duplicate resort-dates: identical {ident}, conflicting {confl}")
    L.append(f"rows with an unreadable date: {bad_date}")
    return L


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--inputs", nargs="+", required=True)
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args(argv)
    if a.check:
        print("\n".join(check(a.inputs)))
        return 0
    if not a.out:
        ap.error("--out is required unless --check")
    result = run(a.inputs, a.out, a.today)
    print(f"wrote resort_cycles.md and resort_cycles.json for {len(result)} resorts to {a.out}")
    failed = length_failures(result)
    if failed:
        print(f"Length check failed: not for publishing (RARITY.md §5): {', '.join(failed)}")
        return LENGTH_FAIL_EXIT
    return 0


if __name__ == "__main__":
    sys.exit(main())
