#!/usr/bin/env python3
"""Does the Utah RRFS chart help? The live test beside NBM and HRRR. The definitions, the pairs, the looks and the
outcomes are research/PLAN.md section 11 (fixed Dec 22 2026, before any comparison was computed); this header only says
how the code reads them.

  utah_rrfs_score.py MAIN ARCHIVE RUNS      (run by obs.yml; exit 1 and no output changed if RUNS holds no saved run)
  MAIN: a checkout of main (live/reported.csv, pipeline/obs.json). RUNS: a checkout of runs-<season> (rrfs/*.csv and
  -log.csv from rrfs_save.py, shortrange/*.csv from shortrange_save.py). ARCHIVE: the obs checkout. Writes
    latest/utah-rrfs.md              the page
    scores/utah-rrfs-counts.csv      the coverage counts, rewritten each run
    scores/utah-rrfs-looks.csv       one line per look date once settled; never changed after
    scores/utah-rrfs-look1.md, 2     the figures of a look, written once, copied into the page from then on. Its last
                                     line repeats its ledger line, so a run killed between the two files loses nothing.
  After shortrange_save.SEASON_END it changes nothing and exits 0: RUNS is then next season's branch.

BLIND UNTIL A LOOK. Only hold_look() compares a forecast with a report, and only run() calls it, on a look date. The
counts use whether a report exists and counts, never its amount (test_utah_rrfs.py changes every amount and compares
the output byte for byte). There is no switch to run a look early; don't add one.

READINGS OF SECTION 11 (choices the section leaves open)
- First morning Dec 15 2026: the first whose run (Dec 14) can have a saved chart. Last: Apr 30 2027.
- A report counts when score_forecasts.verified_report says so: read as the resort's own report that morning.
- A site is in the test from its date in JOINED. Winter Park and Snowmass have none; when obs.json gains a report_mt
  for one, the page asks for the date, so the mornings before it never join by themselves.
- A look date is settled by the first run on or after it once both are true (ready()):
  reports: the last morning's are in at every site, or it is GRACE days old (a report may never come);
  NBM and HRRR: every hour of every morning through the look is saved, or that morning is SAVE_LIMIT days old. NOAA keeps
  the files and the save refills, so a gap is normally a late save and the look waits for it; one still there after
  SAVE_LIMIT days is taken as absent at NOAA, and the morning is a counted loss. So look 2 is held by May 14.
  A 10th that falls short is settled too: later backfills do not reopen it.
- P is printed only for the three pairs at a look that reads them: not in a description table, not under 20 votes, and
  not at a look 2 that follows a pass at look 1.
- "Rows lost to an unread chart": the chart was there but refused, unverified or missing one of the two hours; N, H and
  the report exist and N or H says 3"+. A chart that never came is counted apart.
- The chart-point table and the 06z table use the main table's rows and storms, less those without the values.
- R is read at the chart's point. rrfs_save.py keeps no 22Z or 23Z hour for it, so the night table has no R.
- The night before is each morning with a since-close number (no 3"+ rule; a printed 0 counts), its own unit, at the sites in NIGHT
  only: section 11 names them, so a resort that starts printing the number does not join by itself. It runs from 16:00 MT
  (lift close) to the report, which gives section 11's hours in both seasons.
"""
import csv
import datetime as dt
import io
import os
import pathlib
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hrrr_archive_fetch as haf  # noqa: E402
import score_forecasts as sf  # noqa: E402
import shortrange_save as ss  # noqa: E402
from hrrr_score import binom_p  # noqa: E402

FIRST, LAST = dt.date(2026, 12, 15), dt.date(2027, 4, 30)
JOINED = {"CLN": FIRST, "JHRV": FIRST, "STORM": FIRST, "SCEC2": FIRST, "CO070": FIRST, "CABTP": None, "SMASS": None}
NAMES = {"CLN": "Alta", "JHRV": "Jackson", "STORM": "Steamboat", "SCEC2": "Arapahoe Basin", "CO070": "Copper",
         "CABTP": "Winter Park", "SMASS": "Snowmass"}
