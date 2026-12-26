#!/usr/bin/env python3
"""Past winters played chase by chase on the forecasts of the time, counted in good ski days. Rules, readings and limits: research/PLAN.md section 47. One-off.

Usage:
    winter_replay.py counts  DATA                       storms the forecasts showed and how often each looked cold and calm; prints no snow and no ski score
    winter_replay.py tries   DATA                       invented ski scores on the real forecasts: what the reading can see
    winter_replay.py score   DATA OUT.md --reviewed     the replay
    winter_replay.py start   DATA RUNS OUT.md --reviewed    where our storm total starts, three days out, against the plain ensemble average
    winter_replay.py packets DATA OUT                   ten storms as numbers only, for the recognition check, and their key (OUT-key.csv, beside the folder)

DATA is a research-data checkout (chase-bar/, storm-ski/, rendezvous-bowl/, ensembles/daily/, our-start/, backtest/obs/) with alta_collins_daily.csv (branch climo) and USC00420072.csv (its address: chase-bar/README.md)
beside them. RUNS is a runs-<season> checkout with utah/<name>-fam."""
import collections
import csv
import datetime as dt
import itertools
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chase_bar as c  # noqa: E402
import passed_over as po  # noqa: E402
import storm_ski as s  # noqa: E402

D1, PLACES = c.D1, c.PLACES
CODE = {"Alta": "CLN", "Jackson": "JHRV"}
WINTERS = tuple(w for w in range(2004, 2026) if w != 2019)      # no past forecasts for 2019-20
GOOD_SIZE, CALM, GAP = c.OKAY, 20, 5                            # inches a trip must be expected to bring; kt at 700 mb (section 34's tested line); days between two trips' first mornings
WAIT, OFFER, BUST = (1, 14), .25, c.FLOOR                       # the waiting plan's first morning; good days a winter; inches
DEALS, SEED = 1000, 20261228
LOOK = "Holding out for cold and calm"
PLANS = ("First good storms", LOOK, "Holding out for size", "Nothing before Jan 14", "Cold and calm ones only", "Best of what was forecast")
Option = collections.namedtuple("Option", "winter issue first place called look good fell")      # called: inches, before the past record of such calls is allowed for; good: good ski days of three


# ---------- what each day's forecast showed ----------
def newest(runs, issue):
    """The run the temperature and wind come from: the issue day's, else the day before's (they were kept every other day). Never a later one."""
    return next((d for d in (issue, issue - D1) if d in runs), None)


def seen(A, r, first):
    """(looks cold and calm, inches of snow an inch of its water makes) of the trip from `first` on, as run r had it; None past the run's end."""
    days = [s.cold_calm(A, first + D1 * i, ((first - r).days + i,)) for i in range(3)]
    water = [A.fall(r, first + D1 * i) for i in range(3)]
    if None in days or None in water:
        return None
    wet = sum(x[0] for x in water)
    return bool(sum(t <= s.WARM and kt < CALM for t, kt, _ in days) >= 2), float(sum(x[0] * x[2] for x in water) / wet) if wet else 14.


def thin(issues, w):
    """Every third run from Dec 11, the older winters' step, so that no winter is looked at more often than another."""
    return {i for i in issues if (i - dt.date(w, *po.FIRST_RUN)).days % po.STEP == 0}


def trip(view, place, issue, w):
    """(inches, day) of the biggest trip called at a place 3 to 5 days off, or None when a bigger one there is called within four days behind it."""
    mine = {k: v for k, v in view.items() if k[0] == place}
    a = po.best(mine, po.NEAR, issue, w)
    b = a and po.best(mine, range(a[2] + 1, a[2] + 5), issue, w)
    return None if not a or (b and b[0] > a[0]) else (a[0], a[2])


