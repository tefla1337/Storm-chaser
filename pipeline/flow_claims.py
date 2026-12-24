#!/usr/bin/env python3
"""Four flow-pattern claims: in a given 700 mb flow, does NBM miss the snow by more than it does in other flows?
Design, outcomes and limits: research/PLAN.md section 12 (fixed before any result). Standard library only.

Usage:
    flow_claims.py counts <data_dir> [--private DIR]              days and storms per cell; no snow amount, ratio or error
    flow_claims.py score  <data_dir> <out_dir> --reviewed [--private DIR]   writes flow-claims.md
    flow_claims.py stress <data_dir> <out_dir> --reviewed [--private DIR]  writes stress.md: descriptions of A1, written after its result
    flow_claims.py counts|score ... --claim SB1                   Steamboat's northwest-wind test alone (section 19, Test 1): steamboat-nw.md
    flow_claims.py log    <runs checkout> [out.md]                A1's forecast-wind log, from the saved runs; never what fell

`log` reads runs/nbm and runs/ecmwf_ifs025_ensemble of a runs-<season> checkout and nothing else; rules: section 12, "Forecast-wind log".
`stress` tries to break A1 and changes no outcome. It also reads blend/core and backtest/obs/snotel_daily.csv.
`score` refuses without --reviewed (design before results) and while a 700 mb wind file is missing or short. Both read whether
a report exists; only `score` reads its amount.

<data_dir> is a checkout of research-data: blend/asnow, blend/asnow1h/12z, backtest/l0_700, backtest/obs,
rendezvous-bowl/rb_daily.csv. DIR (default: private/ in this repo) holds resort_daily_snow.csv, read for Winter Park
(and, with --claim SB1, for Steamboat's mid-mountain; that needs only blend/asnow and backtest/l0_700 beside it).
The output holds counts and cell aggregates, never a date or a day's value.

Definitions (PLAN section 12):
  Row     one site and report morning M, Nov 15 to Apr 15, with N, NBM's snowfall (in) over the report's own hours.
          Alta and Jackson: the 06z run of M-1, periods that tile the hours exactly, at the site's point. Winter Park:
          the 12z run of M-1 at the resort's point (the 06z archive holds Berthoud Pass only), stored from 2022-23; in
          daylight time it holds 23 of the 24 hours. The Bowl has two sets of rows: its 24 h ending 11:00 MST (JHRV, the
          one J1 is judged in) and ending 05:00 local (JHRV-5AM, which can only block a J1 pass).
  Flow    vector-mean direction and mean temperature of the hourly archived 700 hPa wind over the report's 24 h.
  Storm   a run of consecutive mornings with N >= 1" at that site, drawn before reports, wind or cells are looked at.
  Index   what fell on the claim's days / what would have fallen if NBM missed there as it does in other flows:
          sum(R) / sum(N x k), k = sum(R) / sum(N) of the other-flow days in the same band of N.
"""
import argparse
import collections
import csv
import datetime as dt
import json
import math
import pathlib
import random
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_fetch as bf  # noqa: E402
import backtest_score as bs  # noqa: E402
import formula_fit as ff  # noqa: E402
import hrrr_score as hs  # noqa: E402
import replay as rp  # noqa: E402

D1 = dt.timedelta(days=1)
MAIN = (2022, 2023, 2024, 2025)      # after NBM's July 2022 patch: the test
LESS_USED = (2021, 2022)             # the winters the playbook's cards drew on least: a check, never the test
SEASONS = (2021, 2022, 2023, 2024, 2025)
CUT_IN = 1.0                         # NBM snowfall, inches; also what makes a storm day
CUT2_IN = 3.0                        # the 3"+ index: on the wrong side of 1.00 it blocks a pass
CUT2_STORMS = 10                     # ... when it rests on this many claim storms and this many other-flow storms
COLD_C = -10.0                       # A1's own temperature; its cold comparison blocks from MIN_STORMS cold other-flow storms
BANDS = tuple((lo, hi) for _, lo, hi in ff.BANDS[1:])   # 1-3, 3-6, 6-12, 12+
BAND_DAYS, BAND_STORMS = 10, 5       # an other-flow band under this joins the band below
MIN_STORMS = 20                      # claim's storms, and other-flow storms, in the MAIN seasons
SEASON_STORMS = 5                    # a season counts
MIN_COUNTING = 3
LADDER_DAYS, LADDER_STORMS = 10, 3   # ROADMAP section 3's own bar for a season, printed beside
EFFECT = {1: 1.10, -1: 0.90}          # by side: a miss worth acting on (section 9's edge: more than whole-inch rounding)
TAIL_PASS = 0.05 / 4                 # one-sided 5% shared by the four claims, whatever the number too thin
TAIL_FAIL = 0.05
BOOT_N, SEED = 10000, 20261222
WP_POINT = "R-WINTERPARK"
WP_RESORT = rp.RESORT_NAME["CABTP"]
ALT = "JHRV-5AM"                     # the Bowl's other window
CLOCK = {"CLN": "04:00 MST", "JHRV": "11:00 MST", ALT: "05:00", "CABTP": "05:00"}   # the Bowl's is inferred, Winter Park's assumed
POINT = {ALT: "JHRV"}                # whose forecast, wind and report a row set reads, where it is not its own name
SITE_NAME = {"CLN": "Alta (Collins)", "JHRV": "Jackson (Rendezvous Bowl)", "CABTP": "Winter Park"}
# out: directions kept out of the claim's other-flow days (both Alta claims leave out each other's flow).
CLAIMS = {
    "A1": {"site": "CLN", "dir": (280, 340), "t_max": COLD_C, "side": 1, "out": ((280, 340), (235, 260))},
    "A3": {"site": "CLN", "dir": (235, 260), "t_max": None, "side": -1, "out": ((280, 340), (235, 260))},
    "J1": {"site": "JHRV", "dir": (250, 280), "t_max": None, "side": 1, "out": ((250, 280),), "alt": ALT},
    "W1": {"site": "CABTP", "dir": (300, 350), "t_max": None, "side": 1, "out": ((300, 350),)},
}
FOUR, SITES = tuple(CLAIMS), tuple(CLOCK)   # section 12's: `counts` and `score` without --claim
OUTCOMES = {
    "too thin": "too thin to say: counts only.",
    "fail": "no: the interval leaves no room for a 10% miss of the claimed kind beyond other flows.",
    "pass": "yes: a proposal to Aybars, a named reason to go {way} NBM {where}. No file changes by itself.",
    "relative only": "NBM does differ {where}, but its own number there is not off by 10%: no reason to go {way} NBM.",
    "not shown": "not shown: a modest effect is still possible. No change.",
}
# what a result may say, whatever the outcome (section 12: A1 is never worded as a flow effect)
WHERE = {"A1": "on cold northwest days"}   # every other claim: "in this flow"
LIMIT = {"A1": "Cold northwest days as a package: whether the cold or the direction does it is not separated."}

