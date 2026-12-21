#!/usr/bin/env python3
"""Tests for rarity_cycles.py, fixed windows (run: python3 pipeline/test_rarity_cycles.py). Synthetic fixtures only."""
import contextlib, datetime as dt, io, json, os, pathlib, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import rarity_cycles as rc

D = dt.date
FAILS = []


def ok(cond, what):
    if not cond:
        FAILS.append(what)
        print("FAIL", what)


def rows_from(resort, start, codes, est="no"):
    """codes: list of snow_in strings; None = no row that day; ("yes", "4") = a row with that estimated value."""
    out, d = [], start
    for c in codes:
        if c is not None:
            e, s = c if isinstance(c, tuple) else (est, c)
            out.append({"resort": resort, "date": d.isoformat(), "snow_in": s, "estimated": e})
        d += dt.timedelta(days=1)
    return out


def days_of(codes, start=D(2023, 1, 1)):
    days, *_ = rc.build_days(rows_from("R", start, codes))
    return days["R"]


# --- a. report mornings, gaps, duplicates (no storm-day threshold: every report morning counts, Dec 20) ---
ok(rc.classify_row({"estimated": " No ", "snow_in": "4"}) == (rc.REPORT, 4.0), "a: estimated ' No ' is a report")
for e in ("yes", "unknown", ""):
    ok(rc.classify_row({"estimated": e, "snow_in": "4"})[0] == rc.GAP, f"a: estimated {e!r} is a gap")
for s_ in ("T", "trace", " TRACE "):
    ok(rc.classify_row({"estimated": "no", "snow_in": s_}) == (rc.REPORT, 0.0), f"a: {s_!r} is a report of 0")
for s_, v in (("0", 0.0), ("1.0", 1.0), ("2.9", 2.9), ("3.0", 3.0), ("14", 14.0)):
    ok(rc.classify_row({"estimated": "no", "snow_in": s_}) == (rc.REPORT, v), f"a: {s_} is a report morning, value kept")
ok(not any(hasattr(rc, x) for x in ("ACTIVE_MIN", "DRY_TO_CLOSE", "LENGTH_MAX", "FLAG_DAYS", "cycles_for")),
   "a: storm-day threshold, cycle rules, flag and length check are gone")
for s_ in ("", "abc", "-2", "nan", "1e3"):
    ok(rc.classify_row({"estimated": "no", "snow_in": s_})[0] == rc.GAP, f"a: snow {s_!r} is a gap")
dup = rows_from("R", D(2023, 1, 1), ["5", "5"]) + rows_from("R", D(2023, 1, 1), ["5", "7"])
days, ident, confl, _ = rc.build_days(dup)
ok((ident, confl) == (1, 1), "a: duplicate counts identical 1, conflicting 1")
ok(days["R"][D(2023, 1, 1)] == (rc.REPORT, 5.0), "a: identical duplicate counts once")
ok(days["R"][D(2023, 1, 2)][0] == rc.GAP, "a: conflicting duplicate is a gap")

# --- b. seasons ---
ok(rc.season_of(D(2025, 6, 30)) == 2024 and rc.season_of(D(2025, 7, 1)) == 2025, "b: season turns Jul 1")
ok(rc.season_name(2025) == "2025\u201326" and rc.season_name(1999) == "1999\u201300", "b: season names")
# a window's season is its first day's: a 3-day window Jun 30 – Jul 2 belongs to the season ending Jun 30
w = rc.windows_for(days_of(["4", "4", "4"], start=D(2023, 6, 30)), 3)
ok(len(w) == 1 and w[0]["season"] == 2022 and w[0]["first"] == D(2023, 6, 30), "b: window season from its first day")

# --- c. window lengths and totals (rules 1, 2) ---
ok(rc.WINDOWS == (3, 5, 7), "c: window lengths 3, 5, 7 days")
dd = days_of(["1", "2", "T", "4", "0", "5", "1"])
ok(rc.window_sums(dd, 3) == {D(2023, 1, 3): 3.0, D(2023, 1, 4): 6.0, D(2023, 1, 5): 4.0, D(2023, 1, 6): 9.0,
                             D(2023, 1, 7): 6.0}, f"c: 3-day totals are the sum of the 3 mornings: {rc.window_sums(dd, 3)}")
ok(rc.window_sums(dd, 7) == {D(2023, 1, 7): 13.0}, "c: one 7-day window over seven mornings")
ok(rc.window_sums(dd, 5)[D(2023, 1, 5)] == 7.0, "c: 5-day total")
# a gap morning (estimated, unreadable, or no row) skips every window holding it, and adds nothing
for gap in (("yes", "9"), ("no", "abc"), None):
    g = rc.window_sums(days_of(["4", "4", gap, "4", "4", "4", "4"]), 3)
    ok(sorted(g) == [D(2023, 1, 6), D(2023, 1, 7)] and set(g.values()) == {12.0},
       f"c: gap {gap!r} skips each window holding it: {g}")

