#!/usr/bin/env python3
"""Checks for leadtime_score.py (question 4, lead time, on the Blend core data): the tests research/PLAN.md lists
before any result is read, and the scoring rules it fixes. Synthetic inputs only; no network, no pytest.
Run: python3 pipeline/test_leadtime_score.py   (exits 1 on the first failure)"""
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
import blend_score as b  # noqa: E402
import leadtime_score as lt  # noqa: E402

D1 = dt.timedelta(days=1)
CUT = [("notable", 1.0), ("rare", 2.0), ("very rare", 3.0)]


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def d(m, day, y=2022):
    return dt.date(y, m, day)


def new_core():
    return {"data": {}, "seasons": {}}


def add_run(core, site, rd, wet=None, last_lead=10, clock="calendar day"):
    """A run of day rd whose forecast for day rd+k (k = 1..last_lead) is wet.get(day, 0) inches, split over the
    four 6 h totals matched to the clock."""
    wet = wet or {}
    run = core["data"].setdefault((site, rd), {})
    for k in range(1, last_lead + 1):
        day = rd + k * D1
        for e in b.core_ends(day, clock):
            run[e] = {"mm": wet.get(day, 0.0) * 25.4 / 4}


def obs_days(first, last, wet=None, gaps=()):
    wet = wet or {}
    out, x = {}, first
    while x <= last:
        if x not in gaps:
            out[x] = {"water": wet.get(x, 0.0)}
        x += D1
    return out


def ser(daily, name="Tower (SNOTEL)", site="STORM", clock="calendar day"):
    return lt.series(name, site, clock, daily)


def runs_every_day(core, site, first, last, wet_by_run=None, **kw):
    wet_by_run = wet_by_run or {}
    x = first
    while x <= last:
        add_run(core, site, x, wet_by_run.get(x), **kw)
        x += D1


# ---------------------------------------------------------------- events: the climo rule, unchanged, with edge flags
ev = lt.kept_events(obs_days(d(11, 20), d(12, 31), {d(12, 1): 1, d(12, 2): 1, d(12, 3): 1,
                                                     d(12, 4): .5, d(12, 5): .5, d(12, 6): .5}), 3)
check([(e["end"], round(e["value"], 2), e["edge"]) for e in ev] == [(d(12, 3), 3.0, False), (d(12, 8), 0.5, True)],
      "Dec 1-3 then Dec 4-6: one event ending Dec 3 and a 0.5\" tail ending Dec 8, flagged edge (PLAN.md's example)")

# ---------------------------------------------------------------- the Dec 7 signal: lead 3, no lead-5 credit
core = new_core()
runs_every_day(core, "STORM", d(11, 25), d(12, 31), {d(12, 7): {d(12, 12): 1, d(12, 13): 1, d(12, 14): 1}})
s = ser(obs_days(d(11, 15), d(12, 31), {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1}))
rec, al, ex = lt.score_series(s, core, 3, CUT)
byl = {r["lead"]: r for r in rec if r["first"] == d(12, 10)}
check(byl[3]["sig_tier"] == "very rare" and byl[3]["run_date"] == d(12, 7) and byl[5]["sig_tier"] is None
      and byl[7]["sig_tier"] is None,
      "a Dec 12-14 signal issued Dec 7 shows a Dec 10-12 cycle at lead 3, not at lead 5 or 7")
a = [r for r in al if r["run_date"] == d(12, 7)]
check(len(a) == 1 and a[0]["lead"] == 5 and a[0]["cyc_tier"] == "very rare",
      "the same signal, dated from its own run, is a lead-5 signal and a hit")

# ---------------------------------------------------------------- false alerts: dated from the issue date
core = new_core()
runs_every_day(core, "STORM", d(12, 10), d(12, 31), {d(12, 20): {d(12, 25): 1, d(12, 26): 1, d(12, 27): 1}})
s = ser(obs_days(d(12, 1), d(12, 31)))
rec, al, ex = lt.score_series(s, core, 3, CUT)
check([(r["run_date"], r["lead"], r["cyc_tier"]) for r in al] == [(d(12, 20), 5, None)] and not rec,
      "a signal with no observed cycle is a false alert at its own lead (first day minus run date)")

