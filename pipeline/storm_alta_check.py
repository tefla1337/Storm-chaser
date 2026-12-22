#!/usr/bin/env python3
"""Does the estimated daytime snow change the winner? Storm nights at the Alta-Collins stake, scored twice (research/PLAN.md
section 10, "Storm nights", "A check on D at Alta"; a description, never a reading).

  python3 pipeline/storm_alta_check.py DATA OUT --board CLN_1999_2023_complete_v2.csv 20250409_CLN_2023_2024_complete_Wasserstein.csv

DATA is a research-data checkout. The two board files are public (not committed; CC BY-NC): M. L. Wasserstein and W. J.
Steenburgh, Alta-Collins Snow and Liquid Precipitation Equivalent Observations 2000-2023 (doi 10.7278/S50d-nsy5-8bje,
hive.utah.edu/records/280qy-4ee96) and 2023-2024 (hive.utah.edu/records/6hdjr-stw17).

A board row's time is the START of its 12 h, local standard time. The Collins daily row S (11Z S to 11Z S+1) is therefore the 04
row of S plus the 16 row of S, and the 16 row of S (23Z S to 11Z S+1) is the night the 00z runs of S+1 forecast from 00Z on.
Way 1: O_H, O_N and their average, each plus NBM's 18z f06 hour (23Z to 00Z, on the board, in no 00z run), against the 16 row.
Way 2: the storm-nights totals with D against the 24 h row, as hrrr_score.py scores them, on the same nights and blocks.

--all-nights writes alta-nights.md instead: every night of the two winters by way 1 (PLAN section 10, "Measured nights at Alta": the
rules, and Aybars's two-winter exception, which lives in two_winters() here and nowhere else). Not in the plan's words, chosen here:
the storm-night line keeps the existing page's blocks, so its votes and the other nights' do not add up to the all-nights row; the
other nights are all the rest (quiet, unknown, no D or no 24 h report, before Nov 15 or after Apr 15); the interval is the 250th lowest
and 250th highest of the 10,000 draws; the three members share a cell's draws; an even winter is not "the other way"."""
import argparse
import csv
import math
import pathlib
import random
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hrrr_score as hs  # noqa: E402

STAKE = "Alta-Collins (stake) snow"
SEASONS = (2022, 2023)                     # the board ends Apr 2024, the same-time pull starts Nov 2022
CELLS = (("scored", "rule's cell"), ("nearest", "nearest cell"))
NAMES = {"H": "HRRR", "N": "NBM", "X": "average"}
DRAWS, SEED = 10_000, 20261222
OUTCOMES = {
    1: ("Nearer than NBM", "Proposal: that member joins the proposed Alta shadow line."),
    2: ("NBM nearer", "Proposal: Alta's night number leans on NBM."),
    3: ("No winner, but a lean", "Proposal: the proposed Alta shadow line prints that lean beside the member's number."),
    4: ("Neither", "No change."),
}


def load_board(paths):
    """{(ISO date, "04" or "16"): inches} by the row's start; the same row twice with two values stops the run."""
    out = {}
    for p in paths:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rd = csv.reader(f)
            head = next(rd)
            if head[:2] != ["Time (LST)", "12 hr Snow (in.)"]:
                sys.exit(f"{p}: unexpected header {head}")
            for row in rd:
                if not row or not row[0].strip() or row[1].strip() == "":
                    continue
                day, hour = row[0].split()
                key, v = (day, hour.zfill(2)), float(row[1])
                if out.setdefault(key, v) != v:
                    sys.exit(f"{p}: {row[0]} twice with different values")
    return out


def night_rows(rows, board, hour):
    """(rows for way 1, the same nights for way 2). hour(day): inches in the 23Z to 00Z hour, the same for all members."""
    one, two = [], []
    for r in rows:
        b, h = board.get((r["day"].isoformat(), "16")), hour(r["day"])
        if r["season"] in SEASONS and b is not None and h is not None:
            one.append(dict(r, obs=b, H=r["OH"] + h, N=r["ON"] + h, X=r["OX"] + h))
            two.append(r)
    return one, two


