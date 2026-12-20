#!/usr/bin/env python3
"""Tests for rarity_cycles.py (run: python3 pipeline/test_rarity_cycles.py). Synthetic fixtures only."""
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


def cycles(codes, start=D(2023, 1, 1)):
    days, *_ = rc.build_days(rows_from("R", start, codes))
    return rc.cycles_for(days["R"])


# --- a. report mornings, dry, gaps, duplicates ---
ok(rc.classify_row({"estimated": " No ", "snow_in": "4"}) == (rc.ACTIVE, 4.0), "a: estimated ' No ' is a report")
for e in ("yes", "unknown", ""):
    ok(rc.classify_row({"estimated": e, "snow_in": "4"})[0] == rc.GAP, f"a: estimated {e!r} is a gap")
for s in ("T", "trace", " TRACE "):
    ok(rc.classify_row({"estimated": "no", "snow_in": s}) == (rc.DRY, 0.0), f"a: {s!r} is dry 0")
ok(rc.classify_row({"estimated": "no", "snow_in": "0.9"})[0] == rc.DRY, "a: 0.9 is dry")
# storm (active) day is 3.0"+, the scorecard's storm morning (Aybars, Dec 20 2026, after the first run)
ok(rc.classify_row({"estimated": "no", "snow_in": "1.0"}) == (rc.DRY, 1.0), "a: 1.0 is dry (under 3), value kept")
ok(rc.classify_row({"estimated": "no", "snow_in": "2"}) == (rc.DRY, 2.0), "a: 2 is dry, value kept")
ok(rc.classify_row({"estimated": "no", "snow_in": "2.9"})[0] == rc.DRY, "a: 2.9 is dry")
ok(rc.classify_row({"estimated": "no", "snow_in": "3.0"}) == (rc.ACTIVE, 3.0), "a: 3.0 is a storm day")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_forecasts
ok(rc.ACTIVE_MIN == score_forecasts.SLICE_WET == 3.0, "a: storm day threshold is the scorecard's SLICE_WET")
for s in ("", "abc", "-2", "nan", "1e3"):
    ok(rc.classify_row({"estimated": "no", "snow_in": s})[0] == rc.GAP, f"a: snow {s!r} is a gap")
dup = rows_from("R", D(2023, 1, 1), ["5", "5"]) + rows_from("R", D(2023, 1, 1), ["5", "7"])
days, ident, confl, _ = rc.build_days(dup)
ok((ident, confl) == (1, 1), "a: duplicate counts identical 1, conflicting 1")
ok(days["R"][D(2023, 1, 1)] == (rc.ACTIVE, 5.0), "a: identical duplicate counts once")
ok(days["R"][D(2023, 1, 2)][0] == rc.GAP, "a: conflicting duplicate is a gap")
# a date with no row is a gap: two missing days inside an active run exclude the cycle (see d)
c = cycles(["4", None, None, "4"])
ok(len(c) == 1 and c[0]["gaps_inside"] == 2, "a: dates with no row are gap mornings")

# --- b. seasons ---
ok(rc.season_of(D(2025, 6, 30)) == 2024 and rc.season_of(D(2025, 7, 1)) == 2025, "b: season turns Jul 1")
ok(rc.season_name(2025) == "2025\u201326" and rc.season_name(1999) == "1999\u201300", "b: season names")
# a season's walk stops at its last report: Jun 29 active, Jul 1 active -> two seasons, two cycles
c = cycles(["4", "0", "4"], start=D(2023, 6, 29))
ok(len(c) == 2 and {x["season"] for x in c} == {2022, 2023}, "b: cycles do not cross Jul 1")

