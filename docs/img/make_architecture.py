#!/usr/bin/env python3
"""Build docs/img/architecture.svg from the documented workflows and scan procedure.

Run from the repository root with python3 docs/img/make_architecture.py.
"""
from pathlib import Path
from xml.sax.saxutils import escape

INK, MUTED, RULE = "#152535", "#46596A", "#BFCCD6"
BLUE, PALE, GRAY = "#155887", "#EDF5FB", "#F5F7F9"
TEAL, MINT, NAVY = "#006A65", "#E6F5F1", "#132F48"
RUST = "#964516"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="1158" '
    'viewBox="0 0 1160 1158" role="img" aria-labelledby="title desc">',
    '<title id="title">System architecture</title>',
    '<desc id="desc">Four automated feeds, direct reads and repository evidence enter the scan. The issued forecast supports separate reviews of trip decisions and water forecasts.</desc>',
    '<rect width="100%" height="100%" fill="white"/>',
]


def text(x, y, s, size=18, color=INK, bold=False, mono=False, align="start"):
    font = "Consolas, Liberation Mono, monospace" if mono else "Arial, Helvetica, sans-serif"
    weight = 700 if bold else 400
    svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
               f'font-weight="{weight}" fill="{color}" text-anchor="{align}">{escape(s)}</text>')


def box(x, y, w, h, fill="white", stroke=RULE, radius=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')


def line(d, color=RULE, width=1, dash="none"):
    svg.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" '
               f'stroke-dasharray="{dash}" fill="none"/>')


def arrow(x, y, direction, color=BLUE):
    shape = {"right": "l-11 -6v12", "down": "l-6 -11h12", "up": "l-6 11h12"}[direction]
    svg.append(f'<path d="M{x} {y}{shape}Z" fill="{color}"/>')


def stage(y, number, title, caption, color):
    box(24, y, 46, 34, color, color, 5)
    text(47, y + 24, number, 20, "white", True, True, "middle")
    text(84, y + 26, title, 26, NAVY, True)
    text(1134, y + 24, caption, 17, MUTED, align="end")


# Data products are subordinate to providers. The file column is relative to each branch.
stage(22, "01", "Collect and reduce", "GitHub Actions   /   scheduled checks in UTC", BLUE)
box(24, 76, 1112, 40, "#DFEBF5", "none", 4)
for x, title in [(42, "PROVIDER  /  PRODUCTS"), (501, "WORKFLOW"), (774, "BRANCH  /  ARTIFACTS")]:
    text(x, 102, title, 16, BLUE, True)
feeds = [
    ("University of Utah Weather Center",
     ["Utah Snow Ensemble, lake effect", "RRFS Snow Ensemble plumes · opt-in"],
     "plumes.yml", "Hourly at :41", "plumes", ["ens/<run>/   rrfs/<run>/", "latest/alta.md"]),
    ("Open-Meteo",
     ["IFS ENS, AIFS ENS, GEFS, AI GEFS,", "WeatherNext 2  +  NBM baseline"],
     "flow.yml", "Hourly at :47", "flow", ["latest/{summary,trend,nbm}.md", "runs/nbm/<snapshot>.json"]),
    ("NRCS SNOTEL", ["Water, depth and temperature · 11 stations"],
     "obs.yml", "13:05 / 15:05 / 22:05", "obs", ["daily/   latest/obs.md"]),
    ("Resort and station archives", ["Alta.com daily records and NRCS SNOTEL"],
     "climo.yml", "Monday at 09:37", "climo", ["latest/climo.md"]),
]
y = 116
for provider, products, job, frequency, branch, files in feeds:
    h = 49 + 25 * len(products)
    mid = y + h // 2
    text(42, y + 30, provider, 20, INK, True)
    for j, product in enumerate(products):
        text(42, y + 55 + 25 * j, product, 18, MUTED)
    box(490, mid - 28, 217, 56, GRAY, RULE, 6)
    text(598, mid - 3, job, 18, INK, True, True, "middle")
    text(598, mid + 19, frequency, 16, MUTED, align="middle")
    for start in (442, 712):
        line(f"M{start} {mid}h30", BLUE, 2)
        arrow(start + 39, mid, "right")
    text(774, y + 30, branch, 20, BLUE, True, True)
    for j, path in enumerate(files):
        text(774, y + 55 + j * 24, path, 17, INK, mono=True)
    line(f"M1092 {mid}H1120", BLUE, 2)
    svg.append(f'<circle cx="1120" cy="{mid}" r="4" fill="{BLUE}"/>')
    y += h
    line(f"M24 {y}H1136")

