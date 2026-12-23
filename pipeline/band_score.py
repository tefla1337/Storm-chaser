"""Grade the brief's likely band and threshold odds (playbook/method.md §4) on forecast rows already logged.

Usage: python pipeline/band_score.py --main MAIN --rd RD --resort private/resort_daily_snow.csv
           --resort private/resort_daily_snow_wy_ut.csv --out SUMMARY.md
       python pipeline/band_score.py --brief LO ML HI         (the brief's band and odds text for one amount)
       python pipeline/band_score.py --range ML FIRST        (where to start the range of a most likely ML inches whose
                                                               first report morning is FIRST days after today)
       python pipeline/band_score.py --issued YYYY-MM-DD      (one line per `system` or `system-day` row issued that
                                                               day with a snow range, the second marked "single
                                                               morning"; the daily scan pastes these, SCAN.md Write)
MAIN = this repo; RD = a checkout of the replay-data branch (replay/, batch2/). The summary holds aggregates only;
no row's reported amount is written anywhere (the resort record is private, CLAUDE.md).

Definitions and reading rules: research/backtest.md, "Likely band and odds, graded on rows already logged",
committed (acb2778) before this script or any result. In short:
- Pools never pooled: live (one pool per edition: score_forecasts.py header, "Evening edition"; `live/forecasts.csv`, source system, ranged rows, verified reports at the primary
  resort), batch 1 (main set only; surprise counted beside) and batch 2 (all 60).
- A same-day revision (score_forecasts.py header, "Same-day revisions") is not a second live row: the first is graded.
- The shape applies only when 0 < lo < ml < hi; other rows are "n/a" by reason and never graded.
- Band = ml * (end / ml) ** 0.53, rounded half up; a hit is band low <= report <= band high.
- Lines 6/12/18 (+24 when hi >= 24), dropped under ml / 2 or over 1.5 * hi; chance = 1 - Phi(z) by side, rounded
  to 5%, held to 5-95%; a line verifies at report >= line.
- Unit: the replay (batches); site + report window (live). 90% intervals: 10,000 unit resamples, seed 20261221.
- Under 20 rows: counts only. A label needs 30+ rows from 10+ units; otherwise a share with no label. Rows are
  forecast rows (an odds cell counts the rows that contribute a line, not the lines).
- Brier reference: each line's own observed share in the pool, weighted by its line count in a mixed cell.
"""
import argparse
import csv
import datetime as dt
import math
import pathlib
import random
import sys
from statistics import NormalDist

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

EXP = 0.53
Z90 = 1.28
LINES = (6.0, 12.0, 18.0)
LINE24 = 24.0
SEED = 20261221
BOOT_N = 10000
TAIL = 0.05
THIN, LABEL_ROWS, LABEL_UNITS = 20, 30, 10
BINS = (("5-20%", 0.05, 0.20), ("25-45%", 0.25, 0.45), ("50%", 0.50, 0.50), ("55-75%", 0.55, 0.75),
        ("80-95%", 0.80, 0.95))
PHI = NormalDist().cdf


# Starting shares of the most likely, (low, high) at 9" and at 18" (the medians of the test's two sizes, 0.7" and 1.4" of water at
# about 13:1), by days to the first report morning. playbook/model-trust.md, "Ranges widen with distance".
START = {(4, 6): ((0.33, 2.2), (0.43, 1.7)), (7, 9): ((0.15, 2.6), (0.34, 2.0))}
START_MIN = 6


def start_shares(ml, first):
    """(low, high) as shares of the most likely, or None where the rule says nothing. Between 9" and 18" on a log scale; held outside."""
    pair = next((v for (a, b), v in START.items() if a <= first <= b), None)
    if pair is None or ml < START_MIN:
        return None
    t = min(max(math.log(ml / 9) / math.log(2), 0), 1)
    return tuple(p + t * (q - p) for p, q in zip(*pair))


def range_text(ml, first):
    s = start_shares(ml, first)
    if s is None:
        why = "the most likely is under 6\"" if ml < START_MIN else "only first report mornings 4 to 9 days out are covered"
        return f"no starting range ({why}): set it by judgment"
    return f"start at {half_up(ml * s[0])}\u2013{half_up(ml * s[1])}\", most likely {ml:g}\""


def half_up(x):
    return math.floor(x + 0.5)