# ---------------------------------------------------------------- one run per window
core = new_core()
add_run(core, "STORM", d(12, 1), {d(12, 4): 1, d(12, 5): 1}, last_lead=4)
add_run(core, "STORM", d(12, 2), {d(12, 6): 1})
sig = lt.kept_events(lt.run_daily(core, "STORM", "calendar day", d(12, 1)), 3)
check(max(x["end"] for x in sig) == d(12, 5) and max(x["value"] for x in sig) == 2.0,
      "a window is never joined across runs: the run of Dec 1 ends Dec 5, so no Dec 4-6 window of 3\"")

# ---------------------------------------------------------------- complete lead windows only
core = new_core()
runs_every_day(core, "STORM", d(12, 1), d(12, 31))
del core["data"][("STORM", d(12, 3))]                              # lead 7 for a Dec 10 start: no run
core["data"].pop(("STORM", d(12, 5)))
add_run(core, "STORM", d(12, 5), last_lead=6)                      # lead 5: a run 6 days long
s = ser(obs_days(d(11, 15), d(12, 31), {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1}))
rec, al, ex = lt.score_series(s, core, 3, CUT)
check(sorted(r["lead"] for r in rec) == [3] and ex == {("recall", 7, "no run that day"): 1,
                                                        ("recall", 5, "run does not cover the window"): 1},
      "a missing run and a 6-day run leave the cycle out of leads 7 and 5 (counted), not missed")

# ---------------------------------------------------------------- observation gaps
core = new_core()
runs_every_day(core, "STORM", d(12, 10), d(12, 31), {d(12, 20): {d(12, 25): 1, d(12, 26): 1, d(12, 27): 1}})
rec, al, ex = lt.score_series(ser(obs_days(d(12, 1), d(12, 31), gaps={d(12, 26)})), core, 3, CUT)
check(not al and ex == {("alert", 5, "observation gap"): 1},
      "a signal over an observation gap is left out and counted, not a false alert")
rec, al, ex = lt.score_series(ser(obs_days(d(12, 1), d(12, 31), {d(12, 25): 2.5}, gaps={d(12, 26)})), core, 3, CUT)
check(not al and ex == {("alert", 5, "observation gap"): 1, ("recall", 3, lt.GAP_PAIR + ", at notable"): 1,
                        ("recall", 3, lt.GAP_PAIR + ", at rare"): 1},
      "a partly observed window already past the rare cut is left out too, not a hit")
byl = {r["lead"]: r for r in rec}
check(sorted(byl) == [3, 5, 7] and byl[3]["sig_gap"] and not any(lt.counts_at(byl[3], t) for t in lt.THRESHOLDS)
      and all(byl[n]["sig_tier"] is None and lt.counts_at(byl[n], "rare") for n in (5, 7)),
      "the complete Dec 23-25 cycle (rare) paired with that very rare gap signal is left out of lead 3 at notable and "
      "rare (counted): no recall credit, not a miss; at leads 5 and 7, where no signal pairs, it is still a miss")
core = new_core()                                                  # the same gap, a signal of only notable (1.5")
runs_every_day(core, "STORM", d(12, 10), d(12, 31), {d(12, 20): {d(12, 25): .5, d(12, 26): .5, d(12, 27): .5}})
rec, al, ex = lt.score_series(ser(obs_days(d(12, 1), d(12, 31), {d(12, 25): 2.5}, gaps={d(12, 26)})), core, 3, CUT)
r3 = [r for r in rec if r["lead"] == 3]
check(not al and ex == {("alert", 5, "observation gap"): 1, ("recall", 3, lt.GAP_PAIR + ", at notable"): 1}
      and len(r3) == 1 and r3[0]["sig_gap"] and r3[0]["sig_tier"] == "notable" and not lt.counts_at(r3[0], "notable")
      and lt.counts_at(r3[0], "rare") and not lt.shown("rare")(r3[0]),
      "a notable gap signal paired with a rare cycle: alert left out, cycle left out at notable only, and still a "
      "miss at rare, which the signal could not have reached (PR 38 review)")