def options(said, sky, scored, snow, windows=None):
    """[Option] by issue day, and how many were left out for a gap: a rule that sees only the forecast can't know of one, so they go for every plan alike.
    said: {(winter, issue): {(place, k): inches}}; sky(place, issue, first) -> `seen`; scored(place, day) -> True, False or None."""
    out, gaps = [], collections.Counter()
    for (w, issue), view in sorted(said.items()):
        for p in PLACES:
            got = w in WINTERS and trip(view, p, issue, w)
            if not got:
                continue
            first = issue + D1 * (got[1] + 1)
            if windows and not c.open_day(first, 3, windows):
                continue
            look, fell, good = sky(p, issue, first), c.total(snow[p], first), [scored(p, first + D1 * i) for i in range(3)]
            why = "no run for its temperature and wind" if look is None else "a day that can't be scored" if fell is None or None in good else None
            if why:
                gaps[p, why] += 1
                continue
            out.append(Option(w, issue, first, p, got[0] * look[1], look[0], sum(good), fell))
    return out, gaps


def load(data):
    """(said, sky, {how scored: scored}, snow). 'own': each place by section 34's own measure; 'alike': Alta scored Jackson's way too, temperature for density and the model's air for the balloon's, so the two can stand side by side."""
    work = data / "ski" / "storm-ski" if (data / "ski").exists() else data / "storm-ski"
    snow, fc, trim, _ = po.load_all(data)
    said = {k: v for k, v in po.said_by(fc, snow, trim).items() if k[0] in WINTERS}
    six = po.six_said(data, snow)
    said |= {k: v for k, v in six.items() if k[1] in thin({i for w, i in six if w == k[0]}, k[0])}
    place = {p: s.Place(work, code) for p, code in CODE.items()}
    A = {p: s.Ahead(a) for p, a in place.items()}

    def sky(p, issue, first):
        r = newest(place[p].runs, issue)
        return None if r is None else seen(A[p], r, first)

    def own(p, d):
        x = place[p].day(d)
        return None if x is None else x["good"]

    def alike(p, d):
        x = s.checks(place[p].snow, place[p].model, d, True)
        return None if x is None else x["good"]
    return said, sky, {"own": own, "alike": alike}, snow


# ---------- the plans ----------
def expected(opts, w):
    """[inches each option is expected to bring]: a straight line, what fell on what was called, by place, from the winters other than w."""
    lines = {p: c.line([(0, 0, o.called, o.fell) for o in opts if o.place == p and o.winter != w]) for p in {o.place for o in opts}}
    return [lines[o.place][0] + lines[o.place][1] * o.called for o in opts]


def pick(mine, k, value, need, floor=0.):
    """The chases of one winter: [Option]. mine: [(Option, inches expected)] by issue day. value(option, inches) ranks what is on offer that day; need(morning, chases left) is what the best of it must reach."""
    out = []
    for _, today in itertools.groupby(mine, key=lambda x: x[0].issue):
        open_ = [(value(o, e), e, o) for o, e in today if not out or (o.first - out[-1].first).days >= GAP]
        if len(out) < k and open_:
            v, _, o = max(open_, key=lambda x: x[:2])
            if v > floor and v >= need(c.at(o.winter, o.issue), k - len(out)):
                out.append(o)
    return out


def stream(rows, value):
    """{issue morning: the best value on offer}, one winter, for the bars."""
    out = {}
    for o, e in rows:
        i = c.at(o.winter, o.issue) - FIRST_AT
        out[i] = max(out.get(i, 0.), value(o, e))
    return out


FIRST_AT = -4                                                    # the earliest issue day, Dec 11, counted from Dec 15


