#!/usr/bin/env python3
"""Checks for the decision log's grading (Dec 21 2026; rules in the score_forecasts.py header, "Decision log"). No
network, no pytest. Run from anywhere: python3 pipeline/test_decision_log.py (exits 1 on the first failure).

Covers: the start date; the final call per day and region cutoff (Utah's MST clock, late rows, file order against issue
time); a GO only on its best day and a superseded GO not at all; SKIP per named resort and region-wide, with the
incomplete negative waiting and then unscorable; WATCH states; the primary and in-day grades; headline and all-resorts
counts apart; Tiers 1-2 floor only; worth; answers asked, waiting and missing; skied without a call; missed days in three
states; units; the thin line and the shares; the spot-check draw, counts and command; bad rows listed, never a crash;
the morning pick table (3 am boundary, apart from the graded call's cutoff); the empty log's one line; the snow since the lifts closed (read, shown beside the 24 h, in no grade); and the rest of the scorecard unchanged by the section."""
import contextlib
import datetime as dt
import hashlib
import io
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

HEAD = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n"   # rep() rows are shorter: older rows
CHECK_HEAD = "checked,morning,resort,row_24h,page,page_24h,result,writer,note\n"
SLUG = {"CLN": "alta", "JHRV": "jacksonhole-rendezvous-bowl", "GTFM": "grandtarghee", "STORM": "steamboat-summit",
        "CABTP": "winterpark", "SCEC2": "arapahoebasin", "CO070": "copper", "SMASS": "snowmass"}
CO = ("STORM", "CABTP", "SCEC2", "CO070", "SMASS")
TMP = tempfile.TemporaryDirectory()
MAIN = pathlib.Path(TMP.name) / "main"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def D(x):
    """"12-24" or "01-02" -> its ISO date this season."""
    return ("2026-" if x[:2] == "12" else "2027-") + x


def call(at, region, site, a, b, best, word, tier=3, alt=""):
    return f"call,{D(at.split()[0])},{at.split()[1]},{region},{site},{alt},{D(a)},{D(b)},{D(best) if best else ''},{word},medium,{tier},m1,x-1/scan,,,,\n"


def did(at, region, day, what, where="", worth=""):
    return f"did,{D(at)},10:00,{region},,,{D(day)},{D(day)},,,,,m1,x-1/scan,{what},{where},{worth},\n"


def rep(day, site, snow, kind="reported", window="report"):
    return f"{D(day)},{SLUG.get(site, site)},{snow},{kind},,,,{D(day)},,{window},\n"


def utc(day, hour=18):
    return dt.datetime.fromisoformat(D(day)).replace(hour=hour, tzinfo=dt.timezone.utc)


def score(log, reports="", now="12-30", checks=""):
    write(MAIN / "pipeline/obs.json", (HERE / "obs.json").read_text(encoding="utf-8"))   # the real stakes and clocks
    write(MAIN / "live/decisions.csv", "# comment\n" + HEAD + log)
    write(MAIN / "live/reported.csv", "# comment\n" + REP_HEAD + reports)
    write(MAIN / "live/reported_check.csv", "# comment\n" + CHECK_HEAD + checks)
    now = utc(now) if isinstance(now, str) else now
    return sf.score_decisions(MAIN, now), "\n".join(sf.decision_section(MAIN, now))


def states(r, day, region="Colorado"):
    x = next(x for x in r["days"] if x["key"] == (region, dt.date.fromisoformat(D(day))))
    return [(s, p[0], q[0]) for s, p, q in x["grades"]]


def line(text, start):
    return next(x for x in text.split("\n") if x.startswith(start))


# ---------------------------------------------------------------- empty, start date, bad rows
r, t = score("")
check(r is None and t.strip().split("\n")[1:] == ["No calls or answers logged yet (`live/decisions.csv`)."],
      "an empty log prints one plain line")
(MAIN / "live/decisions.csv").unlink()
(MAIN / "live/reported_check.csv").unlink()
check("No calls or answers" in "\n".join(sf.decision_section(MAIN, utc("12-30"))), "no log file: the same line, no crash")

check(sf.DLOG_START == dt.date(2026, 12, 21), "the log starts Dec 21 2026")
r, t = score(call("12-20 10:00", "Colorado", "SMASS", "12-22", "12-22", "12-22", "GO"), rep("12-22", "SMASS", 9))
check(not r["days"] and len(r["old"]) == 1 and "not counted (issued before 2026-12-21)" in t, "a row issued Dec 20 is shown, not counted")
r, _ = score(call("12-21 17:30", "Colorado", "SMASS", "12-22", "12-22", "12-22", "GO"), rep("12-22", "SMASS", 9))
check(states(r, "12-22")[0][1] == "made", "a row issued Dec 21 counts")

