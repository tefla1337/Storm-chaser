#!/usr/bin/env python3
"""Draw the trip decision windows from ROADMAP.md §1 and playbook/decide.md.

Run with python3 docs/img/make_lifecycle.py. No external dependencies.
"""
from pathlib import Path
from xml.sax.saxutils import escape

NIGHT, GRID, WHITE = "#0C2438", "#345064", "#F5FBFF"
ICE, TEAL, SUN = "#BDD6E4", "#7FE3D1", "#FFCA70"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="458" '
    'viewBox="0 0 1080 458" role="img" aria-labelledby="title desc">',
    '<title id="title">When to make the call</title>',
    '<desc id="desc">Plan the long trip 5–7 days out and flag solo trips 4–5 days out. '
    'Decide both 2–3 days out. Look at Colorado 1–2 days out and decide the day before.</desc>',
    f'<rect width="1080" height="458" fill="{NIGHT}"/>',
]


def label(x, y, text, size=22, color=WHITE, weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
               f'font-family="Arial, Helvetica, sans-serif" font-weight="{weight}" '
               f'text-anchor="{anchor}">{escape(text)}</text>')


# A schematic mountain horizon separates the title from the time axis.
svg += [
    f'<circle cx="901" cy="71" r="43" fill="{SUN}"/>',
    '<path fill="#28506A" d="M475 126L558 90 582 98 663 60 683 64 715 48 825 94 '
    '922 58 947 68 1011 41 1030 51 1080 31V126Z"/>',
    '<path fill="#5787A1" d="M529 126L643 83 659 87 694 72 759 94 796 77 '
    '832 85 870 74 956 101 1020 65 1080 90V126Z"/>',
    '<path fill="#ACCEDD" d="M604 126L705 85 724 86 803 27 827 53 837 51 884 87 '
    '916 95 976 65 995 83 1037 96 1080 85V126Z"/>',
    '<path fill="#F5FBFF" d="M643 118L705 85 724 86 803 27 782 65 751 83 769 65 '
    '716 103 711 96ZM803 27L827 53 837 51 864 73 833 63 830 70ZM916 95L976 65 958 87 960 79Z"/>',
    '<path fill="#21435C" d="M594 126L683 105 707 109 741 96 807 56 800 74 829 91 '
    '842 81 874 101 904 110 966 88 997 107 1080 77V126Z"/>',
    '<path fill="#132F47" d="M654 126L775 97 792 99 809 88 888 116 913 110 934 113 '
    '990 95 1010 98 1080 71V126Z"/>',
]
label(36, 47, "STORM CHASER     /     TRIP PLANNING", 17, TEAL, 700)
label(34, 96, "When to make the call", 42, WHITE, 700)

# One column per lead day. Use inclusive bounds for every tier.
LEFT, STEP = 280, 110
label(36, 166, "DAYS OUT", 18, ICE, 700)
for i, day in enumerate(range(7, 0, -1)):
    x = LEFT + i * STEP
    label(x + STEP // 2, 167, str(day), 23, WHITE, 700, "middle")
    svg.append(f'<path d="M{x} 184V436" stroke="{GRID}" stroke-dasharray="4 5"/>')
for y in (126, 184, 268, 352, 436):
    svg.append(f'<path d="M30 {y}H1050" stroke="{GRID}"/>')


def window(y, first, last, text, fill):
    left = LEFT + (7 - first) * STEP
    width = (first - last + 1) * STEP
    svg.append(f'<rect x="{left + 5}" y="{y - 25}" width="{width - 10}" '
               f'height="50" rx="7" fill="{fill}"/>')
    label(left + width // 2, y + 7, text, 21, NIGHT, 700, "middle")


for i, (trip, start, stop, action) in enumerate([
    ("Long trip", 7, 5, "Soft plan"),
    ("Solo trip", 5, 4, "Heads-up"),
    ("Colorado day", 2, 2, "Check"),
]):
    y = 226 + 84 * i
    label(36, y - 9, f"TIER {i + 1}", 16, ICE, 700)
    label(35, y + 19, trip, 25, WHITE, 700)
    window(y, start, stop, action, TEAL)
    if i < 2:
        window(y, 3, 2, "Decide", SUN)
    else:
        window(y, 1, 1, "Decide", SUN)

svg.append("</svg>")
Path(__file__).with_name("lifecycle.svg").write_bytes(("\n".join(svg) + "\n").encode("utf-8"))
