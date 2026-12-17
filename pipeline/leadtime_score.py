#!/usr/bin/env python3
"""Question 4 (lead time) on the Blend from NOAA's archive (research/PLAN.md section 1, question 4: "Cycle",
its sub-bullets, "Scoring rules for question 4" and "Which source answers which question" item 4).

Usage:
    leadtime_score.py coverage <data_dir> <out_dir>              counts only (no forecast-vs-observed number)
    leadtime_score.py score    <data_dir> <out_dir> --reviewed   q4_leadtime.md: missed windows and false alerts

"Design before results": `score` refuses to run without --reviewed, as blend_score.py does.

<data_dir> is a checkout of the research-data branch:
    blend/core/<season>.csv, <season>-log.csv   07z run, 6 h totals (mm) ending 00/06/12/18Z (blend_score.load_product)
    backtest/obs/snotel_daily.csv               SNOTEL end-of-day accumulated precipitation (triplet,date,prec); the
                                                tier cuts need seasons back to the station's start, added with
                                                `backtest_fetch.py extend-snotel` (the file held 2020-21 on, Dec 16)
    backtest/obs/alta_collins_daily.csv         the Alta-Collins plot (as the climo lane's cache)

What it does, all fixed in PLAN.md before any result:
  * Events: build_climo.events, unchanged, on both sides (3-day and 7-day windows of daily water, declustered biggest
    first, end dates at least 2W-1 days apart, a window needing a value on every day, floor FLOOR_IN). Observed daily
    water is build_climo's own daily rule (snotel_daily, alta_daily). A forecast day is blend_score.core_daily: the four
    6 h totals of ONE run matched to the observation clock; a signal's every day comes from that run.
  * Tiers: notable / rare / very rare cuts (build_climo.TIERS) of the observed events in the seasons through
    LAST_CUT_SEASON that the climo rule admits (COVERAGE of ski days, at least MIN_SEASONS seasons, else the
    station has no tier and is left out). Signals are tiered against the same cuts, no bias correction.
  * Thresholds are cumulative: at T, a cycle counts if its tier is at least T and is shown if its paired signal's is;
    a signal counts if its tier is at least T and is a hit if its paired cycle's is, else a false alert.
  * Recall: an observed cycle with first day S, lead N: only the run of day S-N, which must cover every day of the
    cycle (else left out of that lead, counted by reason). False alerts: a signal's lead is its first day minus its
    run date; it is scored only if the observations cover every day of its window (else left out, counted), and it
    earns no recall credit either: a cycle paired with such a signal is left out of that lead at the thresholds the
    signal reaches (counted by reason and threshold); at a higher threshold the signal could not have shown the
    cycle whatever the missing day held, so the cycle stays a miss there.
  * Pairing, within one run: every event above the floor on both sides, one to one, most overlapping days first,
    then nearest start.
  * Grouping: within each lead, threshold and window length, members in one region whose windows overlap
    (transitively) are one event: shown at every member, at none, or split (false alerts: false at every member, at
    none, or split). Counts always; shares only at MIN_EVENTS events or more ("too few" below).
  * Edge events (end exactly 2W-1 days from a bigger kept one) are flagged; every table is printed with and without.
  * Columns by run date: 2020-21 to 2024-25 pooled (the headline), the older Blend (runs before the QPF06 patch,
    blend_score.VERSION_SPLIT), post-patch through 2024-25, and 2025-26 (held out). No column includes v5.x.
"""
import csv
import datetime as dt
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402
import blend_score as b  # noqa: E402
import build_climo as bc  # noqa: E402