# Section 19, Test 1: Steamboat, northwest flow, the private mid-mountain report. Rows, flow, storms, bands, index, redraw and votes are
# section 12's; the outcomes, the range and the season check are its own (evaluate_sb).
SB, SB_SITE = "SB1", "STORM"
CLOCK[SB_SITE], SITE_NAME[SB_SITE] = "05:00", "Steamboat (mid-mountain)"
CLAIMS[SB] = {"site": SB_SITE, "dir": (280, 340), "t_max": None, "side": 1, "out": ((280, 340),)}
SB_SEED, SB_TAIL, SB_DAYS = 20261224, 0.05, 40   # a 90% range; under 40 claim days is too thin
SB_NO = 'a brief that gives northwest flow as a reason adds "tested at mid-mountain and not found; unknown at the summit".'
SB_OUTCOMES = {
    "too thin": "too thin to say: counts only. The brief says it is untested.",
    "no": f"no: the range leaves no room for a 10% miss beyond other flows; {SB_NO}",
    "yes": "yes: a shadow number at mid-mountain on mornings forecast northwest, scored beside the live rows. Never a rule, and nothing for the summit.",
    "different, no use": f"NBM is merely less high in this flow; {SB_NO}",
    "not shown": "not shown: a modest effect is still possible. The brief says it is untested.",
}


# ---------------------------------------------------------------- rows, flow, storms
def in_dir(wd, lohi):
    return lohi[0] <= wd < lohi[1]


def cell(claim, wind):
    """'claim', 'other', 'left out' (the claimed direction but too warm, or the other Alta claim's flow), or None (no wind)."""
    if wind is None:
        return None
    c = CLAIMS[claim]
    if in_dir(wind["wd"], c["dir"]) and (c["t_max"] is None or wind["t"] <= c["t_max"]):
        return "claim"
    return "left out" if any(in_dir(wind["wd"], d) for d in c["out"]) else "other"


def report_hours(site, morning):
    """Hour-ending labels of the 24 h to the report."""
    end = rp.report_end_utc(CLOCK[site], morning)
    return [end - bs.H * i for i in range(23, -1, -1)]


def mornings(season):
    d, out = dt.date(season, 11, 15), []
    while d <= dt.date(season + 1, 4, 15):
        out.append(d)
        d += D1
    return out


def assign_storms(rows):
    """Sets r["storm"]: consecutive mornings with N >= CUT_IN at a site. A drier morning or a missing forecast ends one."""
    prev = None
    for r in sorted(rows, key=lambda r: (r["site"], r["day"])):
        if r["n"] < CUT_IN:
            r["storm"], prev = None, None
            continue
        joined = prev and prev["site"] == r["site"] and r["day"] - prev["day"] == D1
        r["storm"] = prev["storm"] if joined else f"{r['site']}|{r['day'].isoformat()}"
        prev = r


def build_rows(n_of, wind_of, report_of, seasons=SEASONS, sites=None):
    """Rows with N >= CUT_IN. n_of, wind_of, report_of: f(site, morning) -> value or None. "R" is None without a report."""
    rows = [{"site": s, "day": d, "season": y, "n": n_of(s, d)} for s in sites or CLOCK for y in seasons for d in mornings(y)]
    rows = [r for r in rows if r["n"] is not None]
    assign_storms(rows)
    rows = [r for r in rows if r["storm"]]
    for r in rows:
        r["wind"], r["R"] = wind_of(r["site"], r["day"]), report_of(r["site"], r["day"])
    return rows


def wind_files_missing(rd, sites=SITES, seasons=SEASONS):
    """Wind files `score` needs that are missing or short. Not Winter Park's 2021-22: its NBM starts in 2022-23."""
    out = []
    for s in sites:
        for y in seasons:
            if s in POINT or (s, y) == ("CABTP", 2021):
                continue
            f = rd / "backtest" / "l0_700" / f"{s}_{y}.csv"
            full, want = bf.l0_hours(f, y)
            if full < bf.L0_MIN_SHARE * want:
                out.append(f"{f.name} ({full} of {want} hours)" if f.exists() else f.name)
    return out


def load_private(private):
    f = pathlib.Path(private) / "resort_daily_snow.csv"
    if not f.exists():
        raise SystemExit(f"refused: the private resort record is not staged at {f} (CLAUDE.md, 'Private data')")
    return rp.read_resort([str(f)])


def load_sb(rd, private, amounts):
    """Steamboat's rows, test winters only. amounts=False as in load()."""
    asnow = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in MAIN])
    if not asnow:
        raise SystemExit(f"refused: blend/asnow is missing under {rd}")
    wind, resort = bs.load_l0(rd / "backtest", SB_SITE), load_private(private)

    def n_of(site, m):
        v = ff.n_value(asnow, site, m - D1, 1, CLOCK[site])[0]
        return v["n_in"] if v and v["n_exact"] else None

    def report_of(site, m):
        v = resort.get((rp.RESORT_NAME[site], m))
        return v if amounts or v is None else True

    return build_rows(n_of, lambda s, m: bs.summarize_700(wind, report_hours(s, m)), report_of, MAIN, (SB_SITE,))


def load(rd, private, amounts):
    """Rows from the data branch. amounts=False replaces every report by True: a count can never see an amount."""
    asnow = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in SEASONS])
    store = hs.same_load(rd, {WP_POINT})
    if not asnow or store is None:
        raise SystemExit(f"refused: blend/asnow or blend/asnow1h/12z is missing under {rd}")
    wind = {s: bs.load_l0(rd / "backtest", POINT.get(s, s)) for s in SITES}
    alta = bs.load_alta(rd / "backtest")
    bowl = bs.load_rb(rd / "rendezvous-bowl" / "rb_daily.csv")
    resort = load_private(private)

    def n_of(site, m):
        if site == "CABTP":
            return hs.same_value(store, WP_POINT, rp.report_end_utc(CLOCK[site], m), "W1")[0]
        v = ff.n_value(asnow, POINT.get(site, site), m - D1, 1, CLOCK[site])[0]
        return v["n_in"] if v and v["n_exact"] else None

    def report_of(site, m):
        v = {"CLN": lambda: alta.get(m - D1, (None,))[0], "JHRV": lambda: bowl.get(m),
             "CABTP": lambda: resort.get((WP_RESORT, m))}[POINT.get(site, site)]()
        return v if amounts or v is None else True

    return build_rows(n_of, lambda s, m: bs.summarize_700(wind[s], report_hours(s, m)), report_of, sites=SITES)


def split(rows, claim, seasons, cut=CUT_IN, site=None):
    """(claim rows, other-flow rows) with a report and wind, N >= cut, in the seasons. site: another row set (J1's ALT)."""
    use = [r for r in rows if r["site"] == (site or CLAIMS[claim]["site"]) and r["season"] in seasons and r["n"] >= cut
           and r["R"] is not None]
    return [r for r in use if cell(claim, r["wind"]) == "claim"], [r for r in use if cell(claim, r["wind"]) == "other"]


