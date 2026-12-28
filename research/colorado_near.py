#!/usr/bin/env python3
"""Does our snow number miss in a steady way in Colorado, the next morning and two to four mornings out? Stretches A and B of research/PLAN.md section 76. Tests and words: colorado_misses.py.

Usage:
    colorado_near.py counts DATA REPORTS                       forecasts and blocks by resort, stretch, winter and slice: whether a report exists, never an amount
    colorado_near.py tries  DATA REPORTS [A|B]                 what the tests can see, on invented reports: whether a report exists, never an amount
    colorado_near.py read   DATA REPORTS OUT.md --reviewed     the one read; every slice also in OUT.csv. No date and no single report leaves

DATA is a research-data checkout (blend/asnow, blend/asnow1h/12z, hrrr, storm-ski, colorado-chart). REPORTS is the private report file, read where it is.

The clock. A report is the 24 hours to 5 am Mountain: 12Z to 12Z in standard time, 11Z to 11Z in daylight time.
    A, the 12z run of the day before: its hours 1 to 24. In daylight time its hours 1 to 23, so the first of the report's 24 hours is missing: it was over before the run began.
    B, the 06z run: four six-hour periods to 12Z. Past hour 36 there is nothing finer, so in daylight time the 24 hours end an hour late (6 am).
A missing hour, period or run gives no number: nothing is filled in, and no other run stands in. Where the start is an average, both have to be there.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import colorado_misses as cm  # noqa: E402
import formula_fit as ff  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402
import replay as rp  # noqa: E402

AT = {"STORM": "R-STEAMBOAT", "CABTP": "R-WINTERPARK", "CO070": "R-COPPER", "SCEC2": "R-ABASIN", "SMASS": "R-SNOWMASS", "HIGH": "R-HIGHLANDS"}
AVERAGED = ("STORM", "SCEC2", "CO070")                                            # three_way.py starts these from an average, the rest from NBM alone
FIVE = {c: "SMASS" if c == "HIGH" else c for c in cm.PLACES}                      # B and the American have no point at Highlands: Snowmass's number
CLOCK, LEADS = "05:00", (2, 3, 4)
TEST, BEFORE = (2022, 2023, 2024, 2025), (2020, 2021)                             # winters by the year they start
STRETCH = {"A": "The next morning", "B": "Two to four mornings out"}
NUMBER = {"A": "The number: the average of NBM and HRRR at Steamboat, A-Basin and Copper, NBM alone at the others; each the 12z run of the day before, at the resort. In daylight time the run holds 23 of the 24 hours, so March and April read a little low by themselves.",
          "B": "The number: NBM's 06z run, a morning at a time, at the points it was saved at. Highlands is read against Snowmass's number. A morning counts once for each run that reaches it, so up to three times."}
DAYS = {"A": {}, "B": {f"{k} mornings out": (k,) for k in LEADS}}
ALL = "All of them"
WHERE = [*cm.SHORT.values(), ALL]
SAME = 1.10                                                                       # another forecast goes the same way from here
LEVEL_AT = 6                                                                      # inches: said and came


# ---------- the numbers: {(place, issue date, report morning): inches} ----------
def hourly(data, first=(11, 2), last=(5, 1)):
    """(NBM, HRRR) for the next morning, each its 12z run of the day before at the resort's own point."""
    store, nbm, hrrr = hs.same_load(data, set(AT.values())) or {"vals": {}, "named": {}}, {}, {}
    totals = hs.load_totals(data, "hrrr", [hs.season_name(y) for y in cm.SIX], {})
    for y in cm.SIX:
        for k in range((dt.date(y + 1, *last) - dt.date(y, *first)).days + 1):
            m = dt.date(y, *first) + k * cm.D1
            end = rp.report_end_utc(CLOCK, m)
            run, a, b = hf.forecast_window(end, "first24")
            for c, point in AT.items():
                n, h = hs.same_value(store, point, end, "W1")[0], hf.window_total(totals, f"{run:%Y%m%d%H}", hs.pkey(point, (0, 0)), "asnow", a, b)
                if n is not None:
                    nbm[c, m - cm.D1, m] = n
                if h is not None:
                    hrrr[c, m - cm.D1, m] = h / ff.MM
    return nbm, hrrr


