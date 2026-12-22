"""Draw the brief's picture of our own forecast from the rows already logged (Aybars, Dec 21 2026; pipeline/SCAN.md).

Usage: python3 pipeline/brief_visual.py --issued YYYY-MM-DD [--afternoon] [--main MAIN] [--out DIR]
Writes DIR/YYYY-MM-DD.light.svg and .dark.svg (with --afternoon, YYYY-MM-DD-pm.*; default live/briefs/) and prints
the one line to paste in the brief. Standard library only; 390 units wide, so it reads on a phone.

It makes no number of its own. One card per call, by report window, most snow first:
- Rows: band_score.system_ranged(), the ones `band_score.py --issued` prints. A site and window logged twice in a day
  (the afternoon look logs a changed call again, `writer` ending "/afternoon") shows the newest row; without
  --afternoon, afternoon rows are left out, so a morning picture can be redrawn later unchanged.
- Bar: thin = the range (snow_lo to snow_hi, both printed), thick = the likely band, line = most likely (the big
  number). Boxes: the odds of 6", 12", 18" and 24" (24" only when the high end reaches it, none past 1.5x the high
  end: method.md §4). A line under half the most likely, which the text leaves out, is shown: same chance(). Where the
  shape doesn't apply the card says so and draws the range only.
- Trend: change in the most likely since the last call issued on an earlier day for the same site and report mornings
  (its weekday is named when that wasn't yesterday), and a line of each day's last call, today's morning call too.
  Other mornings are never compared: "new" means these exact mornings had no earlier call.
- GO / WATCH: the newest `live/decisions.csv` call holding a ski day in the window, on the resort it picks.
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

# Name, and the stake where it isn't the headline.
SITES = {"CLN": ("Alta", ""), "JHRV": ("Jackson", "Rendezvous Bowl"), "GTFM": ("Targhee", ""),
         "STORM": ("Steamboat", "summit"), "CABTP": ("Winter Park", ""), "SCEC2": ("A-Basin", ""),
         "CO070": ("Copper", ""), "SMASS": ("Snowmass", "")}
THEMES = {
    "light": {"bg": "#ffffff", "card": "#f4f6f8", "ink": "#191919", "dim": "#5f5f5f", "grid": "#dcdcdc",
              "blue": "#257de0", "tail": 0.40, "on_blue": "#ffffff", "odds": "#00a37f", "go": "#007a5e",
              "on_go": "#ffffff", "up": "#1a66bd", "down": "#b8480f"},
    "dark": {"bg": "#191919", "card": "#222427", "ink": "#efefef", "dim": "#a8a8a8", "grid": "#3d3d3d",
             "blue": "#338ced", "tail": 0.60, "on_blue": "#10233a", "odds": "#00a888", "go": "#00a888",
             "on_go": "#06251f", "up": "#6fb0f5", "down": "#f2925c"}}
W, PAD, X0, X1 = 390, 10, 34, 346
CARD, GAP = 72, 6
TREND_N = 7


def is_pm(r):
    return (r.get("writer") or "").strip().endswith("/afternoon")


def calls(rows, issued, afternoon=False):
    """The day's calls, one per site and report window: {site, first, last, lo, ml, hi, ok, then: [(issue day, most
    likely)] of each earlier day's last call, am: this morning's (lo, ml, hi), None if not called then}."""
    import score_forecasts as sf
    seen = {}
    for r in bs.system_ranged(rows):
        day = (r.get("issued") or "").strip()
        if day > issued or (day == issued and is_pm(r) and not afternoon):
            continue
        first, last, _ = sf.snow_window(r)
        lo, ml, hi = (sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))
        seen.setdefault((r["site"].strip(), first, last), []).append((day, is_pm(r), lo, ml, hi))
    out = []
    for (site, first, last), xs in seen.items():
        today = [x for x in xs if x[0] == issued]
        if not today:
            continue
        _, _, lo, ml, hi = today[-1]
        before = {x[0]: x[3] for x in xs if x[0] < issued and x[3] is not None}     # a day's last call wins
        out.append({"site": site, "first": first, "last": last, "lo": lo, "ml": ml, "hi": hi,
                    "ok": bs.na_reason(lo, ml, hi) is None, "then": sorted(before.items()),
                    "am": next((x[2:] for x in reversed(today) if not x[1]), None)})
    return sorted(out, key=lambda c: (c["first"], c["last"], -(c["ml"] if c["ml"] is not None else -1), c["site"]))


def tags(main_dir, issued, cs, afternoon=False):
    """{(site, first, last): "GO" | "WATCH"} from the decision log: on each ski day of a window the region's newest
    call holds, and it tags the resort it picks (GO before WATCH)."""
    import score_forecasts as sf
    log = [c for c in sf.load_decisions(pathlib.Path(main_dir))[0]
           if c["at"].astimezone(sf.MT).date().isoformat() <= issued
           and (afternoon or not (is_pm(c) and c["at"].astimezone(sf.MT).date().isoformat() == issued))]
    out = {}
    for c in cs:
        for n in range((c["last"] - c["first"]).days + 1):
            day = c["first"] + dt.timedelta(n)
            held = [x for x in log if x["region"] == sf.SLICE_REGION.get(c["site"]) and x["from"] <= day <= x["to"]]
            x = max(held, key=lambda x: (x["at"], x["i"]), default=None)
            if x and x["sites"][:1] == [c["site"]] and x["call"] in ("GO", "WATCH"):
                k = (c["site"], c["first"], c["last"])
                out[k] = "GO" if "GO" in (x["call"], out.get(k)) else "WATCH"
    return out


def odds(c):
    """[(line, chance)] for the boxes; [] where §4's shape doesn't apply."""
    if not c["ok"]:
        return []
    ts = [t for t in bs.LINES if t <= 1.5 * c["hi"]] + ([bs.LINE24] if c["hi"] >= bs.LINE24 else [])
    return [(t, bs.chance(t, c["lo"], c["ml"], c["hi"])) for t in ts]


def change(c, issued):
    """(inches since the last earlier-day call, its weekday if that wasn't yesterday), or None when new."""
    if not c["then"] or c["ml"] is None:
        return None
    day, ml = c["then"][-1]
    then = dt.date.fromisoformat(day)
    return round(c["ml"] - ml, 2), "" if (issued - then).days == 1 else then.strftime("%a")


def mix(a, b, w):
    """Hex colour w of the way from a to b."""
    pa, pb = (([int(x[i:i + 2], 16) for i in (1, 3, 5)]) for x in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * w):02x}" for p, q in zip(pa, pb))