def na_reason(lo, ml, hi):
    """None when the shape applies (0 < lo < ml < hi), else why not."""
    if None in (lo, ml, hi):
        return "a missing number"
    if ml <= 0:
        return "most likely 0"
    if lo <= 0:
        return "low 0"
    if not lo < ml < hi:
        return "a tie or out of order"
    return None


def band(lo, ml, hi):
    return half_up(ml * (lo / ml) ** EXP), half_up(ml * (hi / ml) ** EXP)


def chance(t, lo, ml, hi):
    """§4's stated chance of reaching t inches, rounded to 5% and held to 5-95%."""
    if t >= ml:
        z = math.log(t / ml) / (math.log(hi / ml) / Z90)
    else:
        z = math.log(t / ml) / (math.log(ml / lo) / Z90)
    p = 1 - PHI(z)
    return min(0.95, max(0.05, half_up(p * 20) / 20))


def lines(lo, ml, hi):
    """[(line, stated chance)] as the brief shows them."""
    ts = list(LINES) + ([LINE24] if hi >= LINE24 else [])
    return [(t, chance(t, lo, ml, hi)) for t in ts if not (t < ml / 2 or t > 1.5 * hi)]


# ------------------------------------------------------------------ grading
def grade_rows(rows):
    """rows: dicts with unit, lo, ml, hi, obs (None = not graded). Returns per-row records for graded shape rows,
    plus counts of everything else."""
    out = {"rows": len(rows), "not_graded": 0, "na": {}, "na_6in": 0, "na_graded": 0, "graded": []}
    for r in rows:
        why = na_reason(r["lo"], r["ml"], r["hi"])
        if r["obs"] is None:
            out["not_graded"] += 1
            continue
        if why:
            out["na"][why] = out["na"].get(why, 0) + 1
            out["na_graded"] += 1
            out["na_6in"] += r["obs"] >= 6
            continue
        blo, bhi = band(r["lo"], r["ml"], r["hi"])
        o = r["obs"]
        out["graded"].append({"unit": r["unit"], "keep": r.get("keep", True),
                              "pos": "below" if o < blo else "above" if o > bhi else "inside",
                              "lines": [(t, p, o >= t) for t, p in lines(r["lo"], r["ml"], r["hi"])]})
    return out


def boot(units, stat, seed=SEED, n=BOOT_N):
    """90% interval of stat(list of unit groups) over unit resamples; None with fewer than 2 units."""
    ks = sorted(units)
    if len(ks) < 2:
        return None
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        v = stat([units[k] for k in (rng.choice(ks) for _ in ks)])
        if v is not None:
            vals.append(v)
    vals.sort()
    if not vals:
        return None
    pick = lambda q: vals[min(len(vals) - 1, max(0, math.ceil(q * len(vals)) - 1))]
    return pick(TAIL), pick(1 - TAIL)


def size(n, units):
    if n < THIN:
        return "counts"
    return "label" if n >= LABEL_ROWS and units >= LABEL_UNITS else "share"


def band_cell(g):
    by = {}
    for x in g:
        by.setdefault(x["unit"], []).append(x["pos"] == "inside")
    n = len(g)
    c = {"n": n, "units": len(by), "inside": sum(x["pos"] == "inside" for x in g),
         "below": sum(x["pos"] == "below" for x in g), "above": sum(x["pos"] == "above" for x in g),
         "size": size(n, len(by)), "ci": None, "label": ""}
    if c["size"] != "counts":
        c["ci"] = boot(by, lambda gs: sum(map(sum, gs)) / sum(map(len, gs)))
    if c["size"] == "label" and c["ci"]:
        c["label"] = "too narrow" if c["ci"][1] < 0.5 else "too wide" if c["ci"][0] > 0.5 else "consistent with 50%"
    return c


def odds_cell(items):
    """items: [(unit, row, line, stated, verified)]. The minimums count forecast rows, not lines; the Brier
    reference is each line's own observed share, so a mixed-line cell weights each line by its line count."""
    by, rows, per_t = {}, set(), {}
    for u, r, t, p, v in items:
        by.setdefault(u, []).append((p, v))
        rows.add(r)
        per_t.setdefault(t, []).append(v)
    n = len(items)
    c = {"n": n, "rows": len(rows), "units": len(by), "size": size(len(rows), len(by)), "ci": None, "label": "",
         "reached": sum(v for *_, v in items)}
    if n:
        c["stated"] = sum(p for _, _, _, p, _ in items) / n
        c["observed"] = c["reached"] / n
        c["diff"] = c["observed"] - c["stated"]
        base = {t: sum(vs) / len(vs) for t, vs in per_t.items()}
        c["brier"] = sum((p - v) ** 2 for _, _, _, p, v in items) / n
        c["brier_ref"] = sum((base[t] - v) ** 2 for _, _, t, _, v in items) / n
    if c["size"] != "counts":
        c["ci"] = boot(by, lambda gs: sum(v - p for g_ in gs for p, v in g_) / sum(map(len, gs)))
    if c["size"] == "label" and c["ci"]:
        c["label"] = "overstated" if c["ci"][1] < 0 else "understated" if c["ci"][0] > 0 else "consistent"
    return c