# --- d. one window per storm: the climo lane's declustering (rule 3) ---
for W, gap_ok in ((3, 5), (5, 9), (7, 13)):
    for apart, kept in ((gap_ok, 2), (gap_ok - 1, 1)):
        sums = {D(2023, 1, 1): 20.0, D(2023, 1, 1) + dt.timedelta(days=apart): 10.0}
        got = rc.decluster(sums, W)
        ok(len(got) == kept, f"d: W={W}: ends {apart} days apart keep {kept} (2W-1 = {gap_ok})")
sums = {D(2023, 1, 1): 5.0, D(2023, 1, 3): 9.0, D(2023, 1, 9): 9.0, D(2023, 1, 5): 9.0}
ok(rc.decluster(sums, 3) == [(D(2023, 1, 3), 9.0), (D(2023, 1, 9), 9.0)],
   f"d: biggest first, ties by earlier end, spacing 5: {rc.decluster(sums, 3)}")
# a long run of 4" mornings is not one unit: 20 days give 3-day windows ending days 3, 8, 13, 18 and 7-day ones
# ending days 7 and 20
dd = days_of(["4"] * 20)
w3 = rc.windows_for(dd, 3)
w7 = rc.windows_for(dd, 7)
ok([(w["first"].day, w["total"]) for w in w3 if w["total"] > 0] == [(1, 12.0), (6, 12.0), (11, 12.0), (16, 12.0)],
   f"d: 20 storm days -> four 3-day windows: {[(w['first'], w['total']) for w in w3]}")
ok([(w["first"].day, w["total"]) for w in w7] == [(1, 28.0), (14, 28.0)], f"d: two 7-day windows: {w7}")
# mirrors build_climo.events() (no import in the script): the two agree on a fixture with ties
import build_climo
vals = [(i * 37 % 23) / 2 for i in range(150)]          # 0..11 in half inches, many ties
fx = {D(2023, 11, 1) + dt.timedelta(days=i): v for i, v in enumerate(vals)}
for W in rc.WINDOWS:
    mine = [e for e, _ in rc.decluster(fx, W)]
    theirs = [e for e, _ in build_climo.events(None, "x", W, float("-inf"), sums={d: {"x": v} for d, v in fx.items()})]
    ok(mine == theirs and len(mine) > 5, f"d: W={W}: decluster agrees with build_climo.events ({len(mine)} kept)")

# --- e. ranked set (rule 4) ---
def win(season, first, total):
    return {"season": season, "first": first, "total": total}


s = rc.summarise([win(2023, D(2023, 11, 15), 6.0), win(2023, D(2024, 4, 15), 8.0), win(2023, D(2023, 11, 14), 9.0),
                  win(2024, D(2024, 4, 16), 9.0), win(2023, D(2024, 1, 5), 5.9), win(2023, D(2024, 1, 6), 20.0)],
                 {2023})
ok(s["n"] == 3, "e: 6.0 kept, 5.9 out, first day Nov 15 and Apr 15 in, Nov 14 and Apr 16 out")
s2 = rc.summarise([win(2023, D(2024, 1, 1), 10.0), win(2026, D(2027, 1, 1), 10.0)], {2023})
ok(s2["n"] == 1, "e: only the given (complete) seasons")
# the first day decides, not the end: a 3-day window ending Nov 16 starts Nov 14 and is out
dd = days_of(["0"] * 10 + ["3", "3", "3"] + ["0"] * 10, start=D(2023, 11, 4))
ok([w["first"] for w in rc.windows_for(dd, 3) if w["total"] >= 6] == [D(2023, 11, 14)]
   and rc.summarise(rc.windows_for(dd, 3), {2023})["n"] == 0, "e: a window starting Nov 14 is out of the ranked set")
# declustering runs before the date filter: the bigger Nov 13–15 window blocks Nov 15–17 (RARITY.md §5 rule 4)
dd = days_of(["0"] * 9 + ["5", "5", "5", "1", "1"] + ["0"] * 9, start=D(2023, 11, 4))
ws = rc.windows_for(dd, 3)
ok([w["first"] for w in ws if w["total"] >= 6] == [D(2023, 11, 13)] and rc.summarise(ws, {2023})["n"] == 0,
   f"e: kept windows are chosen first, then the first-day filter: {[(w['first'], w['total']) for w in ws][:3]}")