def start(nbm, hrrr):
    """What a call starts from: the plain average of the two where both are there, NBM alone at the others."""
    return {k: (v + hrrr[k]) / 2 if k[0] in AVERAGED else v for k, v in nbm.items() if k[0] not in AVERAGED or k in hrrr}


def ahead(asnow):
    """NBM's 06z run, report mornings 2 to 4 after its date. asnow: formula_fit.load_asnow's."""
    out = {}
    for d, run in asnow.items():
        if run["cycles"] == {ff.N_CYCLE}:
            for k in LEADS:
                m = d + k * cm.D1
                end = ff.nearest_end(ff.hours_between(ff.run_dt(d, int(ff.N_CYCLE)), rp.report_end_utc(CLOCK, m)), 0)
                for c, point in FIVE.items():
                    v = [run["vals"].get((point, end - 24 + 6 * i, end - 18 + 6 * i)) for i in range(4)]
                    if None not in v:
                        out[c, d, m] = sum(v) * ff.M_TO_IN
    return out


def american(data):
    """The American ensemble's mean times Utah's ratio (colorado-chart/, 00z), mornings 2 to 4 after its date, at the level it was saved at: an index doesn't mind the level, only which mornings reach 1"."""
    out = {}
    for y in cm.SIX:
        with gzip.open(data / f"colorado-chart/{y}-gefs.csv.gz", "rt") as h:
            for issue, place, m, what, *v in csv.reader(h):
                if what == "snow" and int(m) in LEADS and "" not in v:
                    d = dt.date.fromisoformat(issue)
                    for c in (c for c, p in FIVE.items() if p == place):
                        out[c, d, d + int(m) * cm.D1] = float(np.mean(np.array(v, float)))
    return out


def load(data, have):
    """{stretch: {"rows": the number tested, "before": the same in the two winters before, "HRRR" and so on: another forecast's rows}}. Another forecast is sorted by the weather of the run the number itself would have had."""
    sky, (nbm, hrrr), us = cm.weather(data), hourly(data), american(data)
    late = ahead(ff.load_asnow(data, [hs.season_name(y) for y in cm.SIX]))
    in_ = lambda numbers, ys: cm.rows({k: v for k, v in numbers.items() if cm.winter(k[2]) in ys}, have, sky)  # noqa: E731
    day2 = {(c, d + cm.D1, m): v for (c, d, m), v in us.items() if (m - d).days == 2}      # its files start at morning 2: for the next morning, the run of the day before
    return {"A": {"rows": in_(start(nbm, hrrr), TEST), "NBM alone": in_(nbm, TEST), "HRRR alone": in_(hrrr, cm.SIX), "The American ensemble, a day older": in_(day2, cm.SIX)},
            "B": {"rows": in_(late, TEST), "before": in_(late, BEFORE), "The American ensemble": in_(us, cm.SIX)}}


# ---------- the slices, judged as one list ----------
def sorts(rs, stretch, cut=None):
    """{slice: 1 in, 0 not, -1 no weather} by how its chance is worked out: weather, dates, sizes."""
    by = cm.by_date(rs, DAYS[stretch])
    return cm.by_weather(rs, cut), {n: s for n, s in by.items() if "forecast" not in n}, {n: s for n, s in by.items() if "forecast" in n}


def chances(rs, parts, dr, n, seed=cm.SEED):
    """What chance alone gives for each kind of slice, [try, slice, place + 1]: the weather turned round, or, for dates and sizes, the blocks redrawn, about 1 instead of about the value read."""
    out = [cm.turned(rs, parts[0], n, seed)]
    for i, part in enumerate(parts[1:]):
        x = np.array([[cm.index(rs, s, w, sized=not i)[:, -1] for s in part.values()] for w in dr])
        out.append(np.exp(logs(x) - np.nanmean(logs(x), 0)))
    return out


def logs(x):
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.log(x)
    return np.where(np.isfinite(x), x, np.nan)