NIGHT = ("STORM", "CO070")   # the night-before table's sites (section 11): Steamboat's summit and Copper
REGIONS = ("Utah", "Jackson", "Colorado")
BIG, HUGE, EPS = 3.0, 6.0, 1e-9
TENTHS = [dt.date(2027, m, 10) for m in (1, 2, 3, 4)]
LOOK_STORMS, MIN_VOTES, ALPHA, LEAN_VOTES, GRACE, SAVE_LIMIT = 30, 20, 0.025, 5, 3, 14
NEG_IN = haf.NEG_TOL["asnow"] / 25.4     # a run total may dip by a packing step (hrrr_archive_fetch.py)
LIFT_CLOSE = dt.time(16, 0)
READ = {1: ("UN", "N"), 2: ("U", "N"), 3: ("UHN", "HN")}
# A pair's side is named by its members, averaged: "UN" = (U + N) / 2.
PAIRS = [*READ.values(), ("HN", "N"), ("U", "R")]
LOSSES = {"chart": "Utah chart there but not usable (unverified, refused or an hour unread)", "chart-none": "no Utah chart, or not read yet",
          "nbm": "NBM hour not saved", "hrrr": "HRRR hour not saved", "report-wait": "report not in yet",
          "report-none": "no report logged", "report-uncounted": "report logged but not counted (history or estimate)"}
LOOK_COLS = ["date", "through", "kind", "storms", "rows", "pair1", "pair2", "pair3", "settled_utc"]
UTC, DAY = dt.timezone.utc, dt.timedelta(1)


# ---------------------------------------------------------------- windows
def window(day, clock, early=False):
    """(run id, S, E) for a report morning: the newest run at or before S, or with early the 06z run of S's day."""
    s, e, _ = sf.report_window(day, clock)
    run = sf.pick_run(s, e, s + dt.timedelta(hours=sf.RRFS_POST_H))
    return sf.rrfs_run_id(run.replace(hour=6) if early else run), s, e


def night_window(day, clock):
    """(18z run id, lift close, E) for the night before a report morning."""
    e = sf.report_window(day, clock)[1]
    s = dt.datetime.combine(day - DAY, LIFT_CLOSE, sf.MT).astimezone(UTC)
    return f"{day - DAY:%Y%m%d}18", s, e


# ---------------------------------------------------------------- saved values
def load_short(runs_dir):
    """{(model, run, site, point): {lead_end_h: inches}} from shortrange/*.csv; the first row for a key stands."""
    out = {}
    for f in sorted((pathlib.Path(runs_dir) / "shortrange").glob("*.csv")):
        for r in csv.DictReader(io.StringIO(f.read_text())):
            v = sf.num(r["inches"])
            if v is not None:
                out.setdefault((r["model"], r["run_utc"], r["site"], r["point"]), {}).setdefault(int(r["lead_end_h"]), v)
    return out


def nbm_sum(short, run, site, point, s, e):
    a, b = sf._leads(run, s, e)
    t = short.get(("nbm", run, site, point), {})
    vals = [t.get(h) for h in range(a + 1, b + 1)]
    return None if None in vals else sum(vals)


def hrrr_diff(short, run, site, point, s, e):
    a, b = sf._leads(run, s, e)
    t = short.get(("hrrr", run, site, point), {})
    lo, hi = 0.0 if a == 0 else t.get(a), t.get(b)
    if lo is None or hi is None or hi - lo < -NEG_IN:
        return None
    return max(hi - lo, 0.0)


def members(store, short, at_chart, site, run, s, e, point="resort"):
    """{"U", "N", "H", "R"}: inches or None. at_chart: the site code R is stored under at the chart's point."""
    return {"U": sf.utah_mean(store, run, site, s, e)[0], "N": nbm_sum(short, run, site, point, s, e),
            "H": hrrr_diff(short, run, site, point, s, e), "R": sf.member_mean(store, run, at_chart, "asnow", s, e)[0]}


