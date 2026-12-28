#!/usr/bin/env python3
"""The same past storms on every version of our computed storm total at Alta and Jackson.
Rules, readings and limits: research/PLAN.md section 51; warm storms at Alta (`m21`), section 75 (warm_line.py has the rest of it). On section 41's data and code (our_start.py) and section 46's odds (big_odds.py).

Usage:
    regrade.py counts DATA                      totals, storms, how often each version differs: opens no report
    regrade.py trial  DATA                      how often each reading comes up on invented reports: opens no report (about a minute, on four cores)
    regrade.py run    DATA OUT.md --reviewed    the table (for research-data our-start/regrade.md), printed too

DATA is a research-data checkout: our-start/, ensembles/daily/, backtest/obs/, rendezvous-bowl/.
A new version: one function of a Row below, and one line in VERSIONS. Never edit an old one, and write its numbers in it: the live rule moves on, the old version must not.
A version nobody has said yes to yet is a draft: it has a word for a name, and takes its m number from pipeline/SCAN.md in the commit that brings it live. LIVE names the one pipeline/fam_total.py follows in this checkout.
A version that changes the range rule needs a range of its own here first; so far there is one for all (band_score.py --range).
"""
import collections
import datetime as dt
import multiprocessing
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import big_odds as bo  # noqa: E402
import fam_total as ft  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

SEASONS = p15.OLD + p15.NEW
LOCK = dt.date(2026, 11, 1)                                                       # this winter's dated reads (PLAN sections 27 and 46, the Jackson chart) come first, Apr 30 2027: moving this is a decision, not a fix
LEVEL = {("CLN", "ecmwf"): 1.799, ("CLN", "gefs"): 1.738, ("JHRV", "ecmwf"): 1.290, ("JHRV", "gefs"): 1.486}      # our_start.utah_level on Dec 26 2026: written in, so nothing of this winter is opened
SAVED = ([-20, -14.5, -7], [.845, 1.192, .847]), 84, .94, .9                      # the bend, its hours, its level and the 10% the saved chart rows were made with at Alta (app_radar.BEND, NEAR, TRIM)
FLOOR, BIG, WARM = 6, 12, -7                                                      # inches the two raw forecasts average; the same for "big"; C 400 m above the stake, the model's own, for the groups
RANGED = 4                                                                        # the range rule starts at this many mornings out
AGREE, NONE = 5, "No clear difference"                                            # of the six winters, how many have to go the same way before a word is said
APART = 5                                                                         # days between first mornings: storms of their own

Row = collections.namedtuple("Row", "place day first n season utah chart read crest warm y")
# utah: the middle of Utah's two rebuilt lines; chart: the middle of the 15-day chart's two averages, None without one; read: C 400 m above the stake read back from the chart's snow ratio, as the live rule does;
# crest: the model's own there, weighed as the live rule weighs it (each family's average member, by the chart's water); warm: the same over all members alike, which the kinds of storm below are cut by; y: what fell, None unread


# ---------- the versions: what our number was, or would have been ----------
def due(r):
    """(month, day) of the first report morning."""
    d = r.day + dt.timedelta(days=r.first)
    return d.month, d.day


def plain(r):
    return r.utah


def m13(r):
    return r.utah * 1.1 if r.place == "CLN" and (1, 1) <= due(r) <= (4, 10) and r.utah >= 5 else r.utah


def chart_or_why(r):
    """The chart's middle, or why it isn't used, in the live rule's order and rounding; None where the rule doesn't reach. A dry chart has no temperature."""
    if r.place != "CLN" or (4, 10) < due(r) < (11, 18):
        return None
    if r.chart is None:
        return "no chart"
    mid = round(r.chart, 1)
    return "warm" if mid > 0 and round(r.read, 1) >= -7 else "under 5" if mid < 5 else r.chart


def m14(r):
    x = chart_or_why(r)
    return m13(r) if x is None or isinstance(x, str) else x


def m21(r):
    """m14 on the model's own temperature: section 75. The live chart saves it by 6 hours; here it is the past forecasts' stand-in."""
    return m14(r._replace(read=r.crest))