def play(opts, k, looks=None):
    """{plan: {winter: [Option]}}. Everything a plan learns (what calls bring, what a look is worth, its bars) comes from the other winters."""
    if looks is not None:
        opts = [o._replace(look=x) for o, x in zip(opts, looks)]
    out = {p: {} for p in PLANS}
    last = max(c.at(o.winter, o.issue) for o in opts) - FIRST_AT
    for w in sorted({o.winter for o in opts}):
        rows = list(zip(opts, expected(opts, w)))
        by = {y: [x for x in rows if x[0].winter == y] for y in {o.winter for o in opts}}
        others = [v for y, v in by.items() if y != w]
        big = [o for v in others for o, e in v if e >= GOOD_SIZE]
        every = np.mean([o.good for o in big]) if big else 0.
        worth = {}
        for p, f in itertools.product({o.place for o in opts}, (True, False)):
            g = [o.good for o in big if o.place == p and o.look is f]
            worth[p, f] = float(np.mean(g)) if g else float(every)
        size = lambda o, e: e  # noqa: E731
        by_look = lambda o, e: worth[o.place, o.look] if e >= GOOD_SIZE else 0.  # noqa: E731,B023
        b_size = c.bars([stream(v, size) for v in others], k, last=last)
        b_look = c.bars([{i: x for i, x in stream(v, by_look).items() if x > 0} for v in others], k, floor=0, last=last)
        enough = lambda i, left: GOOD_SIZE  # noqa: E731
        out["First good storms"][w] = pick(by[w], k, size, enough)
        out[LOOK][w] = pick(by[w], k, by_look, lambda i, left: b_look[left - 1, i - FIRST_AT])  # noqa: B023
        out["Holding out for size"][w] = pick(by[w], k, size, lambda i, left: b_size[left - 1, i - FIRST_AT], c.FLOOR)  # noqa: B023
        out["Nothing before Jan 14"][w] = pick([x for x in by[w] if x[0].first >= c.date(w, WAIT)], k, size, enough)
        out["Cold and calm ones only"][w] = pick([x for x in by[w] if x[0].look], k, size, enough)
        fine = [o for o, e in by[w] if e >= GOOD_SIZE]
        sets = [q for n in range(k + 1) for q in itertools.combinations(fine, n) if all((b.first - a.first).days >= GAP for a, b in zip(q, q[1:]))]
        out["Best of what was forecast"][w] = list(max(sets, key=lambda q: (sum(o.good for o in q), -len(q))))
    return out


def days(plan):
    return np.array([sum(o.good for o in plan[w]) for w in sorted(plan)], float)


def lead(a, b):
    d = days(a) - days(b)
    return float(d.mean()), *c.wide(d), int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())


def say(r):
    return f"{LOOK} got better skiing than going at the first good storms" if r[1] > 0 else f"{LOOK} got worse skiing than going at the first good storms" if r[2] < 0 else "Not shown"


def offered(alta_first, alta_wait, alta_size, both_first):
    """Is the look put to Aybars as a way to choose chases? Average leads of holding out for the look, two chases, every date."""
    return alta_first >= OFFER and min(alta_wait, alta_size, both_first) >= 0


def leads(plans):
    return [lead(plans[LOOK], plans[x])[0] for x in ("First good storms", "Nothing before Jan 14", "Holding out for size")]


def dealt(opts, k, n=DEALS):
    """Leads of holding out for the look over the first good storms when the looks are dealt out again among the same place's trips of the same month: what the look adds beyond luck and the calendar."""
    rng, keys = np.random.default_rng(SEED), np.array([PLACES.index(o.place) * 100 + o.first.month for o in opts])
    looks, out = np.array([o.look for o in opts]), []
    for _ in range(n):
        z = looks.copy()
        for q in np.unique(keys):
            z[keys == q] = rng.permutation(z[keys == q])
        p = play(opts, k, [bool(x) for x in z])
        out.append(lead(p[LOOK], p["First good storms"])[0])
    return np.array(out)


# ---------- the page ----------
def table(plans):
    yield "| Plan | Good days a winter | Chases used | Inches a chase | Under 12\" | Winters with no good day | Cold and calm ahead by (99%) | Ahead / level / behind |"
    yield "|---|---|---|---|---|---|---|---|"
    for name, p in plans.items():
        got = [o for v in p.values() for o in v]
        r = lead(plans[LOOK], p)
        beside = " | " if name == LOOK else f"{r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}) | {r[3]} / {r[4]} / {r[5]}"
        yield f"| {name} | {days(p).mean():.2f} | {len(got) / len(p):.1f} | {np.mean([o.fell for o in got]) if got else 0:.0f} | {sum(o.fell < BUST for o in got)} of {len(got)} | {int((days(p) == 0).sum())} | {beside} |"


def one(o):
    return f"{o.first:%b} {o.first.day} {o.place}{' (cold and calm)' if o.look else ''}: {o.fell:.0f}\", {o.good} good"


