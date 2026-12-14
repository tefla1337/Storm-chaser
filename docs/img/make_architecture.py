#!/usr/bin/env python3
"""Draw the scan and its two verification paths from SCAN.md and live/_template.md.

Run with python3 docs/img/make_architecture.py. No external dependencies.
"""
from pathlib import Path
from xml.sax.saxutils import escape

INK, BODY, PAPER = "#0C2438", "#324F65", "#EFF6FA"
TEAL, MINT, SUN = "#06685F", "#7FE3D1", "#FFCA70"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="628" '
    'viewBox="0 0 1080 628" role="img" aria-labelledby="title desc">',
    '<title id="title">From the daily scan to verification</title>',
    '<desc id="desc">Weather data, forecasters and the playbook inform the brief. '
    'Storm logs check the trip call against conditions. The automated scorecard checks '
    'logged water forecasts against SNOTEL, with matching National Blend runs as a baseline.</desc>',
    f'<rect width="1080" height="628" fill="{PAPER}"/>',
]


def label(x, y, text, size=21, color=BODY, weight=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
               f'font-family="Arial, Helvetica, sans-serif" font-weight="{weight}">{escape(text)}</text>')


def arrow(x, top, bottom):
    svg.append(f'<path d="M{x} {top}V{bottom - 5}" stroke="{TEAL}" stroke-width="3"/>')
    svg.append(f'<path d="M{x} {bottom}l-8 -10h16Z" fill="{TEAL}"/>')


def panel(x, y, w, h):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
               'fill="#FFFFFF" stroke="#C4D8E2" stroke-width="2"/>')


# The three input groups reach the same scan through different routes.
inputs = [
    ("GITHUB ACTIONS", "Weather data", "Ensembles, observations", "and historical thresholds"),
    ("DIRECT READS", "Local forecasts", "NWS discussions, expert", "posts and resort reports"),
    ("REPOSITORY", "Trip context", "Playbook, past storms", "and the season so far"),
]
for x, (source, name, line1, line2) in zip((30, 376, 722), inputs):
    panel(x, 28, 328, 158)
    label(x + 22, 64, source, 17, TEAL, 700)
    label(x + 22, 101, name, 27, INK, 700)
    label(x + 22, 134, line1)
    label(x + 22, 161, line2)
    arrow(x + 164, 187, 222)

svg.append(f'<rect x="30" y="224" width="1020" height="126" rx="12" fill="{INK}"/>')
label(56, 268, "DAILY SCAN    /    CLAUDE", 18, MINT, 700)
label(55, 316, "GO / WATCH / SKIP", 36, SUN, 700)
svg.append('<path d="M455 248V326" stroke="#507086" stroke-width="2"/>')
label(488, 277, "Which mountain and which morning?", 27, PAPER, 700)
label(488, 314, "Snow range, confidence and what could change", 21, PAPER)

for x in (279, 801):
    arrow(x, 350, 387)
    panel(x - 249, 390, 498, 210)

label(54, 429, "STORM LOG    /    TRIP REVIEW", 17, TEAL, 700)
label(54, 473, "Was the call right?", 29, INK, 700)
label(54, 513, "Check snow quality, terrain and access.")
label(54, 544, "Compare the best window with Colorado.")
label(54, 575, "Feed verified lessons into the playbook.")

label(576, 429, "SCORECARD    /    AUTOMATED", 17, TEAL, 700)
label(576, 473, "How close was the forecast?", 29, INK, 700)
label(576, 513, "Check water totals against SNOTEL.")
label(576, 544, "Compare with the National Blend only")
label(576, 575, "when the snapshot and hours match.")

svg.append("</svg>")
Path(__file__).with_name("architecture.svg").write_bytes(("\n".join(svg) + "\n").encode("utf-8"))
