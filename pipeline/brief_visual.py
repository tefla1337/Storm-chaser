"""Draw the daily brief's forecast picture from the rows already logged (Aybars, Dec 21 2026; pipeline/SCAN.md Write).

Usage: python3 pipeline/brief_visual.py --issued YYYY-MM-DD [--main MAIN] [--out DIR]
Writes DIR/YYYY-MM-DD.light.svg and .dark.svg (default live/briefs/) and prints the block to paste in the brief.
Standard library only; an SVG each for GitHub's light and dark pages, 390 units wide so it reads on a phone.

It makes no number of its own. Rows are band_score.system_ranged() (the ones `band_score.py --issued` prints), the
bands and odds are band_score.band() and chance(), so the picture and the text can't disagree.
- Top, week at a glance: resort rows, report-morning columns, the most likely inches, shaded by the odds of 6"+.
  A call for several mornings is one wide cell: the log holds one total for them, never a split by day.
- Below, one bar per call: thin bar = the range (snow_lo to snow_hi), thick bar = the likely band, line = most
  likely, with the 6"+ and 12"+ odds beside it. The left end is the bust side, the right end the upside.
- Lines the text leaves out (method.md §4): one under half the most likely shows chance() anyway; one past 1.5x the
  high end shows "≤5%". Where the shape doesn't apply the range is drawn and the odds say n/a.
"""
import argparse
import datetime as dt
import math
import pathlib
import sys
from html import escape

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as bs  # noqa: E402

# Fixed order, so a resort sits in the same place every day: name, and the stake where it isn't the headline.
SITES = {"CLN": ("Alta", ""), "JHRV": ("Jackson", "Rendezvous Bowl"), "GTFM": ("Targhee", ""),
         "STORM": ("Steamboat", "summit"), "CABTP": ("Winter Park", ""), "SCEC2": ("A-Basin", ""),
         "CO070": ("Copper", ""), "SMASS": ("Snowmass", "")}
THEMES = {"light": {"bg": "#ffffff", "ink": "#191919", "dim": "#5f5f5f", "grid": "#dcdcdc", "blue": "#257de0", "tail": 0.42},
          "dark": {"bg": "#191919", "ink": "#efefef", "dim": "#a8a8a8", "grid": "#3a3a3a", "blue": "#338ced", "tail": 0.6}}
W, PAD, NAME_W = 390, 10, 92
SHADE_MAX = 0.55          # share of blue at 100%: the text on top keeps its contrast in both themes


def calls(rows, issued):
    """[{site, first, last, lo, ml, hi, ok}] for the day's ranged system rows, in SITES order then by window."""
    import score_forecasts as sf
    out = []
    for r in bs.system_ranged(r for r in rows if (r.get("issued") or "").strip() == issued):
        first, last, _ = sf.snow_window(r)
        lo, ml, hi = (sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))
        out.append({"site": r["site"].strip(), "first": first, "last": last, "lo": lo, "ml": ml, "hi": hi,
                    "ok": bs.na_reason(lo, ml, hi) is None})
    order = list(SITES)
    return sorted(out, key=lambda c: (order.index(c["site"]) if c["site"] in SITES else 99, c["site"],
                                      c["first"], c["last"]))


def odds(c, t):
    """(share for shading, text) for reaching t inches."""
    if not c["ok"]:
        return None, "n/a"
    if t > 1.5 * c["hi"]:
        return 0.0, "≤5%"
    p = bs.chance(t, c["lo"], c["ml"], c["hi"])
    return p, f"{round(100 * p)}%"


def mix(a, b, w):
    """Hex colour w of the way from a to b."""
    pa, pb = (([int(x[i:i + 2], 16) for i in (1, 3, 5)]) for x in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * w):02x}" for p, q in zip(pa, pb))


def lanes(cs):
    """Rows of the top grid: [(site, [calls])]; a site's overlapping windows go on separate rows."""
    out = []
    for c in cs:
        for site, row in out:
            if site == c["site"] and all(c["first"] > o["last"] or c["last"] < o["first"] for o in row):
                row.append(c)
                break
        else:
            out.append((c["site"], [c]))
    return out


def spread(lo, ml, hi, x):
    """Label x positions for the three amounts under a bar: the outer two pushed off the middle one if they'd touch,
    and the whole set moved right if that would push the low one past zero, into the resort's name."""
    w = [3.3 * len(bs.inch(v)) + 2 for v in (lo, ml, hi)]
    a = max(min(x(lo), x(ml) - w[0] - w[1]), x(0))
    b = max(x(ml), a + w[0] + w[1])
    return a, b, max(x(hi), b + w[1] + w[2])


