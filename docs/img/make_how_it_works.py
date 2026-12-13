#!/usr/bin/env python3
"""Builds docs/img/how-it-works.svg for the Storm Chaser README."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
W, H = 1200, 860
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
NAVY, SLATE, LINE = "#14233B", "#5A6A82", "#D5DEEA"
BLUE, GREEN, AMBER, RED, PURPLE, TEAL = "#2F6FDE", "#2E9E6A", "#E09B12", "#D64F4A", "#7458C9", "#1C8C9C"

o = []
a = o.append


def text(x, y, s, size=14, color=NAVY, weight=400, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    a(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
      f'text-anchor="{anchor}"{st}>{escape(s)}</text>')


def lines(x, y, rows, size=14, color=NAVY, gap=20, weight=400):
    for i, r in enumerate(rows):
        text(x, y + i * gap, r, size, color, weight)


def bullets(x, y, items, color, size=14, gap=21, sub_gap=19):
    """items: list of lists (first line gets the dot, the rest are continuation lines)."""
    cy = y
    for it in items:
        a(f'<circle cx="{x+4}" cy="{cy-5}" r="3.2" fill="{color}"/>')
        for j, ln in enumerate(it):
            text(x + 16, cy, ln, size, NAVY if j == 0 else SLATE)
            cy += sub_gap if j < len(it) - 1 else gap
        cy += 6
    return cy


def card(x, y, w, h, n, title, kicker, color):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="{color}"/>')
    a(f'<circle cx="{x+30}" cy="{y+40}" r="15" fill="{color}"/>')
    text(x + 30, y + 46, str(n), 16, "#FFFFFF", 700, "middle")
    text(x + 54, y + 46, title, 19, NAVY, 800)
    lines(x + 20, y + 78, kicker, 13.5, SLATE, 18)


def arrow(x1, y1, x2, y2, color=SLATE):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2-9}" y2="{y2}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    a(f'<path d="M{x2},{y2} l-12,-7 l0,14 z" fill="{color}"/>')


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">')
a('<defs>'
  '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
  '<stop offset="0" stop-color="#EEF4FC"/><stop offset="1" stop-color="#F9FBFE"/></linearGradient>'
  '<linearGradient id="mtn" x1="0" y1="0" x2="0" y2="1">'
  '<stop offset="0" stop-color="#DCE6F3"/><stop offset="1" stop-color="#EEF3FA"/></linearGradient>'
  '<filter id="sh" x="-10%" y="-10%" width="120%" height="130%">'
  '<feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#14233B" flood-opacity="0.10"/></filter>'
  '</defs>')
a(f'<rect width="{W}" height="{H}" rx="22" fill="url(#sky)"/>')
# mountains in the background
a('<path d="M0,760 L120,640 L190,690 L300,560 L380,640 L470,590 L560,680 L650,600 L760,520 L850,620 '
  'L930,580 L1030,650 L1110,600 L1200,660 L1200,860 L0,860 Z" fill="url(#mtn)"/>')
a('<path d="M300,560 L330,588 L312,585 L300,600 L288,584 L272,588 Z M760,520 L792,552 L774,548 L760,566 '
  'L746,548 L728,552 Z" fill="#FFFFFF" opacity="0.9"/>')

# header
text(40, 58, "How Storm Chaser decides", 30, NAVY, 800)
text(40, 88, "Every morning, one question: is any storm worth the drive, which day should I ski, and how sure are we?",
     16, SLATE)

# cards
CY, CH, CW = 118, 430, 262
xs = [40, 330, 620, 910]
a('<g filter="url(#sh)">')
card(xs[0], CY, CW, CH, 1, "GATHER", ["Robots fetch the data before", "breakfast. Free and automatic."], BLUE)
card(xs[1], CY, CW, CH, 2, "WEIGH", ["Read it all against a playbook", "built from past storms."], TEAL)
card(xs[2], CY, CW, CH, 3, "DECIDE", ["One call per place, on my", "phone by about 10 am."], GREEN)
card(xs[3], CY, CW, CH, 4, "KEEP SCORE", ["Write the call down before the", "storm. Check it after."], AMBER)
a('</g>')

by = CY + 136
bullets(xs[0] + 22, by, [
    ["5 global forecast models,", "each run dozens of times"],
    ["University of Utah snow", "forecasts for Alta"],
    ["The National Weather", "Service's baseline forecast"],
    ["Snow measured at 11", "mountain weather stations"],
    ["What the human experts", "say: NWS, OpenSnow, local", "forecasters"],
], BLUE)
bullets(xs[1] + 22, by, [
    ["8 storm patterns and what", "each does to the skiing"],
    ["Which forecast to trust,", "for which kind of storm"],
    ["41 past storms (2016–26),", "167 storm phases to compare"],
    ["Each forecaster's track", "record: who runs high or low"],
    ["Will it ski? Light snow on top,", "wind, snow level, base, roads"],
], TEAL)
bullets(xs[3] + 22, by, [
    ["Every call is logged before", "the snow starts"],
    ["Scored automatically against", "what actually fell"],
    ["Compared with the NWS", "baseline: are we adding", "anything?"],
    ["Honest about misses", "(Alta, Dec 12: called 9–14\",", "got 17\")"],
], AMBER)

# phone mock in DECIDE
px, py = xs[2] + 46, CY + 128
a(f'<rect x="{px}" y="{py}" width="170" height="232" rx="22" fill="{NAVY}"/>')
a(f'<rect x="{px+8}" y="{py+12}" width="154" height="208" rx="15" fill="#FFFFFF"/>')
a(f'<rect x="{px+63}" y="{py+4}" width="44" height="4" rx="2" fill="#3A4C68"/>')
text(px + 85, py + 34, "Daily brief", 12, SLATE, 700, "middle")
rows = [("Jackson", "WATCH", AMBER, "ski Wed, the calm", "cold morning after"),
        ("Alta", "SKIP", RED, "one-and-done storm", ""),
        ("Colorado", "NO TRIP", SLATE, "Steamboat best, but", "terrain is tiny")]
ry = py + 58
for name, tag, col, l1, l2 in rows:
    text(px + 20, ry, name, 13, NAVY, 700)
    tw = 12 + 8.2 * len(tag)
    a(f'<rect x="{px+150-tw}" y="{ry-13}" width="{tw}" height="18" rx="9" fill="{col}"/>')
    text(px + 150 - tw / 2, ry, tag, 10.5, "#FFFFFF", 800, "middle")
    text(px + 20, ry + 17, l1, 11, SLATE)
    if l2:
        text(px + 20, ry + 31, l2, 11, SLATE)
    ry += 58 if l2 else 44
text(xs[2] + CW / 2, CY + 392, "Plus the best day, how sure,", 13.5, NAVY, 600, "middle")
text(xs[2] + CW / 2, CY + 411, "and how it will actually ski.", 13.5, NAVY, 600, "middle")

for i in range(3):
    arrow(xs[i] + CW + 4, CY + 215, xs[i + 1] - 4, CY + 215)

# learn loop: from KEEP SCORE back to WEIGH
ly = CY + CH + 62
x4, x2 = xs[3] + CW / 2, xs[1] + CW / 2
a(f'<path d="M{x4},{CY+CH+2} L{x4},{ly} L{x2},{ly} L{x2},{CY+CH+12}" fill="none" stroke="{PURPLE}" '
  f'stroke-width="3.5" stroke-dasharray="2 9" stroke-linecap="round"/>')
a(f'<path d="M{x2},{CY+CH+2} l-8,13 l16,0 z" fill="{PURPLE}"/>')
pw = 560
pxl = (x2 + x4) / 2 - pw / 2
a(f'<rect x="{pxl}" y="{ly-30}" width="{pw}" height="60" rx="30" fill="#FFFFFF" stroke="{PURPLE}" stroke-width="2"/>')
a(f'<circle cx="{pxl+34}" cy="{ly}" r="15" fill="{PURPLE}"/>')
text(pxl + 34, ly + 6, "5", 16, "#FFFFFF", 700, "middle")
text(pxl + 60, ly - 5, "LEARN", 17, NAVY, 800)
text(pxl + 128, ly - 5, "Rules earn trust with evidence and lose it with misses.", 13.5, NAVY)
text(pxl + 60, ly + 16, "A critic run reviews the system twice a week; big trips get a blind second opinion.", 12.5, SLATE)

# trip tiers band
ty = 742
text(40, ty - 14, "BUILT AROUND REAL TRIPS", 12.5, SLATE, 800)
tiers = [("Tier 1", "The one long trip with Sarah", "(and the dog): plan 5–7 days out", "#2F6FDE"),
         ("Tier 2", "Solo trips to Alta or Jackson:", "must clearly beat Colorado", "#1C8C9C"),
         ("Tier 3", "Colorado day trips:", "timing is everything", "#2E9E6A")]
tw_ = 362
for i, (t1, l1, l2, col) in enumerate(tiers):
    x = 40 + i * (tw_ + 17)
    a(f'<rect x="{x}" y="{ty}" width="{tw_}" height="72" rx="14" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>')
    a(f'<rect x="{x+16}" y="{ty+18}" width="66" height="36" rx="10" fill="{col}"/>')
    text(x + 49, ty + 42, t1, 14, "#FFFFFF", 800, "middle")
    text(x + 96, ty + 32, l1, 14, NAVY, 600)
    text(x + 96, ty + 52, l2, 13.5, SLATE)

a('</svg>')
open(OUT, "w").write("\n".join(o))