def window_text(first, last):
    """('Tue + Wed total', 'Dec 22–23 morning reports')"""
    n = (last - first).days
    if n > 2:
        head = f'{first.strftime("%a")}–{last.strftime("%a")} total'
    else:
        head = " + ".join((first + dt.timedelta(i)).strftime("%a") for i in range(n + 1)) + (" total" if n else "")
    dates = f'{first.strftime("%b")} {first.day}'
    if n:
        dates += "–" + ("" if last.month == first.month else last.strftime("%b ")) + str(last.day)
    return head, dates + (" morning reports" if n else " morning report")


class Svg:
    def __init__(self, theme):
        self.t, self.parts = THEMES[theme], []

    def text(self, x, y, s, size=12, fill="ink", anchor="start", weight=400, halo=False):
        extra = f' stroke="{self.t["card"]}" stroke-width="4" paint-order="stroke"' if halo else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{self.t[fill]}" '
                          f'text-anchor="{anchor}" font-weight="{weight}"{extra}>{escape(s, quote=False)}</text>')

    def rect(self, x, y, w, h, fill, r=3):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 2):.1f}" height="{h:.1f}" rx="{r}" '
                          f'fill="{self.t.get(fill, fill)}"/>')

    def path(self, d, stroke, w=1.0):
        self.parts.append(f'<path d="{d}" fill="none" stroke="{self.t[stroke]}" stroke-width="{w}" '
                          'stroke-linejoin="round" stroke-linecap="round"/>')

    def done(self, h, label):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" '
                f'role="img" aria-label="{escape(label)}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\','
                f'Roboto,Helvetica,Arial,sans-serif">\n<rect width="{W}" height="{h:.0f}" rx="8" fill="{self.t["bg"]}"/>\n'
                + "\n".join(self.parts) + "\n</svg>\n")


def key(s, y):
    s.rect(PAD, y, W - 2 * PAD, 46, "card", 6)
    for x, a in ((22, "start"), (W - 22, "end")):
        s.text(x, y + 20, "1 in 10", 10.5, "dim", a)
        s.text(x, y + 33, "below" if a == "start" else "above", 10.5, "dim", a)
    s.rect(66, y + 18, 258, 8, mix(s.t["card"], s.t["blue"], s.t["tail"]), 4)
    s.rect(130, y + 13, 120, 18, "blue")
    s.rect(182.5, y + 9, 5, 26, "card", 1)
    s.rect(183.5, y + 9, 3, 26, "ink", 1)
    s.text(98, y + 12, "bust side", 10.5, "dim", "middle")
    s.text(287, y + 12, "upside", 10.5, "dim", "middle")
    s.text(156, y + 26, "likely", 10.5, "on_blue", "middle", 600)
    s.text(185, y + 44, "most likely", 9.5, "dim", "middle")


