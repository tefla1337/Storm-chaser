#!/usr/bin/env python3
"""What did the evening miss before Winter Park's and Steamboat's big surprises? Rules: research/PLAN.md section 87.

  surprise_traits.py DIR REPORTS counts               evenings by size of the number, and gaps: whether a report exists, never an amount
  surprise_traits.py DIR REPORTS tries                what the test can see, on invented surprises: the same
  surprise_traits.py DIR REPORTS read --reviewed      the one reading
  surprise_traits.py DIR REPORTS later --reviewed     what was looked at after it: Steamboat's cold evenings as the live card would sort them
DIR is laid out as for surprise_alarm.py (its pulled.jsonl unzipped), with storm-ski/gefs.csv.gz too. REPORTS is the private Colorado report file, read where it is: only counts, shares and averages are printed.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import colorado_misses as cm  # noqa: E402
import colorado_regrade as cr  # noqa: E402
import surprise_alarm as sa  # noqa: E402

PLACES = {"Winter Park": "CABTP", "Steamboat": "STORM"}
OLDER = ("2020-21", "2021-22")
EDGES = {"Winter Park": (.05, .3, 1., 2., 3.), "Steamboat": (.05, .3, 1., 2., 3., 4.)}    # sizes of the number, inches; the last runs to 6. Winter Park has too few evenings over 4 to split
TRAITS = {"mild": "temperature at 700 mb, C", "north": "how far north the wind comes from (1 due north, -1 due south)", "wind": "wind at 700 mb, m/s",
          "apart": "HRRR and NBM apart, inches", "hrrr": "HRRR over NBM, inches", "next": "NBM's snow in the 6 hours after the report, inches",
          "rose": "NBM's rise from its 12z to its 18z run, inches", "near": "the highest number at the other four, inches"}
OLD_TRAITS = ("mild", "north", "wind", "near")                                     # what the two older winters can give
SEEN = ("mild", "north", "wind")                                                   # sorted by in section 76, on these winters
SHUFFLES, SEED, STRENGTHS = 4000, 84, (1, 4, 8, 16)
ANY, ALONE = 1 / 40, 1 / 20
USE_FROM, USE_ODDS, USE_TIMES, USE_FEWEST = 2., .25, 2., 5
Row = collections.namedtuple("Row", "place winter day number traits")


def points(root, winters):
    """HRRR snow and water {(run, lead, place): inches}, NBM's hours {(run, lead, place): inches}."""
    code, snow, water, nbm = {v: k for k, v in sa.SITES.items()}, {}, {}, {}
    for w in winters:
        for f in (f"{w}.csv", f"{w}-18z.csv"):
            if not (root / "hrrr" / f).exists():
                continue
            with (root / "hrrr" / f).open() as h:
                for r in csv.DictReader(h):
                    if r["point"] in code:
                        k = r["run_utc"], int(r["lead_h"]), code[r["point"]]
                        for d, c in ((snow, "asnow_mm"), (water, "apcp_mm")):
                            if r[c]:
                                d[k] = float(r[c]) * sa.IN
        for z in ("12z", "18z"):
            p = root / "blend/asnow1h" / z / f"{w}.csv"
            if p.exists():
                with p.open() as h:
                    for r in csv.DictReader(h):
                        if r["site"] in code and r["period_h"] == "1" and r["asnow"]:
                            nbm[f"{r['run_date'].replace('-', '')}{z[:2]}", int(r["lead_end_h"]), code[r["site"]]] = float(r["asnow"]) / .0254
    return snow, water, nbm


def add(d, run, a, b, s):
    v = [d.get((f"{run:%Y%m%d%H}", k, s)) for k in range(a, b + 1)]
    return None if None in v else sum(v)


