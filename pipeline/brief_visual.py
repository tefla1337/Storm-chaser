"""Draw the brief's picture of our own forecast from the rows already logged (Aybars, Dec 21 2026; pipeline/SCAN.md).

Usage: python3 pipeline/brief_visual.py --issued YYYY-MM-DD [--afternoon] [--main MAIN] [--out DIR]
Writes DIR/YYYY-MM-DD.light.svg and .dark.svg (with --afternoon, YYYY-MM-DD-pm.*; default live/briefs/) and prints
the one line to paste in the brief. Standard library only; 390 units wide, so it reads on a phone.

It makes no number of its own. One card per call, by report window, most snow first:
- Rows: band_score.system_ranged(), the ones `band_score.py --issued` prints. A site and window logged twice in a day
  (a later update logs a changed call again, `writer` ending "/morning" or "/afternoon") shows the newest row; without
  --afternoon, later updates' rows are left out, so the day's first picture can be redrawn later unchanged.
- Bar: thin = the range (snow_lo to snow_hi, both printed), thick = the likely band, line = most likely (the big
  number). Boxes: the odds of 6", 12", 18" and 24" (24" only when the high end reaches it, none past 1.5x the high
  end: method.md §4). A line under half the most likely, which the text leaves out, is shown: same chance(). Where the
  shape doesn't apply the card says so and draws the range only.
- Trend, under the bar: the most likely for the same site and report mornings at every look that logged one, "am" for
  the morning brief and "pm" for the afternoon update, which logs a call only when it changes it; the newest TREND_N.
  Other mornings are never compared: "new" means these exact mornings had no call on an earlier day. The change beside
  the big number is since the last call of an earlier day, named when that wasn't yesterday.
- Single morning: a card whose mornings include one of the same look's `system-day` rows (score_forecasts.py header,
  "Single-morning calls") gets one text line with that report alone, the newest row; its change since the morning is
  listed at the foot like the others.
- When it falls: the day's `live/timing.csv` rows (hours and rules in its header), three amounts per day-trip resort,
  to the half inch, darker for more snow, above the key because they need none, and under them our number for
  that morning's report and the part of it from 4 pm to 5 am (`to_report`; nothing when blank; "nearly all", no number,
  when it is as much as ours or more). Nothing is drawn without a row.
- Stake: `obs.json` "reports", the primary entry's stake and stake_ft (approximate).
"""
import argparse
import csv
import datetime as dt
import json
import math
import pathlib
import sys
from html import escape

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as bs  # noqa: E402

NAMES = {"CLN": "Alta", "JHRV": "Jackson", "GTFM": "Targhee", "STORM": "Steamboat", "CABTP": "Winter Park",
         "SCEC2": "A-Basin", "CO070": "Copper", "SMASS": "Snowmass"}
STAKES = {site: f'{x["stake"]}, {x["stake_ft"]:,} ft'
          for site, xs in json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["reports"].items()
          for x in xs if x["primary"]}
FIVE_AM = {site for site, xs in json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["reports"].items()
           for x in xs if x["primary"] and x.get("report_mt") == "05:00"}      # Winter Park and Snowmass publish no hour
THEMES = {
    "light": {"bg": "#ffffff", "card": "#f4f6f8", "ink": "#191919", "dim": "#5f5f5f", "grid": "#dcdcdc",
              "blue": "#257de0", "tail": 0.40, "on_blue": "#ffffff", "odds": "#00a37f",
              "up": "#1a66bd", "down": "#b8480f"},
    "dark": {"bg": "#191919", "card": "#222427", "ink": "#efefef", "dim": "#a8a8a8", "grid": "#3d3d3d",
             "blue": "#338ced", "tail": 0.60, "on_blue": "#10233a", "odds": "#00a888",
             "up": "#6fb0f5", "down": "#f2925c"}}
W, PAD, X0, X1 = 390, 10, 34, 346
CARD, TREND, GAP = 72, 48, 6           # a card's height, its trend row's, the space between cards
ALONE = 17                             # the single-morning line's height
TREND_N = 7