def build(main_dir, runs_dir, today):
    """One dict per site-morning from FIRST to today. "says" and "selected" come from the forecasts and from whether a
    counted report exists; "rep" (the amount) is read by pair_table and the look alone."""
    store, short = sf.load_rrfs(runs_dir), load_short(runs_dir)
    clocks, slugs, reported = sf.report_clocks(main_dir), sf.load_resorts(main_dir)[0], sf.load_reported(main_dir)
    rows, r_sites = [], {k[1] for k in store["a"]}
    for site, joined in JOINED.items():
        day, at_chart = joined, f"{site}-plume" if f"{site}-plume" in r_sites else site
        while joined and clocks.get(site) and day <= min(today, LAST):
            run, s, e = window(day, clocks[site])
            m = members(store, short, at_chart, site, run, s, e)
            rep, _, prov, _ = sf.snow_obs(slugs[site], reported, day, day)
            counted = sf.verified_report(prov)
            logged = (slugs[site], day.isoformat()) in reported
            lost = []
            if m["U"] is None:
                status = store["bstat"].get((run, site), ("absent",))[0]
                lost.append("chart-none" if status == "absent" else "chart")
            lost += [k for k, v in (("nbm", m["N"]), ("hrrr", m["H"])) if v is None]
            if not counted:
                lost.append("report-uncounted" if logged else "report-wait" if (today - day).days < GRACE else "report-none")
            erun, _, _ = window(day, clocks[site], early=True)
            nrun, ns, ne = night_window(day, clocks[site])
            top = max((m[k] for k in "UNH" if m[k] is not None), default=None)
            rows.append({"site": site, "region": sf.SLICE_REGION[site], "day": day, "run": run, "main": m, "lost": lost,
                         "complete": not lost, "top": top, "says": top is not None and top >= BIG - EPS,
                         "selected": not lost and top >= BIG - EPS, "rep": rep if counted else None,
                         "chart": members(store, short, at_chart, site, run, s, e, "chart"),
                         "early": members(store, short, at_chart, site, erun, s, e),
                         "night": members(store, short, at_chart, site, nrun, ns, ne),
                         "since_close": reported[(slugs[site], day.isoformat())]["since_close"] if counted else None})
            day += DAY
    return rows


# ---------------------------------------------------------------- storms and votes
def storm_ids(rows, joined=False):
    """{(site, day): storm id} of the selected rows. A storm is a run of consecutive mornings in a region (or anywhere,
    joined) on which some existing member says 3"+, drawn before the incomplete rows are dropped."""
    key = (lambda r: "all") if joined else (lambda r: r["region"])
    wet = {(key(r), r["day"]) for r in rows if r["says"]}
    out = {}
    for r in rows:
        if r["selected"]:
            d = r["day"]
            while (key(r), d - DAY) in wet:
                d -= DAY
            out[(r["site"], r["day"])] = (key(r), d)
    return out


def n_storms(rows):
    return len(set(storm_ids(rows).values()))


def pair_table(rows, kind, ids, obs="rep", pairs=PAIRS, base="UNH"):
    """{(a, b): figures} for every pair, from the rows in ids that have the pair's members and `base`'s in `kind`.
    research/rrfs_snow.py passes its own pairs and base; the live test uses the defaults."""
    out = {}
    for a, b in pairs:
        need, xs = set(a + b + base), []
        for r in rows:
            v = r[kind]
            if (r["site"], r["day"]) in ids and None not in (*(v[k] for k in need), r[obs]):
                f = [statistics.fmean(v[k] for k in x) for x in (a, b)]
                xs.append((ids[(r["site"], r["day"])], f[0], f[1], r[obs]))
        by = {}
        for sid, fa, fb, o in xs:
            gap = abs(fb - o) - abs(fa - o)
            by.setdefault(sid, []).append(0 if abs(gap) < EPS else 1 if gap > 0 else -1)
        lean = [sum(v) for v in by.values()]
        p = {"a": a, "b": b, "n": len(xs), "storms": len(by), "votes": (sum(x > 0 for x in lean), sum(x < 0 for x in lean))}
        if xs:
            for i, x in ((1, "a"), (2, "b")):
                p["me_" + x] = statistics.fmean(t[i] - t[3] for t in xs)
                p["mae_" + x] = statistics.median(abs(t[i] - t[3]) for t in xs)
                p["mean_" + x] = statistics.fmean(t[i] for t in xs)
            p["mean_rep"] = statistics.fmean(t[3] for t in xs)
        out[(a, b)] = p
    return out