def story(plans, opts):
    yield "| Winter | Holding out for cold and calm | The first good storms | Best one it passed up |"
    yield "|---|---|---|---|"
    for w in sorted(plans[LOOK]):
        ours = plans[LOOK][w]
        left = [o for o, e in zip(opts, expected(opts, w)) if o.winter == w and e >= GOOD_SIZE and all(abs((o.first - x.first).days) >= GAP for x in ours)]
        best = max(left, key=lambda o: (o.good, o.fell), default=None)
        yield f"| {w}-{(w + 1) % 100:02d} | " + " | ".join("; ".join(map(one, v)) or "none" for v in (ours, plans["First good storms"][w], [best] if best else [])) + " |"


def sets(data):
    """{name: (options, gaps)}: Alta alone by its own measure (the reading), both places on one yardstick, Jackson alone; every date and this winter's open ones."""
    said, sky, scored, snow = load(data)
    memo = {}

    def look(*x):
        if x not in memo:
            memo[x] = sky(*x)
        return memo[x]
    out = {}
    for windows, when in ((None, "every date"), (c.OPEN_NOW, "this winter's open dates")):
        own, g = options(said, look, scored["own"], snow, windows)
        both, g2 = options(said, look, scored["alike"], snow, windows)
        for p in PLACES:
            out[f"{p}, {when}"] = [o for o in own if o.place == p], {k: v for k, v in g.items() if k[0] == p}
        out[f"Both places, {when}"] = both, dict(g2)
    return out


def fine(opts):
    """The options expected to bring GOOD_SIZE or more, each by the other winters."""
    e = {w: expected(opts, w) for w in {o.winter for o in opts}}
    return [o for i, o in enumerate(opts) if e[o.winter][i] >= GOOD_SIZE]


def counts(data):
    for name, (opts, gaps) in sets(data).items():
        f = fine(opts)
        n = collections.Counter(o.winter for o in f)
        print(f"{name}: {len(opts)} looks with a trip, {len(f)} expected to bring {GOOD_SIZE:.0f}\"+, {min(n[w] for w in WINTERS)} to {max(n.values())} a winter; cold and calm {sum(o.look for o in f)} of them "
              f"({sum(o.look for o in f if o.first < c.date(o.winter, WAIT))} of {sum(o.first < c.date(o.winter, WAIT) for o in f)} before Jan 14); left out: " + (", ".join(f"{p} {why} {v}" for (p, why), v in gaps.items()) or "none"))


def tries(data, n=200):
    """Three ski days, each good with a chance that depends on the look, or on the date alone; snow as it fell."""
    rng, got = np.random.default_rng(47), sets(data)
    alta, both = got["Alta, every date"][0], got["Both places, every date"][0]
    early = lambda o: o.first < c.date(o.winter, WAIT)  # noqa: E731
    truths = {"the look is worthless (47% of days good)": lambda o: .47, "only the date counts (33% before Jan 14, 53% after)": lambda o: .33 if early(o) else .53,
              "about what section 34 saw (56 against 40%)": lambda o: .56 if o.look else .40, "stronger (65 against 33%)": lambda o: .65 if o.look else .33}
    print("| Made-up truth | Holding out for cold and calm over the first good storms, Alta | Its spread | Clear of 0 | Offered |\n|---|---|---|---|---|")
    for name, chance in truths.items():
        r, ok = [], 0
        for _ in range(n):
            a, b = ([o._replace(good=int(rng.binomial(3, chance(o)))) for o in x] for x in (alta, both))
            p, q = play(a, 2), play(b, 2)
            r.append(lead(p[LOOK], p["First good storms"]))
            ok += offered(*leads(p), leads(q)[0])
        r = np.array([x[:3] for x in r])
        print(f"| {name} | {r[:, 0].mean():+.2f} | {r[:, 0].std():.2f} | {np.mean(r[:, 1] > 0):.0%} | {ok / n:.0%} |", flush=True)