def judge(rs, stretch, dr, luck, wide=None):
    """[Slice] of a stretch. colorado_misses.read judges each kind of slice among its own; the rule says among all the slices of the stretch, so `whole` is worked out again here over the three kinds together.
    The word is given again too, from the winters that have an index: read's own counts a winter without one as going a low slice's way. wide: the redraws the ranges come from (dr unless said)."""
    found = []
    for i, (part, by_luck) in enumerate(zip(sorts(rs, stretch), luck)):
        names, x = list(part), logs(by_luck)
        mid, sd = np.nanmean(x, 0), np.nanstd(x, 0)
        for s in cm.read(rs, part, dr if wide is None else wide, by_luck, sized=i < 2):
            at = names.index(s.name), WHERE.index(s.place)
            found.append((s, abs(np.log(s.index) - mid[at]) / sd[at], np.abs(x[:, at[0], at[1]] - mid[at]) / sd[at]))
    far, out = np.nanmax([q[2] for q in found], 0), []
    for s, z, _ in found:
        whole = float(np.mean(far >= z))
        word, same = cm.spell(s.index, s.own, whole, [v for v in s.winters if not np.isnan(v)])
        out.append(s._replace(whole=whole, word=word, same=same))
    return out


def stretch_read(rs, stretch, n=cm.SHIFTS, draws=cm.DRAWS):
    """([Slice], redraws, (leads, steady misses) by chance, at most)"""
    dr = cm.redraws(rs, draws)
    luck = chances(rs, sorts(rs, stretch), dr, n)
    m = min(len(x) for x in luck)
    return judge(rs, stretch, dr, luck), dr, cm.by_luck(rs, None, np.exp(logs(np.concatenate([x[:m] for x in luck], 1))))      # an index of 0 would spoil its slice for every try


# ---------- part 3, the first check, and part 4 ----------
def inside(rs, stretch, name, place, cut=None):
    """(the slice as 1, 0, -1; the rows it is read on)"""
    s = {n: v for part in sorts(rs, stretch, cut) for n, v in part.items()}[name]
    return s, (s == 1) & ((place == ALL) | (rs.place == WHERE.index(place)))


def other_forecast(rs, stretch, s, cut, winters=cm.SIX):
    """(index, winters going the slice's way, winters read, mornings) of one slice in another forecast, its own mornings of 1"+, the same cut points."""
    rs = cm.Rows(*(x[np.isin(rs.winter, winters)] for x in rs))
    part, m = inside(rs, stretch, s.name, s.place, cut)
    at = cm.index(rs, part, sized="forecast" not in s.name)[WHERE.index(s.place)]
    by = [at[j] for j, y in enumerate(cm.SIX) if (m & (rs.winter == y)).sum() >= 3]
    return at[-1], sum((v > 1) == (s.index > 1) for v in by), len(by), int(m.sum())


def goes_too(v, index):
    return v >= SAME if index > 1 else v <= 1 / SAME


def without(rs):
    """Each number times its resort's own overall factor, made without that winter: what a slice's factor has to beat."""
    out = np.empty(len(rs.f))
    for p in np.unique(rs.place):
        for y in np.unique(rs.winter[rs.place == p]):
            m, rest = (rs.place == p) & (rs.winter == y), (rs.place == p) & (rs.winter != y)
            out[m] = rs.f[m] * cm.best(rs.f[rest], rs.r[rest])
    return out


def levels(rs, dr):
    """{place: (word, share above, range, fell over said, each winter, said and came, mornings, share above where it says 3")}. A number says 3" from 2.5"."""
    out = {}
    for p, name in enumerate(cm.SHORT.values()):
        m = rs.place == p
        f, r = rs.f[m], rs.r[m]
        out[name] = (*cm.level(f, r, rs.winter[m], dr[:, m]), cm.said_came(f, r, LEVEL_AT), int(m.sum()), cm.share_above(f[f >= 2.5], r[f >= 2.5], np.ones((f >= 2.5).sum())))
    return out


# ---------- the page ----------
pct = lambda v: "–" if np.isnan(v) else f"{round(100 * v)}%"  # noqa: E731
num = lambda v: "–" if np.isnan(v) else f"{v:.2f}"  # noqa: E731
year = lambda y: f"{y}-{(y + 1) % 100:02d}"  # noqa: E731
row = lambda *cells: "| " + " | ".join(str(c) for c in cells) + " |"  # noqa: E731
head = lambda *cells: [row(*cells), "|" + "---|" * len(cells)]  # noqa: E731


