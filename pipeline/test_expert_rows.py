#!/usr/bin/env python3
"""Checks for expert and outside-model rows in the scorer (Aybars, Dec 17 2026: "Yes, and yes"; rules in the
score_forecasts.py header, "Expert and outside-model rows", and pipeline/SCAN.md Write step 4, "Expert rows").
No network, no pytest needed. Run from anywhere: python3 pipeline/test_expert_rows.py (exits 1 on the first failure).

Covers: an expert row with blank water is scored on its snow and doesn't stop the scorer; expert rows are kept out
of every system tally, the storms, the version lines, the latest table and the "no forecast logged" list; pairing
picks the first system row in file order for the same issue day, site and mornings; every source gets its own
block and opensnow-model lands in the model block beside NBM; one-sided bounds; the ledger-key rules; labels may be
blank on these rows; system and blind output is unchanged byte for byte when expert rows are added, our Slices
table included (rows issued from Dec 17, at reading size); and each source gets our slices, status and membership
lines on its own rows, in a table rules_check never takes for ours. PR 64 review: a mistyped source is listed
unscorable and every other row keeps scoring; expert rows count from EXPERT_START (2026-12-18), only for report
mornings after the issue day, and not with snow_lo above snow_hi; the section says the pairs are not independent."""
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
import score_forecasts as sf  # noqa: E402

sf.STANDING_START = None   # these fixtures are rows from before the two updates that run past any start date

REAL_START = sf.EXPERT_START
# The fixtures below were written before the start date and are dated Dec 14-17; they test the scoring rules, so
# they run with the start moved back. The start date itself is checked at the end with the real value.
sf.EXPERT_START = dt.date(2026, 12, 1)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


HEAD = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,"
        "pw_ml,pw_lo,pw_hi,method,writer\n")
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}],
                                                "CLN": [{"slug": "alta", "primary": True}]}})
T19 = dt.datetime(2026, 12, 19, 18, tzinfo=dt.timezone.utc)


def rep(morning, resort, snow):
    return f"{morning},{resort},{snow},reported,,,,{morning},,report,\n"


def row(issued, site, start, end, ml, lo, hi, source, frm, to, water=("0.30", "0.15", "0.55"), labels=",",
        conf="medium", note="t"):
    w = ",".join(water)
    return f"{issued},{site},{start},{end},{w},{ml},{conf},{source},{note},{lo},{hi},{frm},{to},,,,{labels}\n"


# System: Steamboat, issued Dec 14, water Dec 15-16, snow for the Dec 16 and 17 report mornings.
SYS = row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 6, 3, 9, "system", "2026-12-16", "2026-12-17",
          labels="m1,fable-5.2/scan")
BLIND = row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 10, 6, 14, "blind", "2026-12-16", "2026-12-17",
            labels="m1,opus-5.5/blind")
SYS_CLN = row("2026-12-14", "CLN", "2026-12-15", "2026-12-16", 4, 2, 7, "system", "2026-12-16", "2026-12-16",
              labels="m1,fable-5.2/scan")
REPORTS = (rep("2026-12-16", "steamboat", 5) + rep("2026-12-17", "steamboat", 3) + rep("2026-12-16", "alta", 9))
WATER = {"2026-12-15": 0.4, "2026-12-16": 0.3, "2026-12-17": 0.0}  # a storm at STORM's station: 0.7" over two days


def ex(source, ml, lo, hi, site="STORM", frm="2026-12-16", to="2026-12-17", issued="2026-12-14", start=None, end=None,
       labels=",", note=None):
    note = note or {"opensnow-model": "half-days", "nws": "grid-steps"}.get(source, "x")   # the tags the scorer asks for
    return row(issued, site, start or frm, end or to, ml, lo, hi, source, frm, to, water=("", "", ""), labels=labels,
               conf="", note=note)


class FakeNow(dt.datetime):
    at = T19

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow


def setup(t, rows):
    write(t / "main/live/forecasts.csv", "# comment\n" + HEAD + rows)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REPORTS)
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "main/live/briefs/2026-12-14.inputs.json", json.dumps({"nbm": {"snapshot": "202612141715"}}))
    write(t / "flow/runs/nbm/202612141715.json", json.dumps({"sites": {
        "STORM": {"days": [{"morning": "2026-12-16", "snow_in": 4.0}, {"morning": "2026-12-17", "snow_in": 1.0}]},
        "CLN": {"days": [{"morning": "2026-12-16", "snow_in": 6.0}]}}}))
    write(t / "obs/daily/2026-12-18.json", json.dumps({"fetched": "x", "stations": {
        "825:CO:SNTL": {"site": "STORM", "daily_water": WATER, "daily_depth": {}},
        "766:UT:SNTL": {"site": "CLN", "daily_water": {"2026-12-15": 0.0, "2026-12-16": 0.05}, "daily_depth": {}}}}))


def run(t):
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    with (t / "obs/scores/scored_snow.csv").open() as f:
        return list(csv.DictReader(f))


def card(t):
    return (t / "obs/latest/scorecard.md").read_text()


def files(t):
    """Every output file except the snow ledger, frozen NBM snow and scored_snow (which gain the expert rows)."""
    out = {}
    for p in sorted((t / "obs").rglob("*")):
        if p.is_file() and p.name not in ("snow_ledger.csv", "nbm_snow_frozen.json", "scored_snow.csv", "scorecard.md"):
            out[str(p.relative_to(t))] = p.read_bytes()
    return out


def rows_by(path, source_ok):
    with path.open() as f:
        return [{k: v for k, v in e.items() if k != "recorded_utc"} for e in csv.DictReader(f) if source_ok(e["source"])]


EXPERTS = (ex("opensnow", 7, 5, 10, note="Joel") + ex("nws", 4, "", "") + ex("steenburgh", 12, 8, 14, site="CLN",
           frm="2026-12-16", to="2026-12-16") + ex("linden", "", 6, "") + ex("opensnow-model", 8, "", ""))

# ---------------------------------------------------------------- blank water scores; nothing of ours moves
with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
    ta, tb = pathlib.Path(a), pathlib.Path(b)
    setup(ta, SYS + BLIND + SYS_CLN)
    setup(tb, SYS + EXPERTS + BLIND + SYS_CLN)
    run(ta)
    s = run(tb)   # before the change: ValueError on float("") in the water loop
    by = {e["source"]: e for e in s}
    check(set(by) == {"system", "blind", "opensnow", "nws", "steenburgh", "linden", "opensnow-model"},
          "expert and model rows with blank water are scored on their snow; the scorer runs to the end")
    check(by["opensnow"]["obs_snow"] == "8.0" and by["opensnow"]["hit"] == "True" and by["opensnow"]["err"] == "-1.0"
          and by["opensnow"]["width"] == "5.0" and by["opensnow"]["counted"] == "True"
          and by["opensnow"]["nbm_snow"] == "5.0",
          "an expert's range is scored exactly like ours: same stake, mornings, error, range hit, width; NBM for the same mornings")
    check(by["steenburgh"]["resort"] == "alta" and by["steenburgh"]["obs_snow"] == "9.0" and by["steenburgh"]["hit"] == "True",
          "Jim's Alta-Collins row is scored on CLN's stake")
    check(by["linden"]["err"] == "" and by["linden"]["hit"] == "" and by["linden"]["counted"] == "True",
          "a one-sided row with no most likely: no error, no range hit, still counted")
    ca, cb = card(ta), card(tb)
    check(ca.split("## Water at SNOTEL")[0].rstrip() == cb.split("## Experts and outside models")[0].rstrip(),
          "the snow section for our rows reads the same, byte for byte, with the expert rows added")
    check(ca.split("## Water at SNOTEL")[1] == cb.split("## Water at SNOTEL")[1],
          "the water section, its row count, storms and the no-forecast list are unchanged")
    check(files(ta) == files(tb), "water ledger, frozen NBM water and scored water are unchanged (no expert row in them)")
    same = lambda src: src in ("system", "blind")
    check(rows_by(ta / "obs/scores/snow_ledger.csv", same) == rows_by(tb / "obs/scores/snow_ledger.csv", same),
          "our snow ledger entries are unchanged")
    led = list(csv.DictReader((tb / "obs/scores/snow_ledger.csv").open()))
    keys = [e["key"] for e in led]
    check(len(keys) == len(set(keys)) == 8 and "2026-12-14|STORM|2026-12-16|2026-12-17|opensnow|2026-12-16|2026-12-17" in keys,
          "every expert row gets its own ledger key: issued|site|start|end|source|mornings")
    check("| Snow: every row | 2 |" in cb and "| Snow: storms (final call each) | 2 |" in cb
          and "By writer (system and blind rows): fable-5.2/scan 2; opus-5.5/blind 1." in cb and "- By method version (system rows): m1 2." in cb,
          "the system tallies, storms and version lines count our rows only; blank expert labels print nothing")
    latest = cb.split("### Latest snow scores")[1].split("##")[0]
    check(latest.count("| 2026-12-14 |") == 3, "the latest-scores table lists our rows (system and blind) only")