D1 = dt.timedelta(days=1)
FLOOR_IN = 0.2                   # build_climo.main's floor for the water measure (Alta and SNOTEL, 3- and 7-day)
MIN_SEASONS = 8                  # build_climo.main: a station-measure with fewer seasons has no tiers
LAST_CUT_SEASON = 2024           # cuts from seasons through 2024-25 (PLAN.md "Tiers"); the live climo tables are not used
WINDOWS = (3, 7)
RECALL_LEADS = {3: (3, 5, 7), 7: (3,)}      # PLAN.md: a 264 h run holds a 3-day window at 3, 5, 7 and a 7-day at 3
ALERT_LEADS = {3: (3, 5, 6, 7), 7: (3,)}    # signal leads (first day minus run date), each reported on its own
THRESHOLDS = ("notable", "rare", "very rare")
GAP_PAIR = "paired signal over an observation gap"   # PLAN.md "Missed window": such a signal is no hit and no false alert
                                                     # (left out only at the thresholds the signal reaches: counts_at)
LIST_FROM = "rare"               # rare and very rare are listed storm by storm
MIN_EVENTS = 20                  # PLAN.md "Counts": under 20 events a cell is "too few"
MAX_RUN_LEAD = 11                # a 07z 264 h run reaches day R+10 at most (f263 ends 06Z R+11)
SEASONS = b.SEASONS              # cycles and runs: 2020-21 .. 2025-26
COLUMNS = [("before", "runs 2020-21 to 2024-25 (headline)"),
           ("older", f"older Blend (runs before {b.VERSION_SPLIT.isoformat()})"),
           ("post-patch", f"post-patch through {b.season_name(bs.STRESS_FROM - 1)}"),
           ("held-out", f"{b.season_name(bs.STRESS_FROM)} (stress test, held out)")]


def rank(t):
    return bc.ORDER.index(t)


def at_least(t, threshold):
    return t is not None and rank(t) >= rank(threshold)


def column(run_date):
    """'older', 'post-patch' or 'held-out' (blend_score.version_group on the run date)."""
    return b.version_group({"run_date": run_date})


def in_column(col, key):
    return key == col or (key == "before" and col in ("older", "post-patch"))


# ---------------------------------------------------------------- observations and cuts
def load_obs(root):
    """[{"name", "site", "region", "clock", "daily": {date: {"water": in}}, "history": {...}}]: "history" is every
    season on file (for the cuts), "daily" the seasons of the Blend pull (for the cycles). build_climo's daily rules:
    snotel_daily on the SNOTEL accumulations, alta_daily on the Alta-Collins rows."""
    import json
    bt = root / "backtest" / "obs"
    cfg = json.loads((HERE / "obs.json").read_text())
    acc = {}
    with (bt / "snotel_daily.csv").open() as fh:
        for r in csv.DictReader(fh):
            if r["prec"] != "":
                acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"])
    out = []
    for site in cfg["sites"]:
        for st in site["stations"]:
            hist = {d: {"water": v["water"]} for d, v in bc.snotel_daily({"PREC": acc.get(st["triplet"], {})}).items()}
            out.append(series(f"{st['name']} (SNOTEL)", site["code"], "calendar day", hist))
    f = bt / "alta_collins_daily.csv"
    if f.exists():
        with f.open() as fh:
            rows = {r["date"]: r for r in csv.DictReader(fh)
                    if bc.season_of(dt.date.fromisoformat(r["date"])) <= max(SEASONS)}
        hist = {d: {"water": v["water"]} for d, v in bc.alta_daily(rows).items()}
        out.append(series("Alta-Collins (stake)", "CLN", "stake, 04 MST", hist))
    return out


def series(name, site, clock, hist):
    return {"name": name, "site": site, "region": bs.REGION.get(site, site), "clock": clock, "history": hist,
            "daily": {d: v for d, v in hist.items() if bc.season_of(d) in SEASONS}}


def cuts(hist, W):
    """(cuts or None, seasons used): build_climo.climo's tier cuts on the seasons through LAST_CUT_SEASON."""
    ok, _ = bc.eligible_seasons(hist, "water", None)
    full = [y for y in ok if y <= LAST_CUT_SEASON]
    if len(full) < MIN_SEASONS:
        return None, full
    vals = [v["water"] for d, v in bc.events(hist, "water", W, FLOOR_IN) if bc.season_of(d) in full]
    return [(n, bc.pct(vals, p)) for n, p in bc.TIERS], full