tab = [ln for ln in lt.per_series(rec, "recall", 3, (3,)) if ln.startswith("| Tower")]
check("none" in tab[0] and "shown" not in tab[0] and "0 shown, 1 missed" in tab[1],
      "the per-series table reads the same: nothing at notable, one miss at rare")

# ---------------------------------------------------------------- cumulative thresholds
core = new_core()
runs_every_day(core, "STORM", d(12, 1), d(12, 31), {d(12, 7): {d(12, 10): .8, d(12, 11): .8, d(12, 12): .8}})
s = ser(obs_days(d(11, 15), d(12, 31), {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1.2}))
rec, al, ex = lt.score_series(s, core, 3, CUT)
r3 = [r for r in rec if r["lead"] == 3]
check([lt.tally(r3, lt.shown(t))["before"][1] for t in lt.THRESHOLDS] == [1, 1, 0]
      and [lt.tally(r3, lt.shown(t))["before"][3] for t in lt.THRESHOLDS] == [0, 0, 1],
      "a very rare cycle with a rare signal is shown at notable and rare, missed at very rare")
a3 = [r for r in al if r["lead"] == 3]
check([sum(1 for r in a3 if lt.at_least(r["tier"], t)) for t in lt.THRESHOLDS] == [1, 1, 0]
      and all(lt.hit(t)(r) for r in a3 for t in ("notable", "rare")),
      "the rare signal counts at notable and rare and is a hit at both; it is no very rare signal")

# ---------------------------------------------------------------- independent events
rec_all = []
for lead_wet in ({d(12, 7): {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1},
                  d(12, 5): {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1}},):
    core = new_core()
    runs_every_day(core, "STORM", d(12, 1), d(12, 31), lead_wet)
    rec, al, ex = lt.score_series(ser(obs_days(d(11, 15), d(12, 31), {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1})),
                                  core, 3, CUT)
check([lt.tally([r for r in rec if r["lead"] == n], lt.shown("notable"))["before"][:2] for n in (3, 5)] == [[1, 1], [1, 1]],
      "one storm signalled at two leads is one shown event at lead 3 and one at lead 5, never added")

core = new_core()
runs_every_day(core, "STORM", d(12, 1), d(12, 31), {d(12, 7): {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1}})
runs_every_day(core, "CABTP", d(12, 1), d(12, 31))
runs_every_day(core, "CLN", d(12, 1), d(12, 31))
wet = {d(12, 10): 1, d(12, 11): 1, d(12, 12): 1}
wet2 = {d(12, 11): 1, d(12, 12): 1, d(12, 13): 1}
rows = []
for name, site, w in (("Tower (SNOTEL)", "STORM", wet), ("Berthoud Summit (SNOTEL)", "CABTP", wet2),
                      ("Snowbird (SNOTEL)", "CLN", wet)):
    r, _, _ = lt.score_series(ser(obs_days(d(11, 15), d(12, 31), w), name, site), core, 3, CUT)
    rows += [x for x in r if x["lead"] == 3]
co = [r for r in rows if r["region"] == "Colorado"]
check(lt.tally(co, lt.shown("notable"))["before"] == [1, 0, 1, 0]
      and lt.tally([r for r in rows if r["region"] == "Utah"], lt.shown("notable"))["before"] == [1, 0, 0, 1],
      "two Colorado sites with overlapping cycles are one event, split (one shown, one missed); Utah is its own")

