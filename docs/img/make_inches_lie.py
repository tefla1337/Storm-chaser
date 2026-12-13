#!/usr/bin/env python3
"""Builds docs/img/inches-lie.svg: same app, different day (density stack + wind)."""
import sys, random
from xml.sax.saxutils import escape

OUT = sys.argv[1]
W, H = 1200, 620
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
NAVY, SLATE, LINE = "#14233B", "#5A6A82", "#D5DEEA"
RED, GREEN = "#D64F4A", "#2E9E6A"
o = []; a = o.append
random.seed(4)


def text(x, y, s, size=14, color=NAVY, weight=400, anchor="start"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
      f'text-anchor="{anchor}">{escape(s)}</text>')


def layer(x, y, w, h, kind):
    """kind: light (fluffy), dense (heavy, wet), base (old snow), crust."""
    fills = {"light": "#FFFFFF", "dense": "#AFC0D6", "base": "#DDE5EF", "wind": "#8FA3BE"}
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fills[kind]}" stroke="#C3CFDF" stroke-width="1"/>')
    if kind == "light":
        for _ in range(int(w * h / 260)):
            cx, cy = x + random.uniform(6, w - 6), y + random.uniform(5, h - 5)
            a(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{random.uniform(1.4, 2.6):.1f}" fill="#BFD3EE"/>')
    elif kind in ("dense", "wind"):
        for i in range(int(h / 9)):
            yy = y + 6 + i * 9
            a(f'<line x1="{x+6}" y1="{yy}" x2="{x+w-6}" y2="{yy}" stroke="#90A4BF" stroke-width="1.2" opacity="0.7"/>')


def wind(x, y):
    for i, dx in enumerate((0, 24, 8)):
        yy = y + i * 16
        a(f'<path d="M{x+dx},{yy} h70 q18,0 18,-10 q0,-10 -10,-10" fill="none" stroke="{SLATE}" '
          f'stroke-width="3" stroke-linecap="round"/>')


def sun(x, y):
    a(f'<circle cx="{x}" cy="{y}" r="18" fill="#F4B63A"/>')
    for k in range(8):
        import math
        ang = k * math.pi / 4
        a(f'<line x1="{x+26*math.cos(ang):.1f}" y1="{y+26*math.sin(ang):.1f}" x2="{x+36*math.cos(ang):.1f}" '
          f'y2="{y+36*math.sin(ang):.1f}" stroke="#F4B63A" stroke-width="3.5" stroke-linecap="round"/>')


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">')
a(f'<rect width="{W}" height="{H}" rx="22" fill="#F4F8FD"/>')
text(40, 56, "Why the inches lie", 30, NAVY, 800)
text(40, 86, "Two storms as an app shows them, and as they actually ski. Storm Chaser forecasts the second part.", 16, SLATE)

panels = [
    dict(x=40, big='30"', title="The \"huge\" storm", tag="SKIP", tagc=RED,
         stack=[("base", 60, "old snow"), ("light", 55, "cold, light snow first"),
                ("dense", 80, "then warm, heavy snow on top"), ("wind", 18, "wind-packed crust")],
         notes=["Upside down: heavy snow on light snow", "70 mph wind on the ridges: lifts on hold",
                "Skis like wet cement and wind board"], icon="wind"),
    dict(x=620, big='12"', title="The modest storm", tag="GO", tagc=GREEN,
         stack=[("base", 60, "deep, soft base from earlier storms"), ("dense", 35, "a little heavier snow first"),
                ("light", 85, "then cold, light snow on top")],
         notes=["Right side up: light snow on dense", "Then a cold, calm, sunny day",
                "Skis like the best day of the season"], icon="sun"),
]
for p in panels:
    x = p["x"]
    a(f'<rect x="{x}" y="112" width="540" height="476" rx="18" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>')
    text(x + 28, 160, p["big"], 44, NAVY, 800)
    text(x + 28 + (88 if p["big"] == '30"' else 78), 152, p["title"], 18, NAVY, 700)
    text(x + 28 + (88 if p["big"] == '30"' else 78), 174, "what the app shows", 13, SLATE)
    tw = 22 + 9.5 * len(p["tag"])
    a(f'<rect x="{x+512-tw}" y="134" width="{tw}" height="28" rx="14" fill="{p["tagc"]}"/>')
    text(x + 512 - tw / 2, 153, p["tag"], 14, "#FFFFFF", 800, "middle")
    # snow column, drawn bottom-up
    cx, cw, bottom = x + 40, 190, 420
    y = bottom
    for kind, h, label in p["stack"]:
        y -= h
        layer(cx, y, cw, h, kind)
        a(f'<line x1="{cx+cw+6}" y1="{y+h/2}" x2="{cx+cw+22}" y2="{y+h/2}" stroke="{LINE}" stroke-width="1.5"/>')
        text(cx + cw + 28, y + h / 2 + 5, label, 12.5, SLATE)
    a(f'<line x1="{cx-12}" y1="{bottom}" x2="{cx+cw+12}" y2="{bottom}" stroke="{NAVY}" stroke-width="2"/>')
    if p["icon"] == "wind":
        wind(x + 418, 222)
    else:
        sun(x + 460, 250)
    a(f'<line x1="{x+28}" y1="448" x2="{x+512}" y2="448" stroke="{LINE}" stroke-width="1.5"/>')
    ny = 482
    for n in p["notes"]:
        a(f'<circle cx="{x+36}" cy="{ny-5}" r="4" fill="{p["tagc"]}"/>')
        text(x + 50, ny, n, 15.5, NAVY, 500)
        ny += 30
a('</svg>')
open(OUT, "w").write("\n".join(o))