# windows skipped for gaps: counted over windows starting Nov 15 – Apr 15 inside the season's walked span
codes = ["2"] * 30
codes[12] = ("yes", "4")
dd = days_of(codes, start=D(2023, 11, 10))           # walked Nov 10 – Dec 9; gap on Nov 22
ok(rc.gap_skips(dd, 3, {2023}) == (3, 23), f"e: 3-day: 3 skipped of 23 (Nov 15 – Dec 7 starts): {rc.gap_skips(dd, 3, {2023})}")
ok(rc.gap_skips(dd, 7, {2023}) == (7, 19), f"e: 7-day: 7 skipped of 19: {rc.gap_skips(dd, 7, {2023})}")
ok(rc.gap_skips(dd, 3, {2022}) == (0, 0), "e: other seasons not counted")

# --- f. percentile ---
ok(rc.rank(10, [5, 10, 10, 20]) == 50.0, "f: ties count half")
ok(rc.rank(25, [5, 10]) == 100.0 and rc.rank(1, [5, 10]) == 0.0, "f: above all / below all")
S = [5, 10]
rc.rank(7, S)
ok(S == [5, 10], "f: ranking does not add to the set")

# --- g. cuts and labels ---
S = [float(x) for x in range(1, 101)]      # rank(x) = x - 0.5
cuts = rc.cuts_for(S)
ok(cuts == {"notable": 76.0, "rare": 91.0, "very rare": 98.0}, f"g: cuts on 1..100 {cuts}")
ok(rc.cut_for(97, [6.0, 7.0]) is None, "g: no member reaches 97 -> none")
ok(rc.cut_for(75, [6.0, 7.0]) == 7.0, "g: 75 on two cycles")
ok([rc.label(x, S) for x in (98, 97.9, 91, 76, 75.9, 74.9)] ==
   ["very rare", "very rare", "rare", "notable", "notable", "common"],
   "g: labels from percentile: 97.9 ranks p97 (very rare) though the very-rare cut is 98")
ok(rc.label(50, []) == "unavailable", "g: empty set -> unavailable")
# label follows the forecast's own percentile, not the next member up (PR 77 review point 1)
G = [float(x) for x in range(6, 15)] + [20.0]
ok(rc.rank(15, G) == 90.0 and rc.cuts_for(G)["rare"] == 20.0 and rc.label(15, G) == "rare",
   "g: 15 between 14 and 20 ranks p90 -> rare though the rare cut is 20")
ok(rc.label(14, G) == "notable" and rc.label(13.5, G) == "notable" and rc.label(12.9, G) == "common",
   "g: gaps: 13.5 sits at p80 -> notable; 12.9 at p70 -> common")
ok(rc.label(10, [5, 5, 5, 10]) == "notable" and rc.label(10, [10, 10, 10, 10]) == "common",
   "g: ties count half: p87.5 notable; an all-tied set is p50, common")
for x in G:                                  # members: label from rank agrees with the cuts
    c = rc.cuts_for(G)
    by_cut = next((n for n, _ in reversed(rc.TIERS) if c[n] is not None and x >= c[n]), "common")
    ok(rc.label(x, G) == by_cut, f"g: member {x} label matches cuts")
# a cut lost, not moved (PR 77 review point 2): 17 distinct cycles reach p97, 16 do not
A = [float(x) for x in range(17)]
B = [float(x) for x in range(16)]
m = rc.tier_changes(A, B)
ok(rc.cuts_for(A)["very rare"] == 16.0 and rc.cuts_for(B)["very rare"] is None and m["only_in_one"] == ["very rare"]
   and "very rare" not in m["label_differs"], f"i: a lost cut is reported as only in one set, not as a tier change: {m}")
# (notable and rare do change tier here: B's notable cut 12 ranks p73.5, common, in A)
ok(m["label_differs"] == ["notable", "rare"], f"i: 0..16 vs 0..15: notable and rare cuts change tier: {m}")
# label() gives a tier only when the set has a cut for it (PR 77 review of 01219a8, error 4)
ok(rc.label(6.5, [6.0]) == "common" and rc.label(6.0, [6.0]) == "common",
   "g: n=1: no cut exists, so above the one member is common, not very rare")
ok(rc.label(9, [6.0, 7.0, 8.0]) == "notable", "g: n=3: above all reaches only the notable cut (8)")
S16 = [float(x) for x in range(1, 17)]
ok(rc.cuts_for(S16)["very rare"] is None and rc.cuts_for(S16)["rare"] == 15.0 and rc.label(20, S16) == "rare"
   and rc.label(16, S16) == "rare", "g: n=16: no very-rare cut; above every member is rare")
