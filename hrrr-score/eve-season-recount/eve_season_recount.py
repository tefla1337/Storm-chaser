#!/usr/bin/env python3
"""A recount OUTSIDE the scorer (labelled "mine" on the findings page): ROADMAP.md section 3's season-by-season
check on the night-before (eve) quiet-morning pairs. It calls pipeline/hrrr_score.py's own functions for the
records, the quiet mornings, the pairs, the blocks and "closer"; only the grouping by season and the verdict
below are this file's. Counts and rates only; no per-day row is printed. The mean report of a private resort is withheld (Dec 22 2026).

Usage: eve_season_recount.py <repo> <research-data checkout> <private resort csv> [<private resort csv> ...]

The reading of section 3 used here (written by the analyst while reading the first results, not before them;
section 3 itself was fixed earlier, at main 3bbc5a4; where the scorer's printed two-span bar differs, the page says so):
  pooled test   the six seasons together: 20+ site-days, 20+ non-tied blocks, exact two-sided P under 0.05
                (the plan's (e) block test without its 2025-26 half, which section 3 replaced); a pool also
                needs 20 distinct dates.
  season counts 10+ site-days in the cell from 3+ blocks (blocks as PLAN section 6 draws them, on the
                comparison's all-days quiet pairs).
  other way     a counting season whose non-tied block votes favour the other side (an even split is neither).
  passes        pooled test met, 3+ seasons count, none the other way when 3 or 4 count, at most one when 5 or 6.
  finding       passes at both cells on the same side, at a series whose report clock is stated (or the stake).
"""
import pathlib
import sys

repo, root = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
sys.path.insert(0, str(repo / "pipeline"))
import hrrr_score as hs  # noqa: E402

d = hs.load_everything(root, [pathlib.Path(p) for p in sys.argv[3:]])
series, recs = d["series"], d["recs"]
SEAS = hs.HRRR_SEASONS


def judge(sub, bmap, pooled):
    six = hs.stats_on(sub, bmap)
    nt = six["va"] + six["vb"]
    met = six["n"] >= 20 and nt >= 20 and six["p"] < 0.05 and (not pooled or six["dates"] >= 20)
    side = "eve" if six["va"] > six["vb"] else "partner" if six["vb"] > six["va"] else "even"
    per, counts, other = [], 0, 0
    for y in SEAS:
        s = hs.stats_on([i for i in sub if i["season"] == y], bmap)
        c = s["n"] >= 10 and s["blocks"] >= 3
        counts += c
        o = c and ((side == "eve" and s["vb"] > s["va"]) or (side == "partner" and s["va"] > s["vb"]))
        other += o
        per.append(f"{s['va']}/{s['vb']} ({s['n']}; {s['blocks']})" + ("" if c else " x") + (" **other way**" if o else ""))
    ok = met and counts >= 3 and other <= (0 if counts <= 4 else 1)
    return {"six": six, "met": met, "side": side, "per": per, "counts": counts, "other": other, "ok": ok}


out = ["# Night-before (eve) pairs, quiet mornings: season by season (a recount outside the scorer)", "",
       ("The reading of section 3" + __doc__.split("The reading of section 3")[1]).strip().replace("\n", "  \n"), "",
       "Cell text: eve / partner non-tied block votes (site-days; blocks). `x`: the season does not count.", ""]

out += ["## Quiet mornings (decided at the rule's cell from short's and first24's forecasts, never from what fell)", "",
        "| Series | mornings with both morning forecasts: quiet / not | scored pairs (eve, first24's same hours and a report): quiet of all | of mornings reporting 3\"+: quiet of all | of mornings reporting 6\"+: quiet of all |", "|---|---|---|---|---|"]
qmap = hs.quiet_mornings(recs)
for s in series:
    if not hs.eve_series(s):
        continue
    rows = [r for r in recs if r["series"] == s["name"] and r["cell"] == "scored" and "eve" in r["fc"]]
    q = [qmap.get((r["series"], r["day"])) for r in rows]
    w = [r for r in rows if r["obs"] is not None and r["fc"]["eve"] is not None and r["fc"]["first24 eve-hours"] is not None]
    isq = lambda r: qmap.get((r["series"], r["day"])) is True
    f = lambda rs: f"{sum(1 for r in rs if isq(r))} of {len(rs)}"
    out.append(f"| {s['name']} | {q.count(True)} / {q.count(False)} (unknown {q.count(None)}) | {f(w)} | {f([r for r in w if r['obs'] >= 3])} | {f([r for r in w if r['obs'] >= 6])} |")

v = hs.eve_comparisons(series, recs)
out += ["", "## The check", "",
        "| Series | Partner | Subset | Cell | Six seasons: site-days, votes eve/partner, P | mean forecast eve / partner / mean report | " +
        " | ".join(hs.season_name(y) for y in SEAS) + " | seasons that count; other way | at this cell |", "|" + "---|" * (9 + len(SEAS))]
verdicts = {}
for title, partner, items, agree, meta in v:
    its = items["quiet mornings"]
    bmap = hs.blocks(its, hs.WET["asnow"])
    group, cell = meta["group"], title[len(meta["group"]):].strip(" ()")
    for lab, cut in hs.SUBSETS_SNOW:
        sub = [it for it in its if cut is None or max(it["a"], it["b"]) >= cut - 1e-9]
        j = judge(sub, bmap, meta["pooled"])
        s = j["six"]
        m = lambda k: sum(i[k] for i in sub) / len(sub) if sub else float("nan")
        out.append(f"| {group} | {partner} | {lab} | {cell} | {s['n']}, {s['va']}/{s['vb']}, {s['p']:.3g} | {m('a'):.2f} / {m('b'):.2f} / " + (f"{m('obs'):.2f}" if group == "Alta-Collins (stake) snow" else "withheld") + " | "
                   + " | ".join(j["per"]) + f" | {j['counts']}; {j['other']} | "
                   + ("passes, " + j["side"] + " closer" if j["ok"] else "pooled test not met" if not j["met"] else "pooled test met, season check fails") + " |")
        verdicts.setdefault((group, partner, lab), []).append((j, meta["eligible"]))
out += ["", "## Verdicts (both cells)", "", "| Series | Partner | Subset | Verdict |", "|---|---|---|---|"]
tally = {}
for (group, partner, lab), js in verdicts.items():
    oks = [j["ok"] for j, _ in js]
    sides = {j["side"] for j, _ in js if j["ok"]}
    if all(oks) and len(sides) == 1:
        vd = f"passes at both cells, {sides.pop()} closer" + ("" if js[0][1] else ": description (report clock not stated at 5 am)")
    elif any(oks):
        vd = "depends on the cell: description"
    else:
        vd = "description (pooled test not met at either cell)" if not any(j["met"] for j, _ in js) else "description (not met at both cells)"
    key = "finding" if vd.startswith("passes") and js[0][1] else "not"
    tally[(partner, lab, js[0][1], key)] = tally.get((partner, lab, js[0][1], key), 0) + 1
    out.append(f"| {group} | {partner} | {lab} | {vd} |")
out += ["", "## Tally (series-comparisons tried, by partner and subset; `eligible`: report clock stated, or the stake)", ""]
for k in sorted(tally, key=str):
    out.append(f"- eve against {k[0]}, {k[1]}, eligible={k[2]}: {tally[k]} {'pass at both cells' if k[3] == 'finding' else 'not a finding'}")
print("\n".join(out))
