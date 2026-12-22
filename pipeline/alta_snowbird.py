#!/usr/bin/env python3
"""When do Alta and Snowbird report different snow? Rules: research/PLAN.md section 13 (fixed before any result).

Usage: alta_snowbird.py <research-data checkout> [--private DIR] [--after]     prints the tables (markdown); writes nothing

Reads private/resort_daily_snow_wy_ut.csv, backtest/l0_700/CLN_*.csv and backtest/obs/ (Collins stake, SNOTEL).
Prints counts, averages and indexes, never a day's amount.
"""
import argparse
import collections
import csv
import datetime as dt
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402
import flow_claims as fc  # noqa: E402

D1 = dt.timedelta(days=1)
WIND_SEASONS = (2021, 2022, 2023, 2024, 2025)
SEASONS = (2020,) + WIND_SEASONS
BAD_ALTA = {dt.date(2021, 2, d) for d in range(13, 19)}
SNOWBIRD_GAUGE = "766:UT:SNTL"
N_BOOT, SEED, N_KINDS = 10000, 20261222, 10


def between(d, lo, hi):
    return lo <= d < hi if lo < hi else d >= lo or d < hi


KINDS = {
    "S-SW (160-240)": lambda r: between(r["wd"], 160, 240),
    "WSW-W (240-280)": lambda r: between(r["wd"], 240, 280),
    "NW (280-320)": lambda r: between(r["wd"], 280, 320),
    "N (320-40)": lambda r: between(r["wd"], 320, 40),
    "under -10 C": lambda r: r["t"] < -10,
    "-10 to -5 C": lambda r: -10 <= r["t"] <= -5,
    "over -5 C": lambda r: r["t"] > -5,
    "wind 20 kt+": lambda r: r["ws"] >= 20,
    "front passed": lambda r: r["front"],
    '6"+ mornings': lambda r: r["a"] + r["s"] >= 12,
}
assert len(KINDS) == N_KINDS