def score(data):
    got = sets(data)
    plans = {name: {k: play(o, k) for k in (1, 2, 3)} for name, (o, _) in got.items()}
    a, b = plans["Alta, every date"][2], plans["Both places, every date"][2]
    r, ok = lead(a[LOOK], a["First good storms"]), offered(*leads(a), leads(b)[0])
    luck = dealt(got["Alta, every date"][0], 2)
    L = ["# Past winters played on the forecasts of the time", "", "Rules: `research/PLAN.md` section 47. Script: `research/winter_replay.py`. Good ski days a winter; a chase is three set mornings.", "",
         f"**Alta, two chases, every date: {say(r)}.** Its lead over the first good storms: {r[0]:+.2f} good days a winter (99% {r[1]:+.2f} to {r[2]:+.2f}), ahead in {r[3]}, level in {r[4]}, behind in {r[5]}.",
         f"Over waiting until Jan 14: {leads(a)[1]:+.2f}. Over holding out for size: {leads(a)[2]:+.2f}. Both places on one yardstick, over the first good storms: {leads(b)[0]:+.2f}. **{'Offered' if ok else 'Not offered'}** as a way to choose chases.",
         f"The looks dealt out again within place and month, {DEALS} times: {luck.mean():+.2f} on average, a lead as big as the real one in {np.mean(luck >= r[0] - 1e-9):.1%}.", ""]
    for name, (opts, gaps) in got.items():
        f = fine(opts)
        L += [f"## {name}", "", f"{len(f)} trips expected to bring {GOOD_SIZE:.0f}\"+. " + "; ".join(f"{what}: {len(v)}, {np.mean([o.good for o in v]):.2f} good days of three, {np.mean([o.fell for o in v]):.0f}\" fell, under 12\" {np.mean([o.fell < BUST for o in v]):.0%}"
              for what, v in (("cold and calm", [o for o in f if o.look]), ("the rest", [o for o in f if not o.look])) if v) + ". Left out: " + (", ".join(f"{p} {why} {v}" for (p, why), v in gaps.items()) or "none") + ".", ""]
        for k in (2, 1, 3):
            L += [f"### {k} chase{'s' * (k > 1)}", "", *table(plans[name][k]), ""]
    return L + ["## Winter by winter, both places, two chases", "", *story(b, got["Both places, every date"][0])]


# ---------- where our total starts, against the plain ensemble average ----------
def plain_factors(ts, fell):
    """{(place's winter, family): inches that fell for an inch of forecast water}, from the other two winters of its era (section 35's way)."""
    out = {}
    for era in c.ERAS:
        for w in era:
            for f in ts[0]["water"]:
                q = [(y, t["water"][f]) for t, y in zip(ts, fell) if t["season"] in era and t["season"] != w]
                out[w, f] = sum(y for y, _ in q) / sum(x for _, x in q)
    return out


def our_number(t, o, big):
    """Where our call starts since the card "Alta's start: the 15-day chart's middle, but in warm storms": at Alta the chart's middle unless the storm is warm or under 5"; else Utah's middle (a tenth more at Alta from January)."""
    chart = o.corrected(t)
    return chart if t.place == "CLN" and chart >= big and t.warm < o.WARM else o.today(t)


def start(data, runs):
    import our_start as o
    import plume15 as p15
    level, _ = o.utah_level(data, runs)
    factors, fc, have = o.water_factors(data), o.load(data, p15.OLD + p15.NEW), o.reports(data)
    L = ["# Where our storm total starts, against the plain ensemble average", "", "Rules: `research/PLAN.md` section 47, part 2. Three mornings, the first one three days after the run; six winters; inches at the Collins stake and Rendezvous Bowl. 95% ranges.", "",
         "| Place | Reading | Average miss, plain / ours | Ours smaller by | Winters ours was closer | Reports above plain / ours | Over what fell, plain / ours | Totals / blocks |", "|---|---|---|---|---|---|---|---|"]
    for place, name in o.PLACES.items():
        ts, fell = [], []
        for t in o.totals(fc, level, factors, place):
            y = o.fell(have[place], t)
            if (t.first, t.n) == (c.COMMIT, 3) and y is not None:
                water = {f: float(fc[f, place, t.day]["water"][t.first - o.MORNINGS[0]:t.first - o.MORNINGS[0] + 3].mean(1).sum()) for f in o.FAMS}
                ts.append({"t": t, "season": t.season, "water": water})
                fell.append(y)
        k = plain_factors(ts, fell)
        plain = np.array([np.mean([x["water"][f] * k[x["season"], f] for f in o.FAMS]) for x in ts])
        ours = np.array([our_number(x["t"], o, o.RAISE_FROM) for x in ts])
        q = (plain + ours) / 2 >= o.STORM
        _, v = o.compare([x["t"].day for x, z in zip(ts, q) if z], plain[q], ours[q], np.array(fell)[q])
        words = "Ours is closer" if v["r_gain"][0] > 0 else "The plain average is closer" if v["r_gain"][1] < 0 else "Not settled"
        L.append(f"| {name} | **{words}** | {v['miss'][0]:.2f}\" / {v['miss'][1]:.2f}\" | {v['gain']:.1%} ({v['r_gain'][0]:.1%} to {v['r_gain'][1]:.1%}) | {v['closer']} of {len(v['by'])} | {v['now']:.0%} / {v['new']:.0%} | {v['level'][0]:.2f} / {v['level'][1]:.2f} | {v['n']} / {v['blocks']} |")
    return L