def evenings(root):
    """Rows of the uncalled evenings (section 81's) at the two mountains, reports unseen."""
    (root / "gauges").mkdir(exist_ok=True)
    data, (snow, water, nbm), sky, out = sa.load(root), points(root, sa.WINTERS), cm.weather(root), []
    for (w, d), row in data.items():
        if not sa.uncalled(row):
            continue
        end = dt.datetime.combine(d, dt.time(5), sa.MT).astimezone(sa.UTC)
        eve = (end - 24 * sa.H).replace(hour=18)                                   # 11 am the day before, noon in daylight time
        noon, last = eve - 6 * sa.H, int((end - eve) / sa.H)
        for s, c in PLACES.items():
            air, n, early = sky(c, d - cm.D1, d), add(nbm, eve, 1, last, s), add(nbm, noon, 7, last + 6, s)
            h, after = snow.get((f"{eve:%Y%m%d%H}", last, s)), add(nbm, eve, last + 1, last + 6, s)
            t = dict.fromkeys(TRAITS)
            if air:
                t |= {"mild": air[0], "north": float(np.cos(np.radians(cm.bearing(*air[1:])))), "wind": float(np.hypot(*air[1:]))}
            t |= {"apart": abs(h - n), "hrrr": h - n, "next": after, "rose": None if early is None else n - early,
                  "near": max(x["evening"] for q, x in row.items() if q != s)}
            t["bearing"], t["water"] = float(cm.bearing(*air[1:])) if air else None, water.get((f"{eve:%Y%m%d%H}", last, s))
            out.append(Row(s, w, d, row[s]["evening"], t))
    return out


def older(root):
    """The same from HRRR's 12z run alone in the two winters before NBM's hours are saved."""
    (snow, _, _), sky, out = points(root, OLDER), cm.weather(root), []
    for w in OLDER:
        d = dt.date(int(w[:4]), 11, 20)
        while d <= dt.date(int(w[:4]) + 1, 4, 15):
            end = dt.datetime.combine(d, dt.time(5), sa.MT).astimezone(sa.UTC)
            run = (end - 24 * sa.H).replace(hour=12)
            v = {s: snow.get((f"{run:%Y%m%d%H}", int((end - run) / sa.H), s)) for s in sa.SITES}
            if None not in v.values() and all(v[s] < sa.BAR[s] for s in v):
                for s, c in PLACES.items():
                    if air := sky(c, d - cm.D1, d):
                        out.append(Row(s, w, d, v[s], {"mild": air[0], "north": float(np.cos(np.radians(cm.bearing(*air[1:])))), "wind": float(np.hypot(*air[1:])),
                                                       "near": max(x for q, x in v.items() if q != s)}))
            d += dt.timedelta(days=1)
    return out


def firsts(rows, big):
    """Rows and flags with one surprise a storm: of surprises on mornings in a row at a mountain only the first stays."""
    days = {(r.place, r.day) for r, b in zip(rows, big) if b}
    keep = [i for i, (r, b) in enumerate(zip(rows, big)) if not (b and (r.place, r.day - cm.D1) in days)]
    return [rows[i] for i in keep], np.array([bool(big[i]) for i in keep])


def order(x, big, cell):
    """Mean over the surprises of the share of the same cell's ordinary evenings with a lower value, ties half. None if there is no pair."""
    got = []
    for c in np.unique(cell[big]):
        a, b = x[big & (cell == c)], x[~big & (cell == c)]
        if len(b):
            got += [float(((b < v).sum() + (b == v).sum() / 2) / len(b)) for v in a]
    return float(np.mean(got)) if got else None


def size(r):
    return int(np.searchsorted(EDGES[r.place], r.number, side="right"))


def cells(rows):
    return np.array([10 * list(PLACES).index(r.place) + size(r) for r in rows])


def ranks(x, cell):
    """Each value's place among its cell, 0 to 1, ties shared; nan stays out."""
    out = np.full(len(x), np.nan)
    for c in np.unique(cell):
        m = (cell == c) & ~np.isnan(x)
        v = x[m]
        out[m] = ((v[:, None] > v).sum(1) + ((v[:, None] == v).sum(1) - 1) / 2) / max(len(v) - 1, 1)
    return out