def calls(rows, issued, afternoon=False):
    """The day's calls, one per site and report window: {site, first, last, lo, ml, hi, ok, trend: [(issue
    day, slot (score_forecasts.SLOTS), most likely)] of each look that logged one, am: the day's first (lo, ml, hi), None if not called then,
    alone: {day, lo, ml, hi, am} of the newest single-morning row inside the window, or None,
    mornings: {day: most likely} of the newest single-morning row for each day in it}.
    A window a later update moved replaces the earlier one: a window that one from a later update of the day at that site overlaps is left out.
    afternoon: with the day's later updates, the morning's and the afternoon's; else its first alone."""
    import score_forecasts as sf
    seen = {}
    for r in bs.system_ranged(rows):
        day = (r.get("issued") or "").strip()
        if day > issued or (day == issued and sf.slot(r) != "am" and not afternoon):
            continue
        first, last, _ = sf.snow_window(r)
        lo, ml, hi = (sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))
        seen.setdefault((r["site"].strip(), first, last), []).append((day, sf.slot(r), lo, ml, hi))
    days = [r for r in bs.system_ranged(rows, (sf.DAY_SOURCE,)) if (r.get("issued") or "").strip() == issued
            and (afternoon or sf.slot(r) == "am") and not sf.day_problem(r)]

    def alone(site, first, last):
        mine = [(sf.d(r["snow_from"]), sf.slot(r), *(sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))) for r in days
                if r["site"].strip() == site and first < last and first <= sf.d(r["snow_from"]) <= last]
        if not mine:
            return None
        day, _, lo, ml, hi = mine[-1]
        return {"day": day, "lo": lo, "ml": ml, "hi": hi,
                "am": next((x[2:] for x in reversed(mine) if x[0] == day and x[1] == "am"), None)}

    out = []
    for (site, first, last), xs in seen.items():
        today = [x for x in xs if x[0] == issued]
        if not today:
            continue
        _, _, lo, ml, hi = today[-1]
        looks = {(x[0], x[1]): x[3] for x in xs if x[3] is not None}        # a look's last row wins
        out.append({"site": site, "first": first, "last": last, "lo": lo, "ml": ml, "hi": hi,
                    "ok": bs.na_reason(lo, ml, hi) is None, "trend": [(*k, v) for k, v in sorted(looks.items())],
                    "am": next((x[2:] for x in reversed(today) if x[1] == "am"), None), "alone": alone(site, first, last),
                    "mornings": {sf.d(r["snow_from"]): sf.num(r["snow_ml"]) for r in days
                                 if r["site"].strip() == site and first <= sf.d(r["snow_from"]) <= last}})
    by = {w: max(x[1] for x in xs if x[0] == issued) for w, xs in seen.items() if any(x[0] == issued for x in xs)}      # the last update to log each window
    out = [c for c in out if not any(s == c["site"] and a <= c["last"] and c["first"] <= b and u > by[c["site"], c["first"], c["last"]]
                                     for (s, a, b), u in by.items())]
    return sorted(out, key=lambda c: (c["first"], c["last"], -(c["ml"] if c["ml"] is not None else -1), c["site"]))


def odds(c):
    """[(line, chance)] for the boxes; [] where §4's shape doesn't apply."""
    if not c["ok"]:
        return []
    ts = [t for t in bs.LINES if t <= 1.5 * c["hi"]] + ([bs.LINE24] if c["hi"] >= bs.LINE24 else [])
    return [(t, bs.chance(t, c["lo"], c["ml"], c["hi"])) for t in ts]


def change(c, issued):
    """(inches since the last earlier-day call, its weekday if that wasn't yesterday), or None when new."""
    before = [(day, ml) for day, _, ml in c["trend"] if day < issued.isoformat()]
    if not before or c["ml"] is None:
        return None
    day, ml = before[-1]
    then = dt.date.fromisoformat(day)
    return round(c["ml"] - ml, 2), "" if (issued - then).days == 1 else then.strftime("%a")