# ---------------------------------------------------------------- events, runs, pairing
def kept_events(daily, W):
    """build_climo.events (floor FLOOR_IN) as dicts {"first", "end", "value", "edge"}; edge = the end is exactly
    2W-1 days from a bigger kept event's."""
    ev = bc.events(daily, "water", W, FLOOR_IN)
    out = []
    for i, (d, v) in enumerate(ev):
        edge = any(abs((d - e).days) == 2 * W - 1 for e, _ in ev[:i])
        out.append({"first": d - (W - 1) * D1, "end": d, "value": v["water"], "edge": edge})
    return sorted(out, key=lambda e: e["end"])


def run_daily(core, site, clock, run_date):
    """{day: {"water": in}}: the run of run_date's own forecast for each observation day it covers in full."""
    out = {}
    for lead in range(1, MAX_RUN_LEAD + 1):
        v = b.core_daily(core, site, run_date + lead * D1, clock, lead)
        if v is not None:
            out[run_date + lead * D1] = {"water": v}
    return out


def overlap(a, b_):
    return ((min(a["end"], b_["end"]) - max(a["first"], b_["first"])).days + 1)


def pair(signals, cycles):
    """{signal index: cycle index}: one to one, overlap of at least a day, most overlapping days first, then
    nearest start (then earliest signal, earliest cycle)."""
    cands = []
    for i, s in enumerate(signals):
        for j, c in enumerate(cycles):
            ov = overlap(s, c)
            if ov >= 1:
                cands.append((-ov, abs((s["first"] - c["first"]).days), s["first"], c["first"], i, j))
    used_s, used_c, out = set(), set(), {}
    for *_, i, j in sorted(cands):
        if i not in used_s and j not in used_c:
            out[i] = j
            used_s.add(i)
            used_c.add(j)
    return out


def run_dates(core, site):
    return sorted(rd for (s, rd) in core["data"] if s == site)


def score_series(s, core, W, cut):
    """Recall rows, alert rows and exclusion counts for one series and window length.
    recall row: {series, site, region, W, lead, run_date, first, end, value, tier, edge, sig_value, sig_tier, sig_gap}
    alert row:  {series, site, region, W, lead, run_date, first, end, value, tier, edge, obs_value, cyc_tier}
    excluded: {("recall", lead, reason) | ("alert", lead, "observation gap"): count}, notable-or-bigger only.
    A cycle whose paired notable-or-bigger signal lies over an observation gap keeps its row, flagged sig_gap. At each
    threshold the signal reaches, the cycle is left out of that lead (neither shown nor missed; counts_at), counted
    as ("recall", lead, "<GAP_PAIR>, at <threshold>"). Above the signal's tier it is a miss like any other."""
    cycles = kept_events(s["daily"], W)
    for c in cycles:
        c["tier"] = bc.tier(c["value"], cut)
    base = {"series": s["name"], "site": s["site"], "region": s["region"], "W": W}
    runs = {}

    def run(rd):
        if rd not in runs:
            rdaily = run_daily(core, s["site"], s["clock"], rd) if (s["site"], rd) in core["data"] else None
            sig = kept_events(rdaily, W) if rdaily else []
            for x in sig:
                x["tier"] = bc.tier(x["value"], cut)
            near = [c for c in cycles if sig and c["end"] >= sig[0]["first"] and c["first"] <= sig[-1]["end"]]
            runs[rd] = (rdaily, sig, near, {i: near[j] for i, j in pair(sig, near).items()})
        return runs[rd]

    def observed(x):
        return all(x["first"] + k * D1 in s["daily"] for k in range(W))

    recall, alerts, excl = [], [], {}
    for c in cycles:
        if not at_least(c["tier"], THRESHOLDS[0]):
            continue
        for n in RECALL_LEADS[W]:
            rd = c["first"] - n * D1
            rdaily, sig, near, pairs = run(rd)
            if rdaily is None:
                k = ("recall", n, "no run that day")
            elif any(c["first"] + i * D1 not in rdaily for i in range(W)):
                k = ("recall", n, "run does not cover the window")
            else:
                hit = [sig[i] for i, cc in pairs.items() if cc is c]
                gap = bool(hit) and at_least(hit[0]["tier"], THRESHOLDS[0]) and not observed(hit[0])
                row = dict(base, lead=n, run_date=rd, first=c["first"], end=c["end"], value=c["value"],
                           tier=c["tier"], edge=c["edge"], sig_value=hit[0]["value"] if hit else None,
                           sig_tier=hit[0]["tier"] if hit else None, sig_gap=gap)
                recall.append(row)
                for t in THRESHOLDS:                   # no credit from a signal that cannot itself be scored
                    if at_least(c["tier"], t) and not counts_at(row, t):
                        k = ("recall", n, f"{GAP_PAIR}, at {t}")
                        excl[k] = excl.get(k, 0) + 1
                continue
            excl[k] = excl.get(k, 0) + 1
    for rd in run_dates(core, s["site"]):
        rdaily, sig, near, pairs = run(rd)
        for i, x in enumerate(sig):
            lead = (x["first"] - rd).days
            if lead not in ALERT_LEADS[W] or not at_least(x["tier"], THRESHOLDS[0]):
                continue
            if not observed(x):
                key = ("alert", lead, "observation gap")
                excl[key] = excl.get(key, 0) + 1
                continue
            cc = pairs.get(i)
            alerts.append(dict(base, lead=lead, run_date=rd, first=x["first"], end=x["end"], value=x["value"],
                               tier=x["tier"], edge=x["edge"], obs_value=cc["value"] if cc else None,
                               cyc_tier=cc["tier"] if cc else None))
    return recall, alerts, excl