# ---------------------------------------------------------------- the missed-storm list ignores expert rows
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, row("2026-12-10", "CLN", "2026-12-11", "2026-12-11", 2, 1, 4, "system", "2026-12-12", "2026-12-12",
                 labels="m1,fable-5.2/scan") + ex("opensnow", 7, 5, 10) + ex("nws", 7, 5, 10)
          + ex("opensnow-model", 7, "", ""))
    run(t)
    check("- STORM: 2026-12-15..2026-12-16, 0.7\"" in card(t),
          "a storm only the experts and the model called is still listed as no forecast logged")

# ---------------------------------------------------------------- pairing
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    sys2 = row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 12, 9, 15, "system", "2026-12-16", "2026-12-17",
               labels="m1,fable-5.2/afternoon")
    other_day = row("2026-12-13", "STORM", "2026-12-15", "2026-12-16", 2, 1, 4, "system", "2026-12-16", "2026-12-17")
    other_mornings = row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 1, 0, 2, "system", "2026-12-16", "2026-12-16")
    setup(t, other_day + SYS + ex("opensnow", 7, 5, 10) + sys2 + other_mornings
          + ex("nws", 7, "", "", issued="2026-12-13") + ex("linden", 7, "", "", issued="2026-12-12"))
    s = run(t)
    rows = [r for r in csv.DictReader(l for l in (t / "main/live/forecasts.csv").open() if not l.startswith("#"))]
    sc = sf.score_snow(rows, t / "main", t / "obs", t / "flow", T19, {})[0]
    by = {(x["source"], x["issued"]): x for x in sc}
    check(by[("opensnow", "2026-12-14")]["pair_err"] == -2.0,
          "two system rows for the same day, site and mornings: the expert is paired with the first in file order (6 - 8)")
    check(by[("nws", "2026-12-13")]["pair_err"] == -6.0, "the pair is on the same issue day (Dec 13's row, 2 - 8)")
    check(by[("linden", "2026-12-12")]["pair_err"] is None, "no system row that day: unpaired, still scored")
    c = card(t)
    lin = c.split("**Seth Linden (`linden`)**")[1].split("**")[0]
    check("| every row | 1 |" in lin and "no pairs" in lin, "an unpaired row is counted in its source's block")
    os_ = c.split("**OpenSnow Daily Snow author (`opensnow`)**")[1].split("**")[0]
    check("n=1: 1.0 vs ours 2.0; they're closer in 1, we're closer in 0" in os_ and "n=1: 1.0 vs NBM 3.0" in os_,
          "the block shows the pair's errors and closer counts, and NBM for the same mornings")