def mix(a, b, w):
    """Hex colour w of the way from a to b."""
    pa, pb = (([int(x[i:i + 2], 16) for i in (1, 3, 5)]) for x in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * w):02x}" for p, q in zip(pa, pb))


def window_text(first, last):
    """('Mon to Wed morning', 'Dec 22–23 morning reports'): when the snow falls, since a morning's report counts the day
    before it, then the reports that count it."""
    n = (last - first).days
    head = f'{(first - dt.timedelta(1)).strftime("%a")} to {last.strftime("%a")} morning'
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
    s.rect(PAD, y, W - 2 * PAD, 94, "card", 6)
    for x, a, end in ((22, "start", "low"), (W - 22, "end", "high")):
        s.text(x, y + 26, f"our {end}", 10.5, "ink", a)
    s.rect(74, y + 18, 242, 8, mix(s.t["card"], s.t["blue"], s.t["tail"]), 4)
    s.rect(130, y + 13, 120, 18, "blue")
    s.rect(182.5, y + 9, 5, 26, "card", 1)
    s.rect(183.5, y + 9, 3, 26, "ink", 1)
    s.text(102, y + 12, "bust side", 10.5, "dim", "middle")
    s.text(283, y + 12, "upside", 10.5, "dim", "middle")
    s.text(156, y + 26, "likely", 10.5, "on_blue", "middle", 600)
    s.text(185, y + 44, "most likely", 9.5, "dim", "middle")
    s.rect(22, y + 52, 62, 14, mix(s.t["card"], s.t["odds"], 0.5))
    s.text(53, y + 63, '6"+ 80%', 10.5, anchor="middle", weight=700)
    s.text(90, y + 63, '= an 80% chance of 6 inches or more', 10.5, "dim")
    s.text(22, y + 77, "Trend: am = morning brief, pm = afternoon update if it", 10.5, "dim")
    s.text(22, y + 89, "changed. Newest global runs: usually 06z am, 12z pm.", 10.5, "dim")


def trend(s, c, y):
    """The call at each look, oldest first: a dot, its inches above and the look it came from below."""
    pts = c["trend"][-TREND_N:]
    vs = [v for *_, v in pts]
    mid, k = (min(vs) + max(vs)) / 2, 12 / max(max(vs) - min(vs), 4)        # at most 12 units tall, 3 an inch
    xy = [(42 + 306 * i / (len(vs) - 1), y + 20 - (v - mid) * k) for i, v in enumerate(vs)]
    s.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in xy), "dim", 1.6)
    for i, ((a, b), (day, slot, v)) in enumerate(zip(xy, pts)):
        now = i == len(pts) - 1
        s.parts.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="{s.t["ink" if now else "dim"]}"/>')
        s.text(a, b - 6, f"{bs.inch(v)}", 10.5, "ink" if now else "dim", "middle", 700 if now else 400, halo=True)
        s.text(a, y + 39, f'{dt.date.fromisoformat(day).strftime("%a")} {slot}', 9.5,
               "ink" if now else "dim", "middle", 600 if now else 400)