def load_reports(path):
    out = {"Alta": {}, "Snowbird": {}}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["resort"] in out and r["estimated"] == "no" and r["snow_in"] != "":
                out[r["resort"]][dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    return out["Alta"], out["Snowbird"]


def corr(p):
    n = len(p)
    if n < 3:
        return None
    mx, my = sum(x for x, _ in p) / n, sum(y for _, y in p) / n
    sxy = sum((x - mx) * (y - my) for x, y in p)
    sxx, syy = sum((x - mx) ** 2 for x, _ in p), sum((y - my) ** 2 for _, y in p)
    return sxy / (sxx * syy) ** 0.5 if sxx and syy else None


def slipped_months(alta, bird):
    """{(year, month): lag} for months where Snowbird fits Alta's neighboring day better than the same day."""
    out = {}
    for ym in sorted({(d.year, d.month) for d in alta if bs.in_ski(d)}):
        days = [d for d in alta if (d.year, d.month) == ym and bs.in_ski(d)]
        if sum(1 for d in days if d in bird and alta[d] + bird[d] >= 2) < 5:
            continue
        c = {k: corr([(alta[d], bird[d + k * D1]) for d in days if d + k * D1 in bird]) for k in (-1, 0, 1)}
        best = max((k for k in c if c[k] is not None), key=lambda k: c[k], default=0)
        if best:
            out[ym] = best
    return out


def build(alta, bird, drop_months=()):
    """Mornings averaging 1"+ with both reported, each with its storm (a run of consecutive such mornings)."""
    rows, prev = [], None
    for d in sorted(set(alta) & set(bird) - BAD_ALTA):
        y = bs.season_of(d)
        if not bs.in_ski(d) or y not in SEASONS or (d.year, d.month) in drop_months or alta[d] + bird[d] < 2:
            continue
        storm = prev["storm"] if prev and d - prev["day"] == D1 else d
        prev = {"day": d, "season": y, "a": alta[d], "s": bird[d], "storm": storm}
        rows.append(prev)
    return rows


def add_wind(rows, l0):
    out = []
    for r in rows:
        end = dt.datetime(r["day"].year, r["day"].month, r["day"].day, 11, tzinfo=dt.timezone.utc)
        hrs = [end - dt.timedelta(hours=i) for i in range(23, -1, -1)]
        w, a, b = bs.summarize_700(l0, hrs), bs.summarize_700(l0, hrs[:6], 5), bs.summarize_700(l0, hrs[-6:], 5)
        if w and a and b and r["season"] in WIND_SEASONS:
            out.append({**r, "wd": w["wd"], "t": w["t"], "ws": w["ws"],
                        "front": between(a["wd"], 180, 260) and between(b["wd"], 280, 360)})
    return out


def missed(r):
    return min(r["a"], r["s"]) == 0 and max(r["a"], r["s"]) >= 5


def tally(rows, kind):
    """{season: [Alta in, Snowbird in, Alta out, Snowbird out]}"""
    t = collections.defaultdict(lambda: [0.0] * 4)
    for r in rows:
        i = 0 if KINDS[kind](r) else 2
        t[r["season"]][i] += r["a"]
        t[r["season"]][i + 1] += r["s"]
    return t


def index_of(t):
    got = exp = 0.0
    for a, s, ao, so in t.values():
        if ao > 0 and so > 0:
            got += s
            exp += a * so / ao
    return got / exp if got > 0 and exp > 0 else None


def boot(rows, kind, n=N_BOOT, seed=SEED):
    """Sorted indexes from redrawing whole storms."""
    per = collections.defaultdict(list)
    for r in rows:
        per[r["storm"]].append(r)
    tabs = [dict(tally(v, kind)) for v in per.values()]
    rng, out = random.Random(seed), []
    for _ in range(n):
        t = collections.defaultdict(lambda: [0.0] * 4)
        for x in rng.choices(tabs, k=len(tabs)):
            for y, v in x.items():
                w = t[y]
                for i in range(4):
                    w[i] += v[i]
        i = index_of(t)
        if i is not None:
            out.append(i)
    return sorted(out)


def bounds(b, tail):
    return b[int(tail * len(b))], b[min(len(b) - 1, int((1 - tail) * len(b)))]


def water_rows(rows, alta_w, bird_w):
    """The same mornings with water for snow. Report morning M is the Collins row, and roughly the gauge day, M-1."""
    out = []
    for r in rows:
        a, s = alta_w.get(r["day"] - D1), bird_w.get(r["day"] - D1)
        if a is not None and s is not None:
            out.append({**r, "in_kind": {k: f(r) for k, f in KINDS.items()}, "a": a, "s": max(s, 0.0)})
    return out


def water_index(wrows, kind):
    t = collections.defaultdict(lambda: [0.0] * 4)
    for r in wrows:
        i = 0 if r["in_kind"][kind] else 2
        t[r["season"]][i] += r["a"]
        t[r["season"]][i + 1] += r["s"]
    return index_of(t)


def judge(rows, wrows, kind, n=N_BOOT):
    inn = [r for r in rows if KINDS[kind](r)]
    st_in = {r["storm"] for r in inn}
    st_out = {r["storm"] for r in rows if not KINDS[kind](r)}
    x = index_of(tally(rows, kind))
    b = boot(rows, kind, n)
    res = {"days": len(inn), "storms": len(st_in), "storms_out": len(st_out), "index": x,
           "ci95": bounds(b, 0.025), "ci995": bounds(b, 0.025 / N_KINDS),
           "clean": index_of(tally([r for r in rows if not missed(r)], kind)), "water": water_index(wrows, kind)}
    by = {y: index_of({y: v}) for y, v in tally(rows, kind).items()
          if len({r["storm"] for r in inn if r["season"] == y}) >= 5}
    res["winters"] = by
    side = 1 if x > 1 else -1

    def past(v, by_=0.0):
        return v is not None and side * (v - 1) >= by_ and v != 1

    def clears(ci):
        return ci[0] > 1 if side == 1 else ci[1] < 1

    lead = past(x, 0.10) and clears(res["ci95"])
    ok = (lead and clears(res["ci995"]) and len(st_in) >= 20 and len(st_out) >= 20 and past(res["clean"], 0.05)
          and past(res["water"]) and sum(1 for v in by.values() if v is not None and not past(v)) <= 1)
    res["outcome"] = "shown" if ok else "lead" if lead else "not shown"
    return res


def storm_totals(rows):
    t = {}
    for r in rows:
        v = t.setdefault(r["storm"], [0.0, 0.0, r["season"]])
        v[0] += r["a"]
        v[1] += r["s"]
    return t


def real(a, s):
    return a + s >= 8 and abs(a - s) >= 4 and abs(a - s) >= 0.25 * (a + s) / 2


def often_lines(rows):
    out = ["| Winter | Mornings 1\"+ | 3\"+ apart (Alta / Snowbird more) | Storms 4\"+ | Real difference (Alta / Snowbird more) | Snowbird per inch at Alta |",
           "|---|---|---|---|---|---|"]
    tot = storm_totals(rows)
    for y in (*SEASONS, None):
        rs = [r for r in rows if y in (None, r["season"])]
        st = [v for v in tot.values() if y in (None, v[2]) and v[0] + v[1] >= 8]
        am, sm = sum(r["a"] - r["s"] >= 3 for r in rs), sum(r["s"] - r["a"] >= 3 for r in rs)
        ra, rb = sum(real(*v[:2]) and v[0] > v[1] for v in st), sum(real(*v[:2]) and v[1] > v[0] for v in st)
        ratio = sum(r["s"] for r in rs) / sum(r["a"] for r in rs) if rs else float("nan")
        out.append(f"| {'All' if y is None else bs.season_label(y)[:7]} | {len(rs)} | {am + sm} ({am} / {sm}) | {len(st)} | {ra + rb} ({ra} / {rb}) | {ratio:.2f} |")
    gaps = sorted(abs(v[0] - v[1]) for v in tot.values() if v[0] + v[1] >= 8)
    if gaps:
        out += ["", f'Storms 4"+: the two totals are {gaps[len(gaps) // 2]:g}" apart in the middle storm, {gaps[int(0.9 * len(gaps))]:g}" or more in one in ten.']
    return out


def kind_lines(rows, wrows, n=N_BOOT):
    f = lambda v: "-" if v is None else f"{v:.2f}"  # noqa: E731
    out = ["| Kind | Mornings / storms | Index | 95% | 99.5% | No missed reports | Water | Winters | Outcome |", "|---|---|---|---|---|---|---|---|---|"]
    for k in KINDS:
        r = judge(rows, wrows, k, n)
        w = ", ".join(f"{y % 100}-{y % 100 + 1} {f(v)}" for y, v in sorted(r["winters"].items()))
        out.append(f"| {k} | {r['days']} / {r['storms']} | {f(r['index'])} | {f(r['ci95'][0])} to {f(r['ci95'][1])} | {f(r['ci995'][0])} to {f(r['ci995'][1])} "
                   f"| {f(r['clean'])} | {f(r['water'])} | {w} | {r['outcome']} |")
    return out


def after_lines(rows, wrows, stake_snow):
    """Added after the results were seen: descriptions only, they change no outcome."""
    share = lambda rs: f"{sum(r['s'] for r in rs) / sum(r['a'] for r in rs):.2f}"  # noqa: E731
    out = ["| Mornings averaging | Mornings | Within 1\" | 3\"+ apart (Alta / Snowbird more) | Snowbird per inch at Alta | ... without missed reports |", "|---|---|---|---|---|---|"]
    for lab, lo, hi in (('1" to under 3"', 2, 6), ('3" to under 6"', 6, 12), ('6" to under 12"', 12, 24), ('12"+', 24, 999)):
        rs = [r for r in rows if lo <= r["a"] + r["s"] < hi]
        up, dn = sum(r["a"] - r["s"] >= 3 for r in rs), sum(r["s"] - r["a"] >= 3 for r in rs)
        near = sum(abs(r["a"] - r["s"]) <= 1 for r in rs)
        out.append(f"| {lab} | {len(rs)} | {near} | {up + dn} ({up} / {dn}) | {share(rs)} | {share([r for r in rs if not missed(r)])} |")
    clean = [r for r in rows if not missed(r)]
    ct = [v for v in storm_totals(clean).values() if v[0] + v[1] >= 8]
    out += ["", f'Without missed reports: {len(clean)} mornings, {sum(abs(r["a"] - r["s"]) >= 3 for r in clean)} of them 3"+ apart, '
            f"Snowbird {share(clean)} per inch at Alta; {len(ct)} storms 4\"+, {sum(real(*v[:2]) for v in ct)} with a real difference."]
    big = [r for r in rows if abs(r["a"] - r["s"]) >= 3]
    tot = storm_totals(rows)
    kept = sum(abs(tot[r["storm"]][0] - tot[r["storm"]][1]) >= 3 and (tot[r["storm"]][0] > tot[r["storm"]][1]) == (r["a"] > r["s"]) for r in big)
    c = corr([(r["a"], r["s"]) for r in rows])
    out += ["", f'Of the {len(big)} mornings 3"+ apart, {kept} are in a storm whose totals are still 3"+ apart the same way.',
            f"Same-morning correlation of the two reports: {c:.2f} ({len(rows)} mornings).", "",
            "Storms with a real difference, by the flow of their snowiest morning (2021-22 on):"]
    diff = [t for t, v in tot.items() if real(*v[:2])]
    for t in diff:
        rs = [r for r in wrows if r["storm"] == t]
        if rs:
            top = max(rs, key=lambda r: r["a"] + r["s"])
            out.append(f"- {'Alta' if tot[t][0] > tot[t][1] else 'Snowbird'} more: {bs.dir_bin(top['wd'])}, {bs.temp_bin(top['t'])}, {bs.speed_bin(top['ws'])}")
    swap = [{**r, "a": stake_snow[r["day"] - D1]} for r in wrows if r["day"] - D1 in stake_snow]
    out += ["", f"Index with the Collins stake's own daily snow for Alta's report ({len(swap)} mornings): "
            + "; ".join(f"{k} {index_of(tally(swap, k)):.2f}" for k in KINDS if "mornings" not in k)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--after", action="store_true", help="also print the descriptions added after the results were seen")
    ap.add_argument("--private", default=str(HERE.parent / "private"))
    a = ap.parse_args(argv)
    bt = pathlib.Path(a.data) / "backtest"
    alta, bird = load_reports(pathlib.Path(a.private) / "resort_daily_snow_wy_ut.csv")
    slip = slipped_months(alta, bird)
    rows = build(alta, bird, slip)
    wrows = add_wind(rows, bs.load_l0(bt, "CLN"))
    stake = {d: v[1] for d, v in bs.load_alta(bt).items() if v[1] is not None}
    water = water_rows(wrows, stake, fc.load_gauge(pathlib.Path(a.data), SNOWBIRD_GAUGE))
    print("Months dropped (Snowbird a day off Alta):", ", ".join(f"{y}-{m:02d} ({k:+d})" for (y, m), k in slip.items()) or "none")
    print("Missed reports (0 against 5\"+):", sum(map(missed, rows)), "of", len(rows), "mornings\n")
    print("\n".join(often_lines(rows)), "\n")
    print(f"Mornings with wind: {len(wrows)}; with both waters: {len(water)}\n")
    print("\n".join(kind_lines(wrows, water)))
    if a.after:
        print("\n" + "\n".join(after_lines(rows, wrows, {d: v[0] for d, v in bs.load_alta(bt).items()})))


if __name__ == "__main__":
    main()