def n_storms(rs):
    return len({r["storm"] for r in rs})


# ---------------------------------------------------------------- what is thin (counts only; `score` uses the same rule)
def thin_reasons(rows, claim):
    c, o = split(rows, claim, MAIN)
    out = []
    if n_storms(c) < MIN_STORMS:
        out.append(f"{n_storms(c)} storms in the claim's flow, needs {MIN_STORMS}")
    if n_storms(o) < MIN_STORMS:
        out.append(f"{n_storms(o)} other-flow storms, needs {MIN_STORMS}")
    k = counting(rows, claim, MAIN)
    if len(k) < MIN_COUNTING:
        out.append(f"{len(k)} seasons count, needs {MIN_COUNTING}")
    less = sum(n_storms(split(rows, claim, (y,))[0]) for y in counted_other(rows, claim, LESS_USED))
    if less < SEASON_STORMS:
        out.append(f"{less} storms in the less-used seasons, needs {SEASON_STORMS}")
    return out


def counted_other(rows, claim, seasons):
    """Seasons whose own other-flow days can stand as a comparison."""
    out = []
    for y in seasons:
        o = split(rows, claim, (y,))[1]
        if len(o) >= BAND_DAYS and n_storms(o) >= BAND_STORMS:
            out.append(y)
    return out


def counting(rows, claim, seasons):
    return [y for y in counted_other(rows, claim, seasons) if n_storms(split(rows, claim, (y,))[0]) >= SEASON_STORMS]


def ladder_ok(rows, claim):
    """ROADMAP section 3's season bar, which only lifts a card to `working`: 3+ seasons of 10+ days from 3+ storms, none of
    them (not the 5-storm seasons `counting` uses) pointing the other way."""
    ok = [y for y in counted_other(rows, claim, MAIN) for c in [split(rows, claim, (y,))[0]]
          if len(c) >= LADDER_DAYS and n_storms(c) >= LADDER_STORMS]
    return len(ok) >= 3 and all(on_side(index(*split(rows, claim, (y,))), CLAIMS[claim]["side"]) for y in ok)


# ---------------------------------------------------------------- the index
def band_groups(other):
    """BANDS, each with too few other-flow days or storms joined to the one below (the lowest joins the one above)."""
    def short(g):
        rs = [r for r in other if g[0] <= r["n"] < g[1]]
        return len(rs) < BAND_DAYS or n_storms(rs) < BAND_STORMS
    gs = list(BANDS)
    for i in range(len(gs) - 1, 0, -1):
        if short(gs[i]):
            gs[i - 1:i + 1] = [(gs[i - 1][0], gs[i][1])]
    if len(gs) > 1 and short(gs[0]):
        gs[:2] = [(gs[0][0], gs[1][1])]
    return gs


def group_of(n, groups):
    return next(i for i, (lo, hi) in enumerate(groups) if lo <= n < hi)


def rates(other, groups):
    """k per group: inches that fell per inch NBM called on other-flow days."""
    tot = [[0.0, 0.0] for _ in groups]
    for r in other:
        t = tot[group_of(r["n"], groups)]
        t[0] += r["R"]
        t[1] += r["n"]
    return _rates(tot)


def _rates(tot):
    n = sum(t[1] for t in tot)
    whole = sum(t[0] for t in tot) / n if n else None
    return [t[0] / t[1] if t[1] else whole for t in tot]   # a group empty in a resample takes the rate of all bands


def index(claim_rows, other):
    """The index over one set of seasons, or None."""
    if not claim_rows or not other:
        return None
    gs = band_groups(other)
    k = rates(other, gs)
    e = math.fsum(r["n"] * k[group_of(r["n"], gs)] for r in claim_rows)
    return math.fsum(r["R"] for r in claim_rows) / e if e else None


def index_by_season(rows, claim, seasons):
    """The index with each season's expectation taken from its own other-flow days, or None."""
    got = expect = 0.0
    for y in counted_other(rows, claim, seasons):
        c, o = split(rows, claim, (y,))
        gs = band_groups(o)
        k = rates(o, gs)
        got += math.fsum(r["R"] for r in c)
        expect += math.fsum(r["n"] * k[group_of(r["n"], gs)] for r in c)
    return got / expect if expect else None


def boot_index(claim_rows, other, n=BOOT_N, seed=SEED):
    """Sorted index values over resamples of whole storms: a storm brings its claim days and its other-flow days."""
    gs = band_groups(other)
    g = len(gs)
    units = {}
    for side, rs in ((0, claim_rows), (1, other)):
        for r in rs:
            u = units.setdefault(r["storm"], [0.0] * (1 + 3 * g))   # claim R; per group: claim N, other R, other N
            i = 1 + 3 * group_of(r["n"], gs)
            if side == 0:
                u[0] += r["R"]
                u[i] += r["n"]
            else:
                u[i + 1] += r["R"]
                u[i + 2] += r["n"]
    ks, rng, out = sorted(units), random.Random(seed), []
    for _ in range(n):
        t = [sum(col) for col in zip(*(units[rng.choice(ks)] for _ in ks))]
        k = _rates([[t[1 + 3 * i + 1], t[1 + 3 * i + 2]] for i in range(g)])
        if None in k:
            continue
        e = sum(t[1 + 3 * i] * k[i] for i in range(g))
        if e > 0:
            out.append(t[0] / e)
    return sorted(out)


def quantile(vals, q):
    """Nearest rank."""
    return vals[min(len(vals) - 1, max(0, math.ceil(q * len(vals)) - 1))]


def votes(claim_rows, other, side):
    """(votes on the claimed side, storms voting). One vote a storm, shared among its claim days; a day is held to the
    median other-flow day in its band (inches fell per inch called), not to the mean: reports are skewed, so most days
    fall below a mean in any flow. Days, because a storm of many days is less skewed than a storm of one."""
    gs, by = band_groups(other), {}
    line = [statistics.median(r["R"] / r["n"] for r in other if g[0] <= r["n"] < g[1]) for g in gs]
    for r in claim_rows:
        d = (r["R"] / r["n"] - line[group_of(r["n"], gs)]) * side
        if abs(d) > 1e-9:
            by.setdefault(r["storm"], []).append(d > 0)
    return math.fsum(sum(v) / len(v) for v in by.values()), len(by)


def index_big(rows, claim):
    """The index at NBM CUT2_IN and up, or None when it rests on too few storms to block anything."""
    c, o = split(rows, claim, MAIN, CUT2_IN)
    return index(c, o) if min(n_storms(c), n_storms(o)) >= CUT2_STORMS else None


def cold_compare(claim_rows, other):
    """A1's claim days beside the cold other-flow days: (index of the first / index of the second, both against the rates
    of all other-flow days; days; storms). The ratio is None when nothing fell or was expected on the cold days."""
    cold = [r for r in other if r["wind"]["t"] <= COLD_C]
    base = index(cold, other)
    return (index(claim_rows, other) / base if base else None), len(cold), n_storms(cold)