# ---------------------------------------------------------------- one block per source; the model beside NBM
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, SYS + EXPERTS)
    run(t)
    c = card(t)
    experts = c.split("### Experts")[1].split("### Outside models beside NBM")[0]
    models = c.split("### Outside models beside NBM")[1]
    check(all(f"(`{s}`)**: 1 counted" in experts for s in sf.EXPERT_SOURCES) and "opensnow-model" not in experts,
          "each expert source has its own block, and the model is not among them")
    check("(`opensnow-model`)**: 1 counted" in models and "| every row | 1 | — | — | — | — | 0.0 | +0.0 |" in models
          and "vs NBM 3.0" in models, "opensnow-model lands in the model block beside NBM (8 called, 8 reported)")
    lin = experts.split("(`linden`)**")[1].split("**")[0]
    check("| every row | 1 | — | — | — | 1 of 1 | — | — |" in lin, "a lone low end (\"6+\") is scored as held, nothing else")
    check("| every row | 1 |" in experts and "| STORM (steamboat) | 1 |" in experts and "| lead " not in experts,
          "the system block's every-row and site lines are used; the old ad hoc lead lines are gone (leads are slices now)")
    check("Slices: rows issued from 2026-12-17; rows issued before it in no slice: 1." in experts and "| Source slice |" not in experts,
          "rows issued before SLICE_FROM are in no source slice, as for ours")

# ---------------------------------------------------------------- key rules and labels
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, SYS + ex("opensnow", 7, 5, 10) + ex("opensnow", 2, 1, 3)
          + ex("nws", 7, 5, 10, start="2026-12-15", end="2026-12-16")
          + ex("steenburgh", "", "", "", site="CLN", frm="2026-12-16", to="2026-12-16")
          + ex("linden", "", 2, "", labels="m1,fable-5.2/scan") + ex("opensnow-model", "", "", 3, labels="x,y"))
    s = run(t)
    c = card(t)
    check([e["snow_ml"] for e in s if e["source"] == "opensnow"] == ["7"],
          "a repeated key is not scored twice: the first row stands, the later one is listed unscorable")
    check("repeats an earlier row's issued" in c and "start..end must equal snow_from..snow_to" in c
          and "no snow number" in c, "the key rules and an empty row are named in the expert section")
    check("### Snow unscorable" not in c, "expert unscorables stay out of our unscorable list")
    check(sf.label_text({"source": "nws", "issued": "2026-12-18"}, "writer") == ""
          and sf.label_text({"source": "system", "issued": "2026-12-18"}, "writer") == sf.UNLABELLED
          and sf.label_text({"source": "blind", "issued": "2026-12-18", "writer": "fable-5.2/scan"}, "writer").endswith("(malformed)")
          and sf.label_text({"source": "opensnow-model", "writer": "y"}, "writer") == "y (malformed)",
          "labels: blank is silent on expert and model rows; system and blind rules unchanged")
    hi = [e for e in s if e["source"] == "opensnow-model"][0]
    check(hi["obs_snow"] == "8.0" and hi["counted"] == "True" and "0 of 1" in c.split("(`opensnow-model`)**")[1],
          "a lone high end (\"up to 3\") that was beaten is scored as not held")

# ---------------------------------------------------------------- slices: ours unchanged, each source gets the same slices
import rules_check  # noqa: E402

FakeNow.at = dt.datetime(2027, 3, 1, 18, tzinfo=dt.timezone.utc)
D0 = dt.date(2026, 12, 17)
sys_rows, ex_rows, reps = "", "", ""
for n in range(60):   # issued D0+n for the next morning (lead 1); even n a 6"+ call, odd n a dry call and a dry morning
    iss, mor = D0 + dt.timedelta(n), D0 + dt.timedelta(n + 1)
    big = n % 2 == 0
    ml, lo, hi, fell = (6, 3, 9, 8 if n % 4 == 0 else 4) if big else (1, 0, 2, 0)
    sys_rows += row(iss, "STORM", iss, iss, ml, lo, hi, "system", mor, mor, labels="m1,fable-5.2/scan")
    reps += rep(mor, "steamboat", fell)
    if big:
        ex_rows += ex("opensnow", 7, 5, 10, issued=iss, frm=mor, to=mor) + ex("nws", "", 6, "", issued=iss, frm=mor, to=mor)
    if n < 6:
        ex_rows += ex("opensnow-model", 12, "", "", issued=iss, frm=mor, to=mor)


def setup_slices(t, rows_):
    setup(t, rows_)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + reps)