# ---------------------------------------------------------------- grouping into independent events
def groups(rows):
    """Rows (one lead, threshold, window length, region) grouped by overlapping windows, transitively."""
    out, cur, end = [], [], None
    for r in sorted(rows, key=lambda r: (r["first"], r["end"], r["series"])):
        if cur and r["first"] <= end:
            cur.append(r)
            end = max(end, r["end"])
        else:
            if cur:
                out.append(cur)
            cur, end = [r], r["end"]
    if cur:
        out.append(cur)
    return out


def outcome(group, ok):
    """'all', 'none' or 'split': whether ok(row) holds at every member, at none, or at some."""
    k = sum(1 for r in group if ok(r))
    return "all" if k == len(group) else "none" if k == 0 else "split"


def group_column(group):
    cols = {column(r["run_date"]) for r in group}
    if len(cols) != 1:
        raise ValueError(f"a grouped event spans Blend columns {sorted(cols)}")
    return cols.pop()


def tally(rows, ok):
    """{column key: [n, all, split, none]} of grouped events."""
    t = {k: [0, 0, 0, 0] for k, _ in COLUMNS}
    for g in groups(rows):
        col, o = group_column(g), outcome(g, ok)
        for k, _ in COLUMNS:
            if in_column(col, k):
                c = t[k]
                c[0] += 1
                c[{"all": 1, "split": 2, "none": 3}[o]] += 1
    return t


def cell(c, words):
    n, a, s, z = c
    if n == 0:
        return "none"
    lab = f"{words[0]} {a}, split {s}, {words[1]} {z}"
    if n < MIN_EVENTS:
        return f"n={n} too few: {lab}"
    return f"n={n}: {lab} ({100 * a / n:.0f}% / {100 * s / n:.0f}% / {100 * z / n:.0f}%)"


# ---------------------------------------------------------------- the report
def counts_at(r, threshold):
    """Whether a row is scored at this threshold: its own tier reaches it, and (recall rows) its paired signal is not
    one over an observation gap that reaches it too. Such a signal can be credited at no threshold it reaches; above
    its tier it could not have shown the cycle, so the row is a known miss there and stays in."""
    return at_least(r["tier"], threshold) and not (r.get("sig_gap") and at_least(r["sig_tier"], threshold))