def lead(t):
    return "even" if t["va"] == t["vb"] else "a" if t["va"] > t["vb"] else "b"


def lines(storm, board, hour):
    out = ["# Storm nights at the Alta-Collins stake: does the estimated daytime snow change the winner?", "",
           "A description (2022-23 and 2023-24 only; under the three-season rule). Way 1 needs no daytime estimate: the board's own 4 pm "
           "to 4 am snow. Way 2 is the storm-nights test: D plus the overnight number against the 24 h row. Same nights, same blocks. "
           "Board: Wasserstein and Steenburgh, University of Utah (CC BY-NC).", "",
           "| cut | pair | cell | nights | way 1: block votes, nights closer | way 2: block votes, nights closer | same side |", "|---|---|---|---|---|---|---|"]
    errs = ["", "| cut | cell | nights | mean on the 4 am board | overnight forecast: mean, mean error, median miss | mean error of D against the board's day |",
            "|---|---|---|---|---|---|"]
    for lab, cut in hs.STORM_CUTS:
        for cell, clab in (("scored", "rule's cell"), ("nearest", "nearest cell")):
            every = hs.storm_rows(storm["recs"], "storm", {STAKE}, cell)
            bmap = hs.storm_blocks(every)
            one, two = night_rows(hs.storm_cut(every, cut), board, hour)
            for p in hs.NBM_PAIRS:
                t = [hs.stats_on([dict(r, a=r[p[0]], b=r[p[1]]) for r in q], bmap) for q in (one, two)]
                nm = [hs.STORM_SHOW[m][0] for m in p]
                out.append(f"| {lab} | {nm[0]} / {nm[1]} | {clab} | {len(one)} | " + " | ".join(f"{x['va']}/{x['vb']}, {x['a']}/{x['b']}" for x in t)
                           + f" | {'yes' if lead(t[0]) == lead(t[1]) else 'no'} |")
            if len(one) >= hs.STORM_MIN_VALUES:
                mem = "; ".join(f"{n} {statistics.fmean(r[m] for r in one):.1f}, {statistics.fmean(r[m] - r['obs'] for r in one):+.1f}, "
                                f"{statistics.median(abs(r[m] - r['obs']) for r in one):.1f}" for m, n in zip("HNX", ("HRRR", "NBM", "average")))
                # the report less the night on the board is the board's own day; D misses the first hour and has the last
                day = statistics.fmean(r["D"] - (s["obs"] - r2["obs"]) for r, s, r2 in zip(two, two, one))
                errs.append(f"| {lab} | {clab} | {len(one)} | {statistics.fmean(r['obs'] for r in one):.1f} | {mem} | {day:+.1f} |")
            else:
                errs.append(f"| {lab} | {clab} | {len(one)} | – | – | – |")
    return "\n".join(out + errs) + "\n"


# ---------------------------------------------------------------- every measured night (--all-nights)
def hour_23z(store, day):
    """NBM's 18z f06 of `day`, 23Z to 00Z, inches or None."""
    return hs.same_sum(store, hs.STAKE[0], hs.dt.datetime(day.year, day.month, day.day, 18), 5, 6)[0]