def passed(p, joined):
    """"" or the name of the side that passes: 20+ votes, exact two-sided P under 0.025, joined votes on its side."""
    (x, y), (jx, jy) = p["votes"], joined["votes"]
    if x + y < MIN_VOTES or binom_p(x, x + y) >= ALPHA or (x - y) * (jx - jy) <= 0:
        return ""
    return p["a"] if x > y else p["b"]


def outcome(look1, look2):
    """None, or (1, "UN" | "UHN") | (2, None) | (3, None). look1, look2: None (not held) or {1, 2, 3: passed()}."""
    src = look1 if look1 and look1[1] else look2
    if src is None:
        return None
    if src[1] == "UN":
        return 1, "UHN" if src[3] == "UHN" else "UN"
    return (2, None) if src[1] == "N" else (3, None)


# ---------------------------------------------------------------- the counts (no report amount in this block)
def count_rows(rows):
    """[(measure, scope, count)] by site, by region and over all."""
    out = []
    scopes = ([(NAMES[s], [r for r in rows if r["site"] == s]) for s in dict.fromkeys(r["site"] for r in rows)]
              + [(f"{g} (region)", [r for r in rows if r["region"] == g]) for g in REGIONS] + [("All", rows)])
    for name, xs in scopes:
        sel = [r for r in xs if r["selected"]]
        out += [("mornings", name, len(xs)), ("mornings with U, N, H and report", name, sum(r["complete"] for r in xs)),
                ("rows", name, len(sel)), ('rows at 6"+', name, sum(r["top"] >= HUGE - EPS for r in sel))]
        out += [(f"rows {m} selects", name, sum(r["main"][m] >= BIG - EPS for r in sel)) for m in "UNH"]
        if name not in NAMES.values():
            out.append(("storms", name, n_storms(xs)))
        for k in LOSSES:
            out.append((f"wet mornings lost: {k}", name, sum(k in r["lost"] and r["says"] for r in xs)))
            out.append((f"mornings lost: {k}", name, sum(k in r["lost"] for r in xs)))
    return out


def forecast_means(rows):
    """((n, N's mean) on kept rows, the same on 3"+ rows lost only to an unread chart)."""
    def m(xs):
        return len(xs), statistics.fmean(r["main"]["N"] for r in xs) if xs else None
    return m([r for r in rows if r["selected"]]), m([r for r in rows if r["lost"] == ["chart"] and r["says"]])


def count_lines(rows, counts):
    c = {(m, s): n for m, s, n in counts}
    out = ["## Counts so far", "", "A row is one resort on one morning with the chart (U), NBM (N), HRRR (H) and a counted report all there, "
           "where at least one of the three said 3\" or more.", "",
           '| | Mornings | All four there | Rows | At 6"+ | U said 3"+ | N said 3"+ | H said 3"+ | Storms |', "|---|---|---|---|---|---|---|---|---|"]
    for s in dict.fromkeys(s for _, s, _ in counts):
        cells = [c[(m, s)] for m in ("mornings", "mornings with U, N, H and report", "rows", 'rows at 6"+', "rows U selects",
                                     "rows N selects", "rows H selects")] + [c.get(("storms", s), "")]
        out.append(f"| {s} | " + " | ".join(map(str, cells)) + " |")
    out += ["", "## Mornings that could not be used, by reason", "", "A morning can have more than one reason.", "",
            '| Reason | Where a saved forecast said 3"+ | All mornings |', "|---|---|---|"]
    for k, t in LOSSES.items():
        out.append(f"| {t} | {c[('wet mornings lost: ' + k, 'All')]} | {c[('mornings lost: ' + k, 'All')]} |")
    kept, lost = forecast_means(rows)
    say = lambda x: f"{x[1]:.1f}\" on {x[0]}" if x[0] else "none yet"  # noqa: E731
    out += ["", f"NBM's mean forecast: rows kept {say(kept)}; rows lost to an unread chart {say(lost)}. (A much higher second number would mean "
            "the charts fail on the wetter days.)"]
    return out