S17 = [float(x) for x in range(1, 18)]
ok(rc.cuts_for(S17)["very rare"] == 17.0 and rc.label(20, S17) == "very rare" and rc.label(16.5, S17) == "rare",
   "g: n=17: very-rare cut exists (the largest member); above it is very rare")
ok(rc.label(10, [10.0] * 4) == "common" and rc.label(11, [10.0] * 4) == "common",
   "g: all tied: no cut, above them common")

# --- h. season check (rule 6) ---
cs = [win(2020, D(2021, 1, d), t) for d, t in ((1, 30), (5, 20), (9, 10), (13, 8))] + \
     [win(2021, D(2022, 1, d), t) for d, t in ((1, 40), (5, 12), (9, 6))] + \
     [win(2022, D(2023, 1, d), t) for d, t in ((1, 50), (5, 7))]
s = rc.summarise(cs, {2020, 2021, 2022})
ok(s["season_check_seasons"] == 2 and s["median_best"] == 35 and s["median_third_best"] == 8,
   "h: seasons with 3+ ranked windows; medians of best and third-best")
ok(all(type(s[k]) is float for k in ("median_best", "median_third_best")), "h: medians are always floats")
s1 = rc.summarise([win(2020, D(2021, 1, d), t) for d, t in ((1, 30), (5, 20), (9, 10))], {2020})
ok(type(s1["median_best"]) is float and s1["median_best"] == 30.0, "h: odd-count medians are floats too")
ok(s["season_check_left_out"] == ["2022\u201323"], "h: season with <3 listed as left out")

# --- forecast use (rule 7; no code calls window_for, the scan applies it by hand) ---
ok([rc.window_for(n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 12)] == [3, 3, 3, 5, 5, 7, 7, 7, 7],
   "fc: 1-3 days -> W3, 4-5 -> W5, 6-7 -> W7, longer -> its best 7-day stretch against W7")
try:
    rc.window_for(0)
    ok(False, "fc: a 0-day cycle is refused")
except ValueError:
    pass