with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, tempfile.TemporaryDirectory() as c_:
    ta, tb, tc = pathlib.Path(a), pathlib.Path(b), pathlib.Path(c_)
    setup_slices(ta, sys_rows)
    setup_slices(tb, sys_rows + ex_rows)
    setup_slices(tc, ex_rows)
    run(ta), run(tb), run(tc)
    ca, cb, cc = card(ta), card(tb), card(tc)
    ours = ca.split("### Slices")[1].split("###")[0]
    check("| Snow: forecast or reported 6\"+ | 30 | 30 | reading size |" in ours
          and "| Snow 3\"+: lead 1 | 30 | 30 | reading size |" in ours,
          "fixture: our 6\"+ and 3\"+ lead 1 slices reach reading size with statistics (30 rows, 30 storms)")
    check(ca.split("## Water at SNOTEL")[0].rstrip() == cb.split("## Experts and outside models")[0].rstrip()
          and ca.split("## Water at SNOTEL")[1] == cb.split("## Water at SNOTEL")[1],
          "with 60+ expert and model rows added, every system slice, count, status, membership line and the first-reading "
          "text are byte-identical to the run without them")
    check(rules_check.parse_slices(ca) == rules_check.parse_slices(cb)
          and rules_check.first_reading(rules_check.parse_slices(cb), [])["state"] == "due",
          "rules_check reads the same Slices table (ours) with expert rows present")
    check(rules_check.parse_slices(cc) is None and "| Source slice |" in cc,
          "a card with expert slices only has no Slices table for rules_check: an expert's 6\"+ can't trigger our first reading")
    os_ = cb.split("(`opensnow`)**")[1].split("**")[0]
    check("| Snow: forecast or reported 6\"+ | 30 | 30 | reading size | 50% (n=30) |" in os_
          and "| Snow: forecast or reported 12\"+ | 0 | 0 | description only (never graded) | — |" in os_
          and "| Snow 3\"+: lead 2-3 | 0 | 0 | thin: counts only | — |" in os_
          and "- 6\"+ slice membership: both 15, forecast only 15, reported only 0." in os_,
          "an expert gets our slices, storms, status and membership lines on its own rows (7 called; 8 or 4 fell)")
    nws = cb.split("(`nws`)**")[1].split("**")[0]
    check("| Snow: forecast or reported 6\"+ | 15 | 15 | thin: counts only | — |" in nws
          and "| Snow: forecast or reported 3\"+ | 30 | 30 | reading size | — | — | — | 15 of 30 |" in nws,
          "a one-sided row with no most likely enters a slice on its report only; one end held is shown")
    mod = cb.split("(`opensnow-model`)**")[1]
    check("| Snow: forecast or reported 12\"+ | 6 | 1 | description only (never graded) | — |" in mod
          and "- 12\"+ slice membership: both 0, forecast only 6, reported only 0." in mod,
          "the 12\"+ slice is never graded for a source either; storms come from the source's own 3\"+ rows "
          "(six 12\" calls on six straight mornings: one storm)")
    check("Our first-reading rule applies unchanged" in cb and "doesn't bring it forward" in cb,
          "the expert section states that our first-reading rule governs its slices")
    sl = sf.slice_section([x for x in sf.score_snow(
        [r for r in csv.DictReader(l for l in (tb / "main/live/forecasts.csv").open() if not l.startswith("#"))],
        tb / "main", tb / "obs", tb / "flow", FakeNow.at, {})[0] if x["counted"] and sf.source_of(x) == "system"])
    check("\n".join(sl) in ca, "the Slices section is built from system rows only (slice_section on source system)")
FakeNow.at = T19

# ---------------------------------------------------------------- our rows need water numbers for a water score (Dec 22)
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 6, 3, 9, "system", "2026-12-16", "2026-12-17",
                 water=("", "", "")))
    run(t)
    check("no water score: water_ml blank, water_lo blank, water_hi blank" in card(t) and "scored: 0; pending: 0; unscorable: 1." in card(t),
          "a system row with blank water is listed unscorable (only expert and model rows may leave it blank); the run goes on")