def trend(s, c, issued, y):
    ch = change(c, issued)
    if ch is None:
        s.text(W - 18, y + 20, "new", 12, "dim", "end", 600)
        return
    diff, day = ch
    word = "same" if diff == 0 else f'{"▲" if diff > 0 else "▼"} {bs.inch(abs(diff))}"'
    s.text(W - 18, y + 20, word, 12.5, "dim" if diff == 0 else "up" if diff > 0 else "down", "end", 700)
    if day:
        s.text(W - 18, y + 30, f"since {day}", 9, "dim", "end")
    am = c["am"] and c["am"][1]
    vs = [v for _, v in c["then"]] + ([am] if am is not None and am != c["ml"] else []) + [c["ml"]]
    vs = vs[-TREND_N:]
    mid, k = (min(vs) + max(vs)) / 2, min(3.2, 15 / max(max(vs) - min(vs), 1))
    pts = [(276 + 50 * i / (len(vs) - 1), y + 16 - (v - mid) * k) for i, v in enumerate(vs)]
    s.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts), "dim", 1.6)
    s.parts.append(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3" fill="{s.t["ink"]}"/>')


def card(s, c, tag, issued, x, top, y):
    t = s.t
    s.rect(PAD, y, W - 2 * PAD, CARD, "card", 6)
    name, stake = SITES.get(c["site"], (c["site"], ""))
    best = "?" if c["ml"] is None else f'{bs.inch(c["ml"])}"'
    left, right = 22 + 8.4 * len(name) + 4, 262 - 11.5 * len(best) - 4      # widths estimated: nothing here measures text
    tag_w = {"GO": 30, "WATCH": 45}.get(tag, 0)
    s.text(22, y + 20, name, 14.5, weight=700)
    if stake and left + 5.9 * len(stake) + tag_w <= right:
        s.text(left, y + 20, stake, 10.5, "dim")
        left += 5.9 * len(stake) + 3
    if tag:
        s.rect(left, y + 7, tag_w, 17, "go" if tag == "GO" else "grid", 8)
        s.text(left + tag_w / 2, y + 19.3, tag, 10, "on_go" if tag == "GO" else "ink", "middle", 700)
    s.text(262, y + 22, best, 20, anchor="end", weight=700)
    trend(s, c, issued, y)
    for v in range(6, top + 1, 6):
        s.path(f"M{x(v):.1f} {y + 32}V{y + 68}", "grid")
    lo, ml, hi, by = c["lo"], c["ml"], c["hi"], y + 32
    s.rect(x(lo), by + 3, x(hi) - x(lo), 8, mix(t["card"], t["blue"], t["tail"]), 4)
    if c["ok"]:
        b0, b1 = bs.band(lo, ml, hi)
        s.rect(x(b0), by - 1, x(b1) - x(b0), 16, "blue", 4)
    if ml is not None:
        s.rect(x(ml) - 2.5, by - 4, 5, 22, "card", 1)
        s.rect(x(ml) - 1.5, by - 4, 3, 22, "ink", 1)
    s.text(max(x(lo) - 5, 11 + 7.4 * len(bs.inch(lo))), by + 11.5, bs.inch(lo), 12.5, anchor="end", weight=600, halo=True)
    s.text(x(hi) + 5, by + 11.5, f'{bs.inch(hi)}"', 12.5, weight=600, halo=True)
    if not c["ok"]:
        s.text(22, y + 64, "Likely band and odds n/a for this range.", 10.5, "dim", halo=True)
    wide = x(6) - x(0) >= 51                    # room for the line's name in the box; else it heads the section
    for line, p in odds(c):
        a, b = x(line), x(line + 6)
        s.rect(a + 1, y + 53, b - a - 2, 14, mix(t["card"], t["odds"], 0.06 + 0.55 * p))
        s.text((a + b) / 2, y + 64, (f'{line:.0f}"+ ' if wide else "") + f"{round(100 * p)}%",
               10.5 if wide and top <= 30 else 9.5, anchor="middle", weight=700 if p >= 0.5 else 400)


def since_morning(c):
    """'11" → 10"', or the range when only that moved."""
    if c["am"] is None:
        return "new call"
    lo, ml, hi = c["am"]
    if ml == c["ml"]:
        return f'range {bs.inch(lo)}–{bs.inch(hi)}" → {bs.inch(c["lo"])}–{bs.inch(c["hi"])}"'
    return " → ".join("?" if v is None else f'{bs.inch(v)}"' for v in (ml, c["ml"]))


def draw(cs, tag, issued, theme, afternoon=False):
    s = Svg(theme)
    # room for the 24"+ box whenever it is drawn, and for the largest high end
    top = max([24] + [6 * math.ceil(c["hi"] / 6) for c in cs] + [30 for c in cs if c["hi"] >= bs.LINE24])
    x = lambda v: X0 + (X1 - X0) * v / top
    s.text(PAD, 25, "Our snow forecast", 19, weight=700)
    s.text(W - PAD, 25, f'{issued.strftime("%a %b")} {issued.day}, {"afternoon update" if afternoon else "morning brief"}',
           11, "dim", "end")
    key(s, 38)
    y = 104
    yday = (issued - dt.timedelta(1)).strftime("%a")
    for win in dict.fromkeys((c["first"], c["last"]) for c in cs):
        head, dates = window_text(*win)
        s.text(PAD, y + 8, head, 15, weight=700)
        s.text(PAD, y + 23, dates, 11, "dim")
        s.text(W - 18, y + 23, f"change since {yday}", 11, "dim", "end")
        if x(6) - x(0) < 51:
            y += 14
            for t in bs.LINES + (bs.LINE24,):
                s.text((x(t) + x(t + 6)) / 2, y + 23, f'{t:.0f}"+', 9.5, "dim", "middle")
        y += 30
        for c in (c for c in cs if (c["first"], c["last"]) == win):
            card(s, c, tag.get((c["site"], *win)), issued, x, top, y)
            y += CARD + GAP
        y += 16
    if afternoon:
        y += 6
        s.text(PAD, y + 2, "Since this morning's brief", 15, weight=700)
        y += 20
        moved = [c for c in cs if c["am"] != (c["lo"], c["ml"], c["hi"])]
        for c in moved:
            head = window_text(c["first"], c["last"])[0].removesuffix(" total")
            s.text(22, y, f'{SITES.get(c["site"], (c["site"],))[0]}, {head}', 12)
            s.text(200, y, since_morning(c), 12, weight=600)
            if c["am"] and None not in (c["am"][1], c["ml"]) and c["am"][1] != c["ml"]:
                up = c["ml"] > c["am"][1]
                s.text(W - 18, y, "▲" if up else "▼", 12, "up" if up else "down", "end")
            y += 18
        s.text(22, y, "Everything else held." if moved else "Every call held.", 12, "dim")
        y += 22
    s.text(PAD, y, "1 in 10 is what the ends aim for; odds are estimates from each range.", 10.5, "dim")
    return s.done(y + 14, alt(cs, tag, issued, afternoon))


def alt(cs, tag, issued, afternoon=False):
    """The picture in words, for a screen reader or when the image doesn't load."""
    def one(c):
        name = " ".join(v for v in SITES.get(c["site"], (c["site"], "")) if v)
        k = (c["site"], c["first"], c["last"])
        ch = change(c, issued)
        moved = "new" if ch is None else f'{ch[0]:+g} since {ch[1] or "yesterday"}' if ch[0] else "no change"
        chances = ", ".join(f"{t:.0f}+ {round(100 * p)}%" for t, p in odds(c)) or "odds n/a"
        best = "?" if c["ml"] is None else bs.inch(c["ml"])
        return (f'{name}{f" ({tag[k]})" if k in tag else ""}, {bs.window_label(c["first"], c["last"])}: '
                f'{bs.inch(c["lo"])}–{bs.inch(c["hi"])} in, most likely {best} ({moved}), {chances}')
    return f'Our snow forecast, {issued} {"afternoon" if afternoon else "morning"}. ' + "; ".join(map(one, cs)) + "."


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--issued", required=True, metavar="YYYY-MM-DD")
    ap.add_argument("--afternoon", action="store_true")
    ap.add_argument("--main", default=str(HERE.parent))
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    issued = dt.date.fromisoformat(a.issued)
    cs = calls(bs.read_forecasts(a.main), a.issued, a.afternoon)
    if not cs:
        print(f"no picture: no system rows with a snow range issued {a.issued}")
        return
    tag = tags(a.main, a.issued, cs, a.afternoon)
    out = pathlib.Path(a.out or pathlib.Path(a.main) / "live" / "briefs")
    stem = f'{issued}{"-pm" if a.afternoon else ""}'
    for theme in THEMES:
        (out / f"{stem}.{theme}.svg").write_text(draw(cs, tag, issued, theme, a.afternoon), encoding="utf-8", newline="\n")
    print(f'<picture><source media="(prefers-color-scheme: dark)" srcset="{stem}.dark.svg">'
          f'<img src="{stem}.light.svg" width="480" alt="{escape(alt(cs, tag, issued, a.afternoon))}"></picture>')


if __name__ == "__main__":
    main()