# --- end to end: CSV with BOM, complete seasons, without 2025-26, no leaks ---
def season_rows(resort, year, totals, est="no"):
    """One season: a dry Nov 1 – Mar 31 with storms of two snowy days (t/2 each) every 14 days from Dec 1, so each
    storm gives exactly one kept window of total t at every W (14 >= 2*7-1)."""
    codes = ["0"] * 151
    for i, t in enumerate(totals):
        codes[30 + 14 * i] = f"{t / 2:g}"
        codes[31 + 14 * i] = f"{t / 2:g}"
    return rows_from(resort, D(year, 11, 1), codes, est)


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    rows = []
    base = [7.3, 9.1, 11.7, 13.9, 15.5, 17.7, 21.3, 25.1]
    for y in (2021, 2022, 2023, 2024):
        rows += season_rows("Alpha", y, [x + (y - 2021) * 0.2 for x in base])
    rows += season_rows("Alpha", 2025, [41.3, 45.9, 49.7, 53.1])         # outlier season moves the cuts
    rows += season_rows("Alpha", 2026, [99.9, 99.9, 99.9])                # current season (today 2026-12-20)
    rows += season_rows("Beta", 2024, [8.3, 10.5])
    p = t / "resort_daily_snow.csv"
    with p.open("w", encoding="utf-8-sig", newline="") as fh:
        fh.write("resort,date,snow_in,estimated\r\n")
        for r in rows:
            fh.write(f"{r['resort']},{r['date']},{r['snow_in']},{r['estimated']}\r\n")
    days_txt = {r["date"] for r in rows} - {"2026-12-20"}    # the run date is printed on purpose
    out = t / "out"
    res = rc.run([str(p)], str(out), D(2026, 12, 20))
    ok(all(list(r) == ["3-day", "5-day", "7-day"] for r in res.values()), "c: every resort has W = 3, 5, 7")
    a = res["Alpha"]["3-day"]
    ok(a["all"]["seasons"] == ["2021\u201322", "2022\u201323", "2023\u201324", "2024\u201325", "2025\u201326"],
       "b: complete seasons only (2026-27 left out); BOM header read")
    for wk in ("3-day", "5-day", "7-day"):
        aw = res["Alpha"][wk]
        ok(aw["all"]["n"] == 36 and aw["without_2025_26"]["n"] == 32, f"i: {wk}: one window per storm; without 2025-26 "
           f"drops that season: {aw['all']['n']}, {aw['without_2025_26']['n']}")
        ok("very rare" in aw["cuts_differ"]["label_differs"], f"i: {wk}: outlier season changes a cut's tier, marked")
        ok(aw["all"]["skipped_for_gaps"] == 0 and aw["all"]["windows_considered"] == 5 * (137 - (int(wk[0]) - 1)),
           f"e: {wk}: no gaps; windows considered = starts Nov 15 to W-1 days before the last report (Mar 31, or Mar 30 "
           f"in 2023-24's leap year), 137 days each of 5 seasons: {aw['all']['windows_considered']}")
    ok("2025\u201326" not in a["without_2025_26"]["seasons"], "i: season left out entirely")
    ok(res["Beta"]["3-day"]["all"]["cuts"]["very rare"] is None, "g: small set -> none")
    md = (out / "resort_windows.md").read_text(encoding="utf-8")
    js = (out / "resort_windows.json").read_text(encoding="utf-8")
    ok(not (out / "resort_cycles.md").exists(), "outputs renamed resort_windows.*")
    ok("none (no member reaches threshold)" in md, "g: md says none (no member reaches threshold)")
    ok("fewer than 3 windows" in md, "g: md warns when very rare rests on <3")
    ok(all(f"### {w}-day windows" in md for w in (3, 5, 7)), "md: a section per window length")
    ok("RARITY.md" in md and "2026-12-20" in md and "resort_daily_snow.csv" in md and str(t) not in md,
       "header: pointer, run date, file name not path")
    ok("Length check" not in md and "length_check" not in json.loads(js) and "median_length_rare" not in js,
       "no length check in the outputs")
    ok("A cut changes tier without 2025" in md and "Cut moves more than 1.0" not in md, "i: md marks the resort")
    ok("one window's total" in md and "largest window on record" in md and "mean of two" in md,
       "wording: md says each cut and median is one window's total (PR 77 review of 01219a8, error 2)")
    ok("one window's total" in rc.__doc__ and "largest window on record" in rc.__doc__, "wording: docstring")
    leaked = [d for d in days_txt if d in md or d in js]
    ok(not leaked, f"no fixture dates in outputs: {leaked[:3]}")
    allowed = set()
    for r in (rw for per_w in res.values() for rw in per_w.values()):
        for k in ("all", "without_2025_26"):
            s = r[k]
            allowed |= {v for v in s["cuts"].values() if v is not None}
            allowed |= {s["median_best"], s["median_third_best"]}
    allowed.discard(None)
    totals = {round(x + (y - 2021) * 0.2, 4) for x in base for y in range(2021, 2025)} | \
             {41.3, 45.9, 49.7, 53.1, 99.9, 8.3, 10.5}
    leaked_tot = [x for x in totals - allowed if f"{x:.1f}" in md or json.dumps(x) in js]
    ok(not leaked_tot, f"no per-window totals beyond the aggregates: {leaked_tot[:5]}")
    # refuse --out inside private/
    for bad in (t / "private" / "x", t / "Private"):
        try:
            rc.run([str(p)], str(bad), D(2026, 12, 20))
            ok(False, f"refuses out {bad}")
        except SystemExit:
            ok(not bad.exists(), f"refused out {bad} writes nothing")
    # --check prints aggregates only, never a row or date
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc.main(["--check", "--inputs", str(p)])
    txt = buf.getvalue()
    ok("columns resort_daily_snow.csv: resort, date, snow_in, estimated; 0 other column(s)" in txt,
       "check: column names")
    # --check prints the fixed column names and a count, never a raw header cell (PR 77 review of 01219a8)
    x = t / "extra.csv"
    x.write_text("resort,date,snow_in,estimated,2019-01-01\nAlpha,2023-01-01,4,no,z\n", encoding="utf-8")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc.main(["--check", "--inputs", str(x)])
    txt_x = buf.getvalue()
    ok("2019-01-01" not in txt_x and "columns extra.csv: resort, date, snow_in, estimated; 1 other column(s)" in txt_x,
       f"check: an extra header cell is counted, never printed: {txt_x.splitlines()[:1]}")
    ok("Alpha: " in txt and "duplicate resort-dates: identical 0, conflicting 0" in txt, "check: aggregates")
    ok(not [d for d in days_txt if d in txt], "check prints no dates")
    ok("2021\u201322 151" in txt, "check: report mornings per season")
    # --check counts invalid values by category and never echoes them (PR 77 review point 3)
    m = t / "misplaced.csv"
    m.write_text("resort,date,snow_in,estimated\nAlpha,2019-01-01,2019-01-02,maybe-2019-01-03\n"
                 "Alpha,2019-01-04,-2,no\nAlpha,2019-01-05,abc,\n", encoding="utf-8")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc.main(["--check", "--inputs", str(m)])
    txt = buf.getvalue()
    ok(not [d for d in ("2019-01-01", "2019-01-02", "2019-01-03", "2019-01-04", "2019-01-05", "abc", "maybe")
            if d in txt], "check: a misplaced date or odd token is never printed")
    ok("snow_in values by category: number 0, trace 0, blank 0, negative 1, date-like 1, other 1" in txt
       and "estimated values by category: no 1, yes 0, unknown 0, blank 1, other 1" in txt,
       f"check: invalid values counted by category")
    # missing column refused
    q = t / "bad.csv"
    q.write_text("resort,day,snow_in,estimated\n", encoding="utf-8")
    try:
        rc.read_rows([str(q)])
        ok(False, "missing column refused")
    except SystemExit:
        pass
    # malformed inputs refused without echoing a cell (PR 77 review round 2, point 1)
    for name, body in (("shifted.csv", "resort,date,snow_in,estimated\n2019-01-02,2019-01-01,8,no\n"),
                       ("headerless.csv", "Alpha,2019-01-06,8,no\n")):
        q = t / name
        q.write_text(body, encoding="utf-8")
        for args in (["--check", "--inputs", str(q)], ["--inputs", str(q), "--out", str(t / "o2")]):
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc.main(args)
                ok(False, f"{name}: refused ({args[0]})")
            except SystemExit as e:
                msg = str(e.code) + buf.getvalue()
                ok(not [x for x in ("2019-01-01", "2019-01-02", "2019-01-06", "Alpha") if x in msg],
                   f"{name}: refusal echoes no cell ({args[0]}): {msg}")
        ok(not (t / "o2").exists(), f"{name}: nothing written")