Version = collections.namedtuple("Version", "name number what")
VERSIONS = [
    Version("plain", plain, "the middle of Utah's two lines, standing in for everything up to m12"),
    Version("m13", m13, "at Alta a tenth more from January 1 to April 10"),
    Version("m14", m14, "at Alta the 15-day chart's middle, but in warm storms: -7 C or warmer 400 m above the stake, read back from the chart's own snow ratio"),
    Version("m21", m21, "`m14` on the model's own temperature, saved with each run, since on past forecasts the one read back came out about 1 C too cold near the line"),
]
LIVE = "m21"


# ---------- the storms ----------
def unlocked(days):
    late = [d for d in days if d >= LOCK]
    if late:
        raise SystemExit(f"{min(late)} is locked: nothing from {LOCK} on is regraded until this winter's dated reads are done (research/PLAN.md section 51).")


def read_back(snow, water):
    """{report morning: (C 400 m above the stake, water)} for one family's average member, inches by morning 2 to 9, by the live command's own function; a morning at a time, not 6 hours."""
    (bend, hours, level, trim), whole = SAVED, o.START["CLN"] + 24
    run = lambda v: np.concatenate([[0], np.cumsum(v)])  # noqa: E731                morning m ends at hour 24 (m - 1) + whole
    c = ft.warmth(run(snow), run(water), trim, (*bend, hours - whole, level), 24)
    return {m: (float(t), float(w)) for m, t, w in zip(o.MORNINGS, c, water)}


def gather(data, reports=None, seasons=SEASONS):
    """{place: rows}, every total the live windows allow, no floor. reports None: nothing of what fell is opened."""
    unlocked([dt.date(s + 1, 6, 30) for s in seasons])
    fc, factors, out = o.load(data, seasons), o.water_factors(data), {}
    unlocked([d for *_, d in fc])
    for c in o.PLACES:
        out[c], back = [], {}
        have = {d: v for d, v in reports[c].items() if d < LOCK} if reports else None
        for t in o.totals(fc, LEVEL, factors, c):
            if c == "CLN" and t.day not in back:
                back[t.day] = [read_back(*(fc[f, c, t.day][k].mean(1) * o.WATER[c][n] for k in ("chart", "water"))) for f, n in o.FAMS.items()]
            part = [b[t.first + i] for b in back.get(t.day, ()) for i in range(t.n)]
            wet = sum(w for _, w in part)
            heat, fell = (sum(o.WATER[c][n] * fc[f, c, t.day][k].mean(1)[t.first - o.MORNINGS[0]:][:t.n].sum() for f, n in o.FAMS.items()) for k in ("warm", "water"))
            y = o.fell(have, t) if reports else None
            if not reports or y is not None:
                out[c].append(Row(c, t.day, t.first, t.n, t.season, sum(t.utah.values()) / 2, o.corrected(t), sum(x * w for x, w in part) / wet if wet > 0 else 0., float(heat / fell) if fell > 0 else 0., t.warm, y))
        unlocked([r.day + dt.timedelta(days=r.first + r.n - 1) for r in out[c]])
    return out


def size(r):
    """The two raw forecasts' average: one fixed measure of a storm, whichever versions there are."""
    return (r.utah + r.chart) / 2


def stormy(rows):
    return [r for r in rows if size(r) >= FLOOR]


def alta_warm(r, tenth):
    """Warm storms at Alta in the tenth's months (first morning January 1 to April 10) or before them: pooled, one hides the other."""
    return r.place == "CLN" and r.warm >= WARM and ((1, 1) <= due(r) <= (4, 10)) == tenth


GROUPS = {"All": lambda r: True, "Warm storms": lambda r: r.warm >= WARM,
          "Warm, January 1 to April 10": lambda r: alta_warm(r, True), "Warm, November and December": lambda r: alta_warm(r, False),
          "The rest": lambda r: not r.warm >= WARM, f"{BIG}\"+ called": lambda r: size(r) >= BIG}


def separate(rows):
    """The most of these with first mornings APART days or more from each other: storms of their own."""
    n, last = 0, dt.date.min
    for d in sorted({r.day + dt.timedelta(days=r.first) for r in rows}):
        if (d - last).days >= APART:
            n, last = n + 1, d
    return n