def all_nights(T, store, cells, board):
    """({cell: rows}, {cell: {first missing piece: nights}}): each night S, Nov 1 to Apr 30, that holds all four pieces."""
    import blend_archive_fetch as baf
    rows, gone = {c: [] for c in cells}, {c: {} for c in cells}
    for c, cell in cells.items():
        for d in (d for y in SEASONS for d in baf.season_days(hs.season_name(y))):
            end = hs.obs_end("collins", d)
            pieces = {"no 16 row on the board": board.get((d.isoformat(), "16")),
                      "no HRRR overnight number": hs.window_value(T, end, "overnight", hs.STAKE[0], cell, "asnow")[0],
                      "no NBM overnight number": hs.same_value(store, hs.STAKE[0], end, "W3")[0], "no NBM 23Z hour": hour_23z(store, d)}
            why = next((k for k, v in pieces.items() if v is None), None)
            if why:
                gone[c][why] = gone[c].get(why, 0) + 1
                continue
            obs, oh, on, h = pieces.values()
            ox = (oh + on) / 2
            rows[c].append({"site": STAKE, "day": d, "season": hs.bs.season_of(d), "step": None, "obs": obs, "OH": oh, "ON": on, "OX": ox,
                            "H": oh + h, "N": on + h, "X": ox + h})
    return rows, gone


def night_kinds(storm, every, board, hour):
    """{cell: {"storm": (rows, blocks), "other": (rows, blocks)}}: the existing page's nights on its own blocks, and all the rest."""
    out = {}
    for c, rows in every.items():
        srows = hs.storm_rows(storm["recs"], "storm", {STAKE}, c)
        one, by = night_rows(srows, board, hour)[0], {r["day"]: r for r in rows}
        for r in one:
            if r["day"] not in by or any(abs(r[k] - by[r["day"]][k]) > 1e-9 for k in ("obs", "OH", "ON", "H", "N", "X")):
                sys.exit(f"{r['day']}: a storm night of the existing page is missing from all nights, or differs")
        seen = {r["day"] for r in one}
        out[c] = {"storm": (one, hs.storm_blocks(srows)), "other": ([r for r in rows if r["day"] not in seen], hs.nbm_blocks(rows))}
    return out


def two_winters(rows, pair, bmap):
    """hrrr_score.nbm_test with both winters in place of three seasons: Aybars's exception (Dec 22 2026), this board and these winters only."""
    t = hs.nbm_test(rows, pair, bmap, False)
    a = t["all4"]
    lead, trail = ("va", "vb") if a["va"] > a["vb"] else ("vb", "va")
    why = ("under 20 nights" if a["n"] < hs.MIN_N else "under 20 non-tied blocks" if a["va"] + a["vb"] < hs.MIN_BLOCKS_PRE
           else "P not under 0.05" if a["p"] >= hs.P_MAX else "a winter does not count" if not set(SEASONS) <= set(t["counts"])
           else "a winter votes the other way" if any(t["seasons"][y][trail] > t["seasons"][y][lead] for y in SEASONS) else None)
    return dict(t, win=None if why else pair[0] if lead == "va" else pair[1], why=why)