# ---------------------------------------------------------------- a mistyped source (PR 64 review, error 1)
with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
    ta, tb = pathlib.Path(a), pathlib.Path(b)
    setup(ta, SYS + BLIND + SYS_CLN)
    setup(tb, SYS + ex("OpenSnow", 7, 5, 10) + BLIND + SYS_CLN)
    run(ta)
    s = run(tb)   # before the fix: ValueError on float("") in the water loop, no scorecard at all
    cb = card(tb)
    check({e["source"] for e in s} == {"system", "blind"},
          "a row with an unknown source (blank water) doesn't stop the scorer and is scored nowhere")
    same = lambda src: src in ("system", "blind")
    check(rows_by(ta / "obs/scores/snow_ledger.csv", same) == rows_by(tb / "obs/scores/snow_ledger.csv", same)
          and (ta / "obs/scores/scored.csv").read_bytes() == (tb / "obs/scores/scored.csv").read_bytes()
          and (ta / "obs/scores/ledger.csv").read_text().count("\n") == (tb / "obs/scores/ledger.csv").read_text().count("\n"),
          "our snow and water scores are unchanged beside it")
    why = "unknown source 'OpenSnow'"
    check(why in cb.split("### Snow unscorable")[1].split("##")[0]
          and why in cb.split("### Unscorable (window over")[1].split("##")[0] and "(`OpenSnow`)" not in cb,
          "it is listed unscorable, with the reason, in the snow and the water sections, and gets no block")

# ---------------------------------------------------------------- start date, lead and lo > hi (PR 64 review)
sf.EXPERT_START = REAL_START
check(sf.EXPERT_START == dt.date(2026, 12, 18), "expert and model rows count from 2026-12-18")
FakeNow.at = dt.datetime(2026, 12, 21, 18, tzinfo=dt.timezone.utc)
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    m19 = dict(frm="2026-12-19", to="2026-12-19")
    setup(t, row("2026-12-18", "STORM", "2026-12-19", "2026-12-19", 5, 3, 8, "system", "2026-12-19", "2026-12-19",
                 labels="m1,fable-5.2/scan")
          + ex("opensnow", 7, 5, 10, issued="2026-12-18", **m19)            # counts: issued on the start day, lead 1
          + ex("nws", 6, 4, 8, issued="2026-12-17", **m19)                  # issued before the start
          + ex("linden", 6, "", "", issued="2026-12-18", frm="2026-12-18", to="2026-12-19")   # first morning = issue day
          + ex("steenburgh", 6, 4, 8, site="CLN", issued="2026-12-19", **m19)   # issued the morning it covers
          + ex("opensnow-model", 6, 8, 3, issued="2026-12-18", **m19))      # lo above hi
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + rep("2026-12-18", "steamboat", 2)
          + rep("2026-12-19", "steamboat", 6) + rep("2026-12-19", "alta", 6))
    s = run(t)
    c = card(t)
    check(sorted(e["source"] for e in s) == ["opensnow", "system"],
          "only the expert row issued from the start date, for a morning after its issue day, with lo <= hi, is scored")
    ex_sec = c.split("## Experts and outside models")[1]
    check("nws 2026-12-17 STORM 2026-12-19..2026-12-19: before expert scoring began" in ex_sec,
          "a row issued before EXPERT_START is listed unscorable: before expert scoring began")
    check("linden 2026-12-18 STORM 2026-12-18..2026-12-19: first report morning on or before the issue day" in ex_sec
          and "steenburgh 2026-12-19 CLN 2026-12-19..2026-12-19: first report morning on or before the issue day" in ex_sec,
          "a row whose first report morning is on or before its issue day is listed unscorable (already reported)")
    check("opensnow-model 2026-12-18 STORM 2026-12-19..2026-12-19: snow_lo above snow_hi" in ex_sec,
          "a row with snow_lo above snow_hi is listed unscorable, not counted")
    check("Not an independent comparison: our same-day brief has usually read the expert's post" in ex_sec
          and "issued from 2026-12-18" in ex_sec,
          "the section says the pairs are not independent, and from when rows count")
FakeNow.at = T19

