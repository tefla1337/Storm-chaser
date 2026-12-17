#!/usr/bin/env python3
"""Checks for expert and outside-model rows in the scorer (Aybars, Dec 17 2026: "Yes, and yes"; rules in the
score_forecasts.py header, "Expert and outside-model rows", and pipeline/SCAN.md Write step 4, "Expert rows").
No network, no pytest needed. Run from anywhere: python3 pipeline/test_expert_rows.py (exits 1 on the first failure).

Covers: an expert row with blank water is scored on its snow and doesn't stop the scorer; expert rows are kept out
of every system tally, the storms, the version lines, the latest table and the "no forecast logged" list; pairing
picks the last system row in file order for the same issue day, site and mornings; every source gets its own
block and opensnow-model lands in the model block beside NBM; one-sided bounds; the ledger-key rules; labels may be
blank on these rows; and system and blind output is unchanged byte for byte when expert rows are added."""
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
       labels=",", note="x"):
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
    check(len(keys) == len(set(keys)) == 8 and "2026-12-14|STORM|2026-12-16|2026-12-17|opensnow" in keys,
          "every expert row gets its own ledger key: issued|site|mornings|source")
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
    check(by[("opensnow", "2026-12-14")]["pair_err"] == 4.0,
          "two system rows for the same day, site and mornings: the expert is paired with the last in file order (12 - 8)")
    check(by[("nws", "2026-12-13")]["pair_err"] == -6.0, "the pair is on the same issue day (Dec 13's row, 2 - 8)")
    check(by[("linden", "2026-12-12")]["pair_err"] is None, "no system row that day: unpaired, still scored")
    c = card(t)
    lin = c.split("**Seth Linden (`linden`)**")[1].split("**")[0]
    check("| every row | 1 |" in lin and "no pairs" in lin, "an unpaired row is counted in its source's block")
    os_ = c.split("**OpenSnow Daily Snow author (`opensnow`)**")[1].split("**")[0]
    check("n=1: 1.0 vs ours 4.0; they're closer in 1, we're closer in 0" in os_ and "n=1: 1.0 vs NBM 3.0" in os_,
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
    check("| lead 2-3 | 1 |" in experts and "| STORM (steamboat) | 1 |" in experts,
          "the system block's lead and site slices are used")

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

# ---------------------------------------------------------------- our rows keep today's water rule
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    setup(t, row("2026-12-14", "STORM", "2026-12-15", "2026-12-16", 6, 3, 9, "system", "2026-12-16", "2026-12-17",
                 water=("", "", "")))
    try:
        run(t)
        stopped = False
    except ValueError:
        stopped = True
    check(stopped, "a system row with blank water still stops the scorer, as before (only expert and model rows may)")

print("all expert-row checks passed")