def numbers(rows, versions=None):
    return {v.name: np.array([v.number(r) for r in rows], float) for v in versions or VERSIONS}


def draws(rows, n=o.DRAWS):
    return p15.Draws([r.day for r in rows], n=n, seed=o.SEED)


# ---------- the grades ----------
def grade(rows, x):
    """One version's numbers x beside what fell."""
    y, first = np.array([r.y for r in rows], float), np.array([r.first for r in rows])
    q = first >= RANGED
    out = dict(n=len(rows), storms=separate(rows), miss=np.abs(x - y).mean(), over=x.sum() / y.sum() if y.sum() else np.nan, above=((y > x) + (y == x) / 2).mean(), ranged=int(q.sum()), inside=np.nan, top=np.nan, said=np.nan, came=np.nan)
    if q.any():
        lo, _, hi = bo.spread(x[q], first[q])
        out |= dict(inside=((lo <= y[q]) & (y[q] <= hi)).mean(), top=(y[q] > hi).mean(), said=bo.chances(x[q], first[q])[:, 0].mean(), came=(y[q] >= bo.LINES[0]).mean())
    return out


def words(r, by):
    """r: the 95% range of the newer version's average miss less the older one's, inches; by: that difference in each winter it changed. The range redraws blocks inside the winters, so alone it lets one odd winter make a word."""
    return "Worse on past storms" if r[0] > 0 and sum(v > 0 for v in by) >= AGREE else "Closer on past storms" if r[1] < 0 and sum(v < 0 for v in by) >= AGREE else NONE


def against(rows, old, new, y=None, dr=None):
    y = np.array([r.y for r in rows], float) if y is None else y
    d, season = np.abs(new - y) - np.abs(old - y), np.array([r.season for r in rows])
    gap, r = (dr or draws(rows)).ratio(d, np.ones(len(d)))
    by = {int(s): d[season == s].mean() for s in sorted(set(season[new != old]))}          # a winter it never touched is neither closer nor worse
    return dict(gap=gap, range=r, closer=sum(v < 0 for v in by.values()), winters=len(by), changed=int((new != old).sum()), storms=separate([r for r, k in zip(rows, new != old) if k]), words=words(r, by.values()))


def pairs(got):
    """Each version against the one before where the numbers differ, then the newest against the first."""
    names = list(got)
    p = [(a, b) for a, b in zip(names, names[1:]) if (got[a] != got[b]).any()]
    return p + [(names[0], names[-1])] * (len(p) > 1)


# ---------- the pages ----------
def counts(data):
    for c, rows in gather(data).items():
        ts = stormy(rows)
        got = numbers(ts)
        print(f"{o.PLACES[c]}: {len(rows)} totals, {len(ts)} at {FLOOR}\"+, {separate(ts)} storms, {len(draws(ts, 1).blocks)} ten-day blocks, {len({r.season for r in ts})} winters, {sum(r.first >= RANGED for r in ts)} with a range; "
              + ", ".join(f"{k}: {len(q)} of {separate(q)} storms" for k, f in GROUPS.items() if (q := [r for r in ts if f(r)])))
        print(f"  every total: the chart's middle averages {np.mean([r.chart for r in rows]) / np.mean([r.utah for r in rows]):.2f} times Utah's; {FLOOR}\"+ by the chart {sum(r.chart >= FLOOR for r in rows)}, by Utah {sum(r.utah >= FLOOR for r in rows)}")
        why = collections.Counter(x if isinstance(x := chart_or_why(r), str) else "outside its months or place" if x is None else "used" for r in ts)
        print(f"  the chart's middle: {dict(why)}; of the warm ones by the model, read as warm: {sum(chart_or_why(r) == 'warm' for r in ts if r.warm >= WARM)}")
        for a, b in pairs(got) or [(VERSIONS[0].name, VERSIONS[-1].name)]:
            d = got[a] != got[b]
            print(f"  {b} against {a}: another number on {d.sum()} totals of {separate([r for r, k in zip(ts, d) if k])} storms, {got[b].mean():.2f}\" on average for {got[a].mean():.2f}\"")