# ---------- the recognition check ----------
def drawn(opts, n):
    """n of them in an order drawn by a fixed seed, no two within GAP days at either place: each a storm of its own."""
    out = []
    for i in np.random.default_rng(SEED).permutation(len(opts)):
        if len(out) < n and all(abs((opts[i].first - x.first).days) >= GAP for x in out):
            out.append(opts[i])
    return out


def packets(data, out, n=10):
    """Storms expected to bring 20"+ as numbers only: place, part of the month, and by half day from the run the temperature and wind at 700 mb and the water. No year, no date, no words from a forecaster."""
    said, sky, scored, snow = load(data)
    f = fine(options(said, sky, scored["own"], snow)[0])
    work = data / "ski" / "storm-ski" if (data / "ski").exists() else data / "storm-ski"
    A = {p: s.Ahead(s.Place(work, code)) for p, code in CODE.items()}
    out.mkdir(parents=True, exist_ok=True)
    pick_ = drawn(f, n)
    with open(out.with_name(out.name + "-key.csv"), "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["id", "winter", "issue", "first_ski_day", "place"])
        for i, o in enumerate(pick_, 1):
            w.writerow([f"S{i:02d}", f"{o.winter}-{(o.winter + 1) % 100:02d}", o.issue, o.first, o.place])
            r, a = newest(A[o.place].runs, o.issue), A[o.place]
            lead_ = (o.first - r).days
            part = ("early", "mid", "late")[min(2, (o.first.day - 1) // 10)]
            rows = [f"# Storm S{i:02d}", "", f"Place: {o.place} ({'Collins stake, 9,660 ft' if o.place == 'Alta' else 'Rendezvous Bowl, 9,580 ft'}). Time of year: {part} {o.first:%B}. Ski days: 1, 2 and 3; day 1 is the first.", "",
                    "One American ensemble member's forecast, made a few days ahead. Day 0 is the day before the first ski day.", "", "| Half day ending | Water, inches | 700 mb temperature, C | 700 mb wind, kt |", "|---|---|---|---|"]
            for day in range(-1, 4):
                for hour, word in ((12, "5 am"), (24, "5 pm")):
                    t = (lead_ + day - 1) * 24 + hour
                    if t < 12 or t > 240:
                        continue
                    wet = sum(a.runs[r]["p"].get(q, 0) for q in (t - 6, t)) / 25.4
                    temp, wind = a.air(r, t)
                    rows.append(f"| Day {day}, {word} | {wet:.2f} | {temp:.0f} | {wind:.0f} |")
            (out / f"S{i:02d}.md").write_text("\n".join(rows) + "\n")


def main(argv):
    if len(argv) < 3 or argv[1] not in ("counts", "tries", "score", "start", "packets"):
        sys.exit(__doc__)
    data = pathlib.Path(argv[2])
    if argv[1] in ("counts", "tries"):
        return {"counts": counts, "tries": tries}[argv[1]](data)
    if argv[1] == "packets":
        return packets(data, pathlib.Path(argv[3]))
    if "--reviewed" not in argv:
        sys.exit("The rules (research/PLAN.md section 47) are reviewed before any result is read: add --reviewed once they are.")
    lines = score(data) if argv[1] == "score" else start(data, pathlib.Path(argv[3]))
    pathlib.Path(argv[3 if argv[1] == "score" else 4]).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv)