# ---------------------------------------------------------------- a look
def table_lines(title, note, tables, read=()):
    """tables: [(scope, pair_table result)]. read: the pairs (keys of READ) this table reads; only they get a P."""
    cols = ["Pair", "Where", "Rows", "Storms", "Votes", *(["P"] if read else []), "Mean error", "Median miss", "Mean forecast", "Mean report"]
    out = [f"### {title}", "", *([note, ""] if note else []), f"| {' | '.join(cols)} |", "|---" * len(cols) + "|"]
    for i, (a, b) in enumerate(PAIRS):
        name = f"{a} against {b}" + (f" (pair {i + 1})" if i < 3 else " (description)")
        for scope, t in tables:
            p = t[(a, b)]
            if not p["n"]:
                out.append(f"| {name} | {scope} | 0 | 0 |" + " |" * (len(cols) - 4))
                continue
            x, y = p["votes"]
            pv = (f"{binom_p(x, x + y):.3f} | " if i + 1 in read and scope.startswith("All") and x + y else " | ") if read else ""
            two = lambda k, f: f"{p[k + '_a']:{f}} / {p[k + '_b']:{f}}"  # noqa: E731
            out.append(f"| {name} | {scope} | {p['n']} | {p['storms']} | {x} to {y} | {pv}{two('me', '+.1f')} | {two('mae', '.1f')} | "
                       f"{two('mean', '.1f')} | {p['mean_rep']:.1f} |")
    return out + [""]


def outcome_lines(o, tab, regions):
    n, base = o
    where = ""
    if n in (1, 2):
        side = 1 if n == 1 else -1
        off = [g for g, t in regions if sum(t[READ[1]]["votes"]) >= LEAN_VOTES
               and side * (t[READ[1]]["votes"][0] - t[READ[1]]["votes"][1]) < 0]
        if off:
            where = f" This is for {' and '.join(g for g in REGIONS if g not in off)} only: the votes in {' and '.join(off)} lean the other way."
    if n == 1:
        return [f"**Outcome 1, a proposal to Aybars:** next-morning amounts at these sites start from {base}, as an `observed` card naming the "
                f"run it was tested on (section 11, \"Windows and runs\").{where}"]
    if n == 2:
        return ["**Outcome 2, a proposal to Aybars:** stop leaning on the Utah chart for next-morning amounts; its use for timing stands. Decide "
                f"with it what happens to the Alta long-NW-flow trial card (`DECISIONS.md`, Dec 16), whose floor is the RRFS mean.{where}"]
    x, y = tab[READ[1]]["votes"]
    return [f"**Outcome 3: not shown, no change.** Pair 1 has {x + y} votes. If the mix truly wins 60% of storms, about 45 votes show it only 1 "
            "time in 7; at 70% about 3 in 5; at 80% nearly always. So this is not \"no use\". The test carries on next season, on new "
            "storms only, if Aybars wants it."]


