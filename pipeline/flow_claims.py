#!/usr/bin/env python3
"""Four flow-pattern claims: in a given 700 mb flow, does NBM miss the snow by more than it does in other flows?
Design, outcomes and limits: research/PLAN.md section 12 (fixed before any result). Standard library only.

Usage:
    flow_claims.py counts <data_dir> [--private DIR]              days and storms per cell; no snow amount, ratio or error
    flow_claims.py score  <data_dir> <out_dir> --reviewed [--private DIR]   writes flow-claims.md

`score` refuses without --reviewed (design before results) and while a 700 mb wind file is missing or short. Both read whether
a report exists; only `score` reads its amount.

<data_dir> is a checkout of research-data: blend/asnow, blend/asnow1h/12z, backtest/l0_700, backtest/obs,
rendezvous-bowl/rb_daily.csv. DIR (default: private/ in this repo) holds resort_daily_snow.csv, read for Winter Park.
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
import datetime as dt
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


def build_rows(n_of, wind_of, report_of, seasons=SEASONS):
    """Rows with N >= CUT_IN. n_of, wind_of, report_of: f(site, morning) -> value or None. "R" is None without a report."""
    rows = [{"site": s, "day": d, "season": y, "n": n_of(s, d)} for s in CLOCK for y in seasons for d in mornings(y)]
    rows = [r for r in rows if r["n"] is not None]
    assign_storms(rows)
    rows = [r for r in rows if r["storm"]]
    for r in rows:
        r["wind"], r["R"] = wind_of(r["site"], r["day"]), report_of(r["site"], r["day"])
    return rows


def wind_files_missing(rd):
    """Wind files `score` needs that are missing or short. Not Winter Park's 2021-22: its NBM starts in 2022-23."""
    out = []
    for s in CLOCK:
        for y in SEASONS:
            if s in POINT or (s, y) == ("CABTP", 2021):
                continue
            f = rd / "backtest" / "l0_700" / f"{s}_{y}.csv"
            full, want = bf.l0_hours(f, y)
            if full < bf.L0_MIN_SHARE * want:
                out.append(f"{f.name} ({full} of {want} hours)" if f.exists() else f.name)
    return out


def load(rd, private, amounts):
    """Rows from the data branch. amounts=False replaces every report by True: a count can never see an amount."""
    asnow = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in SEASONS])
    store = hs.same_load(rd, {WP_POINT})
    if not asnow or store is None:
        raise SystemExit(f"refused: blend/asnow or blend/asnow1h/12z is missing under {rd}")
    wind = {s: bs.load_l0(rd / "backtest", POINT.get(s, s)) for s in CLOCK}
    alta = bs.load_alta(rd / "backtest")
    bowl = bs.load_rb(rd / "rendezvous-bowl" / "rb_daily.csv")
    f = pathlib.Path(private) / "resort_daily_snow.csv"
    if not f.exists():
        raise SystemExit(f"refused: the private resort record is not staged at {f} (CLAUDE.md, 'Private data')")
    resort = rp.read_resort([str(f)])

    def n_of(site, m):
        if site == "CABTP":
            return hs.same_value(store, WP_POINT, rp.report_end_utc(CLOCK[site], m), "W1")[0]
        v = ff.n_value(asnow, POINT.get(site, site), m - D1, 1, CLOCK[site])[0]
        return v["n_in"] if v and v["n_exact"] else None

    def report_of(site, m):
        v = {"CLN": lambda: alta.get(m - D1, (None,))[0], "JHRV": lambda: bowl.get(m),
             "CABTP": lambda: resort.get((WP_RESORT, m))}[POINT.get(site, site)]()
        return v if amounts or v is None else True

    return build_rows(n_of, lambda s, m: bs.summarize_700(wind[s], report_hours(s, m)), report_of)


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
        for cl, c in CLAIMS.items():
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
    for cl, c in CLAIMS.items():
        rs = [r for r in rows if r["site"] == c["site"]]
        out.append(f"- {cl}: {sum(cell(cl, r['wind']) == 'left out' for r in rs)} left out by direction or temperature, "
                   f"{sum(r['wind'] is None for r in rs)} without wind, {sum(r['R'] is None for r in rs)} without a report.")
    if not missing:
        out += ["", "## Thin?", ""] + [f"- {cl}: {'; '.join(thin_reasons(rows, cl)) or 'enough storms: scored'}." for cl in CLAIMS]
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
    for cl, c in CLAIMS.items():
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


def score_lines(rows, n=BOOT_N):
    res = [evaluate(rows, cl, n) for cl in CLAIMS]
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
        gs = band_groups(o)
        k = rates(o, gs)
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
                "", "| NBM call | claim days | mean call | other days | mean call | other: fell per inch called |",
                "|---|---|---|---|---|---|"]
        for (lo, hi), kk in zip(gs, k):
            a, b = ([x["n"] for x in rs if lo <= x["n"] < hi] for rs in (c, o))
            mean = lambda v: f"{sum(v) / len(v):.1f}" if v else "-"   # noqa: E731
            out.append(f'| {lo:g}"{"+" if hi == math.inf else f" to {hi:g}" + chr(34)} | {len(a)} | {mean(a)} | {len(b)} | {mean(b)} | {kk:.2f} |')
        out.append("")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Four flow-pattern claims (research/PLAN.md section 12)")
    ap.add_argument("mode", choices=("counts", "score"))
    ap.add_argument("data_dir", type=pathlib.Path)
    ap.add_argument("out_dir", type=pathlib.Path, nargs="?")
    ap.add_argument("--private", type=pathlib.Path, default=HERE.parent / "private")
    ap.add_argument("--reviewed", action="store_true")
    a = ap.parse_args(argv)
    missing = wind_files_missing(a.data_dir)
    if a.mode == "counts":
        print("\n".join(counts_lines(load(a.data_dir, a.private, amounts=False), missing)))
        return
    if not a.reviewed:
        raise SystemExit("refused: score needs --reviewed, passed only after the design and this code are reviewed")
    if missing:
        raise SystemExit(f"refused: 700 mb wind missing or short: {', '.join(missing)}")
    if a.out_dir is None:
        raise SystemExit("refused: score needs an output folder")
    text = "\n".join(score_lines(load(a.data_dir, a.private, amounts=True))) + "\n"
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / "flow-claims.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
