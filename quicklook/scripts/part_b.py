#!/usr/bin/env python3
"""Quick look Part B: per-site lead 1 wet-day range counts with the scorer's own functions.
Usage: part_b.py <main checkout>/pipeline <research-data checkout> <out_csv>"""
import csv, pathlib, sys
sys.path.insert(0, sys.argv[1])
import blend_score as b  # noqa: E402
root = pathlib.Path(sys.argv[2])
qmd = b.load_product(root, "qmd")
series = [s for s in b.load_obs(root) if s["clock"] == "calendar day"]
rows = [r for r in b.qmd_rows(qmd, series, leads=[1])]
VERS = ["v4.1", "v4.2", "held-out"]
def counts(rs):
    c = {k: sum(1 for r in rs if b.inside(r["obs_in"], r) == k) for k in ("below", "inside", "above")}
    return len(rs), c
# 1) reproduce the published pooled cells (region, site-day collapse as the scorer)
sd = [r for r in b.qmd_site_days(rows) if b.is_wet(r)]
print("REPRO (compare with q2_range.md, SNOTEL p50>=0.10, lead 1):")
for reg in ("Colorado", "Jackson", "Utah"):
    for v in VERS:
        g = [r for r in sd if r["region"] == reg and b.qmd_version(r) == v]
        print(" ", reg, v, b.range_cell(g))
out = []
def add(level, key, region, rs):
    for v in VERS:
        g = [r for r in rs if b.qmd_version(r) == v]
        n, c = counts(g)
        out.append({"level": level, "key": key, "region": region, "version": v, "n": n, "thin": n < 20,
                    **{k: c[k] for k in c}, **{f"{k}_pct": (round(100 * c[k] / n) if n else "") for k in c}})
for site in sorted({r["site"] for r in sd}):
    add("site", site, b.bs.REGION[site], [r for r in sd if r["site"] == site])
wet_g = [r for r in rows if b.is_wet(r)]
for name in sorted({r["series"] for r in wet_g}):
    g = [r for r in wet_g if r["series"] == name]
    add("gauge", name, g[0]["region"], g)
with open(sys.argv[3], "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
for o in out:
    print(o["level"], o["key"], o["version"], f"n={o['n']}{' THIN' if o['thin'] else ''}",
          f"below {o['below_pct']}% inside {o['inside_pct']}% above {o['above_pct']}%")