# ---------------------------------------------------------------- the outcome
def on_side(x, side):
    """x on the claimed side of 1.00."""
    return (x - 1.0) * side > 0


def big_enough(x, side):
    """x at or past the edge worth acting on: 1.10 and up for "too low", 0.90 and down for "too high"."""
    return (x - EFFECT[side]) * side >= 0


def evaluate(rows, claim, n=BOOT_N):
    side = CLAIMS[claim]["side"]
    c, o = split(rows, claim, MAIN)
    res = {"claim": claim, "days": len(c), "storms": n_storms(c), "other_days": len(o), "other_storms": n_storms(o),
           "thin": thin_reasons(rows, claim)}
    if res["thin"]:
        return dict(res, outcome="too thin")
    b = boot_index(c, o, n)
    # the end nearest no effect (the pass test) and the end farthest from it (the fail test)
    near = quantile(b, TAIL_PASS if side > 0 else 1 - TAIL_PASS)
    far = quantile(b, 1 - TAIL_FAIL if side > 0 else TAIL_FAIL)
    seasons = {y: index(*split(rows, claim, (y,))) for y in counting(rows, claim, MAIN)}
    wrong = [y for y, v in seasons.items() if not on_side(v, side)]
    k, m = votes(c, o, side)
    res.update(index=index(c, o), near=near, far=far, seasons=seasons, votes=(k, m),
               raw=math.fsum(r["R"] for r in c) / math.fsum(r["n"] for r in c),
               raw_other=math.fsum(r["R"] for r in o) / math.fsum(r["n"] for r in o),
               less_used=index_by_season(rows, claim, LESS_USED), ladder=ladder_ok(rows, claim), big=index_big(rows, claim))
    res["checks"] = {"interval": on_side(near, side), "storms": 2 * k > m, "seasons": not wrong,
                     "less-used seasons": on_side(res["less_used"], side),
                     '3"+ calls': res["big"] is None or on_side(res["big"], side)}
    if CLAIMS[claim]["t_max"] is not None:
        res["cold"] = ratio, _, storms = cold_compare(c, o)
        res["checks"]["cold comparison"] = storms < MIN_STORMS or ratio is None or on_side(ratio, side)
    if "alt" in CLAIMS[claim]:
        ca, oa = split(rows, claim, MAIN, site=CLAIMS[claim]["alt"])
        res["alt"] = index(ca, oa) if min(n_storms(ca), n_storms(oa)) >= MIN_STORMS else None
        res["checks"]["other window"] = res["alt"] is not None and on_side(res["alt"], side)
    res["outcome"] = outcome(res, side)
    return res


def outcome(res, side):
    """First match wins (PLAN section 12)."""
    if not big_enough(res["far"], side):
        return "fail"
    if all(res["checks"].values()):
        return "pass" if big_enough(res["raw"], side) else "relative only"
    return "not shown"


# ---------------------------------------------------------------- pages
def claim_text(claim):
    c = CLAIMS[claim]
    t = f", {c['t_max']:g} C or colder" if c["t_max"] is not None else ""
    hours = "; report hours 11 am to 11 am MST" if "alt" in c else ""
    return f"{SITE_NAME[c['site']]}{hours}, {c['dir'][0]} to {c['dir'][1]} deg{t}: NBM too {'low' if c['side'] > 0 else 'high'}"


def counts_lines(rows, missing):
    def ds(rs):
        return f"{len(rs)} / {n_storms(rs)}"
    head = " | ".join(bs.season_label(y)[:7] for y in SEASONS)
    out = ["# Flow claims: counts only", "",
           "Report mornings / storms, by NBM's snowfall call. No snow amount, ratio or error is read or printed. The test "
           "uses 2022-23 on; 2021-22 enters the less-used check only. `-`: no wind file, or no NBM at the resort point.", ""]
    if missing:
        out += [f"Wind missing or short: {', '.join(missing)}. The verdict on what is thin waits for it.", ""]
    for cut in (CUT_IN, CUT2_IN):
        out += [f'## NBM says {cut:g}"+', "", f"| claim | cell | {head} | test seasons |", "|---|---|" + "---|" * (len(SEASONS) + 1)]
        for cl, c in ((k, CLAIMS[k]) for k in FOUR):
            cells = [("claim", 0, None), ("other flow", 1, None)]
            if c["t_max"] is not None:
                cells.append((f"other flow, {COLD_C:g} C or colder", 2, None))
            if "alt" in c:
                cells += [("claim, 5 am window", 0, c["alt"]), ("other flow, 5 am window", 1, c["alt"])]
            for name, i, site in cells:
                def pick(seasons):
                    a, b = split(rows, cl, seasons, cut, site)
                    return (a, b, [r for r in b if r["wind"]["t"] <= COLD_C])[i]
                cols = []
                for y in SEASONS:
                    has = any(r["wind"] for r in rows if r["site"] == c["site"] and r["season"] == y)
                    cols.append(ds(pick((y,))) if has else "-")
                out.append(f"| {cl} | {name} | {' | '.join(cols)} | {ds(pick(MAIN))} |")
        out.append("")
    out += ["## Days in neither cell", ""]
    for cl, c in ((k, CLAIMS[k]) for k in FOUR):
        rs = [r for r in rows if r["site"] == c["site"]]
        out.append(f"- {cl}: {sum(cell(cl, r['wind']) == 'left out' for r in rs)} left out by direction or temperature, "
                   f"{sum(r['wind'] is None for r in rs)} without wind, {sum(r['R'] is None for r in rs)} without a report.")
    if not missing:
        out += ["", "## Thin?", ""] + [f"- {cl}: {'; '.join(thin_reasons(rows, cl)) or 'enough storms: scored'}." for cl in FOUR]
        out += ["", "## What can block a pass", ""] + block_lines(rows)
    return out


def extra_lines(r):
    out = []
    if "cold" in r:
        ratio, days, storms = r["cold"]
        out.append(f"- Against other-flow days at {COLD_C:g} C or colder ({days} days, {storms} storms): "
                   f"{'nothing to compare' if ratio is None else f'{ratio:.2f} times their index'}"
                   f"{'' if storms >= MIN_STORMS else f'; under {MIN_STORMS} storms, blocks nothing'}.")
    if "alt" in r:
        out.append(f"- Index with the Bowl's day ending 5 am: {'too few storms to confirm' if r['alt'] is None else format(r['alt'], '.2f')}.")
    return out