# --- i. 2025-26 mark is a tier test, not a 1.0" move (PR 77 review of 01219a8, error 1) ---
A = [10.0 * k for k in range(1, 101)]               # cuts 760 / 910 / 980
B = [x + 5.0 for x in A]                            # every cut 5" higher, same tier either way
ok(rc.tier_changes(A, B) == {"label_differs": [], "only_in_one": []},
   "i: cuts 5\" apart but each keeps its tier against the other set: not marked")
C = [float(x) for x in range(1, 101)]               # rare cut 91
D2 = [x for x in C if x not in (89.0, 90.0)] + [91.5, 91.6]   # rare cut 91.6: 0.6" apart
ok(rc.cuts_for(D2)["rare"] == 91.6 and rc.label(91.0, D2) == "notable" and "rare" in rc.tier_changes(C, D2)["label_differs"],
   "i: rare cut 0.6\" apart but 91 ranks notable in the other set: marked")

# --- default run: category counts on stdout; a file with no report morning stops (review addition 7) ---
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    good = t / "good.csv"
    good.write_text("resort,date,snow_in,estimated\nAlpha,2023-01-01,4,no\n", encoding="utf-8")
    for name, body in (("slashdates.csv", "resort,date,snow_in,estimated\nBeta,1/5/2024,8,no\nBeta,1/6/2024,9,no\n"),
                       ("falsy.csv", "resort,date,snow_in,estimated\nBeta,2024-01-05,8,False\nBeta,2024-01-06,9,False\n")):
        q = t / name
        q.write_text(body, encoding="utf-8")
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc.main(["--inputs", str(good), str(q), "--out", str(t / "o3"), "--today", "2026-12-20"])
            ok(False, f"run: {name} with no report morning stops nonzero")
        except SystemExit as e:
            ok(e.code not in (0, None) and name in str(e.code), f"run: {name} stops nonzero, named: {e.code}")
        out_txt = buf.getvalue()
        ok("estimated values by category:" in out_txt and "rows with an unreadable date:" in out_txt,
           f"run: {name}: counts printed")
        ok(not [v for v in ("1/5/2024", "False", "2024-01-05") if v in out_txt], f"run: {name}: no raw value printed")
        ok(not (t / "o3").exists(), f"run: {name}: nothing written")
    ok("rows with an unreadable date: 2" in rc.run_counts([str(good), str(t / "slashdates.csv")])[0][1]
       and "other 2" in rc.run_counts([str(t / "falsy.csv")])[0][0], "run: counts match --check categories")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc.main(["--inputs", str(good), "--out", str(t / "o4"), "--today", "2026-12-20"])
    ok("estimated values by category: no 1, yes 0, unknown 0, blank 0, other 0" in buf.getvalue()
       and (t / "o4" / "resort_windows.md").exists(), "run: a good file prints counts and writes")
ok(rc.fmt_cut(rc.cuts_for([10.0] * 100)["notable"]) == "none (no member reaches threshold)",
   "g: 100 identical totals: no cut, worded as no member reaching it")