def hold_look(rows, n, date, through, look1):
    """(markdown, {1, 2, 3: passed()}) from the rows through the look's last morning."""
    ids, jids = storm_ids(rows), storm_ids(rows, joined=True)
    main, joined = pair_table(rows, "main", ids), pair_table(rows, "main", jids)
    regions = [(g, pair_table([r for r in rows if r["region"] == g], "main", ids)) for g in REGIONS]
    res = {i: passed(main[p], joined[p]) for i, p in READ.items()}
    fixed = look1 is not None and bool(look1[1])
    read = [] if fixed else [i for i, p in READ.items() if sum(main[p]["votes"]) >= MIN_VOTES]
    out = [f"## Look {n}: {date:%b %-d %Y}, reports through {through:%b %-d}", "",
           "Look 1 already passed and fixed the outcome, so this look is a description." if fixed else
           "This look decides every pair." if n == 2 else "Only a pass of pair 1 is final here; without one, look 2 (Apr 30 2027) decides.", ""]
    for i, p in READ.items():
        x, y = main[p]["votes"]
        jx, jy = joined[p]["votes"]
        verdict = ("A description" if fixed else f"{res[i]} passes" if res[i] else "no pass" if i in read else "Too few storms: a description")
        pv = lambda k, n: f" (P {binom_p(k, n):.3f})" if i in read else ""  # noqa: E731,B023
        out.append(f"- Pair {i}, {p[0]} against {p[1]}: {x} to {y}{pv(x, x + y)}; regions joined {jx} to {jy}{pv(jx, jx + jy)}. **{verdict}.**")
    out.append("")
    if not fixed and (n == 2 or res[1]):
        out += outcome_lines(outcome(look1, res) if n == 2 else outcome(res, None), main, regions) + [""]
    chart = pair_table(rows, "chart", ids)
    lean = lambda t: t[READ[2]]["votes"][0] - t[READ[2]]["votes"][1]  # noqa: E731
    if lean(main) < 0 <= lean(chart):
        out += ["The chart loses to NBM at the resort's point but not at its own point, so the place it is drawn for may be why.", ""]
    out += table_lines("The reading: NBM and HRRR at the resort, the chart where it is drawn",
                       "Pairs 2 and 3 share rows with pair 1 and only support it."
                       + (" P is nominal: one weather system can vote in two regions." if read else ""),
                       [("All, by region storm", main), ("All, regions joined", joined), *regions], read)
    out += table_lines("Everything at the chart's own point (description)", "", [("All", chart)])
    out += table_lines("From the 06z run, the one the morning brief has (description)", "The reading's rows that also have the 06z values; at "
                       "Alta, and everywhere in daylight time, the reading already uses the 06z run.", [("All", pair_table(rows, "early", ids))])
    big = {(r["site"], r["day"]) for r in rows if r["selected"] and r["top"] >= HUGE - EPS}
    out += table_lines('Rows where one of the three said 6"+ (description)', "", [("All", pair_table(rows, "main", {k: v for k, v in ids.items() if k in big}))])
    nid = {(r["site"], r["day"]): (r["site"], r["day"]) for r in rows if r["site"] in NIGHT and r["since_close"] is not None}
    night = lambda xs: pair_table(xs, "night", nid, "since_close")  # noqa: E731
    out += table_lines("The night before: 18z run, lift close to the report (description)", "Mornings whose report prints the snow since the "
                       "lifts closed, a printed 0 included, each its own unit: Steamboat's summit and Copper. The hours start at 4 pm, so up to 1 h "
                       "after lift close is missed at Steamboat and up to 1.5 h at Copper, which does not say which close it counts from.",
                       [("All", night(rows)), *((NAMES[s], night([r for r in rows if r["site"] == s])) for s in NIGHT)])
    return "\n".join(out).rstrip() + "\n", res


def ready(rows, through, today):
    """"" when a look can be settled, else what it waits for (header, "A look date is settled")."""
    last = [r for r in rows if r["day"] == through]
    late = any({"nbm", "hrrr"} & set(r["lost"]) and (today - r["day"]).days < SAVE_LIMIT for r in rows)
    return " and ".join([f"the reports of {through:%b %-d}"] * (not last or any("report-wait" in r["lost"] for r in last))
                        + ["NBM or HRRR hours that are not saved yet"] * late)