def test(rows, big, names=tuple(TRAITS), n=SHUFFLES):
    """{(where, trait): order share, chance alone, chance anywhere on the list, by winter}. Chance: the surprises dealt again among the evenings of the same mountain and size."""
    rng, cell = np.random.default_rng(SEED), cells(rows)
    X = {t: np.array([np.nan if r.traits[t] is None else r.traits[t] for r in rows], float) for t in names}
    place, win = np.array([r.place for r in rows]), np.array([r.winter for r in rows])
    where = {**{p: place == p for p in PLACES}, "both": np.ones(len(rows), bool)}
    R = {t: ranks(X[t], cell) for t in names}
    deals = np.zeros((n + 1, len(rows)), bool)
    deals[0] = big
    for c in np.unique(cell):
        at = np.flatnonzero(cell == c)
        k = int(big[at].sum())
        if k:
            for i in range(1, n + 1):
                deals[i, rng.permutation(at)[:k]] = True
    keys, z, share, wins = [], [], {}, {}
    for q, m in where.items():
        for t in names:
            ok = m & ~np.isnan(R[t])
            if not (big & ok).any():
                continue
            d = deals[:, ok]
            s = (d @ R[t][ok]) / np.maximum(d.sum(1), 1)                             # the same order as order(), but for pairs of surprises, and quick
            keys.append((q, t))
            z.append((s - s[1:].mean()) / (s[1:].std() or 1))
            share[q, t] = order(X[t][ok], big[ok], cell[ok])
            wins[q, t] = {w: order(X[t][y & ok], big[y & ok], cell[y & ok]) for w in sorted(set(win)) if (big & ok & (y := win == w)).sum() >= 2}
    z = np.abs(np.array(z))
    top = z[:, 1:].max(0)
    return {k: (share[k], float((1 + (z[i, 1:] >= z[i, 0]).sum()) / (n + 1)), float((1 + (top >= z[i, 0]).sum()) / (n + 1)), wins[k]) for i, k in enumerate(keys)}


def words(got):
    """{(where, trait): word}. What both mountains show together has to lean the same way at each."""
    out = {}
    for (q, t), g in got.items():
        sides = {got[p, t][0] > .5 for p in PLACES if (p, t) in got}
        out[q, t] = "Not shown" if q == "both" and len(sides) > 1 else word(g)
    return out


def word(got):
    s, alone, anywhere, wins = got
    same = [v for v in wins.values() if v is not None and (v - .5) * (s - .5) > 0]
    if len(same) < 3:                                                               # three of the four winters, a winter with under two surprises having no vote
        return "Not shown"
    return "Stands out" if anywhere < ANY else "Lead" if alone < ALONE else "Not shown"


def backs(new, old):
    """What the two older winters say of a trait's direction."""
    if old[1] / 2 >= ALONE:
        return "can't tell"
    return "holds" if (new[0] - .5) * (old[0] - .5) > 0 else "goes the other way"


def usable(rows, big, trait, share):
    """(flagged evenings, surprises among them, how many there would be at the rate of the other evenings of the same size, the other evenings, surprises among those), at a number of 2"+.
    Flagged is the third of each mountain's evenings on the surprises' side. Every surprise counts here."""
    out = np.zeros(5)
    for p in {r.place for r in rows}:
        m = np.array([r.place == p and r.number >= USE_FROM and r.traits[trait] is not None for r in rows])
        x, b, cell = np.array([r.traits[trait] for r, k in zip(rows, m) if k]), np.asarray(big, bool)[m], cells(rows)[m]
        f = x >= np.quantile(x, 2 / 3) if share > .5 else x <= np.quantile(x, 1 / 3)
        due = sum(b[~f & (cell == c)].mean() if (~f & (cell == c)).any() else b[~f].mean() for c in cell[f])
        out += [f.sum(), (f & b).sum(), due, (~f).sum(), (~f & b).sum()]
    return out


def worth(say, u, back):
    """`back`: what the older winters say, or None where they can't be asked."""
    return bool(say == "Stands out" and back != "goes the other way" and u[1] >= USE_FEWEST and u[1] >= USE_ODDS * u[0] and u[1] >= USE_TIMES * u[2])


def pairs(rows, big):
    """Each surprise with the ordinary evening at the same mountain whose number is nearest, each used once (biggest number first; a tie to the earlier date)."""
    left, out = [r for r, b in zip(rows, big) if not b], []
    for r in sorted((r for r, b in zip(rows, big) if b), key=lambda r: (-r.number, r.day)):
        q = min((o for o in left if o.place == r.place), key=lambda o: (abs(o.number - r.number), o.day))
        left.remove(q)
        out.append((r, q))
    return out


def flags(rows, have):
    """(rows with a report, True where it is 6"+)"""
    rows = [r for r in rows if r.day in have[PLACES[r.place]]]
    return rows, np.array([have[PLACES[r.place]][r.day] >= 6 for r in rows])


def fmt(v):
    return "  -" if v is None else f"{100 * v:3.0f}%"