def odds_items(g, pick=lambda t: True):
    return [(x["unit"], i, t, p, v) for i, x in enumerate(g) for t, p, v in x["lines"] if pick(t)]


def bins_table(items):
    out = []
    for name, a, b in BINS:
        xs = [(p, v) for _, _, _, p, v in items if a - 1e-9 <= p <= b + 1e-9]
        out.append((name, len(xs), sum(v for _, v in xs)))
    return out


# ------------------------------------------------------------------ the brief's text (SCAN.md Write)
def inch(x):
    return f"{x:g}"


def brief_text(lo, ml, hi):
    """The band and odds as the brief writes them, from band() and lines() only (no rule of its own)."""
    why = na_reason(lo, ml, hi)
    if why:
        return f"band and odds n/a ({why})."
    blo, bhi = band(lo, ml, hi)
    odds = ", ".join(f'{t:.0f}"+ {round(100 * p)}%' for t, p in lines(lo, ml, hi))
    return f'likely {blo}–{bhi}". Odds (est.): {odds or "no line in reach"}.'


def window_label(first, last):
    """'Tue', or 'Tue + Wed combined' for a multi-morning window (method.md §4, "Say the window")."""
    days = [(first + dt.timedelta(n)).strftime("%a") for n in range((last - first).days + 1)]
    return days[0] if len(days) == 1 else " + ".join(days) + " combined"


def system_ranged(rows, sources=("system",)):
    """`system` rows with a snow range: the rows the grader grades and the picture draws. Never `system-day` by default:
    that morning is already inside a `system` window (score_forecasts.py header, "Single-morning calls")."""
    return [r for r in rows if (r.get("source") or "").strip() in sources and (r.get("snow_lo") or "").strip()
            and (r.get("snow_hi") or "").strip()]