def shown(threshold):
    return lambda r: at_least(r["sig_tier"], threshold)


def hit(threshold):
    return lambda r: at_least(r["cyc_tier"], threshold)


def section(rows, kind, W, leads, edge_free):
    rows = [r for r in rows if r["W"] == W and not (edge_free and r["edge"])]
    words = ("shown", "missed") if kind == "recall" else ("hit", "false")
    head = "| threshold | lead | region | " + " | ".join(lab for _, lab in COLUMNS) + " |"
    out = [head, "|---|---|---|" + "---|" * len(COLUMNS)]
    for t in THRESHOLDS:
        member = (lambda r, t=t: counts_at(r, t))
        ok = shown(t) if kind == "recall" else hit(t)
        for n in leads:
            rl = [r for r in rows if r["lead"] == n and member(r)]
            for reg in sorted({r["region"] for r in rows}):
                tl = tally([r for r in rl if r["region"] == reg], ok)
                out.append(f"| {t} | {n} | {reg} | " + " | ".join(cell(tl[k], words) for k, _ in COLUMNS) + " |")
    return out + [""]


def per_series(rows, kind, W, leads):
    """Ungrouped counts per series beside the headline (with edge events)."""
    rows = [r for r in rows if r["W"] == W]
    ok_of = shown if kind == "recall" else hit
    words = ("shown", "missed") if kind == "recall" else ("hit", "false")
    out = [f"| series | threshold | lead | " + " | ".join(lab for _, lab in COLUMNS) + " |",
           "|---|---|---|" + "---|" * len(COLUMNS)]
    for name in sorted({r["series"] for r in rows}):
        for t in THRESHOLDS:
            for n in leads:
                g = [r for r in rows if r["series"] == name and r["lead"] == n and counts_at(r, t)]
                cells = []
                for k, _ in COLUMNS:
                    gk = [r for r in g if in_column(column(r["run_date"]), k)]
                    a = sum(1 for r in gk if ok_of(t)(r))
                    cells.append(f"{a} {words[0]}, {len(gk) - a} {words[1]}" if gk else "none")
                out.append(f"| {name} | {t} | {n} | " + " | ".join(cells) + " |")
    return out + [""]


def fmt(v):
    return "–" if v is None else f"{v:.2f}"


def storm_list(recall, alerts):
    out = [f"## Storm by storm: {LIST_FROM} and bigger", "",
           "Recall: every observed cycle of at least that tier at each lead scored, with the paired signal of that "
           "lead's run (none = no signal of the run overlapped it; \"over a gap\" = the signal lies over a missing "
           "observation day, so the cycle is left out at the thresholds the signal reaches and missed above them).", "",
           "| W | series | cycle | observed (in) | tier | edge | lead | run | signal (in) | signal tier |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in recall if at_least(r["tier"], LIST_FROM)),
                    key=lambda r: (r["W"], r["first"], r["series"], r["lead"])):
        out.append(f"| {r['W']} | {r['series']} | {r['first']} to {r['end']} | {fmt(r['value'])} | {r['tier']} | "
                   f"{'edge' if r['edge'] else ''} | {r['lead']} | {r['run_date']} | {fmt(r['sig_value'])} | "
                   f"{r['sig_tier'] or 'none'}{', over a gap' if r['sig_gap'] else ''} |")
    out += ["", "False alerts: every scored signal of at least that tier, with its paired cycle.", "",
            "| W | series | signal window | signal (in) | tier | edge | lead | run | observed cycle (in) | cycle tier |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in alerts if at_least(r["tier"], LIST_FROM)),
                    key=lambda r: (r["W"], r["first"], r["series"], r["lead"])):
        out.append(f"| {r['W']} | {r['series']} | {r['first']} to {r['end']} | {fmt(r['value'])} | {r['tier']} | "
                   f"{'edge' if r['edge'] else ''} | {r['lead']} | {r['run_date']} | {fmt(r['obs_value'])} | "
                   f"{r['cyc_tier'] or 'none'} |")
    return out + [""]