def days(rows, issued, afternoon=False, refused=None):
    """The day's "when it falls" rows: the newest per site and ski day still ahead, as {site, day, inches: [one per
    FALLS], report: inches from 4 pm to 5 am or None}, by day, most by last chair first. A row with no basis or an
    unreadable number is left out and named, and no earlier row stands in for it. `refused`, a list, gets the (site, day)
    of each one no later row put right: one for the same site and day, or, a mistyped site or day, the same amounts and basis."""
    import score_forecasts as sf
    seen, typos = {}, {}
    for r in rows:
        if (r.get("issued") or "").strip() != issued:
            continue
        key = tuple((r.get(k) or "").strip() for k in ("site", "ski_day"))
        same = tuple((r.get(k) or "").strip() for k in ("to_report", "before_chair", "lift_hours", "after_close", "basis"))
        try:
            if None in r:                       # a comma in basis shifts writer, so the look can't be told
                raise ValueError("too many fields: no commas in basis")
            if sf.slot(r) != "am" and not afternoon:
                continue
            site, day = r["site"].strip(), dt.date.fromisoformat(r["ski_day"].strip())
            inches = [round(2 * float(r[k])) / 2 for k in ("before_chair", "lift_hours", "after_close")]
            if site not in NAMES or not (r["basis"] or "").strip() or not all(0 <= v < 100 for v in inches) or day.isoformat() <= issued:
                raise ValueError("needs a known site, a basis, three amounts and a ski day after the issue day")
            by5 = (r.get("to_report") or "").strip()
            by5 = round(2 * float(by5)) / 2 if by5 else None
            if by5 is not None and not 0 <= by5 <= inches[0]:
                raise ValueError("to_report is part of before_chair: 0 up to that amount, or blank")
        except (KeyError, TypeError, ValueError, OverflowError, AttributeError) as e:
            print(f"live/timing.csv row not drawn ({e}): {r}", file=sys.stderr)
            seen[key], typos[same] = None, key
            continue
        seen.pop(typos.pop(same, None), None)
        seen[key] = {"site": site, "day": day, "inches": inches, "report": by5}
    if refused is not None:
        refused += [k for k, d in seen.items() if d is None]
    out = [d for d in seen.values() if d]
    return sorted(out, key=lambda d: (d["day"], -sum(d["inches"][:2]), d["site"]))


def read_timing(main_dir):
    path = pathlib.Path(main_dir) / "live" / "timing.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(line for line in fh if line.strip() and not line.startswith("#")))


FALLS = ("before first chair", "lifts running", "after close")


def since_close(d, cs):
    """A "when it falls" row's 4 pm to 5 am part, beside our number for that morning's report: 'Tue 5 am report: most likely
    7", ~5.5" of it since 4 pm Mon'. "Nearly all" when it is as much as that number or more (a total holding the morning
    caps it too), so no part is larger than its whole. "" when it wasn't read."""
    part = d["report"]
    if part is None:
        return ""
    mine = [c for c in cs if c["site"] == d["site"] and c["first"] <= d["day"] <= c["last"]]
    ours = [c["mornings"].get(d["day"], c["ml"] if c["first"] == c["last"] else None) for c in mine]
    ours = next((v for v in ours if v is not None), None)
    most = part and any(v is not None and part >= v for v in [ours, *(c["ml"] for c in mine)])
    report, since = f'{d["day"]:%a} {"5 am " if d["site"] in FIVE_AM else ""}report', f"4 pm {d['day'] - dt.timedelta(1):%a}"
    if ours is None:
        return f"{since} to the {report}: " + ("nearly all of the total" if most else f'~{bs.inch(part)}"')
    return f'{report}: most likely {bs.inch(ours)}", ' + ("nearly all" if most else f'~{bs.inch(part)}" of it') + f" since {since}"


def falls(s, ds, y, cs):
    """The "when it falls" section: a card per resort, three tiles side by side, darker for more snow."""
    for day in dict.fromkeys(d["day"] for d in ds):
        s.text(PAD, y + 8, f'When it falls: {day.strftime("%a %b")} {day.day}', 15, weight=700)
        s.text(PAD, y + 23, "Overnight from 4 pm, lifts 9 am to 4 pm, after close to 9 am", 11, "dim")
        y += 30
        for d in (d for d in ds if d["day"] == day):
            part = since_close(d, cs)
            h = 90 if part else 74
            s.rect(PAD, y, W - 2 * PAD, h, "card", 6)
            title(s, d["site"], y)
            if part:
                s.text(22, y + 80, part, 11)
            for i, (name, v) in enumerate(zip(FALLS, d["inches"])):
                a, w = 22 + i * 117, 112
                heavy = min(v / 8, 1)
                s.rect(a, y + 29, w, 36, mix(s.t["card"], s.t["blue"], 0.10 + 0.55 * heavy), 4)
                s.text(a + w / 2, y + 46, f'~{bs.inch(v)}"', 15, "ink", "middle", 700)
                s.text(a + w / 2, y + 59, name, 10, "ink", "middle")
            y += h + GAP
        y += 16
    return y