def show(got, say):
    for (q, t), g in got.items():
        print(f"{q:12} {t:6} surprises higher {fmt(g[0])} | chance alone {g[1]:.3f}, anywhere {g[2]:.3f} | " + ", ".join(f"{w} {fmt(v).strip()}" for w, v in g[3].items()) + f" | {say[q, t]}")


def table(rows, big):
    for p in PLACES:
        ends = (0., *EDGES[p], 6.)
        for k in range(len(ends) - 1):
            m = [b for r, b in zip(rows, big) if r.place == p and size(r) == k]
            print(f"{p:12} number {ends[k]:g} to {ends[k + 1]:g}: {len(m)} evenings" + (f", {int(sum(m))} with 6\"+" if any(big) else ""))


def after(root, rows, big, have):
    """What went wrong, told after the storm; decides nothing: water against snow ratio, day against night, two days in one report."""
    G = {p: [sa.rh.series(root / "gauges", g, "CO") for g in sa.rh.SITES[p][0]] for p in PLACES}

    def fell(r, a, b):
        v = [g[b] - g[a] for g in G[r.place] if a in g and b in g]
        return float(np.mean(v)) if v else None
    for p in PLACES:
        two = [x for x in pairs(rows, big) if x[0].place == p]
        for name, i in (("surprises", 0), ("ordinary, same number", 1)):
            rs, got = [x[i] for x in two], collections.defaultdict(list)
            for r in rs:
                end = dt.datetime.combine(r.day, dt.time(5), sa.MT).astimezone(sa.UTC)
                eve = (end - 24 * sa.H).replace(hour=18)
                day, night, w = fell(r, end - 24 * sa.H, eve), fell(r, eve, end), r.traits["water"]
                snow = have[PLACES[p]][r.day]
                got["no report the morning before"].append(r.day - cm.D1 not in have[PLACES[p]])
                got["a wind from the east side"].append(r.traits["bearing"] is not None and not cm.WEST[0] <= r.traits["bearing"] < cm.WEST[1])
                got["number"].append(r.number)
                got["report"].append(snow)
                for t in TRAITS:
                    if r.traits[t] is not None:
                        got["trait " + t].append(r.traits[t])
                if None not in (day, night, w):
                    got["gauge water before the 18z runs"].append(day)
                    got["gauge water after"].append(night)
                    got["HRRR water after"].append(w)
                    got["snow with a gauge"].append(snow)
            print(f"{p}, {name} ({len(rs)}): " + "; ".join(f"{k} {np.mean(v):.2f} (n {len(v)})" for k, v in got.items()))
            d, n, s = (sum(got[k]) for k in ("gauge water before the 18z runs", "gauge water after", "snow with a gauge"))
            print(f"   inches of snow to one of gauge water, summed: {s / (d + n) if d + n else float('nan'):.1f}")


def later(root, have):
    """Steamboat, every evening with 2 to 6" said whatever the other mountains said, cold (-9 C and under at the wettest 6 hours) and milder. Written after the reading."""
    air, data, (snow, _, nbm), said = cr.wettest(root), sa.load(root), points(root, sa.WINTERS), collections.defaultdict(list)
    for (w, d), row in data.items():
        t, r = air(d - cm.D1, d), have["STORM"].get(d)
        if r is None or np.isnan(t):
            continue
        end = dt.datetime.combine(d, dt.time(5), sa.MT).astimezone(sa.UTC)
        noon = (end - 24 * sa.H).replace(hour=12)
        n = int((end - noon) / sa.H)
        for name, f in (("the evening's number", row["Steamboat"]["evening"]), ("HRRR 12z alone", snow.get((f"{noon:%Y%m%d%H}", n, "Steamboat"))), ("NBM 12z alone", add(nbm, noon, 1, n, "Steamboat"))):
            if f is not None:
                said[name].append((w, d.month, f, t <= cr.EDGES[0], r))
    ours = said["the evening's number"]
    groups = [(name + ', 2 to 6"', [x for x in v if 2 <= x[2] < 6]) for name, v in said.items()]
    two = groups[0][1]
    groups += [(w, [x for x in two if x[0] == w]) for w in sa.WINTERS] + [("January and February", [x for x in two if x[1] in (1, 2)]), ("other months", [x for x in two if x[1] not in (1, 2)])]
    groups += [(f'{a} to {b}"', [x for x in ours if a <= x[2] < b]) for a, b in ((2, 3), (3, 4), (4, 6))] + [('6"+ said', [x for x in ours if x[2] >= 6])]
    for name, v in groups:
        c, m = ([x for x in v if x[3] == k] for k in (True, False))
        print(f'{name:32} cold: {sum(x[4] >= 6 for x in c)} of {len(c)} got 6"+, fell over said {sum(x[4] for x in c) / (sum(x[2] for x in c) or 1):.2f} | milder: {sum(x[4] >= 6 for x in m)} of {len(m)}, {sum(x[4] for x in m) / (sum(x[2] for x in m) or 1):.2f}')