def factor(v):
    word, gain, (a, b), near, of, k = v
    return f"{'**' + word + '**' if word == 'Helps' else word} | {k:.2f} | {pct(gain)} ({round(100 * a)} to {round(100 * b)}) | {near} of {of}"


def section(name, got, n=cm.SHIFTS, draws=cm.DRAWS):
    """(lines of the page, rows of the table) for one stretch."""
    rs, before = got["rows"], got.get("before")
    slices, dr, (leads, misses) = stretch_read(rs, name, n, draws)
    level, cut = levels(rs, dr), cm.cuts(rs)
    old = cm.Rows(*(np.concatenate(q) for q in zip(before, rs))) if before is not None and len(before.f) else None
    ys = [cm.SIX.index(y) for y in TEST]
    L = [f"## {name}. {STRETCH[name]}", "", f"{NUMBER[name]} {len(rs.f)} {'forecasts' if name == 'B' else 'mornings'}, {np.mean(~np.isnan(rs.t)):.0%} with forecast weather.", "",
         f"**1. The level.** Share of reports above the number in whole inches, a tie counting half; 50% is right. Beside it, no reading: the same where it says 3\"+, inches fallen over inches said, and {LEVEL_AT}\"+ said, came, both.", "",
         *head("Resort", "Word", "Above (95%)", *map(year, TEST), "Above, says 3\"+", "Fell over said", f"{LEVEL_AT}\"+ said / came / both", "Forecasts" if name == "B" else "Mornings")]
    L += [row(p, f"**{w}**", f"{pct(s)} ({100 * r[0]:.0f} to {100 * r[1]:.0f})", *(pct(each[j]) for j in ys), pct(big), num(ratio), " / ".join(map(str, sc)), k) for p, (w, s, r, ratio, each, sc, k, big) in level.items()]
    if before is not None:
        L += ["", "The two winters before, a description (another version of NBM):", "", *head("Resort", *map(year, BEFORE), "Forecasts")]
        for p, place in enumerate(cm.SHORT.values()):
            m = before.place == p
            L.append(row(place, *(pct(cm.share_above(before.f[q], before.r[q], np.ones(q.sum()))) if (q := m & (before.winter == y)).sum() >= 10 else "–" for y in BEFORE), m.sum()))
    flagged = [s for s in slices if s.word in cm.OUR]
    say = lambda k, one, many: f"{k} {one if k == 1 else many}"  # noqa: E731
    count = collections.Counter(s.word for s in slices)
    L += ["", f"**2. The slices.** {len(slices)} read. **{say(count['Steady miss'], 'steady miss', 'steady misses')} and {say(count['Lead'], 'lead', 'leads')}.** How many chance alone gives: {LUCK[name][0]:.1f} leads and {LUCK[name][1]:.2f} steady misses a page with invented reports that hold nothing (`tries`); "
          f"{leads:.1f} and {misses:.2f} by this page's own shuffles, before the winters are counted.", "",
          "Index: what fell in the slice over what would have fallen had the number missed there as on the resort's other mornings; 1.00 is no difference. Chance: of one this far off in this slice alone, and in any slice of this stretch.", "", *CAUTION[name]]
    extra = [year(y) for y in BEFORE] if old is not None else []
    was = {}
    if old is not None:
        for part, sized in zip(sorts(old, name, cut), (True, True, False)):
            for s, v in part.items():
                m = np.array([[((v == 1) & (old.winter == y) & ((old.place == p) | (p == len(cm.PLACES)))).sum() >= 3 for y in BEFORE] for p in range(len(WHERE))])
                was[s] = np.where(m, cm.index(only(old, BEFORE), v[np.isin(old.winter, BEFORE)], sized=sized)[:, [cm.SIX.index(y) for y in BEFORE]], np.nan)
        L += [f"{' and '.join(extra)} are a description and count toward nothing.", ""]
    L += head("Slice", "Where", "Index (95%)", "Chance, alone / any", *map(year, TEST), "Same way", *extra, "Forecasts / blocks" if name == "B" else "Mornings / blocks", "Word")
    L += [row(s.name, s.place, f"{s.index:.2f} ({s.range[0]:.2f} to {s.range[1]:.2f})", f"{share(s.own)} / {share(s.whole)}", *(num(s.winters[j]) for j in ys), f"{s.same} of {np.sum(~np.isnan(s.winters))}",
              *(num(v) for v in (was[s.name][WHERE.index(s.place)] if extra else ())), f"{s.mornings} / {s.storms}", f"**{s.word}**" if s in flagged else s.word) for s in slices]
    L += ["", f"**3. Another forecast.** The same slice, cut at the same points, on that forecast's own 1\"+ mornings: index, winters its way, mornings. It goes the same way from {SAME:.2f}, or {1 / SAME:.2f} and under. HRRR and the American are today's versions; if neither shows a miss, it may be the old NBM's.", ""]
    others = [k for k in got if k not in ("rows", "before")]
    if flagged:
        L += head("Slice", "Where", "Index", *others, "Reading")
        for s in flagged:
            cells, same = [], []
            for k in others:
                v, went, of, m = other_forecast(got[k], name, s, cut)
                four = other_forecast(got[k], name, s, cut, TEST)[0] if len(np.unique(got[k].winter)) > len(TEST) else np.nan
                cells.append(f"{num(v)}, {went} of {of} winters, {m}" + ("" if np.isnan(four) else f"; the last four {four:.2f}"))
                if k != "NBM alone" and goes_too(v, s.index):
                    same.append(k)
            L.append(row(s.name, s.place, f"{s.index:.2f}", *cells, "Also in " + " and ".join(k[0].lower() + k[1:] if k.startswith("The") else k for k in same) if same else "**May be the old version's**"))
        if name == "A":
            L += ["", f"At {', '.join(cm.SHORT[c] for c in AVERAGED)} the number is half HRRR, so HRRR is no outside witness there."]
    else:
        L.append("Nothing to check.")
    L += ["", "**4. Would a fix have helped?** One factor, made without the winter it is tried on. A slice's has to beat the resort's own overall factor too; the smaller gain is shown. The factor is the one from all winters.", ""]
    off = [p for p, v in level.items() if v[0] in ("Runs low", "Runs high")]
    if off or flagged:
        L += head("What", "Where", "Word", "Factor", "Average miss smaller by (95%)", "Winters nearer")
        for p in off:
            m = rs.place == WHERE.index(p)
            L.append(row(level[p][0], p, factor(cm.helps(rs.f[m], rs.r[m], rs.winter[m], dr[:, m]))))
        own = without(rs)
        for s in flagged:
            _, m = inside(rs, name, s.name, s.place, cut)
            L.append(row(s.name, s.place, factor(cm.helps(rs.f[m], rs.r[m], rs.winter[m], dr[:, m], own[m]))))
    else:
        L.append("Nothing to fix.")
    table = [[name, s.name, s.place, *(f"{v:.3f}" for v in (s.index, *s.range, s.own, s.whole)), *("" if np.isnan(v) else f"{v:.3f}" for v in s.winters), s.same, s.mornings, s.storms, s.word] for s in slices]
    return L + [""], table