class Svg:
    def __init__(self, theme):
        self.t, self.parts = THEMES[theme], []

    def text(self, x, y, s, size=12, fill="ink", anchor="start", weight=400, extra=""):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{self.t[fill]}" '
                          f'text-anchor="{anchor}" font-weight="{weight}"{extra}>{escape(s, quote=False)}</text>')

    def rect(self, x, y, w, h, fill, r=3, extra=""):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{extra}/>')

    def line(self, x, y1, y2, fill="grid", w=1):
        self.parts.append(f'<path d="M{x:.1f} {y1:.1f}V{y2:.1f}" stroke="{self.t[fill]}" stroke-width="{w}"/>')

    def odds_cell(self, x, y, w, h, p):
        if p is None:
            self.rect(x, y, w, h, "none", extra=f' stroke="{self.t["dim"]}" stroke-dasharray="3 3"')
        else:
            self.rect(x, y, w, h, mix(self.t["bg"], self.t["blue"], 0.05 + (SHADE_MAX - 0.05) * p))

    def name(self, site, y, two_line_y):
        name, stake = SITES.get(site, (site, ""))
        self.text(PAD, two_line_y if stake else y, name, 13, weight=600)
        if stake:
            self.text(PAD, two_line_y + 12, stake, 10.5, "dim")

    def done(self, h, label):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" '
                f'role="img" aria-label="{escape(label)}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\','
                f'Roboto,Helvetica,Arial,sans-serif">\n<rect width="{W}" height="{h:.0f}" rx="8" fill="{self.t["bg"]}"/>\n'
                + "\n".join(self.parts) + "\n</svg>\n")


def week(s, cs, issued, y):
    first = min([issued + dt.timedelta(1)] + [c["first"] for c in cs])
    n = max((max(c["last"] for c in cs) - first).days + 1, 5)
    x0 = PAD + NAME_W
    cw = (W - PAD - x0) / n
    s.text(PAD, y + 18, "Week at a glance", 16, weight=700)
    s.text(PAD, y + 35, 'Most likely, inches. Stronger blue = better odds of 6"+ (%).', 11.5, "dim")
    s.text(PAD, y + 62, "Morning report:", 11, "dim")
    for i in range(n):
        d = first + dt.timedelta(i)
        s.text(x0 + cw * (i + 0.5), y + 54, d.strftime("%a")[:3 if cw >= 26 else 2], 12 if cw >= 34 else 10, anchor="middle", weight=600)
        s.text(x0 + cw * (i + 0.5), y + 67, str(d.day), 11, "dim", "middle")
    y += 74
    for site, row in lanes(cs):
        s.name(site, y + 23, y + 16)
        for i in range(n):          # an empty day is a dot: no amount was called, which is not a forecast of zero
            d = first + dt.timedelta(i)
            if not any(c["site"] == site and c["first"] <= d <= c["last"] for c in cs):
                s.text(x0 + cw * (i + 0.5), y + 22, "·", 13, "dim", "middle")
        for c in row:
            a = (c["first"] - first).days
            w = cw * ((c["last"] - c["first"]).days + 1)
            p, txt = odds(c, 6.0)
            s.odds_cell(x0 + cw * a + 1.5, y + 1, w - 3, 34, p)
            mid = x0 + cw * a + w / 2
            s.text(mid, y + 17, f'{bs.inch(c["ml"])}"' if c["ml"] is not None else "?", 15, anchor="middle", weight=700)
            s.text(mid, y + 30, txt, 10.5, anchor="middle")
        y += 38
    s.text(PAD, y + 13, "A wide box is one total for all those mornings, not per day.", 11, "dim")
    s.text(PAD, y + 27, "A dot means no amount was called, not a forecast of zero.", 11, "dim")
    return y + 38