def invented(rows, trait, strength, rng):
    """Surprises drawn by the number, and by the trait's place among evenings of that size: `strength` is how many times the odds rise from its lowest to its highest evening. About 20 and 15, as section 81 counted."""
    cell = cells(rows)
    r = np.nan_to_num(ranks(np.array([np.nan if x.traits[trait] is None else x.traits[trait] for x in rows], float), cell), nan=.5)
    big = np.zeros(len(rows), bool)
    for p, n in (("Winter Park", 20), ("Steamboat", 15)):
        at = np.flatnonzero([x.place == p for x in rows])
        w = np.array([rows[i].number + .3 for i in at]) * strength ** r[at]
        big[rng.choice(at, n, replace=False, p=w / w.sum())] = True
    return big


def tried(rows, strength, k=100):
    """How often k invented sets of surprises are found, the trait being NBM's rise between runs."""
    rng, c = np.random.default_rng(SEED), collections.Counter()
    for _ in range(k):
        w = words(test(*firsts(rows, invented(rows, "rose", strength, rng)), n=400))
        c["both: stands out"] += w["both", "rose"] == "Stands out"
        c["both: stands out or lead"] += w["both", "rose"] != "Not shown"
        c["Steamboat: stands out or lead"] += w["Steamboat", "rose"] != "Not shown"
        c["page has one that stands out"] += "Stands out" in w.values()
        c["leads a page"] += sum(x == "Lead" for x in w.values())
    return {a: round(b / k, 2) for a, b in sorted(c.items())}


def main():
    root, private, what = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    have, rows = cm.reports(private), evenings(root)
    if what in ("counts", "tries"):
        have = cm.exists(have)
        rows = flags(rows, have)[0]
        if what == "counts":
            print(len(rows), "uncalled evenings with a report")
            table(rows, [0] * len(rows))
            print("missing:", {t: sum(r.traits[t] is None for r in rows) for t in TRAITS})
            old = flags(older(root), have)[0]
            return print("older winters:", collections.Counter((r.place, r.winter) for r in old))
        with cf.ProcessPoolExecutor(4) as ex:
            for strength, c in zip(STRENGTHS, ex.map(tried, [rows] * len(STRENGTHS), STRENGTHS)):
                print(f"odds {strength} times from lowest to highest:", c)
        return None
    if what == "later" and "--reviewed" in sys.argv:
        return later(root, have)
    if what != "read" or "--reviewed" not in sys.argv:
        sys.exit("read needs --reviewed")
    rows, big = flags(rows, have)
    print("== how near the number was (every surprise)")
    table(rows, big)
    one, b1 = firsts(rows, big)
    print(f"== traits, one surprise a storm: {collections.Counter(r.place for r, b in zip(one, b1) if b)}, on {len({r.day for r, b in zip(one, b1) if b})} dates")
    got = test(one, b1)
    say = words(got)
    show(got, say)
    print("== the two older winters, HRRR's 12z run alone")
    old, ob = flags(older(root), have)
    table(old, ob)
    back = test(*firsts(old, ob), names=OLD_TRAITS)
    older_say = {k: backs(got[k], v) for k, v in back.items()}
    show(back, older_say)
    print("== could it be used: evenings at 2\"+ in the third on the surprises' side, surprises, surprises due by size, the rest, surprises there")
    for (q, t), g in got.items():
        if say[q, t] != "Not shown":
            m = [i for i, r in enumerate(rows) if q in ("both", r.place)]
            u = usable([rows[i] for i in m], big[m], t, g[0])
            print(q, t, u.round(1).tolist(), "WORTH PROPOSING" if worth(say[q, t], u, older_say.get((q, t))) else "not worth proposing")
    print("== after the storm")
    after(root, rows, big, have)
    return None


if __name__ == "__main__":
    main()
