#!/usr/bin/env python3
"""Resort-snow rarity table in fixed 3-, 5- and 7-day windows (pipeline/RARITY.md §5, "Changed again: fixed windows",
Dec 20 2026; the report-morning, gap, season, percentile, cut and label details are in "Fixed before the first run").

Reads the private resort daily-snow files (columns resort, date, snow_in, estimated) and writes only per-resort
aggregates: never a daily row or any window's dates. Each published cut and season median is one window's total
(a median over an even number of seasons is the mean of two), with no date or other detail; on a small set the
very-rare cut is often the resort's largest window on record. Resort names are the one file value published.
Percentile marks (RARITY.md §5, "Added: percentile marks and gap naming") publish more than that: ten marks (p10 to
p90 and p95) for an all-complete-seasons set of 40 or more windows, never for "without 2025-26", each again one
window's total with no date. The p90 mark is the rare cut, so the marks add at most 9 inch figures. Counting both
season sets, one resort and window length goes from at most 10 inch figures (3 cuts and 2 medians in each set) to at
most 19. Worst case with no tied totals, a marked set of 40: 17 are window totals as printed and two are even-season
medians (the mean of two windows) that let two more be worked out, so 19 of its 40 window totals. Ties give away more
windows: those ranked between two equal marks have that total too.
Standard library only; runs on native Windows Python (pathlib, utf-8 with or without a BOM, no shell calls).

  python pipeline/rarity_cycles.py --check --inputs private/resort_daily_snow.csv private/resort_daily_snow_wy_ut.csv
  python pipeline/rarity_cycles.py --inputs private/resort_daily_snow.csv private/resort_daily_snow_wy_ut.csv --out rarity_out

--check prints a schema summary (aggregates only). The default run prints the unreadable-date and `estimated`
category counts to stdout, stops (nonzero, nothing written) when a file has no report morning, and otherwise
writes resort_windows.md and resort_windows.json to --out, which may not sit inside any directory named "private".
--today YYYY-MM-DD sets the run date (tests).
rank(total, totals), label(total, totals) and window_for(days) mirror the rules; no code calls them. The scan reads
the published table by hand (pipeline/SCAN.md Think, "Rarity").
The script keeps its old name (rarity_cycles.py) so the run steps on Aybars's PC do not change.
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
WINDOWS = (3, 5, 7)       # window lengths W, calendar days (Aybars, Dec 20)
RANK_MIN = 6.0            # inches: smallest window total in the ranked set
RANK_DATES = ((11, 15), (4, 15))   # a ranked window's first day falls Nov 15 – Apr 15 inclusive
TIERS = (("notable", 75), ("rare", 90), ("very rare", 97))
EXCLUDE_SEASON = 2025     # "without 2025–26"
MARKS = (10, 20, 30, 40, 50, 60, 70, 80, 90, 95)   # percentile marks, printed only for a set of MARKS_MIN_N or more
MARKS_MIN_N = 40          # why 40 and why 15: RARITY.md §5, "Added: percentile marks and gap naming"
GAP_NAME_PCT = 15         # a window length whose gap-skipped share is above this is named at the top of the page
PLAIN = re.compile(r"^(\d+(\.\d*)?|\.\d+)$")
DATE_LIKE = re.compile(r"\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}")
REPORT, GAP = "report", "gap"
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
    return REPORT, v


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


# ---------- seasons and windows ----------

def season_of(d):
    """Start year of the Jul 1 – Jun 30 season holding d."""
    return d.year if d.month >= 7 else d.year - 1


def season_name(y):
    return f"{y}{DASH}{(y + 1) % 100:02d}"


def kind_on(days, d):
    return days.get(d, (GAP, None))


def in_rank_dates(d):
    (m1, d1), (m2, d2) = RANK_DATES
    return (d.month, d.day) >= (m1, d1) or (d.month, d.day) <= (m2, d2)


def window_sums(days, W):
    """{end date: total} for every W-day window at one resort whose W mornings (end - W + 1 .. end) are all report
    mornings; a window holding any gap morning (including a date with no row) is skipped."""
    out = {}
    for end in sorted(d for d, (k, _) in days.items() if k != GAP):
        win = [kind_on(days, end - dt.timedelta(days=i)) for i in range(W)]
        if all(k != GAP for k, _ in win):
            out[end] = round(sum(v for _, v in win), 4)
    return out


def decluster(sums, W):
    """One window per storm, the climo lane's rule (pipeline/build_climo.py events(), RARITY.md §2): biggest window
    first; a window is kept only if its end date is at least 2W-1 days from every bigger kept one. Ties: earlier
    end date first. Returns [(end, total)] in the order kept. Mirrors build_climo.events (no import: this script
    runs on its own on Aybars's PC); test_rarity_cycles.py checks the two agree."""
    used, out = set(), []
    for end, total in sorted(sums.items(), key=lambda x: (-x[1], x[0])):
        span = {end + dt.timedelta(days=i) for i in range(-W + 1, W)}
        if span & used:
            continue
        used |= span
        out.append((end, total))
    return out


def windows_for(days, W):
    """Kept (declustered) W-day windows at one resort: list of dicts (season, first, total); the season is the
    first day's. Declustering runs over every window at the resort; the ranked set is chosen afterwards."""
    out = []
    for end, total in decluster(window_sums(days, W), W):
        first = end - dt.timedelta(days=W - 1)
        out.append({"season": season_of(first), "first": first, "total": total})
    return out


def season_spans(days):
    """{season: (first, last report morning)} at one resort: the days walked for that season."""
    by = defaultdict(list)
    for d, (k, _) in days.items():
        if k != GAP:
            by[season_of(d)].append(d)
    return {y: (min(ds), max(ds)) for y, ds in by.items()}


def gap_skips(days, W, seasons):
    """(skipped, considered): W-day windows whose first day falls Nov 15 – Apr 15 in the given seasons and whose W
    days lie inside that season's walked span (first to last report morning); skipped = those holding a gap morning.
    A window starting before a resort opens is not counted."""
    skipped = considered = 0
    for y, (lo, hi) in season_spans(days).items():
        if y not in seasons:
            continue
        d = lo
        while d + dt.timedelta(days=W - 1) <= hi:
            if in_rank_dates(d):
                considered += 1
                skipped += any(kind_on(days, d + dt.timedelta(days=i))[0] == GAP for i in range(W))
            d += dt.timedelta(days=1)
    return skipped, considered


def window_for(length_days):
    """Which window a forecast cycle is ranked against (RARITY.md §5, "Changed again: fixed windows", rule 7):
    1–3 days -> 3, 4–5 -> 5, 6 or more -> 7. A cycle longer than 7 days is ranked by its best 7-day stretch, and
    the brief gives the cycle's length beside the label. No code calls it; the scan applies the rule by hand."""
    if length_days < 1:
        raise ValueError("a forecast cycle is at least 1 day")
    return 3 if length_days <= 3 else 5 if length_days <= 5 else 7


# ---------- ranking ----------

def rank(total, totals):
    """Percentile of total against the ranked set's totals (RARITY.md §5): 100 × (below + ½ equal) / n."""
    s = list(totals)
    if not s:
        return None
    below = sum(x < total for x in s)
    equal = sum(x == total for x in s)
    return 100.0 * (below + 0.5 * equal) / len(s)


def cut_for(p, totals):
    """Smallest member of the set whose own percentile is p or more; None when no member reaches it."""
    hits = [x for x in sorted(set(totals)) if rank(x, totals) >= p]
    return hits[0] if hits else None


def cuts_for(totals):
    return {name: cut_for(p, totals) for name, p in TIERS}


def marks_for(totals):
    """{"p10": inches, ... "p95": inches} by cut_for, or None for a set under MARKS_MIN_N. A total at or above a mark
    has at least that percentile; a total under it can still reach it by up to half a tie (RARITY.md §5)."""
    if len(totals) < MARKS_MIN_N:
        return None
    return {f"p{p}": cut_for(p, totals) for p in MARKS}


def label(total, totals):
    """The tier name ("very rare" / "rare" / "notable" / "common") from total's own percentile against the ranked
    set's totals, given only for a tier that has a cut in that set; "unavailable" for an empty set. A total that
    reaches a tier's percentile in a set with no cut for it (it sits above every member) gets the highest tier
    that has a cut, or "common" if none: n = 1 gives only "common"; 16 distinct totals give at most "rare"; 17
    give "very rare" (PR 77 review of 01219a8, error 4). Matches the cuts for a member of the set; between
    members the cuts are descriptive only (15" against 6..14 plus 20 ranks p90, though the rare cut is 20")."""
    p = rank(total, totals)
    if p is None:
        return "unavailable"
    cuts = cuts_for(totals)
    for name, thr in reversed(TIERS):
        if p >= thr and cuts[name] is not None:
            return name
    return "common"


def ranked(windows, seasons):
    """Kept windows of 6.0"+ whose first day falls Nov 15 – Apr 15, in the given seasons."""
    return [w for w in windows if w["season"] in seasons and w["total"] >= RANK_MIN and in_rank_dates(w["first"])]


def summarise(windows, seasons, skips=(0, 0), with_marks=False):
    """Aggregates for one resort and one window length over the given season start years. skips = gap_skips().
    with_marks adds the percentile marks; build() asks for them on the all-seasons set only (RARITY.md §5)."""
    rk = ranked(windows, seasons)
    totals = [w["total"] for w in rk]
    cuts = cuts_for(totals)
    marks = marks_for(totals) if with_marks else None
    at_or_above = {n: (sum(t >= v for t in totals) if v is not None else 0) for n, v in cuts.items()}
    per_season = defaultdict(list)
    for w in rk:
        per_season[w["season"]].append(w["total"])
    checked = sorted(s for s, ts in per_season.items() if len(ts) >= 3)
    best = [sorted(per_season[s], reverse=True)[0] for s in checked]
    third = [sorted(per_season[s], reverse=True)[2] for s in checked]
    out = {
        "seasons": [season_name(s) for s in sorted(seasons)],
        "n": len(rk),
        "skipped_for_gaps": skips[0],
        "windows_considered": skips[1],
        "cuts": cuts,
        "at_or_above": at_or_above,
        "very_rare_rests_on": at_or_above["very rare"],
        "season_check_seasons": len(checked),
        "season_check_left_out": [season_name(s) for s in sorted(seasons) if s not in checked],
        "median_best": float(statistics.median(best)) if best else None,
        "median_third_best": float(statistics.median(third)) if third else None,
    }
    if with_marks:
        out["percentile_marks"] = marks
        out["p95_rests_on"] = sum(t >= marks["p95"] for t in totals) if marks and marks["p95"] is not None else None
    return out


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


def build(paths, today):
    """{resort: {"3-day"|"5-day"|"7-day": {"all", "without_2025_26", "cuts_differ"}}}."""
    rows, _ = read_rows(paths)
    days, _, _, _ = build_days(rows)
    current = season_of(today)
    result = {}
    for res in sorted(days):
        complete = {y for y in season_spans(days[res]) if y < current}
        without = complete - {EXCLUDE_SEASON}
        per_w = {}
        for W in WINDOWS:
            wins = windows_for(days[res], W)
            per_w[f"{W}-day"] = {
                "all": summarise(wins, complete, gap_skips(days[res], W, complete), with_marks=True),
                "without_2025_26": summarise(wins, without, gap_skips(days[res], W, without)),
                "cuts_differ": tier_changes([w["total"] for w in ranked(wins, complete)],
                                            [w["total"] for w in ranked(wins, without)]),
            }
        result[res] = per_w
    return result


def gap_named(result):
    """[(resort, "3-day"|"5-day"|"7-day", share in percent)] for every resort and window length whose all-seasons
    gap-skipped share is above GAP_NAME_PCT (exactly at it is not named)."""
    out = []
    for res, per_w in result.items():
        for wkey, r in per_w.items():
            k, n = r["all"]["skipped_for_gaps"], r["all"]["windows_considered"]
            if 100 * k > GAP_NAME_PCT * n:
                out.append((res, wkey, 100 * k / n))
    return out


# ---------- output ----------

def fmt(x, unit='"'):
    if x is None:
        return "n/a"
    return f"{x:.1f}{unit}"


def fmt_cut(x):
    return "none (no member reaches threshold)" if x is None else f'{x:.1f}"'


def write_md(result, names, today):
    L = ["# Resort-snow rarity in fixed windows", "",
         "Definition: `pipeline/RARITY.md` §5, \"Changed again: fixed windows\" (Dec 20 2026), with the report-morning, "
         "gap, season, percentile and label rules of \"Fixed before the first run\". Windows of 3, 5 and 7 calendar "
         "days; a window with any gap morning is skipped; one window per storm (biggest first; a window is kept only "
         "if its end date is at least 2W-1 days from every bigger kept one). Ranked set: kept windows of 6.0\" or more "
         "whose first day falls Nov 15 – Apr 15, complete seasons pooled. Aggregates only: no daily rows and no "
         "window's dates. Each cut and season median below is one window's total (a median over an even number of "
         "seasons is the mean of two), with no date or other detail; on a small set the very-rare cut is often the "
         "resort's largest window on record.", "",
         f"Percentile marks (p10 to p90 and p95; `pipeline/RARITY.md` §5, \"Added: percentile marks and gap naming\") are "
         f"printed under \"all complete seasons\" only, for a set of {MARKS_MIN_N} or more windows. Each is also one "
         "window's total, with no date. Counting both season sets, one resort and window length shows up to 19 inch figures with "
         f"marks and up to 10 without; on a set of {MARKS_MIN_N} that can give away 19 of its {MARKS_MIN_N} window "
         "totals (17 printed, two worked out from medians that are the mean of two), and more where totals tie: windows "
         "ranked between two equal marks have that total too. The percentile is among that resort's ranked windows "
         "(6.0\" or more), not all days. A total at or above a mark is at least at that percentile; one just under it may already reach it.", "",
         f"Run date: {today.isoformat()}  ", f"Inputs: {', '.join(names)}", ""]
    L.append(f"**Gap share above {GAP_NAME_PCT}%** (windows skipped for gaps, all complete seasons; the marks and tiers "
             "there are less sure):")
    named = gap_named(result)
    L += [f"- {res}, {wkey}: {share:.1f}%" for res, wkey, share in named] or ["- none"]
    L.append("")
    for res, per_w in result.items():
        L.append(f"## {res}")
        L.append("")
        for wkey, r in per_w.items():
            L.append(f"### {wkey} windows")
            if r["cuts_differ"]["label_differs"]:
                L.append(f"**A cut changes tier without 2025{DASH}26 (it gets a different label against the other "
                         f"set; both sets' cuts below):** {', '.join(r['cuts_differ']['label_differs'])}.")
            if r["cuts_differ"]["only_in_one"]:
                L.append(f"**Cut exists in only one of the two sets (all seasons / without 2025{DASH}26):** "
                         f"{', '.join(r['cuts_differ']['only_in_one'])}.")
            L.append("")
            for key, title in (("all", "All complete seasons"), ("without_2025_26", f"Without 2025{DASH}26")):
                s = r[key]
                L.append(f"#### {wkey}, {title[0].lower() + title[1:]}")
                L.append(f"- Seasons: {', '.join(s['seasons']) or 'none'}")
                L.append(f"- Ranked set n = {s['n']}; windows skipped for gaps: {s['skipped_for_gaps']} of "
                         f"{s['windows_considered']} starting Nov 15 – Apr 15")
                for name, p in TIERS:
                    L.append(f"- {name.capitalize()} (p{p}) cut: {fmt_cut(s['cuts'][name])}; "
                             f"windows at or above: {s['at_or_above'][name]}")
                vr = s["very_rare_rests_on"]
                L.append(f"- The very-rare tier rests on {vr} window{'s' if vr != 1 else ''}.")
                if vr < 3:
                    L.append("- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.")
                pm = s.get("percentile_marks")   # the key is absent for "without 2025-26": no marks, no line
                if pm:
                    L.append("- Percentile marks: " + "; ".join(
                        f"{name} {'none' if v is None else fmt(v)}" for name, v in pm.items()))
                    if s["p95_rests_on"] is not None and s["p95_rests_on"] < 3:
                        L.append(f"- The p95 mark rests on {s['p95_rests_on']} "
                                 f"window{'s' if s['p95_rests_on'] != 1 else ''}; treat it as a rough mark.")
                elif "percentile_marks" in s:
                    L.append(f"- Percentile marks: not printed (fewer than {MARKS_MIN_N} windows).")
                L.append(f"- Season check ({s['season_check_seasons']} seasons with 3+ ranked windows): median best "
                         f"{fmt(s['median_best'])}, median third-best {fmt(s['median_third_best'])}")
                if s["season_check_left_out"]:
                    L.append(f"- Left out of the season check (fewer than 3 ranked windows): "
                             f"{', '.join(s['season_check_left_out'])}")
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
    (o / "resort_windows.md").write_text(write_md(result, names, today), encoding="utf-8")
    doc = {"definition": "pipeline/RARITY.md §5, \"Changed again: fixed windows\"", "run_date": today.isoformat(),
           "inputs": names, "windows": list(WINDOWS), "percentile_marks_min_n": MARKS_MIN_N,
           "gap_share_above_pct": GAP_NAME_PCT,
           "gap_share_named": [{"resort": res, "window": w, "share_pct": round(x, 1)} for res, w, x in gap_named(result)],
           "resorts": result}
    (o / "resort_windows.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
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
    print(f"wrote resort_windows.md and resort_windows.json for {len(result)} resorts to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