def only(rs, winters):
    m = np.isin(rs.winter, winters)
    return cm.Rows(*(x[m] for x in rs))


def share(v):
    return "under 1%" if v < .01 else f"{100 * v:.0f}%"


COLUMNS = ["stretch", "slice", "place", "index", "low", "high", "chance_alone", "chance_any", *(f"w{y}" for y in cm.SIX), "winters_same_way", "forecasts", "blocks", "word"]
LUCK = {"A": (2.9, .13), "B": (2.8, .08)}                                         # leads and steady misses a page where there is nothing, winters counted: from `tries`, Dec 28 2026, before any read
CAUTION = {"A": [], "B": ["Size and days ahead don't stand by themselves here. Reports invented to follow the average of a morning's runs, with nothing else in them, gave 1 to 3\" as a steady miss at all of them together in 52% of tries, 6\"+ in 22%, and 2 mornings out at one resort in 19%: "
                          "runs that disagree are enough for that. Weather and part of the winter hardly ever did (under 1%).", ""]}


def page(got, n=cm.SHIFTS, draws=cm.DRAWS):
    L, table = ["# Does our snow number miss in a steady way in Colorado? The next morning, and two to four mornings out", "",
                "Rules: `research/PLAN.md` section 76. Script: `research/colorado_near.py`. Totals and shares only; no date and no report is listed. Brackets: 95%, ten-day blocks redrawn whole. A morning counts from 1\" forecast.", ""], []
    for name, v in got.items():
        lines, rows = section(name, v, n, draws)
        L, table = L + lines, table + rows
    return "\n".join(L), table