# A forecast just under a cut can already reach that tier (PR 84 review of 8caba08): synthetic, on the Alta 5-day shape, n = 64
# with 6 windows at or above a 55" rare cut. 54.9" ranks 58/64 = p90.625, rare, so SCAN.md never reads "not rare"
# off the cuts alone.
A64 = [6.0 + 0.75 * i for i in range(58)] + [55.0, 56.0, 60.0, 65.0, 74.0, 80.0]
ok(rc.cuts_for(A64)["rare"] == 55.0 and rc.rank(54.9, A64) == 90.625 and rc.label(54.9, A64) == "rare",
   "g: just under the rare cut ranks rare (Alta 5-day shape)")

# --- percentile marks and gap naming (RARITY.md §5, "Added: percentile marks and gap naming", Dec 21) ---
ok(rc.MARKS == (10, 20, 30, 40, 50, 60, 70, 80, 90, 95) and rc.MARKS_MIN_N == 40 and rc.GAP_NAME_PCT == 15,
   "m: marks, minimum set and gap threshold as fixed in RARITY.md §5")
S40 = [6.0 + x for x in range(40)]
ok(rc.marks_for(S40[:39]) is None and rc.marks_for(S40) is not None, "m: 39 windows print no marks, 40 do")
ok(rc.marks_for(S40) == {"p10": 10.0, "p20": 14.0, "p30": 18.0, "p40": 22.0, "p50": 26.0, "p60": 30.0, "p70": 34.0,
                         "p80": 38.0, "p90": 42.0, "p95": 44.0}, f"m: marks on 6..45: {rc.marks_for(S40)}")
ok(rc.marks_for([10.0] * 40)["p50"] == 10.0 and rc.marks_for([10.0] * 40)["p60"] is None,
   "m: ties count half: 40 equal totals sit at p50, no higher mark")