def bars(s, cs, y):
    x0, x1 = PAD + NAME_W + 6, W - PAD - 84
    top = max([18] + [6 * math.ceil(c["hi"] / 6) for c in cs if c["hi"] is not None])
    step = 6 if top <= 36 else 12 if top <= 72 else 24
    x = lambda v: x0 + (x1 - x0) * v / top
    cells = ((6.0, W - PAD - 74), (12.0, W - PAD - 36))
    s.text(PAD, y + 18, "Bust risk and upside", 16, weight=700)
    s.text(PAD, y + 35, "Left end = bust side: we aim for 1 in 10 below it.", 11.5, "dim")
    s.text(PAD, y + 49, "Right end = upside: we aim for 1 in 10 above it.", 11.5, "dim")
    s.text(PAD, y + 63, "Thick bar = likely (about even odds). Line = most likely.", 11.5, "dim")
    halo = f' stroke="{s.t["bg"]}" stroke-width="4" paint-order="stroke"'     # keeps the numbers clear of the grid
    y += 76
    for first, last in sorted({(c["first"], c["last"]) for c in cs}):
        group = [c for c in cs if (c["first"], c["last"]) == (first, last)]
        head = bs.window_label(first, last)
        if (last - first).days > 2:
            head = f'{first.strftime("%a")}–{last.strftime("%a")} combined'
        s.text(PAD, y + 13, f'{head} ({first.strftime("%b")} {first.day}'
               + (f'–{last.day if last.month == first.month else last.strftime("%b ") + str(last.day)}' if last != first else "")
               + ")", 12, weight=600)
        for t, cx in cells:
            s.text(cx + 18, y + 13, f'{t:.0f}"+', 11.5, "dim", "middle", 600)
        y += 19
        y_end = y + 38 * len(group)
        for v in range(0, top + 1, step):
            s.line(x(v), y, y_end)
        for c in group:
            s.name(c["site"], y + 19, y + 14)
            lo, ml, hi = c["lo"], c["ml"], c["hi"]
            if None not in (lo, hi):
                s.rect(x(lo), y + 9, max(x(hi) - x(lo), 2), 6, mix(s.t["bg"], s.t["blue"], s.t["tail"]))
            if c["ok"]:
                b0, b1 = bs.band(lo, ml, hi)
                s.rect(x(b0), y + 5, max(x(b1) - x(b0), 2), 14, s.t["blue"])
            if ml is not None:
                s.rect(x(ml) - 2.5, y + 1, 5, 22, s.t["bg"], 1)
                s.rect(x(ml) - 1.5, y + 1, 3, 22, s.t["ink"], 1)
            if None not in (lo, ml, hi):
                for px, v, bold in zip(spread(lo, ml, hi, x), (lo, ml, hi), (400, 700, 400)):
                    s.text(px, y + 34, bs.inch(v), 11, anchor="middle", weight=bold, extra=halo)
            elif None not in (lo, hi):
                for v in (lo, hi):
                    s.text(x(v), y + 34, bs.inch(v), 11, anchor="middle", extra=halo)
            for t, cx in cells:
                p, txt = odds(c, t)
                s.odds_cell(cx, y + 3, 36, 26, p)
                s.text(cx + 18, y + 20, txt, 12, anchor="middle")
            y += 38
        for v in range(0, top + 1, step):
            s.text(x(v), y + 11, f'{v}"', 10.5, "dim", "middle")
        y += 24
    return y


def alt(cs, issued):
    """The picture in words, for a screen reader or when the image doesn't load."""
    def one(c):
        name = " ".join(x for x in SITES.get(c["site"], (c["site"], "")) if x)
        rng = "–".join("?" if v is None else bs.inch(v) for v in (c["lo"], c["hi"]))
        best = "?" if c["ml"] is None else bs.inch(c["ml"])
        return (f'{name}, {bs.window_label(c["first"], c["last"])}: {rng} in, most likely {best}, '
                f'6+ {odds(c, 6.0)[1]}, 12+ {odds(c, 12.0)[1]}')
    return f"Snow forecast issued {issued}. " + "; ".join(map(one, cs)) + "."


def draw(cs, issued, theme):
    s = Svg(theme)
    y = week(s, cs, issued, 6)
    y = bars(s, cs, y + 8)
    s.text(PAD, y + 8, f'As issued {issued.strftime("%a %b")} {issued.day}. Odds are estimates from each range.', 11, "dim")
    return s.done(y + 20, alt(cs, issued))


def block(cs, issued):
    """What the scan pastes under the brief's opening sentences."""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{issued}.dark.svg">'
            f'<img src="{issued}.light.svg" width="480" alt="{escape(alt(cs, issued))}"></picture>')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--issued", required=True, metavar="YYYY-MM-DD")
    ap.add_argument("--main", default=str(HERE.parent))
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    issued = dt.date.fromisoformat(a.issued)
    cs = calls(bs.read_forecasts(a.main), a.issued)
    if not cs:
        print(f"no picture: no system rows with a snow range issued {a.issued}")
        return
    out = pathlib.Path(a.out or pathlib.Path(a.main) / "live" / "briefs")
    for theme in THEMES:
        (out / f"{issued}.{theme}.svg").write_text(draw(cs, issued, theme), encoding="utf-8", newline="\n")
    print(block(cs, issued))


if __name__ == "__main__":
    main()