def block_lines(rows):
    """From counts alone: which of the extra comparisons rest on enough storms."""
    out = []
    for cl, c in ((k, CLAIMS[k]) for k in FOUR):
        a, b = (n_storms(x) for x in split(rows, cl, MAIN, CUT2_IN))
        out.append(f'- {cl}, 3"+: {a} claim storms, {b} other-flow storms; {"can" if min(a, b) >= CUT2_STORMS else "cannot"} block '
                   f"(needs {CUT2_STORMS} of each).")
        if c["t_max"] is not None:
            n = n_storms([r for r in split(rows, cl, MAIN)[1] if r["wind"]["t"] <= COLD_C])
            out.append(f"- {cl}, cold comparison: {n} cold other-flow storms; {'can' if n >= MIN_STORMS else 'cannot'} block (needs {MIN_STORMS}).")
        if "alt" in c:
            a, b = (n_storms(x) for x in split(rows, cl, MAIN, site=c["alt"]))
            out.append(f"- {cl}, 5 am window: {a} claim storms, {b} other-flow storms; "
                       f"{'can confirm or block' if min(a, b) >= MIN_STORMS else 'cannot confirm, so no pass'} (needs {MIN_STORMS} of each).")
    return out


def band_table(c, o):
    gs = band_groups(o)
    out = ["| NBM call | claim days | mean call | other days | mean call | other: fell per inch called |", "|---|---|---|---|---|---|"]
    for (lo, hi), kk in zip(gs, rates(o, gs)):
        a, b = ([x["n"] for x in rs if lo <= x["n"] < hi] for rs in (c, o))
        mean = lambda v: f"{sum(v) / len(v):.1f}" if v else "-"   # noqa: E731
        out.append(f'| {lo:g}"{"+" if hi == math.inf else f" to {hi:g}" + chr(34)} | {len(a)} | {mean(a)} | {len(b)} | {mean(b)} | {kk:.2f} |')
    return out


def score_lines(rows, n=BOOT_N):
    res = [evaluate(rows, cl, n) for cl in FOUR]
    out = ["# Flow claims: result", "",
           "Index: what fell on the claim's days, over what would have fallen if NBM missed there as it does on other-flow "
           "days with a similar call. 1.00 = no different. Definitions: `research/PLAN.md` section 12.", "",
           f"Claims tried: {len(res)}. Too thin: {sum(r['outcome'] == 'too thin' for r in res)}. "
           f"Passed: {sum(r['outcome'] == 'pass' for r in res)}.", ""]
    for r in res:
        cl, side = r["claim"], CLAIMS[r["claim"]]["side"]
        where = WHERE.get(cl, "in this flow")
        out += [f"## {cl}: {r['outcome']}", "", claim_text(cl) + ".", "",
                f"- **Reading:** {OUTCOMES[r['outcome']].format(way='above' if side > 0 else 'below', where=where)}",
                *([f"- **Limit:** {LIMIT[cl]}"] if cl in LIMIT else []),
                f"- Days / storms: {r['days']} / {r['storms']}; other flow {r['other_days']} / {r['other_storms']}."]
        if r["thin"]:
            out += [f"- Thin: {'; '.join(r['thin'])}.", ""]
            continue
        c, o = split(rows, cl, MAIN)
        out += [f"- Index {r['index']:.2f}; pass limit {r['near']:.2f} (has to be {'above' if side > 0 else 'below'} 1.00); "
                f"far end {r['far']:.2f} (short of {EFFECT[side]:.2f} is a fail).",
                f"- Inches that fell per inch NBM called: {r['raw']:.2f} {where}, {r['raw_other']:.2f} in other flows.",
                f"- Storm votes on the claimed side of the median other-flow day: {r['votes'][0]:.1f} of {r['votes'][1]}.",
                "- By season: " + ", ".join(f"{bs.season_label(y)[:7]} {v:.2f}" for y, v in r["seasons"].items())
                + f"; less-used seasons {r['less_used']:.2f}.",
                "- Checks: " + ", ".join(f"{a} {'yes' if v else 'no'}" for a, v in r["checks"].items())
                + f"; meets the ladder's season bar for `working`: {'yes' if r['ladder'] else 'no'}.",
                f'- Index at 3"+: {"too few storms, blocks nothing" if r["big"] is None else format(r["big"], ".2f")}.',
                *extra_lines(r),
                "", *band_table(c, o), ""]
    return out


# ---------------------------------------------------------------- Steamboat, northwest flow (PLAN section 19, Test 1)
def at_least(x, edge):
    """x at or over edge, a hair of floating point allowed: a value on a line is on it."""
    return x > edge - 1e-9


def sb_thin(rows):
    c, o = split(rows, SB, MAIN)
    have = ((len(c), SB_DAYS, "northwest days"), (n_storms(c), MIN_STORMS, "northwest storms"), (n_storms(o), MIN_STORMS, "other-flow storms"))
    return [f"{n} {what}, needs {want}" for n, want, what in have if n < want]


def sb_seasons(rows):
    """{winter: index against its own other-flow days, or None without any} for the winters that count (10+ claim days from 3+ storms)."""
    cells = {y: split(rows, SB, (y,)) for y in MAIN}
    return {y: index(c, o) for y, (c, o) in cells.items() if len(c) >= LADDER_DAYS and n_storms(c) >= LADDER_STORMS}


def evaluate_sb(rows, n=BOOT_N):
    """First match wins: too thin, no, yes, different (no use), not shown."""
    c, o = split(rows, SB, MAIN)
    res = {"days": len(c), "storms": n_storms(c), "other_days": len(o), "other_storms": n_storms(o), "thin": sb_thin(rows)}
    if res["thin"]:
        return dict(res, outcome="too thin")
    b = boot_index(c, o, n, SB_SEED)
    k, m = votes(c, o, 1)
    res.update(index=index(c, o), low=quantile(b, SB_TAIL), top=quantile(b, 1 - SB_TAIL), seasons=sb_seasons(rows), votes=(k, m),
               raw=math.fsum(r["R"] for r in c) / math.fsum(r["n"] for r in c),
               raw_other=math.fsum(r["R"] for r in o) / math.fsum(r["n"] for r in o), big=index(*split(rows, SB, MAIN, CUT2_IN)))
    s = res["seasons"].values()
    res["checks"] = {"range": not at_least(1.0, res["low"]),
                     "seasons": len(s) >= MIN_COUNTING and all(v is not None and at_least(v, 1.0) for v in s),
                     "storms": 2 * k > m + 1e-9, '3"+ calls': res["big"] is not None and at_least(res["big"], 1.0)}
    if not at_least(res["top"], EFFECT[1]):
        return dict(res, outcome="no")
    if not all(res["checks"].values()):
        return dict(res, outcome="not shown")
    return dict(res, outcome="yes" if at_least(res["raw"], EFFECT[1]) else "different, no use")


def sb_counts_lines(rows, missing):
    out = ["# Steamboat, northwest flow: counts only", "", "Report mornings / storms, by NBM's snowfall call. No snow amount, ratio or error is read or printed.", ""]
    if missing:
        out += [f"Wind missing or short: {', '.join(missing)}. The counts are not final.", ""]
    out += ["| | " + " | ".join(bs.season_label(y)[:7] for y in MAIN) + " | All |", "|---|" + "---|" * (len(MAIN) + 1)]
    for cut in (CUT_IN, CUT2_IN):
        for i, name in enumerate(("northwest", "other")):
            cells = [split(rows, SB, ys, cut)[i] for ys in (*((y,) for y in MAIN), MAIN)]
            out.append(f'| NBM {cut:g}"+, {name} | ' + " | ".join(f"{len(x)} / {n_storms(x)}" for x in cells) + " |")
    return out + ["", f"{sum(r['wind'] is None for r in rows)} mornings without wind, {sum(r['R'] is None for r in rows)} without a report. "
                  f"Thin: {'; '.join(sb_thin(rows)) or 'no'}."]