def title(s, site, y):
    s.parts.append(f'<text x="22" y="{y + 20:.1f}" font-size="14.5" font-weight="700" fill="{s.t["ink"]}">'
                   f'{escape(NAMES.get(site, site))}<tspan dx="6" font-size="10.5" font-weight="400" fill="{s.t["dim"]}">'
                   f'{STAKES.get(site, "")}</tspan></text>')


def height(c):
    return CARD + (ALONE if c["alone"] else 0) + (TREND if len(c["trend"]) > 1 else 0)


def alone_text(o):
    """'Tue report alone: 2–7", most likely 4", 6"+ 20%': the single-morning call on a card."""
    why = bs.na_reason(o["lo"], o["ml"], o["hi"])
    six = "odds n/a" if why else '6"+ out of reach' if 6 > 1.5 * o["hi"] else f'6"+ {round(100 * bs.chance(6, o["lo"], o["ml"], o["hi"]))}%'
    return (f'{o["day"].strftime("%a")} report alone: {bs.inch(o["lo"])}–{bs.inch(o["hi"])}", most likely '
            f'{bs.inch(o["ml"])}", {six}')


def card(s, c, issued, x, top, y):
    t = s.t
    s.rect(PAD, y, W - 2 * PAD, height(c), "card", 6)
    best = "?" if c["ml"] is None else f'{bs.inch(c["ml"])}"'
    title(s, c["site"], y)
    s.text(W - 18, y + 22, best, 20, anchor="end", weight=700)
    ch = change(c, issued)
    word, fill = "new", "dim"
    if ch:
        diff, day = ch
        word = "same" if diff == 0 else f'{"▲" if diff > 0 else "▼"} {bs.inch(abs(diff))}"'
        word += f" vs {day}" if day else ""
        fill = "dim" if diff == 0 else "up" if diff > 0 else "down"
    s.text(W - 18 - 11.5 * len(best) - 6, y + 20, word, 12, fill, "end", 700)
    if len(c["trend"]) > 1:
        under = y + CARD + (ALONE if c["alone"] else 0)
        s.path(f"M22 {under + 1}H{W - 22}", "grid")
        trend(s, c, under + 4)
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
    if c["alone"]:
        s.text(22, y + CARD + 11, alone_text(c["alone"]), 11.5, weight=600)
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


def moves(cs):
    """[(name, window words, call)] of what changed since the morning: each card's call, then its single morning."""
    out = []
    for c in cs:
        name = NAMES.get(c["site"], c["site"])
        if c["am"] != (c["lo"], c["ml"], c["hi"]):
            out.append((name, None, c))
        o = c["alone"]
        if o and o["am"] != (o["lo"], o["ml"], o["hi"]):
            out.append((name, f'{o["day"].strftime("%a")} report alone', o))
    return out