# --- c. cycles ---
c = cycles(["4", "0", "0", "3", "0", "0", "0", "5"])
ok(len(c) == 2 and c[0]["total"] == 7.0 and c[0]["length"] == 4, "c: two dry mornings keep it open; three close")
c = cycles(["4", "0", ("yes", "9"), "0", "3"])
ok(len(c) == 1 and c[0]["total"] == 7.0, "c: a gap is skipped in the dry count (dry, gap, dry stays open)")
c = cycles(["4", "0", ("yes", "9"), ("yes", "9"), ("yes", "9"), ("yes", "9"), "0", "3"])
ok(len(c) == 1, "c: gaps never close a cycle")
c = cycles(["4", "0.5", "T", "3"])
ok(c[0]["total"] == 7.5 and c[0]["length"] == 4, "c: dry mornings inside add their snow to total (§5: every report)")
c = cycles(["4", "1", "2", "5"])
ok(len(c) == 1 and c[0]["total"] == 12.0 and c[0]["length"] == 4, "c: 1-2\" mornings inside count in total")
c = cycles(["4", "2", "2", "2", "5"])
ok(len(c) == 2 and [x["total"] for x in c] == [4.0, 5.0], "c: three 1-2\" mornings end a cycle (they are dry)")
c = cycles(["4", "2", "0", "0", "0"])
ok(len(c) == 1 and c[0]["total"] == 4.0 and c[0]["length"] == 1,
   "c: dry mornings after the last storm day add nothing and do not lengthen it")
c = cycles(["2", "2", "4", "1", "3"])
ok(len(c) == 1 and c[0]["first"] == D(2023, 1, 3) and c[0]["total"] == 8.0,
   "c: a cycle opens on a storm day, not on 1-2\" mornings before it")
c = cycles(["4", "2", ("yes", "9"), "1", "3"])
ok(len(c) == 1 and c[0]["total"] == 10.0, "c: a gap inside adds nothing to total")
c = cycles(["4", "2", "1", "0", "3"])
ok(len(c) == 2 and c[0]["total"] == 4.0, "c: 2, 1, 0 are three dry mornings and close it; their snow is dropped")
c = cycles(["0", "4", "3", "0"])
ok(len(c) == 1 and c[0]["first"] == D(2023, 1, 2) and c[0]["last"] == D(2023, 1, 3), "c: ends on last active day")
c = cycles(["0", "4", "3"])
ok(len(c) == 1 and c[0]["total"] == 7.0, "c: open at season's last report ends there")

# --- d. gaps ---
c = cycles(["4", ("yes", "9"), "4"])
ok(c[0]["gaps_inside"] == 1, "d: one gap inside counted")
c = cycles(["0", "0", "0", "4", ("unknown", "1"), "0", ("yes", "1"), "4", "0", "0", "0"])
ok(c[0]["gaps_inside"] == 2, "d: gaps inside counted in total, not in a row")
c = cycles(["0", ("yes", "1"), ("yes", "1"), "0", "4", "4", "0", "0", "0", "0"])
ok(c[0]["flag_gaps"] == 2, "d: two gaps in the three days before -> flag count 2")
c = cycles(["0", "0", "0", "4", "4", "0", ("yes", "1"), "0", "0"])
ok(c[0]["flag_gaps"] == 1, "d: one gap around")

# --- e. ranked set (via summarise) ---
def cyc(season, first, total, gaps=0, flag=0, length=2):
    return {"season": season, "first": first, "total": total, "gaps_inside": gaps, "flag_gaps": flag,
            "length": length}


s = rc.summarise([cyc(2023, D(2023, 11, 15), 6.0), cyc(2023, D(2024, 4, 15), 8.0), cyc(2023, D(2023, 11, 14), 9.0),
                  cyc(2024, D(2024, 4, 16), 9.0), cyc(2023, D(2024, 1, 5), 5.9), cyc(2023, D(2024, 1, 6), 20.0, gaps=2),
                  cyc(2023, D(2024, 1, 9), 12.0, gaps=1, flag=2)], {2023})
ok(s["n"] == 3, "e: 6.0 kept, 5.9 out, Nov 15 and Apr 15 in, Nov 14 and Apr 16 out, gaps>1 out")
ok(s["excluded_for_gaps"] == 1 and s["flagged"] == 1, "d: excluded and flagged counts")
s2 = rc.summarise([cyc(2023, D(2024, 1, 1), 10.0), cyc(2026, D(2027, 1, 1), 10.0)], {2023})
ok(s2["n"] == 1, "e: only the given (complete) seasons")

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