def sb_lines(rows, n=BOOT_N):
    r = evaluate_sb(rows, n)
    out = [f"# Steamboat, northwest flow: {r['outcome']}", "", claim_text(SB) + ". Definitions: `research/PLAN.md` section 19, Test 1, and section 12.", "",
           f"- **Reading:** {SB_OUTCOMES[r['outcome']]}",
           "- **Limit:** mid-mountain, not the summit; the wind that happened, not a forecast. Even a yes would not explain Dec 12 or 16 2026, when the wind averaged west.",
           f"- Days / storms: {r['days']} / {r['storms']}; other flow {r['other_days']} / {r['other_storms']}."]
    if r["thin"]:
        return out + [f"- Thin: {'; '.join(r['thin'])}."]
    c, o = split(rows, SB, MAIN)
    big = "nothing to compare" if r["big"] is None else f"{r['big']:.2f}"
    return out + [f"- Index {r['index']:.2f}, 90% range {r['low']:.2f} to {r['top']:.2f} (1.00 = no different from other flows).",
                  f"- Inches that fell per inch NBM called: {r['raw']:.2f} in this flow, {r['raw_other']:.2f} in other flows.",
                  f"- Storm votes above the median other-flow day: {r['votes'][0]:.1f} of {r['votes'][1]}.",
                  "- By winter that counts: " + (", ".join(f"{bs.season_label(y)[:7]} " + ("-" if v is None else f"{v:.2f}") for y, v in r["seasons"].items()) or "none") + ".",
                  f'- Index at NBM 3"+: {big}.', "- Checks: " + ", ".join(f"{a} {'yes' if v else 'no'}" for a, v in r["checks"].items()) + ".", "",
                  *band_table(c, o)]


# ---------------------------------------------------------------- stress: descriptions of A1, written after the result
# None of this can change an outcome. Alta only: every input is public.
# windows of the Utah cases the playbook's cold northwest-flow card cites or is contradicted by, days the snow fell, 2022-23 on
CARD_CASES = (("2022-11-28", "2022-11-29"), ("2023-04-02", "2023-04-06"), ("2024-12-12", "2024-12-17"),
              ("2025-03-15", "2025-03-19"), ("2025-12-24", "2025-12-28"), ("2026-01-01", "2026-01-10"))
CORE_LEADS = (11, 17, 23, 29)        # the 07z run's 6 h periods, 5 am to 5 am MST: an hour later than the report's day
GAUGES = {"Atwater gauge": "1308:UT:SNTL", "Snowbird gauge": "766:UT:SNTL"}
STORM_BANDS = ((1, 6), (6, 15), (15, 30), (30, math.inf))   # storm-total calls, inches
NEAREST = 10


def load_core_cln(rd):
    """{morning: NBM's water, inches} at Alta from the 07z run of the day before; a missing period gives none."""
    per = {}
    for y in SEASONS:
        with (rd / "blend" / "core" / f"{bs.season_label(y)[:7]}.csv").open(newline="") as fh:
            for r in csv.DictReader(fh):
                if r["site"] == "CLN" and r["cycle_utc"] == "07" and int(r["lead_h"]) in CORE_LEADS and r["apcp_6h_mm"]:
                    per.setdefault(dt.date.fromisoformat(r["run_date"]) + D1, []).append(float(r["apcp_6h_mm"]) / ff.MM)
    return {m: math.fsum(v) for m, v in per.items() if len(v) == len(CORE_LEADS)}


def load_gauge(rd, triplet):
    """{day: new water} from the running total: the gauge's day ends about 1 am MST the next morning."""
    with (rd / "backtest" / "obs" / "snotel_daily.csv").open(newline="") as fh:
        tot = {dt.date.fromisoformat(r["date"]): float(r["prec"]) for r in csv.DictReader(fh)
               if r["triplet"] == triplet and r["prec"] != ""}
    return {d: tot[d] - tot[d - D1] for d in tot if d - D1 in tot}


def paired_index(claim_rows, other, pair):
    """(index, raw, days) of any (fell, called) pair, bands still set by the day's own NBM snowfall. pair(row) -> tuple or None."""
    gs = band_groups(other)
    c, o = ([(group_of(r["n"], gs), *p) for r in rs for p in [pair(r)] if p] for rs in (claim_rows, other))
    tot = [[math.fsum(x[1] for x in o if x[0] == i), math.fsum(x[2] for x in o if x[0] == i)] for i in range(len(gs))]
    k = _rates(tot)
    fell, called = math.fsum(x[1] for x in c), math.fsum(x[2] for x in c)
    return fell / math.fsum(x[2] * k[x[0]] for x in c), fell / called, len(c)


def storm_total_index(rows, claim_rows):
    """(index, raw of claim storms, raw of the rest, claim storms, other storms), whole storms, banded by the storm's call."""
    tot, has = collections.defaultdict(lambda: [0.0, 0.0]), {r["storm"] for r in claim_rows}
    for r in rows:
        tot[r["storm"]][0] += r["R"]
        tot[r["storm"]][1] += r["n"]
    c, o = [v for s, v in tot.items() if s in has], [v for s, v in tot.items() if s not in has]
    k = _rates([[sum(v[i] for v in o if lo <= v[1] < hi) for i in (0, 1)] for lo, hi in STORM_BANDS])
    fell = sum(v[0] for v in c)
    return (fell / sum(v[1] * k[group_of(v[1], STORM_BANDS)] for v in c), fell / sum(v[1] for v in c),
            sum(v[0] for v in o) / sum(v[1] for v in o), len(c), len(o))


def nearest_index(claim_rows, other, k=NEAREST):
    """The index with no bands: each claim day against the k other-flow days whose call was nearest its own (in ratio)."""
    e = 0.0
    for r in claim_rows:
        near = sorted(other, key=lambda x: abs(math.log(x["n"] / r["n"])))[:k]
        e += r["n"] * sum(x["R"] for x in near) / sum(x["n"] for x in near)
    return sum(r["R"] for r in claim_rows) / e


def without_storms(rs, drop):
    return [r for r in rs if r["storm"] not in drop]


def case_storms(rows, windows):
    """Storms with a report day (the day the snow fell) inside a case window."""
    w = [tuple(dt.date.fromisoformat(x) for x in p) for p in windows]
    return {r["storm"] for r in rows if any(a <= r["day"] - D1 <= b for a, b in w)}