def draw(cs, issued, theme, afternoon=False, ds=()):
    s = Svg(theme)
    # room for the 24"+ box whenever it is drawn, and for the largest high end
    top = max([24] + [6 * math.ceil(c["hi"] / 6) for c in cs] + [30 for c in cs if c["hi"] >= bs.LINE24])
    x = lambda v: X0 + (X1 - X0) * v / top
    s.text(PAD, 25, "Our snow forecast", 19, weight=700)
    s.text(W - PAD, 25, f'{issued.strftime("%a %b")} {issued.day}, {"afternoon update" if afternoon else "morning brief"}',
           11, "dim", "end")
    y = falls(s, ds, 44, cs)
    key(s, y - 6)
    y += 108
    yday = (issued - dt.timedelta(1)).strftime("%a")
    for win in dict.fromkeys((c["first"], c["last"]) for c in cs):
        head, dates = window_text(*win)
        s.text(PAD, y + 8, f"Snow from {head}", 15, weight=700)
        s.text(PAD, y + 23, dates, 11, "dim")
        s.text(W - 18, y + 23, f"change since {yday}", 11, "dim", "end")
        if x(6) - x(0) < 51:
            y += 14
            for t in bs.LINES + (bs.LINE24,):
                s.text((x(t) + x(t + 6)) / 2, y + 23, f'{t:.0f}"+', 9.5, "dim", "middle")
        y += 30
        for c in (c for c in cs if (c["first"], c["last"]) == win):
            card(s, c, issued, x, top, y)
            y += height(c) + GAP
        y += 16
    if afternoon:
        y += 6
        s.text(PAD, y + 2, "Since this morning's brief", 15, weight=700)
        y += 20
        moved = moves(cs)
        for name, words, c in moved:
            head = words or window_text(c["first"], c["last"])[0].removesuffix(" morning")
            s.text(22, y, f"{name}, {head}", 12)
            s.text(218, y, since_morning(c), 12, weight=600)
            if c["am"] and None not in (c["am"][1], c["ml"]) and c["am"][1] != c["ml"]:
                up = c["ml"] > c["am"][1]
                s.text(W - 18, y, "▲" if up else "▼", 12, "up" if up else "down", "end")
            y += 18
        s.text(22, y, "Every other logged call held." if moved else "Every logged call held.", 12, "dim")
        y += 22
    s.text(PAD, y, "Low and high are our judgment, aiming for 1 in 10 to land beyond each.", 10.5, "dim")
    y += 14
    s.text(PAD, y, "Likely (about an even chance) and the odds are worked out from them.", 10.5, "dim")
    return s.done(y + 14, alt(cs, issued, afternoon, ds))


def alt(cs, issued, afternoon=False, ds=()):
    """The picture in words, for a screen reader or when the image doesn't load."""
    def one(c):
        name = NAMES.get(c["site"], c["site"])
        name += f' ({STAKES[c["site"]]})' if c["site"] in STAKES else ""
        ch = change(c, issued)
        moved = "new" if ch is None else f'{ch[0]:+g} since {ch[1] or "yesterday"}' if ch[0] else "no change"
        chances = ", ".join(f"{t:.0f}+ {round(100 * p)}%" for t, p in odds(c)) or "odds n/a"
        best = "?" if c["ml"] is None else bs.inch(c["ml"])
        return (f'{name}, {bs.window_label(c["first"], c["last"])}: '
                f'{bs.inch(c["lo"])}–{bs.inch(c["hi"])} in, most likely {best} ({moved}), {chances}'
                + (f'; {alone_text(c["alone"])}'.replace('"', "") if c["alone"] else ""))
    text = f'Our snow forecast, {issued} {"afternoon" if afternoon else "morning"}. ' + "; ".join(map(one, cs)) + "."
    for d in ds:
        text += (f' When it falls, {NAMES.get(d["site"], d["site"])} {d["day"]:%a}: '
                 + ", ".join(f'about {bs.inch(v)} in {name}' for name, v in zip(FALLS, d["inches"])) + "."
                 + (f" {since_close(d, cs)}.".replace("~", "about ").replace('"', " in") if since_close(d, cs) else ""))
    moved = moves(cs) if afternoon else []
    if moved:
        text += " Since this morning's brief: " + "; ".join(
            f'{name} {words or bs.window_label(c["first"], c["last"])} {since_morning(c)}' for name, words, c in moved) + "."
    return text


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
    ds = days(read_timing(a.main), a.issued, a.afternoon)
    out = pathlib.Path(a.out or pathlib.Path(a.main) / "live" / "briefs")
    stem = f'{issued}{"-pm" if a.afternoon else ""}'
    for theme in THEMES:
        (out / f"{stem}.{theme}.svg").write_text(draw(cs, issued, theme, a.afternoon, ds), encoding="utf-8", newline="\n")
    print(f'<picture><source media="(prefers-color-scheme: dark)" srcset="{stem}.dark.svg">'
          f'<img src="{stem}.light.svg" width="480" alt="{escape(alt(cs, issued, a.afternoon, ds))}"></picture>')


if __name__ == "__main__":
    main()