def read_forecasts(main):
    """The log's rows. A late forecast's go once that same day's evening has logged its own: the picture, the --issued lines and the app
    then show one write-up a day (score_forecasts.py header, "Late forecast"; its own scoring reads the file itself)."""
    import score_forecasts as sf
    with (pathlib.Path(main) / "live" / "forecasts.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(line for line in fh if line.strip() and not line.startswith("#")))
    done = {(r.get("issued") or "").strip() for r in rows if sf.run_of(r) in sf.EVENING_RUNS}
    return [r for r in rows if not (sf.is_missed(r) and (r.get("issued") or "").strip() in done)]


def issued_lines(rows, issued, primary):
    """One line per `system` or `system-day` row with a snow range issued that day: site, report mornings, range, band, odds."""
    import score_forecasts as sf
    out = []
    today = system_ranged((r for r in rows if (r.get("issued") or "").strip() == issued), ("system", sf.DAY_SOURCE))
    revs = sf.same_day_revisions(today)
    last_of = {first: i for i, first in revs.items()}   # each revised call's first row -> its last row
    for i, r in enumerate(today):
        site = r["site"].strip()
        first, last, _ = sf.snow_window(r)
        lo, ml, hi = sf.num(r["snow_lo"]), sf.num(r["snow_ml"]), sf.num(r["snow_hi"])
        rng = f'{inch(lo)}–{inch(hi)}", most likely {inch(ml)}"' if None not in (lo, ml, hi) else "range incomplete"
        name = f"{site} ({primary[site]})" if site in primary else site
        cur = last_of.get(revs.get(i, i))   # None: this call was not revised
        mark = ("" if cur is None else " [current number: revised today, replaces the earlier line for this window]"
                if i == cur else " [replaced later today: don't use]")
        name += ", single morning" if sf.is_day(r) else ""
        out.append(f"{name}, {window_label(first, last)} (reports {first}..{last}): {rng}, "
                   f"{brief_text(lo, ml, hi)}{mark}")
    return out


# ------------------------------------------------------------------ loaders
def load_live(main, evening=False):
    """One edition's live rows, never both (score_forecasts.py header, "Evening edition")."""
    import score_forecasts as sf
    main = pathlib.Path(main)
    primary, _, _ = sf.load_resorts(main)
    reported = sf.load_reported(main)
    out = []
    rows = [r for r in sf.split_editions(read_forecasts(main), main)[0] if sf.evening_era(r.get("issued")) == evening]
    revs = sf.same_day_revisions(rows)
    for r in system_ranged(r for i, r in enumerate(rows) if i not in revs):
        first, last, _ = sf.snow_window(r)
        resort = primary.get(r["site"].strip())
        obs = None
        if resort:
            tot, _, prov, why = sf.snow_obs(resort, reported, first, last)
            obs = tot if why is None and sf.verified_report(prov) else None
        out.append({"unit": (r["site"].strip(), first, last), "lo": sf.num(r["snow_lo"]), "ml": sf.num(r["snow_ml"]),
                    "hi": sf.num(r["snow_hi"]), "obs": obs,
                    # read by formula_fit.py diagnose (PLAN §9 pool B): the lead from the issue day
                    "site": r["site"].strip(), "lead": (first - sf.d(r["issued"])).days,
                    "mornings": (last - first).days + 1})
    return out


def load_replay(rows_csv, picks_csv, resort, keep=None):
    """Replay rows with their report totals from the private record. keep(replay_id) -> bool marks sensitivity rows."""
    import replay as rp
    picks = {p["replay_id"]: p for p in rp.read_picks(picks_csv)}
    out = []
    for r in rp.read_dicts(rows_csv):
        rid = r["replay_id"]
        if rid.startswith("#") or rid not in picks:
            continue
        p = picks[rid]
        a, b = rp.resolve_day(r["snow_from"], p["day"]), rp.resolve_day(r["snow_to"], p["day"])
        obs = [resort.get((rp.RESORT_NAME[r["site"]], a + dt.timedelta(n))) for n in range((b - a).days + 1)]
        out.append({"unit": rid, "set": p["set"], "lo": rp.nnum(r.get("snow_lo")), "ml": rp.nnum(r.get("snow_ml")),
                    "hi": rp.nnum(r.get("snow_hi")), "obs": None if None in obs else sum(obs),
                    "keep": keep(rid) if keep else True,
                    # read by formula_fit.py diagnose (PLAN §9 pool C)
                    "site": r["site"], "lead": (a - p["day"]).days, "mornings": (b - a).days + 1})
    return out


def batch1_unrecognised(leak_dir):
    out = set()
    for f in sorted(pathlib.Path(leak_dir).glob("R*.csv")):
        with f.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if (r.get("recognised") or "").strip().lower() == "no":
                    out.add(r["replay_id"])
    return out


def batch2_keep(rd):
    import replay as rp
    picks = rp.read_picks(str(pathlib.Path(rd) / "batch2" / "picks.csv"))
    leak = rp.read_leak2(rp.read_dicts(str(pathlib.Path(rd) / "batch2" / "leak.csv")), picks)
    ins = {p["replay_id"]: rp.yesno(p["in_sample"]) for p in picks}
    return lambda rid: leak.get(rid, {}).get("recognized") is False and not ins[rid]


# ------------------------------------------------------------------ summary
def pct(x):
    return f"{100 * x:.1f}%"


def ci_txt(ci, signed=False):
    if not ci:
        return ""
    f = (lambda v: f"{100 * v:+.1f}") if signed else (lambda v: f"{100 * v:.1f}")
    return f" [{f(ci[0])}, {f(ci[1])}]"


def band_line(name, c):
    if c["size"] == "counts":
        return f"| {name} | {c['inside']} of {c['n']} ({c['units']} units) | {c['below']} | {c['above']} | counts only |"
    return (f"| {name} | {pct(c['inside'] / c['n'])}{ci_txt(c['ci'])}, n={c['n']} ({c['units']} units) | "
            f"{pct(c['below'] / c['n'])} | {pct(c['above'] / c['n'])} | {c['label'] or 'description, no label'} |")


def odds_line(name, c):
    if not c["n"]:
        return f"| {name} | no lines | | | | |"
    if c["size"] == "counts":
        return (f"| {name} | {c['n']} lines, {c['rows']} rows ({c['units']} units) | | "
                f"{c['reached']} reached | | counts only |")
    return (f"| {name} | {c['n']} lines, {c['rows']} rows ({c['units']} units) | {pct(c['stated'])} | {pct(c['observed'])} | "
            f"{100 * c['diff']:+.1f}{ci_txt(c['ci'], True)} | {c['label'] or 'description, no label'} "
            f"(Brier {c['brier']:.3f} vs {c['brier_ref']:.3f}) |")


def pool_md(title, gr, extra=()):
    g = gr["graded"]
    L = [f"### {title}", "",
         f"Rows {gr['rows']}: not graded (window open, a report missing or not verified) {gr['not_graded']}; "
         f"band and odds n/a {gr['na_graded']} graded rows "
         f"({', '.join(f'{k} {v}' for k, v in sorted(gr['na'].items())) or 'none'}), of which 6\"+ reported "
         f"{gr['na_6in']}; shape graded {len(g)}.", ""]
    L += list(extra)
    L += ["| Band | Inside (90% interval) | Below | Above | Label |", "|---|---|---|---|---|",
          band_line("all", band_cell(g))]
    sens = [x for x in g if x["keep"]]
    if len(sens) != len(g):
        L.append(band_line("sensitivity rows", band_cell(sens)))
    L += ["", "| Odds | Lines | Mean stated | Observed | Observed − stated, points (90%) | Label |",
          "|---|---|---|---|---|---|"]
    for t in LINES + (LINE24,):
        L.append(odds_line(f'{t:.0f}"+', odds_cell(odds_items(g, lambda u, t=t: u == t))))
    allc = odds_cell(odds_items(g))
    L.append(odds_line("all lines", allc))
    if len(sens) != len(g):
        L.append(odds_line("all lines, sensitivity rows", odds_cell(odds_items(sens))))
    L += ["", "By stated chance (all lines; counts): " +
          "; ".join(f"{name}: {v} of {n}" for name, n, v in bins_table(odds_items(g))), ""]
    return L


def summary(live, b1, b1_surprise, b2, evening=None):
    L = ["# Likely band and odds, graded (aggregates only)", "",
         "Definitions: research/backtest.md, \"Likely band and odds, graded on rows already logged\" (acb2778). "
         "Every line is a description. Units: replays (batches), site + report window (live).", ""]
    L += pool_md("Live (source system)", grade_rows(live))
    if evening is not None:
        L += pool_md("Live, evening edition (source system)", grade_rows(evening))
    L += pool_md("Batch 1, main set", grade_rows(b1),
                 extra=[f"Surprise set, beside (outcome-selected, never in a rate): "
                        f"{len(grade_rows(b1_surprise)['graded'])} shape rows graded.", ""])
    L += pool_md("Batch 2", grade_rows(b2))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--main")
    ap.add_argument("--rd")
    ap.add_argument("--resort", action="append")
    ap.add_argument("--out")
    ap.add_argument("--brief", nargs=3, type=float, metavar=("LO", "ML", "HI"))
    ap.add_argument("--range", nargs=2, type=float, metavar=("ML", "FIRST"))
    ap.add_argument("--issued", metavar="YYYY-MM-DD")
    a = ap.parse_args(argv)
    if a.brief:
        print(brief_text(*a.brief))
        return
    if a.range:
        print(range_text(a.range[0], int(a.range[1])))
        return
    if a.issued:
        import score_forecasts as sf
        main_dir = pathlib.Path(a.main or HERE.parent)
        out = issued_lines(read_forecasts(main_dir), a.issued, sf.load_resorts(main_dir)[0])
        print("\n".join(out) if out else f"no system rows with a snow range issued {a.issued}")
        return
    if not (a.main and a.rd and a.resort and a.out):
        ap.error("grading needs --main, --rd, --resort and --out (or use --brief / --issued)")
    import replay as rp
    import score_forecasts as sf
    rd = pathlib.Path(a.rd)
    resort = rp.read_resort(a.resort)
    un1 = batch1_unrecognised(rd / "replay" / "leak")
    b1 = load_replay(str(rd / "replay" / "forecasts.csv"), str(rd / "replay" / "picks.csv"), resort,
                     keep=lambda rid: rid in un1)
    b2 = load_replay(str(rd / "batch2" / "forecasts.csv"), str(rd / "batch2" / "picks.csv"), resort,
                     keep=batch2_keep(rd))
    md = summary(load_live(a.main), [r for r in b1 if r["set"] == "main"], [r for r in b1 if r["set"] == "surprise"], b2,
                 load_live(a.main, True) if sf.EVENING_START else None)
    pathlib.Path(a.out).write_text(md, encoding="utf-8", newline="\n")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