BAD = [(call("12-22 10:00", "Colorado", "XXXX", "12-23", "12-23", "12-23", "GO"), "unknown site 'XXXX'"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "GO", alt="CABTP NOPE"), "unknown site 'NOPE'"),
       (call("12-22 10:00", "Utah", "STORM", "12-23", "12-23", "12-23", "GO"), "site STORM is in Colorado"),
       (call("12-22 10:00", "Idaho", "SMASS", "12-23", "12-23", "12-23", "GO"), "unknown region"),
       (call("12-22 25:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "GO"), "bad time"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "MAYBE"), "unknown call"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "GO", tier=4), "tier '4'"),
       (call("12-22 10:00", "Colorado", "", "12-23", "12-23", "12-23", "WATCH"), "no site on a WATCH"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-23", "", "SKIP"), "ski_from is after"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "12-24", "GO"), "best_day is outside"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "", "SKIP").replace("2026-12-23", "Dec 23"), "bad date in ski_from"),
       (call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "", "SKIP").replace("2026-12-23", "0026-12-23"), "bad date: ski days over"),
       ("call,soon,10:00,Colorado\n", "bad date in issued"), ("maybe,2026-12-22,10:00,Colorado\n", "unknown kind"),
       (did("12-24", "Colorado", "12-23", "skied", "SMASS", 6), "worth '6' is not 1-5"),
       (did("12-24", "Colorado", "12-23", "skied", "SMASS", 0), "worth '0' is not 1-5"),
       *((did("12-24", "Colorado", "12-23", "skied", "SMASS", w), f"worth '{w}' is not 1-5 in halves") for w in ("4.3", "0.5", "5.5", "4.0", "nan", "4 5")),
       (did("12-24", "Colorado", "12-23", "not", "", 4), "worth '4' on a day not skied"),
       (did("12-24", "Colorado", "12-23", "perhaps"), "did is 'perhaps'"),
       (did("12-22", "Colorado", "12-23", "skied", "SMASS", 4), "answer logged before the day"),
       (did("12-25", "Colorado", "12-23", "not").replace("2026-12-23,2026-12-23", "2026-12-23,2026-12-24"), "covers one day")]
for row, why in BAD:
    r, t = score(row)
    check(len(r["bad"]) == 1 and why in r["bad"][0][1] and not r["days"] and why in line(t, "- unreadable, holds no day"),
          f"listed as unreadable: {why}")
r, t = score("".join(x for x, _ in BAD) + call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "GO"), rep("12-23", "SMASS", 7))
check(len(r["bad"]) == len(BAD) and states(r, "12-23")[0][1] == "made", "bad rows beside a good one: the good one is graded")

# ---------------------------------------------------------------- final call and cutoffs
GO23 = call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-24", "12-23", "GO")
both = rep("12-23", "SMASS", 8) + rep("12-24", "SMASS", 2) + rep("12-25", "SMASS", 0)
for at, final in (("12-23 04:59", "SKIP"), ("12-23 05:00", "GO")):
    r, t = score(GO23 + call(at, "Colorado", "SMASS", "12-23", "12-24", "", "SKIP"), both)
    x = r["days"][0]
    check(x["c"]["call"] == final and states(r, "12-24") == [("SMASS", "under", "under")],
          f"a SKIP issued Dec 23 {at[-5:]} MT {'replaces' if final == 'SKIP' else 'is too late for'} that day's GO and holds Dec 24")
    check((len(r["gone"]) == 1 and "superseded GO" in t) if final == "SKIP" else (not r["gone"] and
          "after the cutoff, not graded for 2026-12-23: Colorado SKIP" in t), "and the row not graded is shown as such")