TIED = [6.0 + (i * i * 7 % 61) // 2 for i in range(64)]     # whole inches, many ties
for name, S in (("tied", TIED), ("A64", A64), ("S40", S40)):
    mk = rc.marks_for(S)
    vs = [v for v in mk.values() if v is not None]
    ok(vs == sorted(vs) and list(mk.values())[:len(vs)] == vs, f"m: {name}: marks never fall as p rises: {mk}")
    ok(mk["p90"] == rc.cuts_for(S)["rare"], f"m: {name}: the p90 mark is the rare cut")
    # the reading rule: at or above a mark is at least p; under it, less than p plus half the tie just below
    for p in rc.MARKS:
        v = mk[f"p{p}"]
        if v is None:
            continue
        half = 50.0 * S.count(max([y for y in S if y < v], default=None)) / len(S)
        for x in [z / 4 for z in range(20, 340)]:
            r = rc.rank(x, S)
            ok(r >= p if x >= v else r < p + half, f"m: {name}: {x} against p{p} = {v} ranks {r}")


def page(per):
    """A build()-shaped result for one resort per name: {name: (skipped, considered)}, same at every window."""
    s0 = [win(2023, D(2023, 12, 1), x) for x in S40]
    return {n: {f"{W}-day": {"all": rc.summarise(s0, {2023}, sk, with_marks=True), "without_2025_26": rc.summarise(s0[:39], {2023}, (99, 100)),
                             "cuts_differ": {"label_differs": [], "only_in_one": []}} for W in rc.WINDOWS}
            for n, sk in per.items()}


pg = page({"Edge": (30, 200), "Over": (31, 200), "None": (0, 0)})
ok(rc.gap_named(pg) == [("Over", f"{W}-day", 15.5) for W in rc.WINDOWS],
   f"m: 15% exactly is not named, 15.5% is, by the all-seasons share: {rc.gap_named(pg)}")
md = rc.write_md(pg, ["x.csv"], D(2026, 12, 20))
ok("**Gap share above 15%**" in md and "- Over, 7-day: 15.5%" in md and "- Edge, " not in md, "m: page names the gap shares")
ok("- none\n" in rc.write_md(page({"Edge": (30, 200)}), ["x.csv"], D(2026, 12, 20)), "m: no share above 15% -> none")
ok('- Percentile marks: p10 10.0"; p20 14.0"' in md and 'p95 44.0"' in md
   and "not printed" not in md, "m: page prints the marks")
small = page({"Small": (0, 200)})
for r in small["Small"].values():
    r["all"] = rc.summarise([win(2023, D(2023, 12, 1), x) for x in S40[:39]], {2023}, with_marks=True)
ok("- Percentile marks: not printed (fewer than 40 windows)." in rc.write_md(small, ["x.csv"], D(2026, 12, 20)),
   "m: a small all-seasons set says why it has no marks")
# the highest mark printed may be under p95 (the top five of 40 tied): the total there is at its own mark's
# percentile, not the 95th (RARITY.md §5, Added, item 4)
TOP5 = S40[:35] + [60.0] * 5
ok(rc.marks_for(TOP5)["p95"] is None and rc.marks_for(TOP5)["p90"] == 60.0 and 90 <= rc.rank(60.0, TOP5) < 95,
   "m: with p95 none, the top mark is p90 and the total there ranks under 95")
ok("The p95 mark rests on 2 windows" in md, "m: p95 on fewer than 3 windows is called rough")
ok("up to 19 inch figures" in md and "up to 10 without" in md and "19 of its 40 window totals" in md
   and "most 19." in rc.__doc__ and "19 of its 40 window totals" in rc.__doc__,
   "m: page header and docstring count the figures over both season sets")

# the old figures are unchanged: a fixture run through main's script at 447074d (before the marks), values copied here
OLD = {'3-day': {'all': [75, 49, 894, 24.0, 28.0, 30.0, 18, 10, 4, 29.0, 22.0],
                 'without_2025_26': [63, 43, 745, 25.0, 28.0, 30.0, 15, 9, 3, 28.0, 22.0]},
       '5-day': {'all': [75, 81, 882, 30.0, 33.0, 37.0, 19, 7, 3, 33.0, 30.0],
                 'without_2025_26': [63, 71, 735, 30.0, 33.0, 39.0, 16, 6, 1, 32.0, 28.0]},
       '7-day': {'all': [50, 113, 870, 31.0, 35.0, 39.0, 12, 5, 1, 33.0, 30.0],
                 'without_2025_26': [42, 99, 725, 31.0, 35.0, 39.0, 9, 5, 1, 32.0, 28.0]}}
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    p = t / "f.csv"
    fx = [r for y in range(2020, 2026) for r in rows_from("Gamma", D(y, 11, 1), [
        ("yes", "3") if (i * 7 + y) % 53 == 0 else str((i * i * 31 + i * y) % 97 % 13 if (i // 4 + y) % 3 == 0 else 0)
        for i in range(165)])]
    p.write_text("resort,date,snow_in,estimated\n" + "".join(
        f"{r['resort']},{r['date']},{r['snow_in']},{r['estimated']}\n" for r in fx), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        res = rc.run([str(p)], str(t / "out"), D(2026, 12, 20))
    for wk, sets in OLD.items():
        for key, want in sets.items():
            s = res["Gamma"][wk][key]
            got = [s["n"], s["skipped_for_gaps"], s["windows_considered"], *s["cuts"].values(),
                   *s["at_or_above"].values(), s["median_best"], s["median_third_best"]]
            ok(got == want, f"m: {wk} {key}: figures as before the marks: {got}")
    out = "".join((t / "out" / f).read_text(encoding="utf-8") for f in ("resort_windows.md", "resort_windows.json"))
    ok(res["Gamma"]["3-day"]["all"]["percentile_marks"] and '"percentile_marks": {' in out, "m: fixture prints marks")
    # marks for the all-seasons set only, in the page and the JSON, though the other set also has 40+ windows here
    md, js = ((t / "out" / f).read_text(encoding="utf-8") for f in ("resort_windows.md", "resort_windows.json"))
    for wk, r in json.loads(js)["resorts"]["Gamma"].items():
        ok(r["all"]["percentile_marks"] and r["without_2025_26"]["n"] >= rc.MARKS_MIN_N
           and not {"percentile_marks", "p95_rests_on"} & set(r["without_2025_26"]), f"m: {wk}: JSON marks, all seasons only")
        sec = md.split(f"#### {wk}, without 2025")[1].split("\n#")[0]
        ok("Season check" in sec and "ercentile mark" not in sec and "p95" not in sec, f"m: {wk}: page marks, all seasons only")
        figs = [v for s in r.values() for k in ("cuts", "percentile_marks") for v in (s.get(k) or {}).values()] + \
               [r[k][m] for k in ("all", "without_2025_26") for m in ("median_best", "median_third_best")]
        ok(None not in figs and len(figs) - 1 == 19, f"m: {wk}: 19 inch figures over both sets (p90 is the rare cut)")
    leaked = [r["date"] for r in fx if r["date"] in out and r["date"] != "2026-12-20"]
    ok(not leaked and not rc.DATE_LIKE.search(out.replace("2026-12-20", "")), f"m: no dates in the output: {leaked[:3]}")

if FAILS:
    print(f"rarity_cycles: {len(FAILS)} failed")
    sys.exit(1)
print("rarity_cycles: all tests pass")