# ---------- counts ----------
def exists(have):
    """The reports with every amount taken out, before anything else sees them."""
    return {c: dict.fromkeys(days, np.nan) for c, days in have.items()}


def counts(got):
    blocks = lambda rs, m: len(np.unique(rs.winter[m] * 1000 + (rs.day[m] - np.array([dt.date(y, 10, 1).toordinal() for y in rs.winter[m]])) // cm.BLOCK))  # noqa: E731
    L = ["whether a report exists; no amount is read", ""]
    for name, v in got.items():
        rs, cut = v["rows"], cm.cuts(v["rows"])
        both = v.get("before")
        L += [f"## {name}. {STRETCH[name]}: forecasts of 1\"+ with a report / ten-day blocks", "", *head("Resort", "All", "Mornings", *map(year, TEST), *(map(year, BEFORE) if both is not None else ()), "With weather", "Temperature cuts, C", "Windiest from, m/s")]
        cell = lambda q, m: f"{m.sum()} / {blocks(q, m)}"  # noqa: E731
        for p, place in enumerate(WHERE):
            m = (rs.place == p) | (place == ALL)
            c = cut.get(p)
            L.append(row(place, cell(rs, m), len(np.unique(rs.place[m] * 10 ** 7 + rs.day[m])), *(cell(rs, m & (rs.winter == y)) for y in TEST), *(cell(both, ((both.place == p) | (place == ALL)) & (both.winter == y)) for y in BEFORE if both is not None),
                         f"{np.mean(~np.isnan(rs.t[m])):.0%}", "" if c is None else f"{c[0][0]:.1f}, {c[0][1]:.1f}", "" if c is None else f"{c[1]:.1f}"))
        L += ["", *head("Slice", *WHERE)]
        for part in sorts(rs, name):
            L += [row(n, *(cell(rs, (s == 1) & ((rs.place == p) | (place == ALL))) for p, place in enumerate(WHERE))) for n, s in part.items()]
        L += ["", "Another forecast, 1\"+ of its own with a report: " + "; ".join(f"{k} {len(q.f)}, winters {', '.join(map(year, np.unique(q.winter)))}" for k, q in v.items() if k not in ("rows", "before")), ""]
    return "\n".join(L)


# ---------- tries: what the tests can see ----------
QUICK = 300                                                                       # shifts and redraws a try
NOTHING, SHARED = "nothing", "nothing, one report a morning"
PLANTED = [(NOTHING, 1.), (SHARED, 1.), *(("coldest third", x) for x in (1.25, 1.4, 1.6)), ("November and December", 1.4)]
SPREAD = .5 * (2 * (.7 * .7) ** 2 + .2 ** 2)                                      # half the variance colorado_misses.invented gives the logs: its reports average the number, so their middle lies this far under it


def one_report(rs, g):
    """Invented reports that follow the average of a morning's forecasts, one a morning. colorado_misses.invented gives each run's forecast of the same morning a report of its own, so runs never disagree beside one report; here they do, as they will."""
    first, back = np.unique(rs.place * 10 ** 7 + rs.day, return_index=True, return_inverse=True)[1:]
    mean = (np.bincount(back, rs.f) / np.bincount(back))[back]
    return cm.invented(rs._replace(f=mean), g, {"all": np.ones(len(rs.f))}, slice_="all")[first][back]


def tried(job):
    """Counter of what the page says, over some tries of one setting."""
    rs, stretch, slice_, effect, everywhere, seeds = job
    parts, n = sorts(rs, stretch), collections.Counter()
    slices, dr = {k: v for q in parts for k, v in q.items()}, cm.redraws(rs, QUICK)
    for k in seeds:
        g, at = np.random.default_rng(k), None if everywhere else k % len(cm.PLACES)
        q = rs._replace(r=one_report(rs, g) if slice_ == SHARED else cm.invented(rs, g, slices, effect, at, "coldest third" if effect == 1 else slice_))
        got = judge(q, stretch, dr, chances(q, parts, dr, QUICK, k), wide=dr[:20])
        n["pages with one"] += any(s.word == cm.OUR[0] for s in got)
        for s in got:
            n["page", s.word] += 1
            if effect == 1:
                n[s.name, "one" if s.place != ALL else ALL, s.word] += 1
            elif s.name == slice_ and (everywhere or s.place in (ALL, WHERE[at])):
                n["it", "one" if s.place != ALL else ALL, s.word] += 1
        n["tries"] += 1
    return n


def level_tried(job):
    rs, low, seeds = job
    n, dr = collections.Counter(), cm.redraws(rs, QUICK)
    for k in seeds:
        r = cm.invented(rs._replace(f=rs.f * np.exp(SPREAD) / (1 - low)), np.random.default_rng(k), {"all": np.ones(len(rs.f))}, slice_="all")
        n.update(v[0] for v in levels(rs._replace(r=r), dr).values())
    return n


def tries(got, k=80, workers=4):
    """Tables of how often each word comes up. A share from 80 tries is good to about 5 points; "nothing" gets three times as many."""
    print(f"Invented reports that follow the number but for luck; {QUICK} shifts and redraws a try. Shares of tries: Steady miss / Lead. A slice planted at one resort: the resorts take turns.\n")
    some = lambda m: [range(i, m, workers) for i in range(workers)]  # noqa: E731
    words = lambda n, *key: " / ".join(f"{n[*key, w] / max(1, sum(n[*key, v] for v in (*cm.OUR, cm.CALM))):.1%}" for w in cm.OUR)  # noqa: E731
    with ProcessPoolExecutor(workers) as ex:
        for name, v in got.items():
            rs, null, L = v["rows"], {}, [f"## {name}. {STRETCH[name]}", "", *head("Planted", "Where", "Read at a resort that has it", "Read at all of them together", "Steady misses, leads on the whole page", "Pages with a steady miss", "Tries")]
            for slice_, x in PLANTED:
                if slice_ == SHARED and not DAYS[name]:                           # the next morning has one forecast a morning anyway
                    continue
                for everywhere in (True,) if x == 1 else (False, True):
                    n = sum(ex.map(tried, [(rs, name, slice_, x, everywhere, s) for s in some(3 * k if x == 1 else k)]), collections.Counter())
                    null |= {slice_: n} if x == 1 else {}
                    whole = ", ".join(f"{n['page', w] / n['tries']:.2f}" for w in cm.OUR), f"{n['pages with one'] / n['tries']:.0%}", n["tries"]
                    L.append(row(slice_, "–", "any slice: below", "", *whole) if x == 1 else
                             row(f"{slice_}, {x:g} times", "every resort" if everywhere else "one resort", words(n, "it", "one"), words(n, "it", ALL), *whole))
            L += ["", *head("Slice, nothing there", *(f"{k}: {w}" for k in null for w in ("one resort", "all of them")))]
            L += [row(s, *(words(n, s, w) for n in null.values() for w in ("one", ALL))) for part in sorts(rs, name) for s in part]
            L += ["", *head("The number is under the middle by", "Runs low", "About right", "Not settled", "Runs high")]
            for low in (0, .2, .3):
                n = sum(ex.map(level_tried, [(rs, low, s) for s in some(3 * k)]), collections.Counter())
                L.append(row(f"{low:.0%}", *(f"{n[w] / sum(n.values()):.0%}" for w in ("Runs low", "About right", "Not settled", "Runs high"))))
            print("\n".join(L) + "\n", flush=True)


def main(a):
    if len(a) >= 3 and a[0] in ("counts", "tries") and set(a[3:]) <= set(STRETCH):
        got = load(pathlib.Path(a[1]), exists(cm.reports(a[2])))
        got = {k: v for k, v in got.items() if k in a[3:] or not a[3:]}
        return print(counts(got)) if a[0] == "counts" else tries(got)
    if a[:1] == ["read"]:
        if len(a) != 5 or a[4] != "--reviewed":
            sys.exit("read sets reports beside forecasts: only after the rules and the code are reviewed, with --reviewed")
        text, table = page(load(pathlib.Path(a[1]), cm.reports(a[2])))
        out = pathlib.Path(a[3])
        out.write_text(text)
        with out.with_suffix(".csv").open("w", newline="") as h:
            csv.writer(h, lineterminator="\n").writerows([COLUMNS, *table])
        return None
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