def stress_lines(rd, rows, n=BOOT_N):
    alta = bs.load_alta(rd / "backtest")
    asnow = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in SEASONS])
    water = load_core_cln(rd)
    use = [r for r in rows if r["site"] == "CLN" and r["season"] in MAIN and r["R"] is not None and r["wind"]]
    c, o = split(rows, "A1", MAIN)
    cold = [r for r in o if r["wind"]["t"] <= COLD_C]
    warm = [r for r in use if in_dir(r["wind"]["wd"], CLAIMS["A1"]["dir"]) and r["wind"]["t"] > COLD_C]

    def called(m):
        v = ff.n_value(asnow, "CLN", m - D1, 1, CLOCK["CLN"])[0]
        return v["n_in"] if v and v["n_exact"] else None

    def days(offsets):
        def pair(r):
            fell = [alta.get(r["day"] + (k - 1) * D1, (None,))[0] for k in offsets]
            call = [called(r["day"] + k * D1) for k in offsets]
            return None if None in fell + call else (sum(fell), sum(call))
        return pair

    def raw(rs):
        return sum(r["R"] for r in rs) / sum(r["n"] for r in rs)

    def cut(name, a, b):
        return (f"| {name} | {len(a)} / {n_storms(a)} | {index(a, b):.2f} | {quantile(boot_index(a, b, n), TAIL_PASS):.2f} | "
                f"{raw(a):.2f} |")

    out = ["# A1 under stress: descriptions, not tests", "",
           "Written after A1's result was known. Nothing here can change or strengthen it. Alta (Collins), 2022-23 to 2025-26; "
           "index and bands as in flow-claims.md; `pipeline/flow_claims.py stress`.", "",
           "## Is the snow only on the wrong day?", "", "| NBM's calls and reports summed over | index | claim: fell per inch called | other flow |",
           "|---|---|---|---|"]
    for name, k in (("the claim's day", (0,)), ("the day before alone", (-1,)), ("the day after alone", (1,)),
                    ("the day and the day before", (-1, 0)), ("the day and both neighbours", (-1, 0, 1))):
        i, a, _ = paired_index(c, o, days(k))
        out.append(f"| {name} | {i:.2f} | {a:.2f} | {paired_index(o, o, days(k))[1]:.2f} |")
    i, a, b, nc, no = storm_total_index(use, c)
    out += [f"| whole storms, {nc} with a claim day against {no} without | {i:.2f} | {a:.2f} | {b:.2f} |", "",
            "## Water or fluff?", "", "| days | snow: fell per inch called, index | " +
            " | ".join(f"water, {g}: fell per inch called, index" for g in ("stake", *GAUGES)) + " | snow to water: fell | NBM's |",
            "|---|---|---|---|---|---|---|"]
    gauges = {"stake": {d: v[1] for d, v in alta.items()}, **{g: load_gauge(rd, t) for g, t in GAUGES.items()}}
    for name, rs in (("cold northwest (the claim)", c), ("northwest, warmer than -10 C", warm), ("other flow, -10 C or colder", cold),
                     ("other flow, all", o)):
        cells = []
        for g in gauges.values():
            def pair(r):
                p = (g.get(r["day"] - D1), water.get(r["day"]))
                return None if None in p else p
            i, a, _ = paired_index(rs, o, pair)
            cells.append(f"{a:.2f}, {i:.2f}")
        w = [r for r in rs if r["day"] in water]
        out.append(f"| {name}, {len(rs)} days | {raw(rs):.2f}, {index(rs, o):.2f} | {' | '.join(cells)} | "
                   f"{sum(r['R'] for r in w) / sum(alta[r['day'] - D1][1] for r in w):.1f} | "
                   f"{sum(r['n'] for r in w) / sum(water[r['day']] for r in w):.1f} |")
    out += ["", "## Does one storm or winter carry it?", "", "| left out | claim days / storms | index | pass limit | fell per inch called |",
            "|---|---|---|---|---|", cut("nothing", c, o)]
    ks = sorted({r["storm"] for r in c})
    big = max(ks, key=lambda s: sum(r["R"] for r in c if r["storm"] == s))
    out.append(cut("the storm with the most claim snow", without_storms(c, {big}), without_storms(o, {big})))
    out += [cut(bs.season_label(y)[:7], *([r for r in rs if r["season"] != y] for rs in (c, o))) for y in MAIN]
    drop = case_storms(use, CARD_CASES)
    out.append(cut("storms of the cases on the playbook's card", without_storms(c, drop), without_storms(o, drop)))
    one = [index(without_storms(c, {s}), without_storms(o, {s})) for s in ks]
    out += ["", f"Any one storm left out: {min(one):.2f} to {max(one):.2f}.", "", "## Simpler explanations", "",
            "| NBM call | claim days / storms | claim: fell per inch called | index |", "|---|---|---|---|"]
    for lo, hi in BANDS:
        x = [r for r in c if lo <= r["n"] < hi]
        label = f'{lo:g}"+' if hi == math.inf else f'{lo:g}" to {hi:g}"'
        out.append(f"| {label} | {len(x)} / {n_storms(x)} | {raw(x):.2f} | {index(x, o):.2f} |")
    out += ["", f"- Size of call, no bands: against the {NEAREST} other-flow days with the nearest call, index {nearest_index(c, o):.2f}."]
    for name, tail in (("was larger (the storm's tail)", True), ("was not larger", False)):
        a, b = ([r for r in rs if ((called(r["day"] - D1) or 0) > r["n"]) == tail] for rs in (c, o))
        out.append(f"- Days when NBM's call for the day before {name}: index {index(a, b):.2f}, {len(a)} claim days against {len(b)}.")
    for y in MAIN:
        a, b = split(rows, "A1", (y,))
        k = [r for r in b if r["wind"]["t"] <= COLD_C]
        out.append(f"- {bs.season_label(y)[:7]}, that winter's own rates: claim {index(a, b):.2f} ({len(a)} days); cold days in other "
                   f"flows {index(k, b):.2f} ({len(k)} days).")
    return out + [f"- Days NBM was too low: {sum(r['R'] > r['n'] for r in c)} of {len(c)} on the claim's days, "
                  f"{sum(r['R'] > r['n'] for r in o)} of {len(o)} in other flows."]


# ---------------------------------------------------------------- the forecast-wind log (PLAN section 12, same name)
LOG_FROM, LOG_COUNTS = dt.date(2026, 12, 12), dt.date(2026, 12, 23)   # first row; first row that counts
LOG_MAX_AGE = dt.timedelta(hours=24)          # a run older than this at the cutoff is not used
LOG_WEIGHTS = (0.5, 1, 1, 1, 0.5)             # the 12, 18, 00, 06 and 12Z steps
LOG_ENS = "ecmwf_ifs025_ensemble"
NEAR_DEG, NEAR_C = 5, 1