# The four branches feed the scheduled scan. Keep this bus clear of the stage heading.
line("M1120 165V487H580V561", BLUE, 2)
arrow(580, 573, "down")
stage(514, "02", "Forecast and issue", "Scheduled Claude scan   /   10:00 and 17:17 MT", TEAL)
box(386, 575, 388, 364, NAVY, NAVY, 10)
text(580, 611, "pipeline/SCAN.md", 23, "white", True, True, "middle")
text(580, 641, "Read plumes, flow, obs and climo¹", 18, "#D2E4F2", align="middle")
for i, (title, detail) in enumerate([
    ("Check coverage", "Cycles, valid hours and missing data"),
    ("Resolve storm phases", "Pattern, model trust and analogs"),
    ("Estimate conditions", "Range, confidence, density and wind"),
    ("GO / WATCH / SKIP", "Trip threshold, best window and access"),
]):
    top = 659 + 68 * i
    line(f"M407 {top}H753", "#43627B")
    text(410, top + 27, title, 20, "#82E1D1", True)
    text(410, top + 51, detail, 17, "white")

for top, title, rows in [
    (575, "Direct reads", ["NWS, resort and expert reports", "Utah Weather Center, as needed", "HRRR-Snow · RRFS charts"]),
    (774, "Evidence on main", ["Playbook and phase index", "Season note and decisions", "Open logs and prior briefs"]),
]:
    box(24, top, 316, 165, MINT, "none", 7)
    line(f"M25 {top + 4}v157", TEAL, 4)
    text(42, top + 34, title, 20, TEAL, True)
    for j, row in enumerate(rows):
        text(42, top + 69 + 31 * j, row, 17, INK)
    line(f"M340 {top + 82}h32", TEAL, 2.5)
    arrow(384, top + 82, "right", TEAL)
line("M775 757H797", TEAL, 2.5)
arrow(810, 757, "right", TEAL)
box(812, 575, 324, 364, GRAY, RULE, 7)
text(831, 612, "Issue records on main", 21, TEAL, True)
text(831, 641, "Paths relative to live/", 17, MUTED)
for i, (path, desc) in enumerate([
    ("briefs/<date>.md", "Call and afternoon update"),
    ("briefs/<date>.inputs.json", "Runs, snapshot and stations"),
    ("forecasts.csv", "Amounts, intervals and source"),
    ("<region>-<date>.md", "Storm log and trip reasoning"),
    ("radar.md", "Daily regional calls"),
]):
    text(831, 682 + i * 54, path, 17, BLUE, True, True)
    text(831, 705 + i * 54, desc, 17, MUTED)

text(26, 965, "¹ Read climo at WATCH or higher. HRRR and deterministic RRFS charts are on demand.", 16, MUTED)
stage(990, "03", "Verify", "", RUST)
line("M975 939V1007H296V1031M864 1007V1031", RUST, 2)
for x in (296, 864):
    arrow(x, 1043, "down", RUST)
for x, name, desc, path in [
    (24, "Trip decision  /  within two days", "Check snow quality, openings and the call.",
     "Storm log  →  cases/INDEX.md  →  playbook"),
    (592, "Forecast water  /  obs.yml", "Score against stations and eligible NBM pairs.",
     "scores/ledger.csv  →  latest/scorecard.md"),
]:
    box(x, 1044, 544, 99, "#FBF3ED", "none", 6)
    text(x + 16, 1071, name, 20, RUST, True)
    text(x + 16, 1101, desc)
    text(x + 16, 1127, path, 16, INK, mono=True)

svg.append("</svg>")
Path(__file__).with_name("architecture.svg").write_bytes(("\n".join(svg) + "\n").encode("utf-8"))
