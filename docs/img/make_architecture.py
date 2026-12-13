#!/usr/bin/env python3
"""Builds docs/img/architecture.svg (system data flow). Run: python3 docs/img/make_architecture.py
Update the counts in KNOW below when the case library or index changes."""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "architecture.svg")
KNOW = {"cases": 41, "seasons": 8, "rows": 167}

W, H = 1440, 900
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
INK, MUTED, RULE, PANEL = "#1F2328", "#59636E", "#D1D9E0", "#F6F8FA"
FLOW, FEED, CLAUDE = "#0969DA", "#BC4C00", "#1F2328"

o = []
a = o.append


def t(x, y, s, size=12, color=INK, weight=400, mono=False, anchor="start", ls=None):
    fam = MONO if mono else SANS
    extra = f' letter-spacing="{ls}"' if ls else ""
    a(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{color}" '
      f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def rect(x, y, w, h, fill="#FFFFFF", stroke=RULE, sw=1, rx=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def head(x, y, s, color=MUTED):
    t(x, y, s.upper(), 11, color, 700, ls="0.08em")


def block(x, y, w, title, rows, fill="#FFFFFF", stroke=RULE, sw=1, title_mono=False, gap=17):
    """A box with a bold title and rows. rows: list of (text, mono:bool, muted:bool). Returns bottom y."""
    h = 30 + gap * len(rows) + 6
    rect(x, y, w, h, fill, stroke, sw)
    t(x + 12, y + 21, title, 12.5, INK, 700, mono=title_mono)
    for i, (s, mono, muted) in enumerate(rows):
        t(x + 12, y + 40 + i * gap, s, 11.5 if mono else 12, MUTED if muted else INK, 400, mono=mono)
    return y + h


def arrow(points, color=FLOW, dash=None, width=1.6):
    d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(points))
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{ds} stroke-linejoin="round"/>')
    (x1, y1), (x2, y2) = points[-2], points[-1]
    if x2 != x1:
        s = 1 if x2 > x1 else -1
        a(f'<path d="M{x2},{y2} l{-8*s},-4.5 l0,9 z" fill="{color}"/>')
    else:
        s = 1 if y2 > y1 else -1
        a(f'<path d="M{x2},{y2} l-4.5,{-8*s} l9,0 z" fill="{color}"/>')


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
a(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

# title + legend
t(32, 44, "Storm Chaser: system architecture", 22, INK, 700)
t(32, 68, "Data is reduced to small tables by scheduled jobs; one scheduled model run reasons over them and the playbook; every call is logged and scored.", 13, MUTED)
lx = 1010
arrow([(lx, 100), (lx + 34, 100)])
t(lx + 42, 104, "data", 12, MUTED)
arrow([(lx + 92, 100), (lx + 126, 100)], FEED, "5 4")
t(lx + 134, 104, "feedback", 12, MUTED)
rect(lx + 210, 91, 18, 16, PANEL, RULE)
t(lx + 234, 104, "GitHub Action", 12, MUTED)
rect(lx + 330, 91, 18, 16, "#FFFFFF", CLAUDE, 1.8)
t(lx + 354, 104, "Claude run", 12, MUTED)

# column x positions
C1, C1W = 32, 292
C2, C2W = 368, 318
C3, C3W = 730, 318
C4, C4W = 1092, 316
TOP = 140

# ---- column 1: sources
head(C1, TOP - 12, "Sources")
y = TOP
src = {}
src["utah"] = (y, block(C1, y, C1W, "University of Utah", [
    ("Snow Ensemble plumes, 9 sites", False, False),
    ("Alta-Collins ensemble text; lake effect", False, False),
    ("RRFS plumes when a storm is ≤60 h out", False, True)]))
y = src["utah"][1] + 12
src["om"] = (y, block(C1, y, C1W, "Open-Meteo", [
    ("IFS ENS · AIFS ENS · GEFS", False, False),
    ("AI GEFS · WeatherNext 2", False, False),
    ("National Blend of Models (NBM)", False, False)]))
y = src["om"][1] + 12
src["snotel"] = (y, block(C1, y, C1W, "NRCS SNOTEL", [("11 stations near 8 targets", False, False)]))
y = src["snotel"][1] + 12
src["alta"] = (y, block(C1, y, C1W, "alta.com", [("Alta-Collins daily, 2004–05 on", False, False)]))
y = src["alta"][1] + 12
src["iem"] = (y, block(C1, y, C1W, "IEM text archive", [
    ("AFD SLC · RIW · BOU · GJT", True, False),
    ("WPC PMDEPD · CPC PMDMRD", True, False)]))
y = src["iem"][1] + 12
src["signed"] = (y, block(C1, y, C1W, "Signed-in, via desktop browser", [
    ("OpenSnow Daily Snow, resort reports", False, False),
    ("WeatherBell (storm 3–10 d out)", False, False),
    ("Seth's Weather Report (Colorado)", False, False)]))
y = src["signed"][1] + 12
src["blog"] = (y, block(C1, y, C1W, "Public", [("Jim Steenburgh (Wasatch Weather Weenies)", False, False)]))
src_bottom = src["blog"][1]

# ---- column 2: ingest (GitHub Actions)
head(C2, TOP - 12, "Ingest · GitHub Actions, no LLM")
INGEST_BG = len(o)
a("")
y = TOP + 8
jobs = {}
jobs["plumes"] = (y, block(C2, y, C2W, "plumes.yml · hourly", [
    ("→ branch plumes", True, True),
    ("ens/<run>/<SITE>.png", True, False),
    ("latest/alta.md  latest/lake-effect.md", True, False)], title_mono=True))
y = jobs["plumes"][1] + 12
jobs["flow"] = (y, block(C2, y, C2W, "flow.yml · after 00z / 12z", [
    ("→ branch flow", True, True),
    ("latest/summary.md   700 mb, 15 days", True, False),
    ("latest/trend.md     run-to-run Δ", True, False),
    ("latest/nbm.md       NBM by site", True, False)], title_mono=True))
y = jobs["flow"][1] + 12
jobs["obs"] = (y, block(C2, y, C2W, "obs.yml · 3× daily", [
    ("→ branch obs", True, True),
    ("latest/obs.md", True, False),
    ("latest/scorecard.md ← score_forecasts.py", True, False)], title_mono=True))
y = jobs["obs"][1] + 12
jobs["climo"] = (y, block(C2, y, C2W, "climo.yml · weekly", [
    ("→ branch climo", True, True),
    ("latest/climo.md     rarity tiers", True, False)], title_mono=True))
y = jobs["climo"][1] + 14
t(C2, y + 4, "Triggers: GitHub cron + cron-job.org", 11.5, MUTED)
t(C2, y + 21, "workflow_dispatch backups", 11.5, MUTED)
o[INGEST_BG] = (f'<rect x="{C2-10}" y="{TOP-4}" width="{C2W+20}" height="{y+34-TOP}" rx="8" fill="{PANEL}" stroke="{RULE}" stroke-width="1"/>')

# source -> job arrows
for s, j in (("utah", "plumes"), ("om", "flow"), ("snotel", "obs"), ("alta", "climo")):
    sy = (src[s][0] + src[s][1]) / 2
    jy = (jobs[j][0] + jobs[j][1]) / 2
    mx = C1 + C1W + 22
    arrow([(C1 + C1W, sy), (mx, sy), (mx, jy), (C2 - 2, jy)])

# ---- column 3: scan
head(C3, TOP - 12, "Scan · scheduled Claude run")
SY = TOP
SCAN_BG = len(o)
a("")
t(C3 + 14, SY + 26, "pipeline/SCAN.md", 13, INK, 700, mono=True)
t(C3 + 14, SY + 46, "10:00 MT brief · 17:17 MT second look", 12, MUTED)
steps = [
    ("1", "Read the lanes and expert posts", None),
    ("2", "Pattern + phases", "patterns.md P1–P8"),
    ("3", "Which tool to trust, per phase", "model-trust.md, forecasters/"),
    ("4", "Lookalike phases widen the range", "cases/INDEX.md"),
    ("5", "Range · most likely · confidence", None),
    ("6", "Ski quality: density stack, 700 mb", "wind at peak rates, snow level, access"),
    ("7", "GO / WATCH / SKIP + best day", "decide.md, tier bar"),
]
yy = SY + 80
for n, s, sub in steps:
    a(f'<circle cx="{C3+24}" cy="{yy-4}" r="9" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>')
    t(C3 + 24, yy, n, 11, INK, 700, anchor="middle")
    t(C3 + 42, yy, s, 12.5, INK, 600)
    if sub:
        t(C3 + 42, yy + 17, sub, 11.5, MUTED, mono=sub.endswith((".md", "P1–P8", "/")) or ".md" in sub)
    yy += 46 if sub else 32
a(f'<line x1="{C3+14}" y1="{yy-8}" x2="{C3+C3W-14}" y2="{yy-8}" stroke="{RULE}"/>')
t(C3 + 14, yy + 12, "At WATCH: rarity read (climo)", 12, INK)
t(C3 + 14, yy + 30, "At COMMIT, Tier 1–2: blind second forecast", 12, INK)
t(C3 + 14, yy + 48, "Signed-in reads scale with the storm", 12, MUTED)
SH = yy + 66 - SY
o[SCAN_BG] = f'<rect x="{C3}" y="{SY}" width="{C3W}" height="{SH}" rx="8" fill="#FFFFFF" stroke="{CLAUDE}" stroke-width="1.8"/>'
scan_mid = SY + 260

# lanes -> scan (one bus)
bx = C2 + C2W + 22
arrow([(C2 + C2W + 10, scan_mid), (C3 - 2, scan_mid)])
for j in jobs.values():
    jy = (j[0] + j[1]) / 2
    a(f'<path d="M{C2+C2W},{jy} L{bx},{jy}" stroke="{FLOW}" stroke-width="1.6" fill="none"/>')
a(f'<path d="M{bx},{(jobs["plumes"][0]+jobs["plumes"][1])/2} L{bx},{(jobs["climo"][0]+jobs["climo"][1])/2}" '
  f'stroke="{FLOW}" stroke-width="1.6" fill="none"/>')
# expert reads bypass ingest
ey = (src["iem"][0] + src["blog"][1]) / 2
for s in ("iem", "signed", "blog"):
    sy = (src[s][0] + src[s][1]) / 2
    a(f'<path d="M{C1+C1W},{sy} L{C1+C1W+12},{sy} L{C1+C1W+12},{ey}" stroke="{FLOW}" stroke-width="1.6" fill="none"/>')
low = SY + SH - 40
arrow([(C1 + C1W + 12, ey), (C1 + C1W + 12, 612), (C3 - 26, 612), (C3 - 26, low), (C3 - 2, low)])
t(C1 + C1W + 26, 606, "expert reads, direct", 11.5, MUTED)

# ---- column 4: outputs
head(C4, TOP - 12, "Outputs · live/")
y = TOP
outs = {}
outs["brief"] = (y, block(C4, y, C4W, "briefs/YYYY-MM-DD.md", [
    ("Headline call per region, then phases,", False, False),
    ("numbers with sources, two-week outlook", False, False),
    ("→ push notification", False, True)], title_mono=True))
y = outs["brief"][1] + 12
outs["csv"] = (y, block(C4, y, C4W, "forecasts.csv", [
    ("Every site amount the brief calls:", False, False),
    ("window, range, most likely, confidence", False, False),
    ("Append-only", False, True)], title_mono=True))
y = outs["csv"][1] + 12
outs["log"] = (y, block(C4, y, C4W, "<region>-<date>.md", [
    ("One log per storm that could move a trip:", False, False),
    ("WATCH → COMMIT → EXECUTE → verified", True, False),
    ("Both forecasts when a blind run exists", False, True)], title_mono=True))
y = outs["log"][1] + 12
outs["misc"] = (y, block(C4, y, C4W, "radar.md · season-YYYY-YY.md", [
    ("Running radar; weekly base and bar", False, False)], title_mono=True))
for k in outs:
    oy = (outs[k][0] + outs[k][1]) / 2
    a(f'<path d="M{C3+C3W},{oy} L{C3+C3W+22},{oy}" stroke="{FLOW}" stroke-width="1.6" fill="none"/>')
    arrow([(C3 + C3W + 22, oy), (C4 - 2, oy)])
a(f'<path d="M{C3+C3W+22},{(outs["brief"][0]+outs["brief"][1])/2} L{C3+C3W+22},{(outs["misc"][0]+outs["misc"][1])/2}" '
  f'stroke="{FLOW}" stroke-width="1.6" fill="none"/>')
a(f'<path d="M{C3+C3W},{scan_mid} L{C3+C3W+22},{scan_mid}" stroke="{FLOW}" stroke-width="1.6" fill="none"/>')

# ---- bottom: knowledge (main branch)
KY = 652
head(C2 - 10, KY - 12, "Knowledge · main branch")
rect(C2 - 10, KY, C3 + C3W - C2 + 10, 210, "#FFFFFF", RULE, 1, 8)
kx = C2 + 4
t(kx, KY + 26, "playbook/", 13, INK, 700, mono=True)
rows = [("decide.md", "one-page GO / WATCH / SKIP"), ("method.md", "the reasoning procedure"),
        ("patterns.md", "8 storm patterns → ski quality"), ("model-trust.md", "tool trust by setup and lead"),
        ("chase-rules.md", "trip tiers and bars"), ("sites/  forecasters/", "access; per-forecaster scorecards")]
for i, (f, d) in enumerate(rows):
    t(kx, KY + 50 + i * 24, f, 11.5, INK, mono=True)
    t(kx + 150, KY + 50 + i * 24, d, 12, MUTED)
kx2 = C3 + 30
t(kx2, KY + 26, "cases/", 13, INK, 700, mono=True)
crow = [(f"{KNOW['cases']} storm cycles, {KNOW['seasons']} seasons", False),
        ("utah/  jackson/  colorado/", True),
        (f"INDEX.md  {KNOW['rows']} phase rows", True),
        ("← build_index.py (vocab-checked)", True),
        ("lint_cases.py on every push", True),
        ("no inference: unknown stays –", False)]
for i, (s, m) in enumerate(crow):
    t(kx2, KY + 50 + i * 24, s, 11.5 if m else 12, INK if i < 3 else MUTED, mono=m)
# knowledge -> scan
arrow([(C3 + C3W / 2, KY - 2 - 0), (C3 + C3W / 2, SY + 522)], FLOW) if False else None
arrow([(C3 + 60, KY), (C3 + 60, SY + SH + 2)])

# ---- bottom right: feedback
FY = KY
head(C4, FY - 12, "Feedback", FEED)
rect(C4, FY, C4W, 210, "#FFFFFF", FEED, 1.2, 8, dash="5 4")
fb = [("Verify each storm log at D+1–2", False, INK),
      ("against resort reports, SNOTEL, AFDs", False, MUTED),
      ("Scorecard: range hit rate, bias,", False, INK),
      ("us vs NBM, by confidence and lead", False, MUTED),
      ("Rules move on evidence:", False, INK),
      ("prior → observed → working → trusted", True, MUTED),
      ("REVIEW.md critic run, Wed + Sun", True, INK),
      ("→ IMPROVE.md (≤15 open items)", True, MUTED)]
for i, (s, m, c) in enumerate(fb):
    t(C4 + 14, FY + 26 + i * 22, s, 11.5 if m else 12, c, mono=m)
# outputs -> feedback, feedback -> knowledge
arrow([(C4 + C4W / 2, outs["misc"][1]), (C4 + C4W / 2, FY - 2)], FEED, "5 4")
arrow([(C4, FY + 150), (C3 + C3W + 2, FY + 150)], FEED, "5 4")

a('</svg>')
open(OUT, "w").write("\n".join(o))
print(OUT)