# --- h. season check ---
cs = [cyc(2020, D(2021, 1, d), t) for d, t in ((1, 30), (5, 20), (9, 10), (13, 8))] + \
     [cyc(2021, D(2022, 1, d), t) for d, t in ((1, 40), (5, 12), (9, 6))] + \
     [cyc(2022, D(2023, 1, d), t) for d, t in ((1, 50), (5, 7))]
s = rc.summarise(cs, {2020, 2021, 2022})
ok(s["season_check_seasons"] == 2 and s["median_best"] == 35 and s["median_third_best"] == 8,
   "h: seasons with 3+ ranked cycles; medians of best and third-best")
ok(all(type(s[k]) is float for k in ("median_best", "median_third_best", "median_length_rare")),
   f"h: medians are always floats: {[type(s[k]).__name__ for k in ('median_best', 'median_third_best', 'median_length_rare')]}")
s1 = rc.summarise([cyc(2020, D(2021, 1, d), t, length=n)
                   for d, t, n in ((1, 30, 3), (5, 20, 5), (9, 10, 7), (13, 8, 2), (17, 7, 2))], {2020})
ok(type(s1["median_length_rare"]) is float and type(s1["median_best"]) is float,
   "h: odd-count medians are floats too")
ok(s["season_check_left_out"] == ["2022\u201323"], "h: season with <3 listed as left out")

# --- end to end: CSV with BOM, complete seasons, without 2025-26, no leaks ---
def season_rows(resort, year, totals, est="no"):
    """One season: a dry Nov 1 – Mar 31 with cycles of two active days (t/2 each) every 10 days from Dec 1."""
    codes = ["0"] * 151
    for i, t in enumerate(totals):
        codes[30 + 10 * i] = f"{t / 2:g}"
        codes[31 + 10 * i] = f"{t / 2:g}"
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
    a = res["Alpha"]
    ok(a["all"]["seasons"] == ["2021\u201322", "2022\u201323", "2023\u201324", "2024\u201325", "2025\u201326"],
       "b: complete seasons only (2026-27 left out); BOM header read")
    ok(a["all"]["n"] == 36 and a["without_2025_26"]["n"] == 32, "i: without 2025-26 drops that season")
    ok("2025\u201326" not in a["without_2025_26"]["seasons"], "i: season left out entirely")
    ok("very rare" in a["cuts_differ"]["label_differs"], "i: outlier season changes a cut's tier, marked")
    ok(res["Beta"]["all"]["cuts"]["very rare"] is None, "g: small set -> none")
    md = (out / "resort_cycles.md").read_text(encoding="utf-8")
    js = (out / "resort_cycles.json").read_text(encoding="utf-8")
    ok("none (no member reaches threshold)" in md, "g: md says none (no member reaches threshold)")
    ok("fewer than 3 cycles" in md, "g: md warns when very rare rests on <3")
    ok("RARITY.md" in md and "2026-12-20" in md and "resort_daily_snow.csv" in md and str(t) not in md,
       "header: pointer, run date, file name not path")
    ok("Length check passed" in md and "Length check failed" not in md
       and json.loads(js)["length_check"]["failed"] == [], "len: short cycles pass the length check")
    ok("A cut changes tier without 2025" in md and "Cut moves more than 1.0" not in md, "i: md marks the resort")
    ok("one cycle's total" in md and "largest cycle on record" in md,
       "wording: md says each cut and median is one cycle's total (PR 77 review of 01219a8, error 2)")
    ok("one cycle's total" in rc.__doc__ and "largest cycle on record" in rc.__doc__, "wording: docstring")
    leaked = [d for d in days_txt if d in md or d in js]
    ok(not leaked, f"no fixture dates in outputs: {leaked[:3]}")
    allowed = set()
    for r in res.values():
        for k in ("all", "without_2025_26"):
            s = r[k]
            allowed |= {v for v in s["cuts"].values() if v is not None}
            allowed |= {s["median_best"], s["median_third_best"]}
    allowed.discard(None)
    totals = {round(x + (y - 2021) * 0.2, 4) for x in base for y in range(2021, 2025)} | \
             {41.3, 45.9, 49.7, 53.1, 99.9, 8.3, 10.5}
    leaked_tot = [x for x in totals - allowed if f"{x:.1f}" in md or json.dumps(x) in js]
    ok(not leaked_tot, f"no per-cycle totals beyond the aggregates: {leaked_tot[:5]}")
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
       and (t / "o4" / "resort_cycles.md").exists(), "run: a good file prints counts and writes")