def load_saved(runs, lane):
    """[{run, saved, site}] of a lane's files: run start, when Alta's numbers were in hand, Alta's block. No run time: left out."""
    out = []
    for f in sorted((runs / "runs" / lane).glob("*.json")):
        j = json.loads(f.read_text())
        if j.get("run"):
            run = dt.datetime.fromisoformat(j["run"]) if lane == "nbm" else dt.datetime.strptime(j["run"] + "+0000", "%Y%m%d%H%z")
            out.append({"run": run, "saved": dt.datetime.fromisoformat(j.get("patched") or j["fetched"]),
                        "site": j["sites"].get(CLAIMS["A1"]["site"]) or {}})
    if not out:
        raise SystemExit(f"refused: no saved runs in {runs / 'runs' / lane}")
    return out


def newest_by(files, cutoff):
    """(file, None): the newest run fetched by the cutoff; or (None, why not)."""
    f = max((f for f in files if f["saved"] <= cutoff), key=lambda f: (f["run"], f["saved"]), default=None)
    if f is None:
        return None, "none saved by the cutoff"
    if cutoff - f["run"] > LOG_MAX_AGE:
        return None, f"newest run {f['run']:%b %d %H}Z, over 24 h old"
    return f, None


def forecast_flow(steps, m):
    """{"wd", "t"} over 12Z to 12Z, the end steps at half weight, or None when any of the five is missing."""
    by, x, y, t = {s["valid"]: s for s in steps}, 0.0, 0.0, 0.0
    for i, w in enumerate(LOG_WEIGHTS):
        at = dt.datetime(m.year, m.month, m.day, 12) - D1 + i * dt.timedelta(hours=6)
        s = by.get(f"{at:%Y-%m-%dT%H:%MZ}") or {}
        if s.get("dir") is None or not s.get("wind") or not s.get("temp"):
            return None
        x += w * s["wind"][1] * math.sin(math.radians(s["dir"]))
        y += w * s["wind"][1] * math.cos(math.radians(s["dir"]))
        t += w * s["temp"][1]
    # rounded so that a mean on a boundary is on it, not a hair off in floating point
    return {"wd": round(math.degrees(math.atan2(x, y)), 3) % 360, "t": round(t / sum(LOG_WEIGHTS), 3)}


def flag_of(n, flow):
    """(flagged, near the line); (None, False) when it cannot be said."""
    if n is not None and n < CUT_IN:
        return False, False
    if n is None or flow is None:
        return None, False
    def hit(d, t):
        return cell("A1", {"wd": (flow["wd"] + d) % 360, "t": flow["t"] + t}) == "claim"
    return hit(0, 0), any(hit(d, t) != hit(0, 0) for d in (-NEAR_DEG, 0, NEAR_DEG) for t in (-NEAR_C, 0, NEAR_C))


def log_rows(runs):
    nbm, ens = load_saved(runs, "nbm"), load_saved(runs, LOG_ENS)
    last, out = max(f["saved"] for f in nbm + ens), []
    for m in mornings(LOG_FROM.year):
        cutoff = rp.report_end_utc(CLOCK[CLAIMS["A1"]["site"]], m - D1)
        if m < LOG_FROM or cutoff >= last:
            continue
        (a, why_n), (b, why_f) = newest_by(nbm, cutoff), newest_by(ens, cutoff)
        n = next((x["snow_in"] for x in a["site"].get("days", []) if x["morning"] == m.isoformat()), None) if a else None
        flow = forecast_flow(b["site"].get("steps", []), m) if b else None
        out.append({"day": m, "n": n, "flow": flow, "flag": flag_of(n, flow), "counts": m >= LOG_COUNTS,
                    "nbm": why_n or f"{a['run']:%b %d %H}Z" + ("" if n is not None else ", no snow for this morning"),
                    "ens": why_f or f"{b['run']:%b %d %H}Z" + ("" if flow else ", a step is missing")})
    return out


def log_lines(rows):
    c = CLAIMS["A1"]
    out = ["# Alta: forecast wind beside NBM's call (generated)", "",
           "What was in hand at 4:00 am MST the day before each report morning. What fell is never read here. Rules: `research/PLAN.md` "
           "section 12, \"Forecast-wind log\". NBM's snow is for the 24 h to 6 am Mountain; the wind and temperature are ECMWF's ensemble at "
           "700 mb, 5 am to 5 am MST; the stake's day is 4 am to 4 am MST.",
           f'Flag: NBM {CUT_IN:g}"+, {c["dir"][0]} to {c["dir"][1]} deg, {c["t_max"]:g} C or colder. Near the line: up to {NEAR_DEG} deg and '
           f"{NEAR_C} C would change it.", "",
           "| Report morning | NBM's call | NBM run | Wind from | Temp | ECMWF run | Flag | |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        f, (hit, near) = r["flow"], r["flag"]
        out.append(f"| {r['day']:%b %d %Y} | " + (f'{r["n"]:.1f}"' if r["n"] is not None else "blank") + f" | {r['nbm']} | "
                   + (f"{f['wd']:.1f} deg | {f['t']:.2f} C" if f else "blank | blank") + f" | {r['ens']} | "
                   + ("can't say" if hit is None else ("yes" if hit else "no") + (", near the line" if near else ""))
                   + f" | {'counts' if r['counts'] else 'before the log'} |")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Four flow-pattern claims (research/PLAN.md section 12)")
    ap.add_argument("mode", choices=("counts", "score", "stress", "log"))
    ap.add_argument("data_dir", type=pathlib.Path)
    ap.add_argument("out_dir", type=pathlib.Path, nargs="?")
    ap.add_argument("--private", type=pathlib.Path, default=HERE.parent / "private")
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--claim", choices=(SB,), help="Steamboat's test (section 19) instead of section 12's four; counts and score only")
    a = ap.parse_args(argv)
    if a.claim and a.mode not in ("counts", "score"):
        ap.error("--claim goes with counts or score")
    if a.mode == "log":
        text = "\n".join(log_lines(log_rows(a.data_dir))) + "\n"
        if a.out_dir:   # for this mode a file, not a folder
            a.out_dir.write_text(text, encoding="utf-8")
        print(text)
        return
    missing = wind_files_missing(a.data_dir, (SB_SITE,), MAIN) if a.claim else wind_files_missing(a.data_dir)
    loader = load_sb if a.claim else load
    if a.mode == "counts":
        print("\n".join((sb_counts_lines if a.claim else counts_lines)(loader(a.data_dir, a.private, amounts=False), missing)))
        return
    if not a.reviewed:
        raise SystemExit(f"refused: {a.mode} needs --reviewed, passed only after the design and this code are reviewed")
    if missing:
        raise SystemExit(f"refused: 700 mb wind missing or short: {', '.join(missing)}")
    if a.out_dir is None:
        raise SystemExit(f"refused: {a.mode} needs an output folder")
    rows = loader(a.data_dir, a.private, amounts=True)
    text = "\n".join(stress_lines(a.data_dir, rows) if a.mode == "stress" else (sb_lines if a.claim else score_lines)(rows)) + "\n"
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / ("stress.md" if a.mode == "stress" else "steamboat-nw.md" if a.claim else "flow-claims.md")).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