def put(path, text):
    """Write a file whole or not at all."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


# ---------------------------------------------------------------- the run
def run(main_dir, archive, runs_dir, today):
    if today > ss.SEASON_END:
        print(f"utah_rrfs_score: the test's season ended on {ss.SEASON_END}; the last page stays")
        return 0
    main_dir, archive = pathlib.Path(main_dir), pathlib.Path(archive)
    rows = build(main_dir, runs_dir, today)
    if not any(r["main"]["N"] is not None and r["main"]["H"] is not None for r in rows):
        print("utah_rrfs_score: no saved NBM and HRRR run found; the last page stays")
        return 1
    scores, latest = archive / "scores", archive / "latest"
    scores.mkdir(parents=True, exist_ok=True)
    latest.mkdir(parents=True, exist_ok=True)
    ledger_p = scores / "utah-rrfs-looks.csv"
    ledger = list(csv.DictReader(io.StringIO(ledger_p.read_text()))) if ledger_p.exists() else []
    look_p = {n: scores / f"utah-rrfs-look{n}.md" for n in (1, 2)}
    for n, p in look_p.items():
        if p.exists() and f"look {n}" not in {r["kind"] for r in ledger}:   # killed between a look file and its ledger line
            ledger.append(dict(zip(LOOK_COLS, re.search(r"<!-- ledger: (.*) -->", p.read_text())[1].split(","))))
    held = {r["kind"]: {i: r[f"pair{i}"] for i in READ} for r in ledger if r["kind"] != "count only"}
    done, wait = {r["date"] for r in ledger}, ""

    def write_ledger():
        buf = io.StringIO()
        w = csv.DictWriter(buf, LOOK_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(ledger)
        put(ledger_p, buf.getvalue())

    def settle(date, through, kind, xs, res, n=0, text=""):
        row = [date.isoformat(), through.isoformat(), kind, n_storms(xs), sum(r["selected"] for r in xs), *(res[i] for i in READ),
               dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ")]
        if n:
            put(look_p[n], f"{text}\n<!-- ledger: {','.join(map(str, row))} -->\n")
        ledger.append(dict(zip(LOOK_COLS, row)))
        write_ledger()

    for date in [*TENTHS, LAST]:
        final = date == LAST
        if date > today or date.isoformat() in done or (not final and "look 1" in held):
            continue
        through = date if final else date - DAY
        xs = [r for r in rows if r["day"] <= through]
        why = ready(xs, through, today)
        if why:
            wait = f"The {date:%b %-d} check waits for {why}."
            break
        if not final and n_storms(xs) < LOOK_STORMS:
            settle(date, through, "count only", xs, {i: "" for i in READ})
            continue
        n = 2 if final else 1
        text, res = hold_look(xs, n, date, through, held.get("look 1"))
        held[f"look {n}"] = res
        settle(date, through, f"look {n}", xs, res, n, text)

    counts = count_rows(rows)
    looks = [p for n, p in look_p.items() if f"look {n}" in held]
    out = ["# Does the Utah RRFS chart help next-morning snow amounts?", "",
           f"Generated {today:%b %-d %Y} by `pipeline/utah_rrfs_score.py`. Rules, fixed before any comparison: `research/PLAN.md` section 11.", ""]
    if not looks:
        out += ["Changes nothing today. Until enough storms are in, this page shows how much has been collected and nothing about how the forecasts "
                f"did. First check: the first 10th of a month with {LOOK_STORMS}+ storms; last: Apr 30 2027.", ""]
    if wait:
        out += [wait, ""]
    for p in looks:
        out += [p.read_text()]
    clocks = sf.report_clocks(main_dir)
    for s in [s for s, j in JOINED.items() if j is None and clocks.get(s)]:
        out += [f"{NAMES[s]} now has a report time in `obs.json`: enter its first morning in `JOINED` (`utah_rrfs_score.py`) to add it.", ""]
    out += count_lines(rows, counts)
    newest = {m: max((r["run"] for r in rows if r["main"][m] is not None), default="none") for m in "UNH"}
    out += ["", f"Newest run used: chart {newest['U']}, NBM {newest['N']}, HRRR {newest['H']} (UTC)."]
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows([("measure", "scope", "count"), *counts])
    (scores / "utah-rrfs-counts.csv").write_text(buf.getvalue())
    if ledger:
        write_ledger()
    (latest / "utah-rrfs.md").write_text("\n".join(out) + "\n")
    print(f"utah_rrfs_score: {sum(r['selected'] for r in rows)} rows, {n_storms(rows)} storms")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: utah_rrfs_score.py MAIN ARCHIVE RUNS")
    sys.exit(run(*sys.argv[1:], dt.datetime.now(sf.MT).date()))
