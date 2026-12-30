#!/usr/bin/env python3
"""Do the Weather Service's written peak forecasts bring our snow number closer? Rules, words and limits: research/PLAN.md section 97.

    nws_peak_grade.py counts DATA [PRIVATE]                      forecasts by place and winter: whether a report exists, never an amount
    nws_peak_grade.py tries  DATA [PRIVATE]                      what the readings can see, on invented reports: whether a report exists, never an amount
    nws_peak_grade.py read   DATA PRIVATE OUT.md --reviewed      the one read. No date and no single report leaves. PRIVATE "-": Alta and Jackson only, whose reports are public

DATA is a research-data checkout: nws-peaks, blend/asnow, blend/asnow1h/12z, hrrr, backtest/obs, rendezvous-bowl. PRIVATE is the private Colorado report file, read where it is; without it only Alta and Jackson count.

THE NUMBERS, inches over the 24 hours to a report morning M
  W   the Weather Service: the newest product issued from 8 pm two evenings before M to 5 am on the day before (A), or a day earlier (B); its day period (ends 4 to 7 pm) and night period (ends 4 to 7 am) added.
      The 12 hour row; where it has no snow, its two 6 hour rows. A period that isn't whole gives no number, and no older product stands in for a hole.
  N   NBM. A: the 12z run of the day before M, hourly, at the resort's own point (issued AFTER W). B: the 06z run two days before M, four 6 hour periods, at the points it was saved at (issued within hours of W)
  S   what a call starts from. A: the average of N and HRRR's 12z run at Alta, Jackson, Steamboat, A-Basin and Copper, N alone at Winter Park and Snowmass. B: N
  SW  W taken in as one more equal voice: the plain average of everything in S and W
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import colorado_misses as cm  # noqa: E402
import formula_fit as ff  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402
import our_start as o  # noqa: E402
import replay as rp  # noqa: E402

# place: (name, office, the peaks whose average is W, NBM and HRRR's point for A, NBM's for B, HRRR in the start)
PLACES = {
    "STORM": ("Steamboat", "BOU", ("MT. WERNER",), "R-STEAMBOAT", "STORM", True),
    "CABTP": ("Winter Park", "BOU", ("BERTHOUD PASS",), "R-WINTERPARK", "CABTP", False),
    "CO070": ("Copper", "BOU", ("VAIL PASS", "FREMONT PASS"), "R-COPPER", "CO070", True),
    "SCEC2": ("A-Basin", "BOU", ("LOVELAND PASS",), "R-ABASIN", "SCEC2", True),
    "SMASS": ("Snowmass", "BOU", ("SNOWMASS",), "R-SNOWMASS", "SMASS", False),
    "CLN": ("Alta", "SLC", ("ALTA",), "R-ALTA", "CLN", True),
    "JHRV": ("Jackson", "RIW", ("RENDEZVOUS MOUNTAIN",), "R-JACKSON", "JHRV", True),
}
COLORADO = ("STORM", "CABTP", "CO070", "SCEC2", "SMASS")
GROUPS = {"Colorado, all five": COLORADO, "Alta": ("CLN",), "Jackson": ("JHRV",)}
WINTERS = {"A": (2022, 2023, 2024, 2025), "B": (2021, 2022, 2023, 2024, 2025)}      # by the year they start: NBM's 12z runs begin in 2022, the peaks' forecasts in 2021
TITLE = {"A": "The next morning", "B": "Two mornings out"}
FIRST, LAST = (11, 20), (4, 15)
CLOCK, D1 = "05:00", dt.timedelta(days=1)
STORM = 1.5                                                                       # a row counts when S or W says 2" in whole inches; never by what fell
BIG, NEAR = 5.5, 2.5                                                              # 6" and 3" as said in whole inches
GAIN = .03                                                                        # the smallest gain worth a change
HOLD = 20.                                                                        # inches a level is held toward 1 by
FLAG = .15                                                                        # how much more often 6"+ has to come when they say it and we don't
BLOCK, DRAWS, SEED = 10, 2000, 97
RANGES = {"BOU": (dt.date(2022, 12, 15), dt.date(2025, 10, 9)), "RIW": (dt.date(2022, 12, 1), cm.LOCK)}      # issue dates whose low and high end can be used (nws_peak_text.py's header), less the fall of 2023
NOT_THEIRS = (dt.date(2023, 10, 1), dt.date(2023, 12, 10))

Rows = collections.namedtuple("Rows", "place winter block S W N SW r low high")   # one line a place and morning; low, high: W's own ends, nan where there are none


# ---------- the Weather Service ----------
def products(path, peaks):
    """{peak: {issued, local: {(end date, "day" or "night"): (snow, low, high)}}} from one office's table; nan where not printed. Local times are wall clock, no zone."""
    raw = collections.defaultdict(dict)
    with gzip.open(path, "rt", newline="") as h:
        for r in csv.DictReader(h):
            if r["peak"] in peaks:
                t = dt.datetime.strptime(r["issued_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=ff.UTC).astimezone(rp.MT).replace(tzinfo=None)
                raw[r["peak"], t][int(r["hours"]), dt.datetime.strptime(r["end_local"], "%Y-%m-%d %H")] = tuple(float(r[k]) if r[k] != "" else np.nan for k in ("snow", "snow_low", "snow_high"))
    out = {p: {} for p in peaks}
    for (p, t), rows in raw.items():
        got = {}
        for hours in (6, 12):                                                     # the 12 hour row last, so it wins wherever it has snow
            for (n, end), v in rows.items():
                part = "night" if 4 <= end.hour <= 7 else "day" if 16 <= end.hour <= 19 else None
                if n != hours or part is None:
                    continue
                if n == 6:
                    before = rows.get((6, end - dt.timedelta(hours=6)))
                    if before is None or np.isnan(before[0] + v[0]):
                        continue
                    v = (before[0] + v[0], np.nan, np.nan)                        # two 6 hour ranges don't add up to one
                if not np.isnan(v[0]):
                    got[end.date(), part] = v
        out[p][t] = got
    return out


def newest(runs, m, back):
    """The newest product issued from 8 pm to 5 am, that 5 am being `back` days before report morning m."""
    five = dt.datetime.combine(m - back * D1, dt.time(5))
    mine = [t for t in runs if five - dt.timedelta(hours=9) <= t < five]
    return runs[max(mine)] if mine else None


def said(runs, m, back):
    """(snow, low, high) of the 24 hours to morning m; the ends only where both halves have one. None if either half has no snow number."""
    p = newest(runs, m, back)
    parts = [] if p is None else [p.get(k) for k in ((m - D1, "day"), (m, "night"))]
    return tuple(np.sum(parts, 0)) if parts and None not in parts else None


def ends_count(office, issued):
    a = RANGES.get(office)
    return bool(a) and a[0] <= issued < a[1] and not NOT_THEIRS[0] <= issued <= NOT_THEIRS[1]


# ---------- the models ----------
def mornings(y):
    a, z = dt.date(y, *FIRST), dt.date(y + 1, *LAST)
    return [a + k * D1 for k in range((z - a).days + 1)]


def models(data):
    """{("A" or "B", place, morning): [NBM] or [NBM, HRRR]}, whole or not there."""
    data, out = pathlib.Path(data), {}
    points = {v[3] for v in PLACES.values()}
    store, totals = hs.same_load(data, points), hs.load_totals(data, "hrrr", [hs.season_name(y) for y in WINTERS["A"]], {})
    late = ff.load_asnow(data, [hs.season_name(y) for y in WINTERS["B"]])
    for c, (_, _, _, point, six, averaged) in PLACES.items():
        for y in WINTERS["A"]:
            for m in mornings(y):
                end = rp.report_end_utc(CLOCK, m)
                v = [hs.same_value(store, point, end, "W1")[0]]
                if averaged:
                    run, a, b = hf.forecast_window(end, "first24")
                    h = hf.window_total(totals, f"{run:%Y%m%d%H}", hs.pkey(point, (0, 0)), "asnow", a, b)
                    v.append(None if h is None else h / ff.MM)
                if None not in v:
                    out["A", c, m] = v
        for y in WINTERS["B"]:
            for m in mornings(y):
                run, d = late.get(m - 2 * D1), m - 2 * D1
                if run and run["cycles"] == {ff.N_CYCLE}:
                    end = ff.nearest_end(ff.hours_between(ff.run_dt(d, int(ff.N_CYCLE)), rp.report_end_utc(CLOCK, m)), 0)
                    v = [run["vals"].get((six, end - 24 + 6 * i, end - 18 + 6 * i)) for i in range(4)]
                    if None not in v:
                        out["B", c, m] = [sum(v) * ff.M_TO_IN]
    return out


# ---------- the reports ----------
def reports(data, private=None):
    """{place: {morning: inches}}, nothing from this winter. Alta's and Jackson's are public (our_start.reports), Colorado's the private file."""
    out = {c: {d: float(v) for d, v in x.items() if d < cm.LOCK} for c, x in o.reports(pathlib.Path(data)).items() if c in PLACES}
    if private:
        out |= {c: v for c, v in cm.reports(private).items() if c in COLORADO}
    return out


def there(have):
    """Every amount taken out: 0 where a report exists."""
    return {c: dict.fromkeys(v, 0.) for c, v in have.items()}


def rows(which, data, have, nums=None):
    """Rows for reading A or B, every morning with W, the models and a report; and {place: {why not: how many}}."""
    nums, got, lost = nums or models(data), [], collections.defaultdict(collections.Counter)
    table = {}
    for office in {v[1] for v in PLACES.values()}:
        table |= {(office, p): x for p, x in products(pathlib.Path(data) / "nws-peaks" / f"{office}.csv.gz", {p for v in PLACES.values() if v[1] == office for p in v[2]}).items()}
    for c in have:
        _, office, peaks, *_ = PLACES[c]
        for y in WINTERS[which]:
            for i, m in enumerate(mornings(y)):
                back = 1 if which == "A" else 2
                w, n, r = [said(table[office, p], m, back) for p in peaks], nums.get((which, c, m)), have[c].get(m)
                if None in w or n is None or r is None:
                    lost[c]["no Weather Service" if None in w else "no model" if n is None else "no report"] += 1
                    continue
                w = np.mean(w, 0)
                low, high = w[1:] if len(peaks) == 1 and ends_count(office, m - back * D1) else (np.nan, np.nan)
                got.append((c, y, y * 100 + i // BLOCK, np.mean(n), w[0], n[0], np.mean([*n, w[0]]), r, low, high))
    return Rows(*(np.array(x) for x in zip(*got))), lost


def pick(R, m):
    return Rows(*(x[m] for x in R))


# ---------- the readings ----------
def redraws(block, draws=DRAWS, seed=SEED):
    """How often each row counts in each redraw: ten-day blocks drawn whole, all places together, each winter keeping its number of them."""
    g, ids = np.random.default_rng(seed), np.unique(block)
    out = np.zeros((draws, len(block)))
    for y in np.unique(ids // 100):
        mine = ids[ids // 100 == y]
        times = g.multinomial(len(mine), np.full(len(mine), 1 / len(mine)), size=draws)
        for j, b in enumerate(mine):
            out[:, block == b] = times[:, [j]]
    return out


def span(v):
    return tuple(np.nanpercentile(v, [2.5, 97.5]))


def level(R, x):
    """x times its own level at each place on the other winters: inches fallen over inches said, held toward 1 by HOLD."""
    out = x.copy()
    for c in np.unique(R.place):
        for y in np.unique(R.winter):
            m, at = (R.place == c) & (R.winter != y), (R.place == c) & (R.winter == y)
            out[at] *= (R.r[m].sum() + HOLD) / (x[m].sum() + HOLD)
    return out


def share_right(x, r):
    """(said 6"+ and came, said or came)"""
    return (x >= BIG) & (r >= BIG), (x >= BIG) | (r >= BIG)


def closer(R, a, b, w):
    """a beside b, both in inches: the average miss of each, a's change in it as a share of b's with its range, winters a is ahead, the change with both levels evened."""
    miss = lambda x: np.abs(x - R.r)  # noqa: E731
    ma, mb = miss(a), miss(b)
    v = (w @ ma) / (w @ mb) - 1
    even = miss(level(R, a)).sum() / miss(level(R, b)).sum() - 1
    ys = np.unique(R.winter)
    (ha, ea), (hb, eb) = share_right(a, R.r), share_right(b, R.r)
    return {"a": ma.mean(), "b": mb.mean(), "change": ma.sum() / mb.sum() - 1, "range": span(v), "ahead": sum(ma[R.winter == y].sum() < mb[R.winter == y].sum() for y in ys), "winters": len(ys),
            "even": even, "right": (ha.sum() / max(ea.sum(), 1), hb.sum() / max(eb.sum(), 1)), "big": (int(ha.sum()), int((a >= BIG).sum()), int(hb.sum()), int((b >= BIG).sum()), int((R.r >= BIG).sum()))}


def word(c):
    """The rule's word for SW beside S (section 97)."""
    lo, hi = c["range"]
    marks = c["change"] <= -GAIN and c["ahead"] >= c["winters"] - 1 and c["even"] < 0 and c["right"][0] >= c["right"][1] - .02
    if marks:
        return "TAKE THEM IN" if hi < 0 else "A LEAN"
    if c["change"] > 0 and lo > 0:
        return "LEAVE THEM OUT"
    return "NO CHANGE"


def flag(R, w):
    """When S says 3 to 5" and W says 6"+: how often 6"+ came, beside the other mornings S says the same inches (3, 4 or 5), since theirs sit nearer the top of ours."""
    near, big, said_ = (R.S >= NEAR) & (R.S < BIG), R.r >= BIG, whole(R.S)
    yes, no = near & (R.W >= BIG), near & (R.W < BIG)

    def apart(k):
        hits = want = n = 0.
        for x in (3, 4, 5):
            a, b = k @ (yes & (said_ == x)), k @ (no & (said_ == x))
            ok = b > 0                                                            # an inch with nothing beside it is left out of both sides
            hits, n = hits + ok * (k @ (yes & big & (said_ == x))), n + ok * a
            want = want + ok * a * (k @ (no & big & (said_ == x))) / np.where(ok, b, 1)
        return np.divide(hits, n, out=np.full(np.shape(n), np.nan), where=n > 0), np.divide(want, n, out=np.full(np.shape(n), np.nan), where=n > 0)
    mine, beside = apart(np.ones((1, len(R.r))))
    v = np.subtract(*apart(w))
    d, (lo, hi) = float(mine[0] - beside[0]), span(v) if yes.any() else (np.nan, np.nan)
    return {"yes": (int((big & yes).sum()), int(yes.sum())), "no": (int((big & no).sum()), int(no.sum())), "beside": float(beside[0]), "diff": d, "range": (lo, hi),
            "word": "TOO FEW" if yes.sum() < 20 else "A REASON TO GO UP" if d >= FLAG and lo > 0 else "NOT A REASON BY ITSELF"}


def storm(R):
    return (R.S >= STORM) | (R.W >= STORM)


# ---------- the page ----------
def pct(x):
    return f"{100 * x:+.1f}%"


def line(name, R, w):
    c = closer(R, R.SW, R.S, w)
    return f"| {name} | {len(R.r)} | {R.r.mean():.1f} | {R.S.mean():.1f} | {R.W.mean():.1f} | {c['b']:.2f} | {c['a']:.2f} | {pct(c['change'])} ({pct(c['range'][0])} to {pct(c['range'][1])}) | {c['ahead']} of {c['winters']} | {pct(c['even'])} | {c['right'][1]:.0%} | {c['right'][0]:.0%} |", c


def alone(words, good, told):
    """Of six answers, one pass by itself is told as less (section 97, "One alone isn't enough")."""
    return [told if w == good else w for w in words] if words.count(good) == 1 else list(words)


def section(which, R):
    out = [f"## {'1' if which == 'A' else '2'}. {TITLE[which]}: does taking the Weather Service in bring our start closer?", "",
           "| | Mornings | Fell | We said | They said | Our miss | With them | Change (95%) | Winters better | Levels evened | 6\"+ right, ours | with them |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    words, R = [], pick(R, storm(R))
    w = redraws(R.block)
    for g, cs in GROUPS.items():
        m = np.isin(R.place, cs)
        if not m.any():
            continue
        text, c = line(f"**{g}**", pick(R, m), w[:, m])
        out.append(text)
        words.append(f"- **{g}: @{word(c)}@**")
        for p in cs if len(cs) > 1 else ():
            q = R.place == p
            if q.any():
                out.append(line(PLACES[p][0], pick(R, q), w[:, q])[0])
    out += ["", *words, "", "Beside, no reading. Each alone:", "", "| | NBM's miss | Theirs | Theirs less NBM's (95%) | Winters theirs is closer | NBM: 6\"+ said, right | They: 6\"+ said, right | 6\"+ came |", "|---|---|---|---|---|---|---|---|"]
    for g, cs in GROUPS.items():
        for name, q in [(f"**{g}**", np.isin(R.place, cs)), *((PLACES[p][0], R.place == p) for p in cs if len(cs) > 1)]:
            if q.any():
                c = closer(pick(R, q), R.W[q], R.N[q], w[:, q])
                ra, sa, rb, sb, came = c["big"]
                out.append(f"| {name} | {c['b']:.2f} | {c['a']:.2f} | {pct(c['change'])} ({pct(c['range'][0])} to {pct(c['range'][1])}) | {c['ahead']} of {c['winters']} | {sb}, {rb} | {sa}, {ra} | {came} |")
    out += ["", "By winter, the change in the miss with them in: " + "; ".join(
        f"{g} " + ", ".join(f"{cm_name(y)} {pct(np.abs(R.SW[q] - R.r[q]).sum() / max(np.abs(R.S[q] - R.r[q]).sum(), 1e-9) - 1)} ({q.sum()})" for y in WINTERS[which] for q in [np.isin(R.place, cs) & (R.winter == y)] if q.any())
        for g, cs in GROUPS.items() if np.isin(R.place, cs).any()) + ".", ""]
    return out


def flags(Rs):
    out = ["## 3. We say 3 to 5\" and they say 6\"+", "", "| | They say 6\"+: 6\"+ came | They don't: 6\"+ came | The same, at the inches we said | Difference (95%) | |", "|---|---|---|---|---|---|"]
    for which, R in Rs.items():
        w = redraws(R.block)
        for g, cs in GROUPS.items():
            q = np.isin(R.place, cs)
            if q.any():
                f = flag(pick(R, q), w[:, q])
                out.append(f"| {g}, {TITLE[which].lower()} | {f['yes'][0]} of {f['yes'][1]} | {f['no'][0]} of {f['no'][1]} | {f['beside']:.0%} | {100 * f['diff']:+.0f} points ({100 * f['range'][0]:+.0f} to {100 * f['range'][1]:+.0f}) | **@{f['word']}@** |")
    return out + [""]


def ends(Rs):
    out = ["## 4. Their low to high end, both halves added (no reading)", "", "| | Mornings | Low to high | Fell under the low end | Inside | Over the high end | High end 6\"+ said, came |", "|---|---|---|---|---|---|---|"]
    for which, R in Rs.items():
        m = storm(R) & ~np.isnan(R.low + R.high)
        for p in PLACES:
            q = m & (R.place == p)
            if q.any():
                lo, hi, r = whole(R.low[q]), whole(R.high[q]), R.r[q]
                out.append(f"| {PLACES[p][0]}, {TITLE[which].lower()} | {q.sum()} | {R.low[q].mean():.1f} to {R.high[q].mean():.1f}\" | {(r < lo).mean():.0%} | {((r >= lo) & (r <= hi)).mean():.0%} | {(r > hi).mean():.0%} | {(hi >= 6).sum()}, {((hi >= 6) & (r >= BIG)).sum()} |")
    return out + [""]


def whole(x):
    return np.floor(np.asarray(x, float) + .5)


def cm_name(y):
    return f"{y}-{(y + 1) % 100:02d}"


def settle(text, good, told):
    """The words between @ marks, once all six are known: with places still unread they stand as they came."""
    parts = text.split("@")
    if len(parts) < 13:
        return "".join(parts)
    parts[1::2] = alone(parts[1::2], good, told)
    return "".join(parts)


def page(Rs):
    out = ["# The Weather Service's written peak forecasts beside ours", "", "`research/nws_peak_grade.py read`; rules: `research/PLAN.md` section 97. Totals and shares only, no date and no single report. Misses in inches, on mornings we or they said 2\" or more.", ""]
    for which, R in Rs.items():
        out += section(which, R)
    return settle("\n".join(out), "TAKE THEM IN", "A LEAN (it passes, but alone of the six)") + "\n" + settle("\n".join(flags(Rs)), "A REASON TO GO UP", "A LEAD (it passes, but alone of the six)") + "\n" + "\n".join(ends(Rs)) + "\n"


def counts(Rs, lost):
    for which, R in Rs.items():
        m = storm(R)
        print(f"{TITLE[which]}: place: mornings with every number and a report, of them storm mornings, blocks with a storm | storm mornings by winter | with their low and high end | they say 6\"+ and we 3 to 5\" | what is missing")
        for c in PLACES:
            q = R.place == c
            if q.any():
                print(PLACES[c][0], q.sum(), (q & m).sum(), len(np.unique(R.block[q & m])), "|", *((q & m & (R.winter == y)).sum() for y in WINTERS[which]), "|", (q & m & ~np.isnan(R.high)).sum(), "|",
                      (q & (R.W >= BIG) & (R.S >= NEAR) & (R.S < BIG)).sum(), "|", dict(lost[which][c]), f"| said on storm mornings: we {R.S[q & m].mean():.2f}, they {R.W[q & m].mean():.2f}, NBM {R.N[q & m].mean():.2f}")


def tries(Rs, k=200):
    """Invented reports. The truth sits round our start, round the average with them in, or round theirs; a storm's luck shared (0.4), a mountain's own (0.45)."""
    g = np.random.default_rng(SEED + 1)
    for which, R in Rs.items():
        R = pick(R, storm(R) | ((R.S >= NEAR) & (R.S < BIG)))
        w = redraws(R.block, 400)
        _, storms = np.unique(R.block, return_inverse=True)
        for world, base in (("round our start", R.S), ("round the average with them", R.SW), ("round theirs", R.W)):
            got = collections.defaultdict(collections.Counter)
            for _ in range(k):
                y = whole(base * np.exp(g.normal(0, .4, storms.max() + 1)[storms] + g.normal(0, .45, len(base))))
                F = R._replace(r=y)
                for name, cs in GROUPS.items():
                    q = np.isin(R.place, cs)
                    if q.any():
                        s = q & storm(R)
                        got[name][word(closer(pick(F, s), F.SW[s], F.S[s], w[:, s]))] += 1
                        got[name + ", flag"][flag(pick(F, q), w[:, q])["word"]] += 1
            for name, c in got.items():
                print(f"{TITLE[which]} | the truth {world} | {name}: " + ", ".join(f"{x} {n / k:.0%}" for x, n in c.most_common()))


def main(a):
    if a[:1] == ["read"] and (len(a) != 5 or a[4] != "--reviewed"):
        sys.exit("read sets reports beside forecasts: only after the rules and the code are reviewed, with --reviewed")
    if a[:1] not in (["counts"], ["tries"], ["read"]) or len(a) not in (2, 3, 5):
        sys.exit(__doc__)
    have = reports(a[1], a[2] if len(a) > 2 and a[2] != "-" else None)
    nums, Rs, lost = models(a[1]), {}, {}
    for which in TITLE:
        Rs[which], lost[which] = rows(which, a[1], have if a[0] == "read" else there(have), nums)
    if a[0] == "read":
        pathlib.Path(a[3]).write_text(page(Rs))
    else:
        counts(Rs, lost) if a[0] == "counts" else tries(Rs)


if __name__ == "__main__":
    main(sys.argv[1:])