def cuts_table(cutinfo):
    out = ["| series | W | cuts: notable / rare / very rare (in) | seasons used |", "|---|---|---|---|"]
    for (name, W), (c, full) in sorted(cutinfo.items()):
        if c is None:
            out.append(f"| {name} | {W} | no tiers: {len(full)} seasons, under {MIN_SEASONS} (left out) | "
                       f"{len(full)} |")
        else:
            out.append(f"| {name} | {W} | " + " / ".join(fmt(v) for _, v in c) +
                       f" | {len(full)} ({b.season_name(min(full))} to {b.season_name(max(full))}) |")
    return out + [""]


def excl_table(excl):
    out = ["| series | W | kind | lead | reason | notable-or-bigger left out |", "|---|---|---|---|---|---|"]
    for (name, W), e in sorted(excl.items()):
        for (kind, lead, reason), n in sorted(e.items()):
            out.append(f"| {name} | {W} | {kind} | {lead} | {reason} | {n} |")
    return out + [""]


HEADER = [
    "# Question 4: lead time on the Blend (NOAA archive, 07z run, 6 h totals)", "",
    "Definitions and reading rules: `research/PLAN.md` (question 4's \"Cycle\" bullets and \"Scoring rules for question "
    "4\"), fixed before any result. **Water tiers only** (no ski quality). **Missed windows:** observed cycles of at "
    "least the threshold, with whether the run of day S-N (first day S) had a paired signal of at least the threshold. "
    "**False alerts:** signals of at least the threshold, dated from their own run (lead = first day minus run date), "
    "with whether their paired observed cycle reached it. A false alert is not a wasted trip.", "",
    "Each cell counts **independent events**: within a lead, members in one region whose windows overlap are one "
    "event; it is shown (hit) at every member, at none (missed / false), or split. Shares only at "
    f"{MIN_EVENTS} events or more; below that a cell is **too few** and supports no rule-card proposal. Leads are "
    "never added together. Columns go by the run date: the pooled runs of 2020-21 to 2024-25 are the headline; the "
    "older and post-patch columns split them at the QPF06 patch (which changed the 6 h totals at 54 to 168 h, these "
    "leads); 2025-26 is held out. **No column includes v5.x**, the Blend in operation since spring 2026.", "",
    "Signals are tiered against the observed cuts with no bias correction, as the scan reads them; the Blend's bias "
    "(question 1) is in `q1_blend.md` beside this page. A grid cell is not a gauge, and the cell's height is unknown "
    "(Jackson is the site to distrust first).", ""]


def score_all(obs, core):
    cutinfo, recall, alerts, excl = {}, [], [], {}
    for s in obs:
        for W in WINDOWS:
            c, full = cuts(s["history"], W)
            cutinfo[(s["name"], W)] = (c, full)
            if c is None:
                continue
            r, a, e = score_series(s, core, W, c)
            recall += r
            alerts += a
            excl[(s["name"], W)] = e
    return cutinfo, recall, alerts, excl