check(lt.cell([5, 2, 1, 2], ("shown", "missed")) == "n=5 too few: shown 2, split 1, missed 2"
      and lt.cell([20, 10, 0, 10], ("shown", "missed")).endswith("(50% / 0% / 50%)"),
      "under 20 events a cell is 'too few' with counts and no share")

# ---------------------------------------------------------------- one-to-one pairing
iv = lambda a, z: {"first": a, "end": z}  # noqa: E731
check(lt.pair([iv(d(12, 1), d(12, 7)), iv(d(12, 6), d(12, 12))], [iv(d(12, 1), d(12, 3)), iv(d(12, 6), d(12, 8))])
      == {0: 0, 1: 1}, "pairs go by most overlapping days: the long signal takes the cycle it overlaps most")
check(lt.pair([iv(d(12, 1), d(12, 7))], [iv(d(12, 1), d(12, 3)), iv(d(12, 6), d(12, 8))]) == {0: 0},
      "one long signal cannot claim two storms")
check(lt.pair([iv(d(12, 2), d(12, 4))], [iv(d(12, 1), d(12, 3)), iv(d(12, 3), d(12, 5))]) == {0: 0},
      "equal overlap: nearest start, then the earlier cycle")
check(lt.pair([iv(d(12, 1), d(12, 3))], [iv(d(12, 4), d(12, 6))]) == {},
      "windows that only touch (Dec 1-3 and Dec 4-6) do not pair: a day of overlap is needed")

# ---------------------------------------------------------------- edge events: with and without
s = ser(obs_days(d(11, 15), d(12, 31), {d(12, 1): 1.2, d(12, 2): 1.2, d(12, 3): 1.2,
                                         d(12, 6): .4, d(12, 7): .4, d(12, 8): .4}))
core = new_core()
runs_every_day(core, "STORM", d(11, 20), d(12, 31))
rec, al, ex = lt.score_series(s, core, 3, CUT)
check({(r["first"], r["edge"]) for r in rec} == {(d(12, 1), False), (d(12, 6), True)}
      and "| notable | 3 | Colorado | n=1 too few" in "\n".join(lt.section(rec, "recall", 3, (3,), True))
      and "| notable | 3 | Colorado | n=2 too few" in "\n".join(lt.section(rec, "recall", 3, (3,), False)),
      "an edge cycle is flagged and dropped from the table printed without edge events")

# ---------------------------------------------------------------- cuts: through 2024-25, eight seasons
hist = {}
for y in range(2016, 2026):
    big = 9.0 if y == 2025 else 1.0 + (y - 2016) * 0.1
    hist.update(obs_days(dt.date(y, 11, 15), dt.date(y + 1, 4, 15), {dt.date(y, 12, 10): big}))
c, full = lt.cuts(hist, 3)
check(full == list(range(2016, 2025)) and max(v for _, v in c) < 2.0,
      "cuts use seasons through 2024-25 only (a huge 2025-26 storm does not move them)")
c7, full7 = lt.cuts({k: v for k, v in hist.items() if lt.bc.season_of(k) >= 2018}, 3)
check(c7 is None and len(full7) == 7, "a station with 7 admitted seasons has no tiers (the climo lane's 8)")

# ---------------------------------------------------------------- columns by run date
check([lt.column(x) for x in (d(12, 1, 2021), d(12, 1, 2022), d(12, 1, 2025))] == ["older", "post-patch", "held-out"]
      and lt.in_column("older", "before") and lt.in_column("post-patch", "before") and not lt.in_column("held-out", "before"),
      "columns by run date: older, post-patch, held-out; the headline pools 2020-21 to 2024-25 only")

# ---------------------------------------------------------------- the stake's clock reaches a day less
core = new_core()
r07 = dt.datetime(2022, 12, 1, 7, tzinfo=dt.timezone.utc)
core["data"][("CLN", d(12, 1))] = {r07 + dt.timedelta(hours=h): {"mm": 0.0} for h in range(11, 264, 6)}   # f011..f263
check(max(lt.run_daily(core, "CLN", "calendar day", d(12, 1))) == d(12, 11)
      and max(lt.run_daily(core, "CLN", "stake, 04 MST", d(12, 1))) == d(12, 10)
      and min(lt.run_daily(core, "CLN", "calendar day", d(12, 1))) == d(12, 2),
      "a run covers SNOTEL days to lead 10 and stake days to lead 9")

