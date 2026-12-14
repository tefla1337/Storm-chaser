#!/usr/bin/env python3
"""Build docs/img/lifecycle.svg from the documented workflows and scan procedure.

Run from the repository root with python3 docs/img/make_lifecycle.py.
"""
from pathlib import Path
from xml.sax.saxutils import escape

INK, MUTED, RULE = "#152535", "#46596A", "#BFCCD6"
BLUE, PALE, GRAY = "#155887", "#EDF5FB", "#F5F7F9"
RUST = "#90421E"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="862" '
    'viewBox="0 0 1160 862" role="img" aria-labelledby="title desc">',
    '<title id="title">One storm by lead time</title>',
    '<desc id="desc">Read down from radar to verification. Each stage lists its guidance, decision and record. The lower axis shows planning and decision windows in days before skiing.</desc>',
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


text(28, 43, "One storm by lead time", 28, INK, True)
text(1132, 42, "The forecast window can span several decision stages", 17, MUTED, align="end")

# playbook/model-trust.md and pipeline/SCAN.md. Stage durations are not a linear scale.
for x, label in [(47, "STAGE"), (231, "GUIDANCE"), (550, "DECISION"), (869, "RECORD")]:
    text(x, 88, label, 16, MUTED, True)

stages = [
    ("RADAR", "7–14 days out",
     ("Global ensembles", "Track, timing, agreement"),
     ("Is there a storm signal?", "Keep totals out of the call."),
     ("radar.md", "Pattern and dates")),
    ("WATCH", "4–6 days out",
     ("24 / 48 h trend, plumes", "Closest cases, climatology"),
     ("Is a trip plausible?", "Compare rarity and base."),
     ("live/<region>-<date>.md", "Open the storm log")),
    ("COMMIT", "2–3 days out",
     ("Utah ensemble, NBM, NWS", "RRFS and HRRR if in range"),
     ("GO or SKIP for Tiers 1–2", "Compare with the blind call."),
     ("forecasts.csv", "Log both forecasts")),
    ("EXECUTE", "0–1 day out",
     ("Observations, HRRR, RRFS", "Lift, road and hazard reports"),
     ("Decide the Colorado trip", "Recheck wind and openings."),
     ("Brief and storm log", "Timing and access changes")),
    ("VERIFY", "1–2 days after",
     ("Station and resort reports", "Observed terrain openings"),
     ("Did the call hold up?", "Separate amount from access."),
     ("cases/INDEX.md", "Index verified phases")),
]
for i, (stage, lead, tools, decision, record) in enumerate(stages):
    y = 103 + i * 77
    box(28, y, 1104, 77, "white" if i % 2 == 0 else GRAY)
    color = [BLUE, BLUE, "#006A65", "#006A65", RUST][i]
    fill = [PALE, PALE, "#E6F5F1", "#E6F5F1", "#FBF2EC"][i]
    box(28, y, 184, 77, fill)
    line(f"M30 {y + 1}v75", color, 4)
    text(46, y + 32, stage, 19, color, True)
    text(46, y + 57, lead, 17, MUTED)
    for x, pair in [(231, tools), (550, decision), (869, record)]:
        code = x == 869 and "." in pair[0]
        text(x, y + 32, pair[0], 16 if code else 18, INK, True, code)
        text(x, y + 57, pair[1], 17, MUTED)
for x in (531, 850):
    line(f"M{x} 103V488")

# Trip notice and commitment windows from playbook/decide.md.
text(28, 535, "Trip decisions", 22, INK, True)
text(1132, 534, "Days before the target ski day", 17, MUTED, align="end")
for day in range(7, -1, -1):
    x = 252 + (7 - day) * 110
    text(x + 55, 569, str(day) if day else "Ski day", 17, MUTED, True, align="middle")
    line(f"M{x} 582V738", RULE, 1, "3 4")
for y in (582, 634, 686, 738):
    line(f"M28 {y}H1132")


def window(y, start, end, label, commit=False):
    x, w = 252 + (7 - start) * 110, (start - end + 1) * 110
    box(x + 3, y - 18, w - 6, 36, BLUE if commit else PALE, BLUE)
    text(x + w / 2, y + 6, label, 17, "white" if commit else BLUE, True, align="middle")


for i, title in enumerate(["Tier 1   Long trip", "Tier 2   Short trip", "Tier 3   Colorado"]):
    text(32, 614 + 52 * i, title, 18, INK, True)
window(608, 7, 5, "Soft plan")
window(660, 5, 4, "Heads-up")
for y in (608, 660):
    window(y, 3, 2, "Commit or skip", True)
window(712, 2, 2, "Compare")
window(712, 1, 1, "Decide", True)
window(712, 0, 0, "Recheck")

# These maxima are measured from initialization, not the time of the scan.
box(28, 761, 1104, 78, "#132F48", "none")
text(46, 793, "Extended runs", 19, "#82E1D1", True)
text(235, 793, "RRFS deterministic  84 h     /     RRFS ensemble  60 h     /     HRRR  48 h", 20, "white", True)
text(46, 820, "From 00, 06, 12 or 18 UTC initialization. Check the actual valid hours before comparing storm phases.", 17, "white")

svg.append("</svg>")
Path(__file__).with_name("lifecycle.svg").write_bytes(("\n".join(svg) + "\n").encode("utf-8"))