def interval(rows, m, bmap):
    """The 95% percentile interval of the pooled mean error, resampling the blocks these rows fall in."""
    by = {}
    for r in rows:
        by.setdefault(bmap[r["day"]], []).append(r[m] - r["obs"])
    sums, rng, draws = [(math.fsum(v), len(v)) for v in by.values()], random.Random(SEED), []
    for _ in range(DRAWS):
        q = rng.choices(sums, k=len(sums))
        draws.append(sum(e for e, _ in q) / sum(n for _, n in q))
    draws.sort()
    return draws[DRAWS // 40 - 1], draws[-(DRAWS // 40)]


def error(rows, m):
    """(nights, mean of forecast - board or None)."""
    return len(rows), statistics.fmean(r[m] - r["obs"] for r in rows) if rows else None


def lean_cell(rows, bmap):
    """{member: its errors at one cell}, rows = the 3\"+ cut. own / other: on the nights that member / the other one says 3\"+ itself."""
    says = {m: hs.storm_cut([dict(r, OH=r["O" + m], ON=r["O" + m]) for r in rows], 3.0) for m in "HNX"}
    out = {}
    for m in "HNX":
        lo, hi = interval(rows, m, bmap) if rows else (None, None)
        out[m] = {"all": error(rows, m), "lo": lo, "hi": hi, "winters": [error([r for r in rows if r["season"] == y], m) for y in SEASONS],
                  "own": error(says[m], m), "other": None if m == "X" else error(says["N" if m == "H" else "H"], m)}
    return out


def leans(cells):
    """{member: ("low", "high" or None, why not)} from lean_cell at each cell."""
    out = {}
    for m in "HNX":
        q = [c[m] for c in cells]
        errs = [e for c in q for _, e in [c["all"], *c["winters"]]]
        s = None if None in errs else "low" if all(e < 0 for e in errs) else "high" if all(e > 0 for e in errs) else None
        if s is None:
            out[m] = None, "the two winters and two cells do not all have one sign"
        elif not all(c["hi"] < 0 if s == "low" else c["lo"] > 0 for c in q):
            out[m] = None, "an interval holds 0"
        elif s == "low" and not all(c["own"][1] is not None and c["own"][1] < 0 for c in q):
            out[m] = None, "not low on the nights it says 3\"+ itself"
        elif s == "high" and m != "X" and not all(c["other"][1] is not None and c["other"][1] > 0 for c in q):
            out[m] = None, "not high on the nights the other member says 3\"+"
        elif s == "high" and m == "X" and not out["H"][0] == out["N"][0] == "high":
            out[m] = None, "HRRR and NBM are not both called high"
        else:
            out[m] = s, None
    return out


def outcome(h_n, x_n, x_h_favours, lean):
    """(1 to 4, the member that joins or None), first match wins. h_n, x_n: who passes H / N and X / N (or None); x_h_favours: who holds
    more X / H votes at both cells; lean: {member: "low", "high" or None}."""
    if h_n == "H" or x_n == "X":
        return 1, "X" if x_n == "X" and not (h_n == "H" and x_h_favours == "H") else "H"
    if "N" in (h_n, x_n):
        return 2, None
    return (3 if any(lean.values()) else 4), None


def chance(n, p):
    """The chance that a member truly winning a share p of n non-tied storms reaches P under 0.05 (that condition alone)."""
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1) if n >= hs.MIN_BLOCKS_PRE and hs.binom_p(k, n) < hs.P_MAX)