def score_md(obs, core):
    cutinfo, recall, alerts, excl = score_all(obs, core)
    out = HEADER + b.season_note(core["seasons"], "Core") + ["", "## Tier cuts (observed, seasons through "
                                                                 f"{b.season_name(LAST_CUT_SEASON)})", ""]
    out += cuts_table(cutinfo)
    for W in WINDOWS:
        for kind, rows, leads, title in (("recall", recall, RECALL_LEADS[W], "Missed windows (recall)"),
                                         ("alert", alerts, ALERT_LEADS[W], "False alerts")):
            for edge_free in (False, True):
                out += [f"## {title}, {W}-day windows, {'without edge events' if edge_free else 'all events'}", ""]
                out += section(rows, kind, W, leads, edge_free)
            out += [f"### {title}, {W}-day windows, per series (ungrouped, edge events included)", ""]
            out += per_series(rows, kind, W, leads)
    out += ["## Left out (not scored, not counted as missed or false)", ""] + excl_table(excl)
    out += storm_list(recall, alerts)
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- coverage (counts only)
def coverage_md(obs, core):
    """Counts only: runs, the seasons behind each cut, observed cycles by tier (observed values only) and how many
    of them have a complete run at each lead (presence of forecast totals, never their values)."""
    out = ["# Question 4 coverage: counts only", "",
           "No forecast value is read here, only whether a run's 6 h totals exist; observed cycles are counted by "
           "tier against the observed cuts. Nothing is compared.", "", *b.season_note(core["seasons"], "Core"), "",
           "| season | run-days stored | expected | gap days |", "|---|---|---|---|"]
    for y in SEASONS:
        i = core["seasons"][y]
        out.append(f"| {b.season_name(y)} | {len(i['stored'])} | {i['expected']} | {len(i['gap'])} |")
    out += ["", "## Observations and cuts", "",
            f"Seasons the climo rule admits for the cuts (at least {bc.COVERAGE:.0%} of ski days with a value, through "
            f"{b.season_name(LAST_CUT_SEASON)}); a station needs {MIN_SEASONS} or it has no tiers.", "",
            "| series | first day on file | seasons admitted | tiers |", "|---|---|---|---|"]
    for s in obs:
        ok, _ = bc.eligible_seasons(s["history"], "water", None)
        full = [y for y in ok if y <= LAST_CUT_SEASON]
        first = min(s["history"]) if s["history"] else "none"
        out.append(f"| {s['name']} | {first} | {len(full)} | {'yes' if len(full) >= MIN_SEASONS else 'no'} |")
    out += ["", f"## Observed cycles, seasons {b.season_name(SEASONS[0])} to {b.season_name(SEASONS[-1])}", "",
            "Events above the floor; by tier where the series has cuts. \"complete at lead N\": notable-or-bigger "
            "cycles whose run of day S-N has every day of the window.", "",
            "| series | W | events | notable / rare / very rare | edge (notable+) | complete at lead N (of notable+) |",
            "|---|---|---|---|---|---|"]
    for s in obs:
        for W in WINDOWS:
            ev = kept_events(s["daily"], W)
            c, _ = cuts(s["history"], W)
            if c is None:
                out.append(f"| {s['name']} | {W} | {len(ev)} | no tiers | – | – |")
                continue
            tiers = [bc.tier(e["value"], c) for e in ev]
            big = [e for e, t in zip(ev, tiers) if at_least(t, "notable")]
            byt = " / ".join(str(sum(1 for t in tiers if t == n)) for n in THRESHOLDS)
            comp = []
            for n in RECALL_LEADS[W]:
                k = 0
                for e in big:
                    rd = e["first"] - n * D1
                    run = core["data"].get((s["site"], rd))
                    if run and all(all(t in run for t in b.core_ends(e["first"] + i * D1, s["clock"])) for i in range(W)):
                        k += 1
                comp.append(f"{n}: {k}")
            out.append(f"| {s['name']} | {W} | {len(ev)} | {byt} | {sum(1 for e in big if e['edge'])} | "
                       f"{', '.join(comp)} |")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- CLI
def main(argv):
    if len(argv) < 4 or argv[1] not in ("coverage", "score"):
        sys.exit(__doc__)
    if argv[1] == "score" and "--reviewed" not in argv:
        sys.exit("score refused: pass --reviewed only after the scoring code has been reviewed (design before results)")
    root, out = pathlib.Path(argv[2]), pathlib.Path(argv[3])
    core = b.load_product(root, "core")
    obs = load_obs(root)
    out.mkdir(parents=True, exist_ok=True)
    if argv[1] == "coverage":
        (out / "q4_coverage.md").write_text(coverage_md(obs, core), encoding="utf-8")
        return
    (out / "q4_leadtime.md").write_text(score_md(obs, core), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv)