r, _ = score(call("12-23 20:00", "Colorado", "SMASS", "12-24", "12-24", "", "SKIP") + call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-24", "12-24", "GO"))
check(r["days"][0]["c"]["call"] == "SKIP", "the last call is the latest issued, not the last in the file")
r, _ = score(GO23 + call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-24", "", "SKIP"), both)
check(r["days"][0]["c"]["call"] == "SKIP", "a corrected call row with the same issue time, appended later, wins")
clocks = sf.report_clocks(MAIN)
cut = lambda reg, day: sf.dlog_cutoff(reg, dt.date.fromisoformat(day), clocks)  # noqa: E731
check(cut("Utah", "2026-12-24").hour == 11 and cut("Jackson", "2026-12-24").hour == 12 and cut("Colorado", "2026-12-24").hour == 12,
      "cutoffs: Utah 04:00 MST, Jackson 05:00 (Targhee's 07:00 is not the earliest), Colorado 05:00")
check(cut("Utah", "2027-04-01").hour == 11 and cut("Colorado", "2027-04-01").hour == 11, "in April Utah's clock stays MST (05:00 MDT)")
check(sf.dlog_cutoff("Colorado", dt.date(2026, 12, 24), {}).hour == 12, "05:00 MT where no report_mt is set")
r, _ = score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-26", "", "SKIP"), now=dt.datetime(2026, 12, 25, 11, 59, tzinfo=dt.timezone.utc))
check([x["key"][1].day for x in r["days"]] == [24], "a day is graded only once its cutoff has passed")

# ---------------------------------------------------------------- GO: best day only; superseded GO
r, t = score(GO23, both)
check([len(x["grades"]) for x in r["days"]] == [1, 0], "a GO is graded on its best day only")
r, _ = score(GO23.replace("2026-12-23,GO", ",GO"), both)
check([len(x["grades"]) for x in r["days"]] == [1, 0] and r["days"][0]["key"][1].day == 23, "best_day blank on a GO: ski_from")
r, t = score(call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-24", "12-24", "GO")
             + call("12-23 17:30", "Colorado", "CABTP", "12-24", "12-24", "12-24", "GO"), rep("12-24", "SMASS", 9) + rep("12-24", "CABTP", 3))
check(states(r, "12-24")[0][:2] == ("CABTP", "under") and "right 0 (0), wrong 1 (1)" in line(t, "| Tier 3 GO | headline")
      and "superseded GO" in t, "a superseded GO is not graded: only the newer row's resort is")

# ---------------------------------------------------------------- SKIP
co = lambda day, snow: "".join(rep(day, s, snow) for s in CO)  # noqa: E731
SK = call("12-22 10:00", "Colorado", "", "12-24", "12-24", "", "SKIP")
r, t = score(SK, co("12-24", 2) + co("12-25", 1))
check(states(r, "12-24") == [(None, "under", "under")] and "right 1 (1), wrong 0 (0)" in line(t, "| Tier 3 SKIP | headline"),
      "region-wide SKIP: right when every scored site is verified under 6\"")
check(line(t, "| Tier 3 SKIP | all resorts") == "| Tier 3 SKIP | all resorts | 0 | 0 |", "a region-wide SKIP names no resort: headline count only")
r, t = score(SK, rep("12-24", "CO070", 6))
check(states(r, "12-24")[0][1] == "made" and "right 0 (0), wrong 1 (1)" in line(t, "| Tier 3 SKIP | headline"),
      "region-wide SKIP: wrong at 6\" at any site, the other reports missing")
part = "".join(rep("12-24", s, 1) for s in CO[:-1])
check(states(score(SK, part, "12-27")[0], "12-24")[0][1] == "waiting" and states(score(SK, part, "12-28")[0], "12-24")[0][1] == "unscorable",
      "an incomplete negative is never right: waiting through 3 days, then unscorable")
r, t = score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-24", "", "SKIP", alt="CABTP"), rep("12-24", "SMASS", 2) + rep("12-24", "CABTP", 7) + rep("12-24", "STORM", 20))
check(states(r, "12-24")[0][1] == "under" and states(r, "12-24")[1][1] == "made", "a SKIP naming resorts is graded at each of them, not at others")
r, _ = score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-26", "", "SKIP"))
check([len(x["grades"]) for x in r["days"]] == [1, 1, 1], "a SKIP is graded on each day of its window")

# ---------------------------------------------------------------- the 6" test, primary and in-day
def one(reports, now="12-30"):
    return states(score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-24", "12-24", "GO"), reports, now)[0], "12-24")[0][1:]


check(one(rep("12-24", "SMASS", 6.0) + rep("12-25", "SMASS", 0)) == ("made", "made"), "6.0\" makes it")
check(one(rep("12-24", "SMASS", 5.9) + rep("12-25", "SMASS", 0)) == ("under", "under"), "5.9\" does not")
check(one(rep("12-24", "SMASS", 4) + rep("12-25", "SMASS", 3)) == ("under", "made"), "in-day adds the next morning's report, beside the primary")
check(one(rep("12-24", "SMASS", 8)) == ("made", "unscorable"), "in-day needs both reports, even when the first alone makes 6\"")
check(one(rep("12-24", "SMASS", 8), "12-24") == ("made", "waiting"), "the next morning not yet in: in-day waits")
check(one(rep("12-24", "SMASS", 8), "12-28") == ("made", "waiting"), "in-day's grace runs from the next morning")
check(one(rep("12-24", "SMASS", 8, kind="history"))[0] == "unscorable" and one(rep("12-24", "SMASS", 8, kind="estimated"))[0] == "unscorable"
      and one(rep("12-24", "SMASS", 8, window="rolling-10am"))[0] == "unscorable", "only a verified report counts (no history, estimate or rolling 24 h)")
check(states(score(call("12-22 10:00", "Jackson", "JHRV", "12-24", "12-24", "12-24", "GO"),
      rep("12-24", "jacksonhole", 12) + rep("12-24", "JHRV", 3))[0], "12-24", "Jackson")[0][1] == "under", "graded at the scored stake (Rendezvous Bowl, not the headline)")
r, t = score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-24", "12-24", "GO"), rep("12-24", "SMASS", 4) + rep("12-25", "SMASS", 3))
row = line(t, "| Tier 3 GO | headline").split("|")
check("right 0 (0), wrong 1 (1)" in row[3] and "right 1 (1), wrong 0 (0)" in row[4], "the primary column comes first, in-day beside it")

# ---------------------------------------------------------------- headline and all resorts
G = call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-24", "12-24", "GO", alt="CABTP CO070 SMASS")
reps = rep("12-24", "SMASS", 9) + rep("12-24", "CABTP", 3) + rep("12-24", "CO070", 2)
r, t = score(G, reps)
check([s for s, _, _ in states(r, "12-24")] == ["SMASS", "CABTP", "CO070"], "each named resort once, the first named is the headline")
check("right 1 (1), wrong 0 (0)" in line(t, "| Tier 3 GO | headline") and "right 1 (1), wrong 2 (1)" in line(t, "| Tier 3 GO | all resorts"),
      "headline and all-resorts counts are separate: 1 and 3 rows, both one unit")
r, t = score(G + did("12-25", "Colorado", "12-24", "skied", "cabtp", 2), reps)
check(states(r, "12-24")[0][0] == "CABTP" and "right 0 (0), wrong 1 (1)" in line(t, "| Tier 3 GO | headline")
      and not r["nocall"] and "headline CABTP 3\": wrong" in t and "right 1 (1), wrong 2 (1)" in line(t, "| Tier 3 GO | all resorts"), "the resort he skied gives the headline")
check(states(score(G + did("12-25", "Colorado", "12-24", "skied", "Eldora", 4), reps)[0], "12-24")[0][0] == "SMASS"
      and states(score(G + did("12-25", "Colorado", "12-24", "not", "CABTP"), reps)[0], "12-24")[0][0] == "SMASS",
      "skied elsewhere, or not skied: the first named stays the headline")

# ---------------------------------------------------------------- WATCH, Tiers 1-2
r, t = score(call("12-22 10:00", "Colorado", "SMASS", "12-24", "12-27", "", "WATCH"), rep("12-24", "SMASS", 9) + rep("12-25", "SMASS", 1), "12-30")
check([x["grades"][0][1][0] for x in r["days"]] == ["made", "under", "unscorable", "waiting"], "WATCH: made, not made, unscorable, waiting, per day")
w = line(t, "| Final WATCH")
check("made 1 (1), not made 1 (1); waiting 1 (1); unscorable 1 (1)" in w and "right" not in w and "wrong" not in w, "a final WATCH is never right or wrong")
r, t = score(call("12-22 10:00", "Utah", "CLN", "12-24", "12-24", "12-24", "GO", tier=2) + call("12-22 10:00", "Jackson", "JHRV", "12-24", "12-24", "", "SKIP", tier=1)
             + did("12-25", "Utah", "12-24", "skied", "CLN", 5), rep("12-24", "CLN", 9) + rep("12-24", "JHRV", 1))
check("CLN 9\": 6\" floor met" in t and "JHRV 1\": 6\" floor not met" in t and "worth 5 (worth it)" in t
      and all(line(t, f"| {g}").endswith("| 0 | 0 |") for g in ("Tier 3 GO", "Tier 3 SKIP", "Final WATCH")) and
      not any(w in line(t, "- 2026-12-24 Utah") + line(t, "- 2026-12-24 Jackson") for w in ("right", "wrong")),
      "Tiers 1-2: floor met / not met, listed, in no group's count")

# ---------------------------------------------------------------- worth, answers, skied no call
WORDS = {"1": "not worth it", "1.5": "not worth it", "2": "not worth it", "2.5": "even", "3": "even", "3.5": "even", "4": "worth it", "4.5": "worth it", "5": "worth it"}
for w, word in WORDS.items():
    r, t = score(did("12-24", "Colorado", "12-23", "skied", "SMASS", w))
    check(not r["bad"] and r["nocall"][0]["answer"]["worth"] == float(w) and f"Skied SMASS, worth {w} ({word})." in t, f"worth {w}: read, printed as written, {word}")
r, t = score("".join(call("12-22 10:00", "Colorado", "SMASS", x, x, x, "GO") + did("12-31", "Colorado", x, "skied", "SMASS", w)
                     for x, w in (("12-23", "4.5"), ("12-25", "3.5"), ("12-27", "2.5"), ("12-29", "1.5"))), "".join(rep(x, "SMASS", 8) for x in ("12-23", "12-25", "12-27", "12-29")), "12-31")
check("worth it 1 (1), even 2 (2), not worth it 1 (1)" in line(t, "- Worth, tier 3 GO")
      and "made and worth 4-5 1 (1), made and worth 1-3.5 3 (3)" in line(t, "- Tier 3 GO against worth, headline"), "half points fall in one group each, and 3.5 is under the 4-5 split")
r, t = score("".join(call("12-22 10:00", "Colorado", "SMASS", x, x, x, "GO") + did("12-31", "Colorado", x, "skied", "SMASS", w)
                     for x, w in (("12-23", 5), ("12-25", 4), ("12-27", 3), ("12-29", 2), ("12-30", 1), ("12-31", ""))),
             rep("12-23", "SMASS", 8) + rep("12-25", "SMASS", 1) + rep("12-27", "SMASS", 8) + rep("12-29", "SMASS", 1), "12-31")
check("worth it 2 (2), even 1 (1), not worth it 2 (1); no number 1 (1)" in line(t, "- Worth, tier 3 GO"),
      "worth: 4 and up worth it, 3 even, 2 and under not, a skied day without a number counted apart")
check("morning report 4 (4) [thin: counts only] made and worth 4-5 1 (1), made and worth 1-3.5 1 (1), not made and worth 4-5 1 (1), not made and worth 1-3.5 1 (1)"
      in line(t, "- Tier 3 GO against worth, headline"), "GO made / not made against worth 4-5")
A = call("12-21 18:00", "Colorado", "SMASS", "12-22", "12-24", "12-23", "WATCH") + call("12-21 18:00", "Utah", "CLN", "12-26", "12-27", "", "WATCH", tier=2) \
    + call("12-21 18:00", "Jackson", "JHRV", "12-22", "12-28", "", "SKIP", tier=2)
check([len(score(A, now="12-29")[0]["asked"][k]) for k in ("answered", "waiting", "missing")] == [0, 3, 0]
      and [len(score(A, now="12-30")[0]["asked"][k]) for k in ("waiting", "missing")] == [2, 1],
      "asked about: a WATCH's best day, else every day; never a SKIP; missing on the 7th day, not the 6th")
r, t = score(A + did("12-29", "Colorado", "12-26", "not"), now="01-02")
check([len(r["asked"][k]) for k in ("answered", "waiting", "missing")] == [1, 1, 1] and "no answer after 7 days: 2026-12-23 Colorado" in t,
      "one answer row answers the day")
check(score(A, now="12-23")[0]["asked"]["waiting"] == [], "a day is not asked about until the day after")
r, t = score(did("12-25", "Utah", "12-24", "skied", "CLN", 5) + did("12-25", "Colorado", "12-23", "skied", "Eldora", 3)
             + did("12-25", "Jackson", "12-23", "not"), rep("12-24", "CLN", 9) + rep("12-25", "CLN", 0))
check(len(r["nocall"]) == 2 and "made 1 (1), not made 0 (0)" in line(t, "| Skied, no call") and "right" not in line(t, "| Skied, no call")
      and "worth it 1 (1), even 1 (1)" in line(t, "- Worth, skied, no call") and "Not a scored site. Skied Eldora" in t
      and line(t, "- Worth, tier 3 GO").endswith(": 0."), "skied without a call: its own group, graded only at a scored site")
r, t = score(did("12-25", "Colorado", "12-24", "skied", "SMASS", 2) + did("12-26", "Colorado", "12-24", "skied", "SMASS", 5))
check(r["nocall"][0]["answer"]["worth"] == 5 and len(r["nocall"]) == 1 and "replaced by a later answer" in t, "two answers for one day: the last counts, the first is shown")

# ---------------------------------------------------------------- missed days
big = co("12-23", 7) + rep("12-24", "STORM", 6) + rep("12-25", "SMASS", 8) + rep("12-26", "SMASS", 5.9) + rep("12-27", "SMASS", 9, kind="history") + rep("12-28", "CLN", 20)
L = call("12-22 10:00", "Colorado", "", "12-24", "12-24", "", "SKIP") + did("12-26", "Colorado", "12-23", "skied", "SMASS", 4) + did("12-26", "Colorado", "12-24", "not")
r, t = score(L, big)
check([(m["key"][1].day, m["state"]) for m in r["missed"]] == [(23, "skied anyway"), (24, "not skied"), (25, "unknown")],
      "missed days: skied anyway, not skied, unknown; once a day, SKIP included, Colorado verified 6\"+ only")
check("3 (2) [thin: counts only] not skied 1 (1), skied anyway 1 (1), unknown 1 (1)" in line(t, "- Missed days"), "counted per state")
check(r["asked"]["missing"] == [], "an unanswered missed day is unknown, not a missing answer")
r, _ = score(did("12-26", "Utah", "12-23", "skied", "CLN", 4) + did("12-26", "Jackson", "12-24", "not"), big)
check([m["state"] for m in r["missed"]] == ["skied anyway", "not skied", "unknown"], "a missed day reads his answer from any region")
r, _ = score(call("12-22 10:00", "Colorado", "SMASS", "12-23", "12-24", "12-23", "GO") + call("12-22 10:01", "Colorado", "SMASS", "12-25", "12-25", "", "WATCH"), big)
check(not r["missed"], "a day a GO or WATCH holds is not missed, the GO's other days included")
r, _ = score(call("12-23 09:00", "Colorado", "SMASS", "12-23", "12-23", "12-23", "GO"), big)
check([m["key"][1].day for m in r["missed"]] == [23, 24, 25], "a GO issued after that morning's report does not save the day")

# ---------------------------------------------------------------- the morning pick against the pick that stood overnight
AM5 = lambda day, clock, site, word="GO", run="5am": call(f"{day} {clock}", "Colorado", site, day, day, day if word == "GO" else "", word).replace("x-1/scan", f"x-1/{run}")  # noqa: E731
EVE = lambda day, site, word="GO", before="12-23": call(f"{before} 17:20", "Colorado", site, day, day, day if word == "GO" else "", word)  # noqa: E731


def pick(log, reports="", now="12-30"):
    r, t = score(log, reports, now)
    return [(p["kind"], p["diff"], sf.pick_word(p)) for p in r["picks"]], t


CLOSE = lambda day, site, snow, close: rep(day, site, snow).rstrip("\n") + f",{close}\n"  # noqa: E731
t = pick(EVE("12-24", "CABTP"))[1]
check("The morning pick" not in t, "no morning row: no table")
for a, b, diff, word in ((4, 6, 2.0, "gained"), (6, 4, -2.0, "lost"), (6, 7, 1.0, "neither"), (6, 4.5, -1.5, "neither")):
    got, t = pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CO070") + did("12-24", "Colorado", "12-24", "skied", "CO070", 4), rep("12-24", "CABTP", a) + CLOSE("12-24", "CO070", b, 3))
    check(got == [("switched", diff, word)] and f'| CABTP {a}" → CO070 {b}" | not given → 3" | {diff:+g}": {word} | Skied CO070, worth 4 (worth it). |' in t
          and "1 (1) [thin: counts only]" in line(t, "- Switches from 2026-12-24 on"), f"standing pick {a}\", morning pick {b}\": {word}")
check("| Tier 3 GO | headline | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) |" in pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CO070"), rep("12-24", "CABTP", 6) + rep("12-24", "CO070", 2))[1],
      "the standing call's grade stays its own resort's")
for reports, now, word in ((rep("12-24", "CO070", 7), "12-24", "waiting"), (rep("12-24", "CO070", 7), "12-30", "no report"),
                           (rep("12-24", "CO070", 7) + rep("12-24", "CABTP", 6, kind="estimated"), "12-30", "no report")):
    got, t = pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CO070"), reports, now)
    check(got == [("switched", None, word)] and f"not compared, {word}" in t and "- Switches from 2026-12-24 on, rows (units): 0; " in t, f"a report not in, or an estimate: not compared ({word})")
got, t = pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CABTP"), rep("12-24", "CABTP", 6))
check(got[0][:2] == ("kept", None) and "Mornings the pick was kept: 1 (1)." in t and "| 2026-12-24 |" not in t, "a kept pick is counted, not compared")
got, t = pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "", "SKIP"), rep("12-24", "CABTP", 3))
check(got[0][:2] == ("skip or put off", None) and "| CABTP 3\" → none that day |" in t and "not compared, not two resorts that day" in t, "GO to SKIP: shown, no inches")
OFF = "GO or WATCH turned SKIP, SKIP turned GO or WATCH, or put off to another day: 1 (1)."
for a, b in (("GO", "SKIP"), ("WATCH", "SKIP"), ("SKIP", "GO"), ("SKIP", "WATCH")):
    got, t = pick(EVE("12-24", "CABTP" if a != "SKIP" else "", a) + AM5("12-24", "05:12", "CABTP" if b != "SKIP" else "", b), rep("12-24", "CABTP", 3))
    check(got[0][:2] == ("skip or put off", None) and OFF in t, f"{a} to {b}: counted under words that name it")
# a morning row for another day is no pick for today, whichever resort it names
for site, word, was in (("CO070", "GO", "GO"), ("CABTP", "GO", "GO"), ("CO070", "WATCH", "GO"), ("CO070", "GO", "SKIP")):
    late = call("12-24 06:00", "Colorado", site, "12-24", "12-25", "12-25", word).replace("/scan", "/chat")
    got, t = pick(EVE("12-24", "CABTP" if was != "SKIP" else "", was) + late, rep("12-24", "CABTP", 4) + rep("12-24", "CO070", 9))
    check(got[0][:2] == ("skip or put off", None) and OFF in t and f"→ {word} {site}, put off to 2026-12-25 (" in t and "→ none that day |" in t
          and "- Switches from 2026-12-24 on, rows (units): 0. No share" in t and "Mornings the pick was kept: 0" in t, f"{was} put off to tomorrow ({word} {site}): listed, not compared")
two = lambda best: call("12-23 17:20", "Colorado", "CABTP", "12-24", "12-25", best, "WATCH") + AM5("12-24", "05:12", "CO070")  # noqa: E731
check(not pick(two("12-25"), rep("12-24", "CABTP", 4) + rep("12-24", "CO070", 9))[0], "a standing WATCH for another day is no pick for today either")
check(pick(two(""), rep("12-24", "CABTP", 4) + rep("12-24", "CO070", 9))[0] == [("switched", 5.0, "gained")], "a standing WATCH with no best day is one for each day of its window")
check("it includes snow from the day before's lift hours" in t, "the table says what its 24 h holds")
check(pick(EVE("12-24", "", "SKIP") + AM5("12-24", "05:12", "", "SKIP"))[0][0][0] == "kept", "SKIP both times is kept")
# which morning rows: a /5am or /chat one from 3 am to 9 am; never a scan's, another day's, or an overnight one
both = rep("12-24", "CABTP", 6) + rep("12-24", "CO070", 9)
for row, n in ((AM5("12-24", "05:45", "CO070", run="chat"), 1), (AM5("12-24", "08:59", "CO070", run="chat"), 1), (AM5("12-24", "09:00", "CO070", run="chat"), 0),
               (AM5("12-24", "06:30", "CO070", run="scan"), 0), (AM5("12-24", "03:00", "CO070"), 1), (AM5("12-24", "03:50", "CO070"), 1), (AM5("12-24", "02:50", "CO070"), 0),
               (AM5("12-24", "03:00", "CO070", run="chat"), 1), (AM5("12-24", "02:59", "CO070", run="chat"), 0), (AM5("12-24", "04:20", "CO070", run="scan"), 0), (AM5("12-24", "09:00", "CO070"), 0),
               (call("12-23 20:00", "Colorado", "CO070", "12-25", "12-25", "12-25", "GO").replace("/scan", "/chat"), 0)):
    check(len(pick(EVE("12-24", "CABTP") + row, both)[0]) == n, f"{'a pick' if n else 'no pick'}: {row.split(',')[2]} {row.split(',')[13]} for {row.split(',')[6]}")
check(pick(EVE("12-24", "CABTP") + AM5("12-24", "02:59", "CO070", run="chat") + AM5("12-24", "03:50", "CABTP"), both)[0] == [("switched", -3.0, "lost")],
      "a chat's call before 3 am is the standing pick itself")
# the check runs about 4 am: a chat's answer to it, before the 5 am cutoff, is the graded call and still a morning pick
check(pick(EVE("12-24", "CABTP") + AM5("12-24", "03:50", "CABTP"), both)[0][0][0] == "kept", "a 3:50 check that keeps the pick")
check(pick(EVE("12-24", "CABTP") + AM5("12-24", "02:50", "CO070") + AM5("12-24", "03:50", "CABTP"), both)[0][0][0] == "kept", "a /5am row before 3 am is never the standing pick either")
for ran in (AM5("12-24", "03:50", "CABTP"), AM5("12-24", "03:50", "CO070"), ""):
    r, t = score(EVE("12-24", "CABTP") + ran + AM5("12-24", "04:20", "CO070", run="chat"), both)
    check([(p["kind"], p["diff"], p["c"]["sites"][0]) for p in r["picks"]] == [("switched", 3.0, "CABTP")] and "| GO CABTP (Dec 23 17:20, scan) → GO CO070 (Dec 24 04:20, chat) |" in t
          and "GO, tier 3 (issued 2026-12-24 04:20): headline CO070 9\": right" in t, "a 4:20 chat switch is graded, and the table shows it against the overnight pick")
r, _ = score(EVE("12-24", "CABTP") + AM5("12-24", "03:50", "CO070"), both)
check(r["days"][0]["c"]["sites"] == ["CABTP"] and r["picks"][0]["diff"] == 3.0, "a 3:50 /5am row is a morning pick and never the graded call")
check(not pick(AM5("12-24", "03:50", "CABTP") + AM5("12-24", "04:20", "CO070", run="chat"), both)[0], "no call before 3 am: a graded morning call has no standing pick to be set against")
check(not pick(call("12-23 17:20", "Colorado", "CABTP", "12-24", "12-24", "12-24", "GO", 2) + AM5("12-24", "04:20", "CO070", run="chat"), both)[0], "a trip's standing call (Tier 1-2) stays out, whatever tier the graded one is")
for clock in ("", "about 4am"):
    r, _ = score(EVE("12-24", "CABTP") + AM5("12-24", "04:20", "CO070", run="chat").replace(",04:20,", f",{clock},"), both)
    check(len(r["bad"]) == 1 and not r["picks"], f"a row with time {clock!r} is listed as unreadable, on neither side")
check(pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CABTP") + AM5("12-24", "05:45", "CO070", run="chat"), both)[0] == [("switched", 3.0, "gained")], "the last one before 9 am is the pick")
check(not pick(call("12-23 17:20", "Jackson", "JHRV", "12-24", "12-24", "12-24", "GO", 2) + call("12-24 05:12", "Jackson", "GTFM", "12-24", "12-24", "12-24", "GO", 2).replace("/scan", "/5am"))[0], "Tier 3 only")
check("put off" not in pick(EVE("12-24", "", "SKIP").replace("2026-12-24,2026-12-24,,", "2026-12-24,2026-12-25,2026-12-25,") + AM5("12-24", "05:12", "CO070"), both)[1].split("### The morning pick")[1].split("- Switches")[0],
      "a SKIP that names a better day is a SKIP, not a pick put off")
trip = call("12-24 06:00", "Colorado", "CO070", "12-24", "12-24", "", "WATCH", 2).replace("/scan", "/chat")
check(pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CABTP") + trip, both)[0][0][0] == "kept", "a trip's morning row (Tier 1-2) does not replace the day-trip pick")
check(not pick(call("12-23 17:20", "Colorado", "CABTP", "12-24", "12-25", "12-25", "GO") + AM5("12-24", "05:12", "CO070"), both)[0], "a GO counts on its best day only")
# Dec 22 was known when this was written: printed, in no count
old = EVE("12-22", "CABTP", before="12-21") + AM5("12-22", "05:45", "CO070", run="chat")
got, t = pick(old, rep("12-22", "CABTP", 4) + rep("12-22", "CO070", 9))
check(got == [("switched", 5.0, "gained")] and "| 2026-12-22 (known before the rule: in no count) |" in t and "- Switches from 2026-12-24 on, rows (units): 0. No share" in t, "a morning from before the rule is shown and not counted")
write(MAIN / "live/timing.csv", "# c\nissued,site,ski_day,to_report\n2026-12-23,CABTP,2026-12-24,2\n2026-12-23,CABTP,2026-12-24,2.5\n2026-12-24,CABTP,2026-12-24,9\n2026-12-23,CO070,2026-12-24,9\n")
t = pick(EVE("12-24", "CABTP") + AM5("12-24", "05:12", "CO070"), rep("12-24", "CABTP", 4) + CLOSE("12-24", "CO070", 6, 5))[1]
check('| 2.5" (our forecast) → 5" |' in t, "since the close: the resort's own number first, else the newest split of ours from before the day, named as a forecast")
(MAIN / "live/timing.csv").unlink()
many = [(f"2027-01-{n:02d}", n) for n in range(2, 23)]
log = "".join(EVE("01-02", "CABTP", before="01-01").replace("2027-01-02", d_).replace("2027-01-01", (dt.date.fromisoformat(d_) - dt.timedelta(1)).isoformat())
              + AM5("01-02", "05:12", "CO070").replace("2027-01-02", d_) for d_, _ in many)
reps21 = "".join(rep("01-02", "CABTP", 4).replace("2027-01-02", d_) + rep("01-02", "CO070", 6 if n > 7 else 2).replace("2027-01-02", d_) for d_, n in many)
check("%" not in line(pick(log, reps21, "01-20")[1], "- Switches") and 'gained 2"+ 15 (1) = 71%' in line(pick(log, reps21, "01-23")[1], "- Switches"), "no share under 20 compared switches")

# ---------------------------------------------------------------- units and the reading rule
day = lambda n: dt.date(2026, 12, 22) + dt.timedelta(n)  # noqa: E731
u = sf.dlog_units({("Colorado", day(0)), ("Colorado", day(1)), ("Colorado", day(3)), ("Utah", day(2))}, [("Colorado", day(5)), ("Colorado", day(6)), ("Colorado", day(2))])
check(len(set(u.values())) == 5 and u[("Colorado", day(0))] == u[("Colorado", day(1))] != u[("Colorado", day(3))]
      and u[("Colorado", day(5))] == u[("Colorado", day(6))], "units: consecutive days in one region; a day with no call or answer ends one")
k = [("Colorado", day(2 * n)) for n in range(31)]
u = sf.dlog_units(k)
cell = lambda a, b: sf.dlog_cell([("right", k[:a]), ("wrong", k[a:a + b])], u)  # noqa: E731
check("%" not in cell(10, 9) and "thin: counts only" in cell(10, 9), "19 rows: counts only")
check("= 75%" in cell(15, 5) and "20 (20) [description]" in cell(15, 5), "20 rows: shares, as a description")
check("reading size" in cell(20, 10) and "reading size" not in cell(20, 9), "reading size at 30 rows and 30 units")
check("reading size" not in sf.dlog_cell([("right", k[:15] * 2)], u), "30 rows in 15 units is not reading size")
check("%" not in sf.dlog_cell([("right", k[:10])], u, [("waiting", k[10:30])]), "waiting and unscorable rows never lift a group over the line")

# ---------------------------------------------------------------- spot-check
names = [f"r{n}" for n in range(200)]
want = [x for x in names if int(hashlib.sha256(f"reported-check-v1|2026-12-22|{x}".encode()).hexdigest()[:8], 16) % 10 == 0]
raw = "".join(rep("12-22", x, 1) for x in names)
score("", raw)
check([x for _, x in sf.spot_draw(MAIN)] == want and 10 < len(want) < 30, "the draw is the header's sha256 rule")
score("", raw + rep("12-22", want[0], 2))
check([x for _, x in sf.spot_draw(MAIN)] == want, "a corrected reported.csv row is drawn once")
score("", raw.replace("2026-12-22", "2026-12-20") + raw.replace(",reported,", ",history,") + raw.replace(",,,,2026-12-22,", ",,,,2026-12-23,"))
check(sf.spot_draw(MAIN) == [], "never drawn: before Dec 21, not kind reported, or captured another day")
ck = lambda x, res, m="2026-12-22": f"2026-12-22,{m},{x},1,page,1,{res},x-1/scan,\n"  # noqa: E731
no = next(x for x in names if x not in want)
_, t = score("", raw, checks=ck(want[0], "mismatch") + ck(want[0], "match") + ck(want[1], "mismatch") + ck(want[2], "unreadable")
             + ck(want[3], "unavailable") + ck(no, "match") + ck(want[4], "fine"))
s = line(t, "Spot-check")
check(f"drawn {len(want)}; checked 2, mismatches 1; unreadable 1; unavailable 1; no check logged {len(want) - 4}: 2026-12-22 {want[4]}" in s,
      "spot-check counts: the last check wins; unreadable and unavailable are not in the checked count")
check("not a drawn row" in t and "unknown result 'fine'" in t and "%" not in s, "checks of undrawn rows and unknown results are shown, not counted; no share under 20")
more = raw + raw.replace("2026-12-22", "2026-12-24")
score("", more)
_, t = score("", more, checks="".join(ck(x, "match" if n else "mismatch", m) for n, (m, x) in enumerate(sf.spot_draw(MAIN)[:20])))
check("checked 20, mismatches 1 = 5%, a description" in t, "a mismatch share from 20 checks")
score("", raw)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    sf.spot_check_cmd(["2026-12-22"], MAIN)
check(out.getvalue().split("\n")[:-2] == [f"2026-12-22 {x}" for x in want], "--spot-check prints the day's drawn rows")
argv, seen, real = sys.argv, [], sf.spot_check_cmd
sys.argv, sf.spot_check_cmd = ["score_forecasts.py", "--spot-check", "2026-12-22"], seen.append
sf.main()
sys.argv, sf.spot_check_cmd = argv, real
check(seen == [["2026-12-22"]], "the flag runs the draw, not the scorer")

# ---------------------------------------------------------------- snow since the lifts closed (Dec 21)
def since(day, site, snow, close, **kw):
    return rep(day, site, snow, **kw).rstrip("\n") + f",{close}\n"


key = lambda site, day: (SLUG[site], D(day))  # noqa: E731
L = call("12-22 10:00", "Colorado", "STORM", "12-24", "12-24", "12-24", "GO", alt="SMASS") + call("12-22 10:00", "Utah", "CLN", "12-24", "12-24", "12-24", "GO", tier=2) \
    + did("12-26", "Colorado", "12-26", "skied", "SMASS", 4) + call("12-22 10:00", "Colorado", "", "12-28", "12-28", "", "SKIP")
vals = [("12-24", "STORM", 9, 2.5), ("12-24", "SMASS", 4, ""), ("12-24", "CLN", 8, 0), ("12-25", "STORM", 3, 3), ("12-26", "SMASS", 7, 6.5),
        ("12-28", "CABTP", 6, 1)]
r, t = score(L, "".join(since(*v) for v in vals))
r0, t0 = score(L, "".join(rep(*v[:3]) for v in vals))
got = sf.load_reported(MAIN)
check(got[key("STORM", "12-24")]["since_close"] is None and got[key("STORM", "12-24")]["snow"] == 9, "a row without the column reads as before, since-close None")
check("STORM 9\" (2.5\" since lifts closed): right (with in-day snow: 12\": right)" in t and "SMASS 4\": wrong" in t,
      "a graded morning prints the since-close number beside its 24 h, none where it is blank, none in the in-day sum")
check("CLN 8\" (0\" since lifts closed): 6\" floor met" in t, "a printed 0 is a number, not a blank")
check("Morning report 7\" (6.5\" since lifts closed) made" in t and "missed day: 2026-12-28, CABTP 6\" (1\" since lifts closed)" in t,
      "shown on the skied-no-call and missed-day lines too")
note = "- \"Since lifts closed\" is the resort's own number"
strip = lambda x: re.sub(r' \([\d.]+" since lifts closed\)', "", "\n".join(y for y in x.split("\n") if not y.startswith(note)))  # noqa: E731
check(note in t and note not in t0 and strip(t) == t0 != t and {k: v for k, v in r.items() if k != "since"} == {k: v for k, v in r0.items() if k != "since"},
      "it changes no grade, count or other line (STORM is right on 9\" though 2.5\" fell since the close)")
_, t = score(L, since("12-24", "STORM", 9, 2.5, kind="history"))
check("since lifts closed" not in t, "not shown on a morning whose 24 h is not graded")
for bad in ("-1", "nan", "all", "9.5"):
    score("", since("12-24", "STORM", 9, bad))
    check(sf.load_reported(MAIN)[key("STORM", "12-24")] == dict(got[key("STORM", "12-24")]), f"since-close {bad!r} is no number; the 24 h stands")
_, t = score(L, since("12-24", "STORM", 9, 9))
check("STORM 9\" (9\" since lifts closed)" in t, "equal to its 24 h is shown; only a larger one is not")
score("", since("12-24", "STORM", 9, 2.5) + since("12-24", "STORM", "", 2.5))
check(sf.load_reported(MAIN)[key("STORM", "12-24")]["since_close"] is None, "a correction that blanks the 24 h blanks it too")
(MAIN / "live/reported.csv").write_text(REP_HEAD.replace(",snow_since_close", "") + rep("12-24", "STORM", 9), encoding="utf-8")
check(sf.load_reported(MAIN)[key("STORM", "12-24")] == got[key("STORM", "12-24")], "a file from before the column parses the same")

stakes = {x["slug"]: x.get("since_close", "") for xs in json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["reports"].values() for x in xs}
check(all(stakes.values()), "obs.json says for every stake whether its source prints the number")   # the log's own rows: preflight.py, test_preflight.py

# ---------------------------------------------------------------- the scorecard
def card(obs, stub=None):
    keep = sf.decision_section
    sf.decision_section = stub or keep
    sys.argv = ["score_forecasts.py", str(MAIN), str(obs)]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        sf.main()
    sf.decision_section, sys.argv = keep, argv
    return [x for x in (obs / "latest/scorecard.md").read_text(encoding="utf-8").split("\n") if not x.startswith("Updated ")], out.getvalue()


score(G + BAD[0][0], reps)
base, _ = card(MAIN.parent / "o1", lambda *a: [])
full, _ = card(MAIN.parent / "o2")
check(full[:len(base) - 1] == base[:-1] and full.count("## Decision log (GO / WATCH / SKIP, what he did, worth it)") == 1
      and full[len(base):len(base) + 1] == ["## Decision log (GO / WATCH / SKIP, what he did, worth it)"], "the section is added at the end; every line before it is unchanged")
crash, said = card(MAIN.parent / "o3", lambda *a: 1 / 0)
check(crash == base[:-1] + ["", "The decision log section failed; see the Actions log.", ""]
      and "decision log scoring failed" in said, "a crash in the section keeps the rest of the scorecard and says so in one line")
print("all decision log checks passed")