def night_lines(every, gone, kinds):
    bmap = {c: hs.nbm_blocks(rows) for c, rows in every.items()}
    cuts = [(lab, {c: hs.storm_cut(rows, cut) for c, rows in every.items()}) for lab, cut in hs.STORM_CUTS[1:] + hs.STORM_CUTS[:1]]
    prim = cuts[0][1]
    tests = {(lab, p): [two_winters(q[c], p, bmap[c]) for c, _ in CELLS] for lab, q in cuts for p in hs.NBM_PAIRS}
    HN, XN, XH = (tests[cuts[0][0], p] for p in hs.NBM_PAIRS)
    lc = [lean_cell(prim[c], bmap[c]) for c, _ in CELLS]
    ln, win = leans(lc), [hs.nbm_winner(HN), hs.nbm_winner(XN)]
    fav = hs.nbm_favours(XH, ("X", "H"))
    k, who = outcome(*win, fav, {m: v[0] for m, v in ln.items()})
    pn = lambda p: f"{NAMES[p[0]]} / {NAMES[p[1]]}"  # noqa: E731
    beat = [f"{NAMES[w]} nearer than {NAMES[p[1] if w == p[0] else p[0]]}" for w, p in zip(win, hs.NBM_PAIRS) if w]
    said = [f"{NAMES[m]} runs {v[0]}" for m, v in ln.items() if v[0]]
    inch = lambda e: "–" if e[1] is None else f"{e[1]:+.1f} ({e[0]})"  # noqa: E731
    out = ["# Measured nights at Alta: every night of 2022-23 and 2023-24, HRRR, NBM and their average", "",
           "The Collins board's own 4 pm to 4 am MST snow, so no daytime estimate. Forecasts: HRRR's and NBM's 00z runs to 4 am and their plain average, each "
           "plus NBM's 18z hour from 4 to 5 pm. Rules: `research/PLAN.md` section 10, \"Measured nights at Alta\". **A second look:** both winters were "
           "already scored with an estimated daytime, and the storm nights against this board. Two winters may be read here only by Aybars's exception; a pass or "
           "a lean is \"seen in two winters at Alta\", never a rule, and says nothing about another resort. Board: Wasserstein and Steenburgh, University of Utah "
           "(CC BY-NC).", "", "## Outcome", "",
           f"**{k}. {OUTCOMES[k][0]}{': the average' if who == 'X' else ': HRRR' if who else ''}.** {OUTCOMES[k][1]} Aybars decides; no brief or card changes.", "",
           "- Passes (either says 3\"+ overnight, both cells): " + ("; ".join(beat) or "none") + ".",
           "- Leans: " + ("; ".join(said) or "none") + ". Not called: " + ("; ".join(f"{NAMES[m]}, {v[1]}" for m, v in ln.items() if v[1]) or "none") + ".",
           "- Hidden by the first match: " + ("; ".join([b for b in beat if k == 1 and not b.startswith(NAMES[who])] + (said if k < 3 else [])) or "nothing") + ".",
           f"- More average / HRRR votes at both cells (a sign): {NAMES[fav] if fav else 'neither'}."]
    if k > 2:
        out.append("- No pass means too few storms to tell, never that they are equal.")
    n = min(t["all4"]["va"] + t["all4"]["vb"] for t in HN + XN)
    out += ["", "**What more winters would add.** 2024-25, then 2025-26, once the board's numbers are in hand, read under the three-season rule beside this result. "
            "Not blind: those two already lean to HRRR over NBM with the estimated daytime, so a pass that appears only then is a second look. The fewest non-tied storms in "
            f"a read cell here is {n}; if later winters bring as many each, the chance that P falls under 0.05 at one cell (the both-cells and season conditions lower it):", "",
            "| a member truly wins | " + " | ".join(f"{y} winters, {n * y // 2} storms" for y in (2, 3, 4)) + " |", "|---|---|---|---|"]
    out += [f"| {p:.0%} of storms | " + " | ".join(f"{chance(n * y // 2, p):.0%}" for y in (2, 3, 4)) + " |" for p in (0.6, 0.65, 0.7)]
    out += ["", "## Who is closer", "", "Votes are storms (blocks drawn once per cell on every night, wet = 1\"+). A pass needs both cells, 20+ nights, 20+ non-tied storms, P under 0.05, and "
            "both winters counting with neither the other way. The two cells are nearly the same data; two pairs give two chances. Average / HRRR is a sign.", "",
            "| cut | pair | cell | nights (storms) | storm votes | P | nights closer (ties) | 2022-23 votes | 2023-24 votes | at this cell |", "|---|---|---|---|---|---|---|---|---|---|"]
    for (lab, p), ts in tests.items():
        for (_, clab), t in zip(CELLS, ts):
            a, w = t["all4"], [t["seasons"][y] for y in SEASONS]
            read = lab == cuts[0][0] and p != ("X", "H")
            out.append(f"| {lab} | {pn(p)} | {clab} | {a['n']} ({a['blocks']}) | {a['va']}/{a['vb']} | {a['p']:.2g} | {a['a']}/{a['b']} ({a['tie']}) | "
                       + " | ".join(f"{x['va']}/{x['vb']} ({x['n']} nights)" for x in w)
                       + f" | {(NAMES[t['win']] + ' passes' if t['win'] else 'no pass: ' + t['why']) if read else 'description'} |")
    out += ["", "| cut | cell | nights | mean on the board | forecast: mean, mean error, median miss |", "|---|---|---|---|---|"]
    for lab, q in cuts:
        for c, clab in CELLS:
            rs = q[c]
            mem = "; ".join(f"{NAMES[m]} {statistics.fmean(r[m] for r in rs):.1f}, {error(rs, m)[1]:+.1f}, {statistics.median(abs(r[m] - r['obs']) for r in rs):.1f}"
                            for m in "HNX") if rs else "–"
            out.append(f"| {lab} | {clab} | {len(rs)} | {statistics.fmean(r['obs'] for r in rs):.1f} | {mem} |" if rs else f"| {lab} | {clab} | 0 | – | – |")
    out += ["", "## Low or high", "", "Mean of forecast less board, inches (nights), either says 3\"+ overnight. The interval is 95%, resampling storms (10,000 draws). A lean needs the interval to leave "
            "out 0 and both winters to have its sign, at both cells; low also needs the nights that member says 3\"+ itself to be low; high needs the nights the other member "
            "says 3\"+ to be high, and the average is high only if both are. Three members, three chances.", "",
            "| member | cell | mean error | 95% interval | 2022-23 | 2023-24 | nights it says 3\"+ itself | nights the other says 3\"+ |", "|---|---|---|---|---|---|---|---|"]
    for m in "HNX":
        for (_, clab), c in zip(CELLS, lc):
            x = c[m]
            ci = "–" if x["lo"] is None else f"{x['lo']:+.2f} to {x['hi']:+.2f}"
            out.append(f"| {NAMES[m]} | {clab} | {inch(x['all'])} | {ci} | " + " | ".join(map(inch, x["winters"])) + f" | {inch(x['own'])} | {inch(x['other']) if x['other'] else '–'} |")
    out += ["", "## Storm nights and the other nights, a sign only", "", "Either says 3\"+ overnight. Storm nights are the existing page's (`nbm-storm-alta.md`), on its own blocks, so the two lines' votes do "
            "not add up to the table above; their nights do. The other nights are all the rest.", "",
            "| nights | cell | count | " + " | ".join(pn(p) + " votes" for p in hs.NBM_PAIRS) + " | mean error HRRR, NBM, average |", "|---|---|---|---|---|---|---|"]
    for kind, klab in (("storm", "storm nights"), ("other", "the other nights")):
        for c, clab in CELLS:
            rows, bm = kinds[c][kind]
            rs = hs.storm_cut(rows, 3.0)
            ts = [hs.stats_on([dict(r, a=r[p[0]], b=r[p[1]]) for r in rs], bm) for p in hs.NBM_PAIRS]
            out.append(f"| {klab} | {clab} | {len(rs)} | " + " | ".join(f"{t['va']}/{t['vb']}" for t in ts) + " | "
                       + (", ".join(f"{error(rs, m)[1]:+.1f}" for m in "HNX") if rs else "–") + " |")
    out += ["", "## Nights left out", ""]
    for c, clab in CELLS:
        out.append(f"- {clab}: {len(every[c])} of {len(every[c]) + sum(gone[c].values())} nights, Nov 1 to Apr 30, are scored. Left out by the first missing piece: "
                   + ("; ".join(f"{why}, {v}" for why, v in gone[c].items()) or "none") + ".")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--board", nargs="+", required=True)
    ap.add_argument("--all-nights", action="store_true", help="write alta-nights.md (every measured night) and not the storm-night page")
    a = ap.parse_args(argv)
    root = pathlib.Path(a.data)
    d = hs.load_everything(root, [], nbm=True, same=True, storm=True)
    store, board = hs.same_load(root, {hs.STAKE[0]}), load_board(a.board)

    def hour(day):
        return hour_23z(store, day)
    if a.all_nights:
        cells = next(s["cells"] for s in d["series"] if s["name"] == STAKE)
        T = hs.load_totals(root, "hrrr", [hs.season_name(y) for y in SEASONS], {hs.STAKE[0]: set(cells.values())})
        every, gone = all_nights(T, store, cells, board)
        name, text = "alta-nights.md", night_lines(every, gone, night_kinds(d["storm"], every, board, hour))
    else:
        name, text = "nbm-storm-alta.md", lines(d["storm"], board, hour)
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(a.out) / name).write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    main()