# --- length check (RARITY.md §5, "Changed after the first run", Dec 20 2026) ---
def long_season(resort, year, big_len):
    """Dec 1 on: eleven short cycles (two storm days, 3.5+k/10 each) and one big cycle of 4" storm days every third
    day spanning big_len days, 1" mornings between them; the big one is the only cycle at or above the rare cut."""
    codes = ["0"] * 151
    for k in range(11):
        codes[30 + 6 * k] = codes[31 + 6 * k] = f"{3.5 + k / 10:g}"
    start = 30 + 6 * 11 + 3
    for i in range(big_len):
        codes[start + i] = "1"
    for i in list(range(0, big_len, 3)) + [big_len - 1]:
        codes[start + i] = "4"
    return rows_from(resort, D(year, 11, 1), codes)


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    rows = long_season("Gamma", 2023, 13) + long_season("Delta", 2023, 10) + long_season("Eps", 2023, 11)
    p = t / "len.csv"
    with p.open("w", encoding="utf-8", newline="") as fh:
        fh.write("resort,date,snow_in,estimated\n")
        for r in rows:
            fh.write(f"{r['resort']},{r['date']},{r['snow_in']},{r['estimated']}\n")
    res = rc.build([str(p)], D(2026, 12, 20))
    ok([res[x]["all"]["median_length_rare"] for x in ("Delta", "Eps", "Gamma")] == [10.0, 11.0, 13.0],
       f"len: fixture rare-cycle lengths {[res[x]['all']['median_length_rare'] for x in ('Delta', 'Eps', 'Gamma')]}")
    ok(rc.length_failures(res) == ["Eps", "Gamma"], "len: over 10 days fails; exactly 10 passes")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = rc.main(["--inputs", str(p), "--out", str(t / "o"), "--today", "2026-12-20"])
    ok(code == 3 == rc.LENGTH_FAIL_EXIT, f"len: failed check exits 3: {code}")
    md = (t / "o" / "resort_cycles.md").read_text(encoding="utf-8")
    js = json.loads((t / "o" / "resort_cycles.json").read_text(encoding="utf-8"))
    head = md.split("## ")[0]
    ok("Length check failed: not for publishing (RARITY.md §5)" in head and "Eps, Gamma" in head
       and "Delta" not in head, "len: md opens with the failure line naming the resorts")
    ok(js["length_check"] == {"max_median_days": 10, "failed": ["Eps", "Gamma"]}, "len: json carries the check")
    ok("Length check failed" in buf.getvalue(), "len: stdout says so")
    q = t / "short.csv"
    q.write_text("resort,date,snow_in,estimated\n" + "".join(
        f"{r['resort']},{r['date']},{r['snow_in']},{r['estimated']}\n" for r in long_season("Delta", 2023, 10)),
        encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        code = rc.main(["--inputs", str(q), "--out", str(t / "o5"), "--today", "2026-12-20"])
    md = (t / "o5" / "resort_cycles.md").read_text(encoding="utf-8")
    ok(code == 0 and "Length check failed" not in md and "Length check passed" in md, "len: 10 days passes, exit 0")

ok(rc.fmt_cut(rc.cuts_for([10.0] * 100)["notable"]) == "none (no member reaches threshold)",
   "g: 100 identical totals: no cut, worded as no member reaching it")

if FAILS:
    print(f"rarity_cycles: {len(FAILS)} failed")
    sys.exit(1)
print("rarity_cycles: all tests pass")
