#!/usr/bin/env python3
"""Builds docs/img/lifecycle.svg: one storm from first signal to verification, by lead time.
Sources: ROADMAP.md §1–2 (tiers, rhythm), playbook/model-trust.md (By lead time)."""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lifecycle.svg")
W, H = 1440, 524
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
INK, MUTED, RULE, PANEL = "#1F2328", "#59636E", "#D1D9E0", "#F6F8FA"
BLUE, FEED = "#0969DA", "#BC4C00"
o = []
a = o.append


def t(x, y, s, size=12, color=INK, weight=400, mono=False, anchor="start", ls=None):
    fam = MONO if mono else SANS
    extra = f' letter-spacing="{ls}"' if ls else ""
    a(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{color}" '
      f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


# piecewise axis: (label, first day, last day, width)
SEGS = [("RADAR", -14, -7, 300), ("WATCH", -6, -4, 250), ("COMMIT", -3, -2, 250),
        ("EXECUTE", -1, 0, 230), ("VERIFY", 1, 2, 190)]
X0 = 220
edges, x = [], X0
for s in SEGS:
    edges.append((x, x + s[3]))
    x += s[3]
XEND = x


def dx(day):
    """x position of the start of a lead day."""
    for (lab, d0, d1, w), (xa, xb) in zip(SEGS, edges):
        if d0 <= day <= d1 + 1:
            return xa + (day - d0) / (d1 - d0 + 1) * w
    return XEND


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
a(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
t(32, 44, "One storm, by lead time", 22, INK, 700)
t(32, 68, "What the system leans on at each stage, when each trip tier decides, and what gets written. Axis not to scale.", 13, MUTED)

TOP = 96
# stage header band
for i, ((lab, d0, d1, w), (xa, xb)) in enumerate(zip(SEGS, edges)):
    fill = PANEL if i % 2 == 0 else "#FFFFFF"
    a(f'<rect x="{xa}" y="{TOP}" width="{xb-xa}" height="{H-TOP-28}" fill="{fill}"/>')
    t((xa + xb) / 2, TOP + 24, lab, 13, INK if lab != "VERIFY" else FEED, 700, anchor="middle", ls="0.08em")
    rng = f"D{d0}…D{d1}" if d0 < 0 and d1 < 0 else (f"D{d0}…D-0 (storm)" if d1 == 0 else f"D+{d0}…D+{d1}")
    t((xa + xb) / 2, TOP + 42, rng.replace("D-14…D-7", "D-14…D-7"), 11.5, MUTED, mono=True, anchor="middle")
a(f'<line x1="{X0}" y1="{TOP+54}" x2="{XEND}" y2="{TOP+54}" stroke="{RULE}"/>')
# storm marker at D-0
sx = dx(0)


rows = [("Lean on", 72), ("Question", 52), ("Trip tiers", 116), ("Written to", 96)]
ry = TOP + 64
row_y = {}
for name, h in rows:
    row_y[name] = ry
    t(32, ry + 22, name.upper(), 11, MUTED, 700, ls="0.08em")
    a(f'<line x1="32" y1="{ry+h}" x2="{XEND}" y2="{ry+h}" stroke="{RULE}"/>')
    ry += h

# lean on (model-trust.md, By lead time)
lean = [
    ["Global ensembles, 00z + 12z", "(IFS ENS, AIFS ENS, GEFS, AI models)", "Pattern, storm signal. Never totals."],
    ["Ensembles + deterministic runs", "Run-to-run trend; agreement over", "any single number"],
    ["Utah Snow Ensemble, NWS AFDs,", "expert write-ups, PEAKS, NBM", "Phases, snow level, density"],
    ["HRRR, RRFS ensemble, obs,", "avalanche forecasts", "Timing, rates, wind, closures"],
    ["Resort reports, SNOTEL,", "Alta-Collins, UAC / BTAC", "What fell, how it skied"],
]
for (xa, xb), ls_ in zip(edges, lean):
    y0 = row_y["Lean on"]
    t(xa + 12, y0 + 22, ls_[0], 12, INK, 600)
    t(xa + 12, y0 + 39, ls_[1], 12, INK)
    t(xa + 12, y0 + 57, ls_[2], 11.5, MUTED)

q = ["Is a storm coming, and where?", "Worth a soft plan?", "Which day, how much, how it skis",
     "Go: roads, wind, openings", "Was the call right?"]
for (xa, xb), s in zip(edges, q):
    t(xa + 12, row_y["Question"] + 31, s, 12.5, INK, 500)

# tier bars
TY = row_y["Trip tiers"]


def bar(y, d0, d1, label, color, solid=True):
    x1, x2 = dx(d0), dx(d1 + 1)
    if solid:
        a(f'<rect x="{x1+2}" y="{y}" width="{x2-x1-4}" height="22" rx="4" fill="{color}"/>')
        t((x1 + x2) / 2, y + 15, label, 11.5, "#FFFFFF", 700, anchor="middle")
    else:
        a(f'<rect x="{x1+2}" y="{y}" width="{x2-x1-4}" height="22" rx="4" fill="#FFFFFF" stroke="{color}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        t((x1 + x2) / 2, y + 15, label, 11.5, color, 700, anchor="middle")


tiers = [("Tier 1 · long trip", [(-7, -5, "soft plan", False), (-3, -2, "commit", True)]),
         ("Tier 2 · solo, out of state", [(-5, -4, "heads-up", False), (-3, -2, "commit", True)]),
         ("Tier 3 · Colorado day", [(-2, -1, "day-before call", True)])]
for i, (lab, bars) in enumerate(tiers):
    y = TY + 12 + i * 34
    t(X0 + 12, y + 15, lab, 12, INK, 600)
    for d0, d1, l, solid in bars:
        bar(y, d0, d1, l, BLUE, solid)
# blind forecast marker
bx = dx(-3) + 4
t(dx(-2) + 4, TY + 30, "", 1)

# written to
WY = row_y["Written to"]
wr = [
    (edges[0], ["live/briefs/  forecasts.csv", "daily, every site; radar.md"]),
    (edges[1], ["live/<region>-<date>.md opened", "only storms that could move a trip"]),
    (edges[2], ["log updated; blind second", "forecast for Tier 1–2"]),
    (edges[3], ["log: EXECUTE; road and", "opening checks"]),
    (edges[4], ["log verified; scorecard;", "evidence tags, rule status"]),
]
for (xa, xb), ls_ in wr:
    for j, s in enumerate(ls_):
        mono = j == 0 and ("live/" in s or s.startswith("forecasts"))
        t(xa + 12, WY + 24 + j * 19, s, 11.5 if mono else 12, INK if j == 0 else MUTED, mono=mono)
    if (xa, xb) == edges[1]:
        pass
# feedback arrow from verify back to the start
fy = WY + 72
a(f'<path d="M{edges[4][0]+12},{fy} L{edges[0][0]+12},{fy}" stroke="{FEED}" stroke-width="1.5" stroke-dasharray="5 4" fill="none"/>')
a(f'<path d="M{edges[0][0]+12},{fy} l8,-4.5 l0,9 z" fill="{FEED}"/>')
t(edges[1][0] + 12, fy - 6, "verified calls count as evidence for the next storm (playbook, cases/INDEX.md)", 11.5, FEED)
a('</svg>')
open(OUT, "w").write("\n".join(o))
print(OUT)