# ---------------------------------------------------------------- opensnow-model counts only with the half-days tag
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    late = dict(issued="2026-12-18", frm="2026-12-19", to="2026-12-19")
    setup(t, SYS + ex("opensnow-model", 9, "", "", note="OpenSnow Next 1-5 Days (window unconfirmed)", **late)
          + ex("opensnow-model", 5, "", "", note="half-days read 10:30 MT: 5", **late)
          + ex("opensnow-model", 7, "", "", site="CLN", note="5-day total not half-days", **late))
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REPORTS + rep("2026-12-19", "steamboat", 6)
          + rep("2026-12-19", "alta", 6))
    s = run(t)
    mod = card(t).split("### Outside models beside NBM")[1]
    check([e["snow_ml"] for e in s if e["source"] == "opensnow-model"] == ["5"],
          "a 5-day-total row never counts, and doesn't block a half-days row for the same day, site and mornings")
    check(": 1 counted, 0 shown not counted, 0 waiting, 2 unscorable" in mod
          and mod.count("not from opensnow_row.py: a 5-day page total covers other hours") == 2,
          "rows without the tag at the start of the note are listed with the reason")
    check(card(t).count(sf.MODEL_LEAN) == 1 and sf.MODEL_LEAN in mod and "leans high" in sf.MODEL_LEAN,
          "the opensnow-model block, and no other, says its number leans high")
    check(sum("opensnow-model" in x for x in (t / "obs/scores/snow_ledger.csv").read_text().splitlines()) == 1,
          "and leave nothing in the snow ledger")

# ---------------------------------------------------------------- nws counts only with the grid-steps tag
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    late = dict(issued="2026-12-18", frm="2026-12-19", to="2026-12-19")
    setup(t, SYS + ex("nws", 9, 6, 12, note="NWS GJT point text Mon 3-7 + Mon night 5-9", **late)
          + ex("nws", 5, "", "", note="grid-steps NWS GJT grid issued Fri 12/18 08:02 MT", **late)
          + ex("nws", 7, "", "", site="CLN", note="text; not grid-steps", **late))
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REPORTS + rep("2026-12-19", "steamboat", 6)
          + rep("2026-12-19", "alta", 6))
    s = run(t)
    check([e["snow_ml"] for e in s if e["source"] == "nws"] == ["5"],
          "a text-period row never counts, and doesn't block a grid-steps row for the same day, site and mornings")
    check(card(t).count("not from nws_rows.py: summed text periods count some 6 h steps twice") == 2,
          "nws rows without the tag at the start of the note are listed with the reason")
    check(sum("nws" in x for x in (t / "obs/scores/snow_ledger.csv").read_text().splitlines()) == 1,
          "and leave nothing in the snow ledger")

# ---------------------------------------------------------------- rebuilt nws rows: counted, told apart, Dec 18-21 only
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    late = dict(issued="2026-12-18", frm="2026-12-19", to="2026-12-19")
    asof = "grid-steps NWS X grid; steps 1; rebuilt 2026-12-22T03:00Z as of the brief's issue"
    setup(t, SYS + ex("nws", 9, 6, 12, note="NWS GJT point text Mon 3-7", **late) + ex("nws", 5, "", "", note=asof, **late)
          + ex("nws", 7, "", "", site="CLN", **late)
          + ex("nws", 4, "", "", note=asof, issued="2026-12-18", frm="2026-12-19", to="2026-12-29")
          + ex("nws", 3, "", "", note=asof, issued="2026-12-22", frm="2026-12-23", to="2026-12-23"))
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REPORTS + rep("2026-12-19", "steamboat", 6)
          + rep("2026-12-19", "alta", 6) + rep("2026-12-23", "steamboat", 6))
    was, FakeNow.at = FakeNow.at, dt.datetime(2026, 12, 24, 20, tzinfo=dt.timezone.utc)
    s = run(t)
    FakeNow.at = was
    check(sorted(e["snow_ml"] for e in s if e["source"] == "nws") == ["5", "7"], "a rebuilt row counts beside the original")
    c = card(t)
    check("1 of the 2 counted, 1 of the 1 waiting" in c, "the scorecard says how many nws rows were rebuilt")
    check("| rebuilt as of issue | 1 |" in c and "| made on the issue day | 1 |" in c, "and gives the two groups apart")
    check("only the rows issued 2026-12-18 to 2026-12-21 may be" in c, "a row rebuilt for any other day never counts")

print("all expert-row checks passed")