def inventor(rows):
    """make(center, k, swing): the k-th set of invented reports around `center`: storm scatter 0.6 on the log scale, most of it shared by totals due within five days, whole winters swinging by `swing` besides."""
    spell, winter = (np.unique(v, return_inverse=True)[1] for v in ([(r.day.toordinal() + r.first) // 5 for r in rows], [r.season for r in rows]))

    def make(center, k, swing):
        g = np.random.default_rng(k)
        return np.floor(center * np.exp(.6 * (.8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(rows))) + swing * g.standard_normal(winter.max() + 1)[winter]) + .5)
    return make


def tied(old, new, make, swing, tries=400):
    """A center between the two versions' numbers around which neither is closer on average, over invented sets of its own."""
    lo, hi = 0, 1
    for _ in range(10):
        t = (lo + hi) / 2
        center = old ** (1 - t) * new ** t
        further = np.mean([(np.abs(new - y) - np.abs(old - y)).mean() for y in (make(center, 10 ** 6 + k, swing) for k in range(tries))])
        lo, hi = (t, hi) if further > 0 else (lo, t)
    return center


HELD = {}                                                                         # {place: what every cell of a trial shares}, filled before the workers start


def tried(job):
    """One cell of the trial: the line it prints."""
    c, a, b, truth, swing, tries = job
    ts, got, dr, make = HELD[c]
    center = tied(got[a], got[b], make, swing) if truth is None else got[truth]
    seen = [against(ts, got[a], got[b], make(center, k, swing), dr) for k in range(tries)]
    worse, closer = (sum(v["words"].startswith(w) for v in seen) / tries for w in ("Worse", "Closer"))
    above, below = (np.mean([f(v["range"]) for v in seen]) for f in (lambda r: r[0] > 0, lambda r: r[1] < 0))
    return f"{o.PLACES[c]}, {b} against {a}, {'neither closer' if truth is None else f'{truth} right'}, winters swing {swing}: Worse {worse:.1%}, Closer {closer:.1%}, neither word {1 - worse - closer:.1%}; the interval alone {above:.1%}, {below:.1%}"


def trial(data, tries=1000, n=1000):
    """How often each word comes up on invented reports when the older version is right, when the newer one is, and when neither is closer; beside it, what the interval alone would have said."""
    jobs = []
    for c, rows in gather(data).items():
        ts = stormy(rows)
        HELD[c] = ts, numbers(ts), draws(ts, n), inventor(ts)
        jobs += [(c, a, b, truth, swing, tries) for a, b in pairs(HELD[c][1]) for swing in (0, .2) for truth in (a, b, None)]
    print(f"{tries} sets of invented reports a line", flush=True)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(tried, jobs):
            print(line, flush=True)


def page(got_rows):
    pc, inch = p15.pc, lambda g, r: f"{g:+.2f}\" ({r[0]:+.2f} to {r[1]:+.2f})"
    L = ["# Past storms on each version of our method", "",
         "Rules: `research/PLAN.md` section 51. Script: `research/regrade.py`. Totals of 2 or 3 mornings first due 3 to 8 days out, winters 2020-21 to 2025-26, inches at the Collins stake and Rendezvous Bowl. The same storms for every version. Brackets are 95% intervals, for these winters: too narrow for the next one.", "",
         "**The computed number only, not our calls:** what Claude's judgment adds can't be rerun. Utah's lines are rebuilt. The rules were chosen on these winters, so the newest version is flattered; the range widths and Alta's bend were fitted on some of them too. No logged call is changed, and this winter's storms aren't in it.", "",
         f"**\"{NONE}\" is the usual answer and clears nothing:** on invented reports a change the size of the tenth gets it 4 times in 5. \"Worse\" and \"Closer\" need the interval clear of 0 and at least {AGREE} of the six winters the same way. Even so one of them comes up about 1 time in 6 when neither version is closer and winters swing.", "",
         f"**The floor:** a total counts when its two raw forecasts, the middle of Utah's two lines and the middle of the 15-day chart's two averages, average {FLOOR}\"+. It leans on the chart at Alta, which runs higher than Utah there, so it picks more of the chart's highs and tilts against `m14` and what follows it. \"Every total\" has no floor.", "",
         "**\"Forecast over what fell\" under 1 isn't a miss by itself.** It adds up inches, and a few very big storms, which no single number can call, carry the sum: on invented reports with the scatter of ours, a number that half the reports beat adds up to about 0.84 of what fell. "
         "Whether a version runs high or low shows in \"Reports above it\", the share of reports over the number: half is right, fewer means it runs high, more that it runs low.", "",
         *(f"- **{v.name}:** {v.what}." for v in VERSIONS), ""]
    for c, rows in got_rows.items():
        ts, name = stormy(rows), o.PLACES[c]
        got = numbers(ts)
        ps = pairs(got)
        shown = [VERSIONS[-1].name] if not ps else list(got)
        L += [f"## {name}", ""] + ([] if ps else ["Every version gives the same number here, so it is printed once.", ""])
        for a, b in ps:
            v = against(ts, got[a], got[b])
            L += [f"- **{b} against {a}: {v['words']}.** Average miss {inch(v['gap'], v['range'])}, plus is worse; closer in {v['closer']} of the {v['winters']} winters it changed; another number on {v['changed']} of {len(ts)} totals, {v['storms']} storms."]
        L += [""] * bool(ps) + ["| Storms | Version | Totals / storms | Average miss | Forecast over what fell | Reports above it (half is right) | Inside the range | Over the top | 12\"+ said / came | Totals with a range |", "|---|---|---|---|---|---|---|---|---|---|"]
        for group, f in GROUPS.items():
            k = np.array([f(r) for r in ts])
            q = [r for r, z in zip(ts, k) if z]
            for v in shown if q else ():
                g = grade(q, got[v][k])
                L.append(f"| {group} | {v if ps else 'all versions'} | {g['n']} / {g['storms']} | {g['miss']:.2f}\" | {g['over']:.2f} | {pc(g['above'])} | {pc(g['inside'])} | {pc(g['top'])} | {pc(g['said'])} / {pc(g['came'])} | {g['ranged']} |")
        for v, x in numbers(rows).items():
            if v in shown:
                g = grade(rows, x)
                L.append(f"| Every total | {v if ps else 'all versions'} | {g['n']} / {g['storms']} | {g['miss']:.2f}\" | {g['over']:.2f} | {pc(g['above'])} | | | | |")
        L.append("")
        if ps:
            L += ["Average miss, newer less older, by kind of storm. After each interval: in how many of the winters it changed the newer one was closer, and how many storms it changed.", "",
                  f"These lines carry no word, and nothing here checks that at least {AGREE} of the six winters agree, so an interval clear of 0 isn't a finding. The last column has no floor on size and decides nothing.", "", "| | " + " | ".join([*list(GROUPS)[1:], "Every total"]) + " |", "|" + "---|" * (len(GROUPS) + 1)]
            for a, b in ps:
                cells = []
                for q in [[r for r in ts if f(r)] for f in list(GROUPS.values())[1:]] + [rows]:
                    x = numbers(q)
                    v = against(q, x[a], x[b]) if q else None
                    cells.append("none" if not v else "the same number" if not v["changed"] else f"{inch(v['gap'], v['range'])}; closer in {v['closer']} of {v['winters']} winters; {v['storms']} storm{'s' * (v['storms'] != 1)}")
                L.append(f"| {b} against {a} | " + " | ".join(cells) + " |")
            L.append("")
    return "\n".join(L)


def main(a):
    if len(a) == 2 and a[0] in ("counts", "trial"):
        globals()[a[0]](pathlib.Path(a[1]))
    elif len(a) in (3, 4) and a[0] == "run":
        if a[3:] != ["--reviewed"]:
            sys.exit("The rules (research/PLAN.md section 51) are reviewed before any result is read: add --reviewed once they are.")
        data = pathlib.Path(a[1])
        text = page(gather(data, o.reports(data)))
        pathlib.Path(a[2]).write_text(text)
        print(text)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