# ---------------------------------------------------------------- loading, coverage, refusal
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    ob = root / "backtest" / "obs"
    ob.mkdir(parents=True)
    with (ob / "snotel_daily.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["triplet", "date", "prec"])
        w.writerows([["825:CO:SNTL", "2021-12-01", "5.0"], ["825:CO:SNTL", "2021-12-02", "5.6"],
                     ["825:CO:SNTL", "2021-12-03", ""], ["825:CO:SNTL", "2021-12-04", "6.0"]])
    with (ob / "alta_collins_daily.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "new_snow", "new_water", "density"])
        w.writerows([["2021-12-05", "10", "0.8", "8"], ["2026-12-05", "10", "0.8", "8"]])
    obs = {s["name"]: s for s in lt.load_obs(root)}
    tw = obs["Tower (Buffalo Pass) (SNOTEL)"]["daily"]
    al = obs["Alta-Collins (stake)"]
    check(round(tw[d(12, 2, 2021)]["water"], 2) == 0.6 and d(12, 3, 2021) not in tw and d(12, 4, 2021) not in tw
          and al["daily"][d(12, 5, 2021)]["water"] == 0.8 and al["daily"][d(12, 6, 2021)]["water"] == 0.0
          and max(al["history"]) == dt.date(2022, 4, 30),
          "observations by the climo lane's daily rules; a blank reading leaves days missing; Alta rows after 2025-26 are not read")

    core = new_core()
    core["seasons"] = {y: {"present": False, "stored": [], "gap": [], "expected": b.season_run_days(y)} for y in lt.SEASONS}
    add_run(core, "STORM", d(12, 1))
    for run in core["data"].values():
        for e in run:
            run[e] = {"mm": None}                  # coverage must never read a forecast value
    text = lt.coverage_md([ser(obs_days(d(11, 15), d(12, 31), {d(12, 10): 1}))], core)
    check("Tower (SNOTEL) | 3 |" in text and "no tiers" in text, "coverage runs on presence alone, reading no forecast value")

    hist = {}
    for y in range(2012, 2026):
        hist.update(obs_days(dt.date(y, 11, 15), dt.date(y + 1, 4, 15), {dt.date(y, 12, 10): 1.0 + 0.2 * (y % 7),
                                                                        dt.date(y, 12, 11): 1.0, dt.date(y, 12, 12): 1.0}))
    core = new_core()
    core["seasons"] = {y: {"present": y == 2022, "stored": [], "gap": [], "expected": b.season_run_days(y)} for y in lt.SEASONS}
    runs_every_day(core, "STORM", d(11, 20), d(12, 31), {d(12, 5): {d(12, 10): 2, d(12, 11): 2, d(12, 12): 2},
                                                         d(12, 20): {d(12, 25): 2, d(12, 26): 2, d(12, 27): 2}})
    text = lt.score_md([ser(hist)], core)
    check("## Missed windows (recall), 3-day windows, all events" in text and "## False alerts, 7-day windows, without edge"
          in text and "| rare | 5 | Colorado | n=1 too few: shown 1, split 0, missed 0" in text
          and "| rare | 5 | Colorado | n=2 too few: hit 1, split 0, false 1" in text and "Storm by storm" in text,
          "score_md on synthetic data: both kinds, both window lengths, with and without edge events, storm list")

    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            lt.main(["leadtime_score.py", "score", str(root), str(root / "out")])
            refused = False
        except SystemExit as e:
            refused = "refused" in str(e)
    check(refused and not (root / "out").exists(), "score refuses without --reviewed and writes nothing")

print("all checks passed")
