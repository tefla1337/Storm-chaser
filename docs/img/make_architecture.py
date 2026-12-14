#!/usr/bin/env python3
"""Build docs/img/architecture.svg from the documented workflows and scan procedure.

Run from the repository root with python3 docs/img/make_architecture.py.
"""
from pathlib import Path
from xml.sax.saxutils import escape

INK, MUTED, RULE = "#152535", "#46596A", "#BFCCD6"
BLUE, PALE, GRAY = "#155887", "#EDF5FB", "#F5F7F9"
RUST = "#90421E"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="942" '
    'viewBox="0 0 1160 942" role="img" aria-labelledby="title desc">',
    '<title id="title">Forecast pipeline and verification</title>',
    '<desc id="desc">Four generated branches, expert reads and case evidence inform the scan. The brief and issue record support separate reviews of the trip and forecast water.</desc>',
    '<rect width="100%" height="100%" fill="white"/>',
]


def text(x, y, s, size=18, color=INK, bold=False, mono=False, align="start"):
    font = "Consolas, Liberation Mono, monospace" if mono else "Arial, Helvetica, sans-serif"
    weight = 700 if bold else 400
    svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
               f'font-weight="{weight}" fill="{color}" text-anchor="{align}">{escape(s)}</text>')


def box(x, y, w, h, fill="white", stroke=RULE):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>')


def line(d, color=RULE, width=1, dash="none"):
    svg.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" '
               f'stroke-dasharray="{dash}" fill="none"/>')


def arrow(x, y, direction, color=BLUE):
    shape = {"right": "l-10 -5v10", "down": "l-5 -10h10", "up": "l-5 10h10"}[direction]
    svg.append(f'<path d="M{x} {y}{shape}Z" fill="{color}"/>')


text(28, 42, "System architecture", 28, INK, True)
text(1130, 41, "Workflow schedules in UTC   /   Forecast times in MT", 17, MUTED, align="end")
for x, label in [(30, "SOURCE"), (370, "GITHUB ACTIONS"), (682, "GENERATED BRANCH  /  FILES")]:
    text(x, 85, label, 16, MUTED, True)

# .github/workflows/*.yml. Dispatches can also run the jobs between cron checks.
feeds = [
    ("University of Utah", "Snow Ensemble, lake effect", "plumes.yml", "Hourly at :41",
     "plumes", "ens/<run>/  ·  latest/alta.md"),
    ("Open-Meteo", "Five ensembles and NBM", "flow.yml", "Hourly at :47",
     "flow", "latest/{summary,trend,nbm}.md"),
    ("NRCS SNOTEL", "Station water and depth", "obs.yml", "13:05  /  15:05  /  22:05",
     "obs", "daily/  ·  latest/obs.md"),
    ("Alta-Collins and SNOTEL", "Historical daily records", "climo.yml", "Monday at 09:37",
     "climo", "latest/climo.md"),
]
for i, (source, data, job, cadence, branch, files) in enumerate(feeds):
    y = 98 + 66 * i
    box(28, y, 286, 66, GRAY)
    text(42, y + 27, source, 19, INK, True)
    text(42, y + 51, data, 17, MUTED)
    box(358, y, 268, 66)
    text(372, y + 27, job, 19, INK, True, True)
    text(372, y + 51, cadence, 17, MUTED)
    box(670, y, 427, 66, PALE)
    text(684, y + 27, branch, 19, BLUE, True, True)
    text(684, y + 51, files, 17, INK, mono=True)
    for left in (314, 626):
        line(f"M{left} {y + 33}h34", BLUE, 2)
        arrow(left + 42, y + 33, "right")
    line(f"M1097 {y + 33}H1128", BLUE, 2)
line("M1128 131V387H580V408", BLUE, 2)
arrow(580, 417, "down")
text(28, 395, "Inputs read directly by the scheduled scan", 17, MUTED)

# The two inputs at left bypass ingest. The scan commits its artifacts together.
for y, title, rows in [
    (418, "Expert reads", ["NWS discussions, OpenSnow", "WeatherBell, resort reports", "Forecaster posts and blogs"]),
    (578, "Evidence on main", ["playbook/  ·  cases/INDEX.md", "live/season-*.md", "DECISIONS.md  ·  open logs"]),
]:
    box(28, y, 315, 142, GRAY)
    text(44, y + 33, title, 20, INK, True)
    for i, row in enumerate(rows):
        text(44, y + 65 + 26 * i, row, 16 if y == 578 else 18, INK, mono=y == 578)
    line(f"M343 {y + 71}h31", BLUE, 2)
    arrow(383, y + 71, "right")

box(385, 418, 390, 302, PALE, BLUE)
text(404, 452, "Claude  /  pipeline/SCAN.md", 21, BLUE, True)
text(404, 480, "10:00 scan   ·   17:17 second look", 18, MUTED)
line("M404 496H756")
for i, step in enumerate([
    "Check run age and coverage",
    "Identify the pattern and phases",
    "Select guidance for each phase",
    "Compare similar historical phases",
    "Set range, center and confidence",
    "Assess ski quality and access",
    "Apply trip criteria and pick a day",
], 1):
    text(403, 496 + 29 * i, str(i).zfill(2), 16, BLUE, True, True)
    text(439, 496 + 29 * i, step)
line("M775 569H806", BLUE, 2)
arrow(815, 569, "right")

box(817, 418, 315, 302)
text(833, 452, "main  /  live/", 20, INK, True, True)
for i, (path, role) in enumerate([
    ("briefs/<date>.md", "Brief and afternoon update"),
    ("briefs/<date>.inputs.json", "Runs, snapshot and stations"),
    ("forecasts.csv", "Site, dates, source and range"),
    ("<region>-<date>.md", "Storm log and trip decision"),
    ("radar.md", "Daily regional calls"),
]):
    text(833, 486 + 49 * i, path, 16, BLUE, True, True)
    text(833, 508 + 49 * i, role, 17, MUTED)

# Verification is a review of evidence, not automatic promotion of rules.
line("M975 720V744H308V758M975 744V758", BLUE, 2)
for x in (308, 975):
    arrow(x, 766, "down")
line("M92 768V729", RUST, 2, "5 4")
arrow(92, 721, "up", RUST)
for x, heading, rows in [
    (28, "Storm review  /  live log", [
        "Check snow, openings and the travel call.",
        "Index verified phases in cases/INDEX.md.",
        "Reassess the rule against supporting and contrary cases."]),
    (592, "Water verification  /  obs.yml", [
        "score_forecasts.py reads issue records, flow and obs.",
        "Record scores and revisions in scores/ledger.csv.",
        "Publish matched comparisons in latest/scorecard.md."]),
]:
    box(x, 768, 540, 148, GRAY)
    text(x + 16, 803, heading, 21, RUST if x == 28 else INK, True)
    for i, row in enumerate(rows):
        text(x + 16, 836 + i * 28, row, 18)

svg.append("</svg>")
Path(__file__).with_name("architecture.svg").write_bytes(("\n".join(svg) + "\n").encode("utf-8"))
