#!/usr/bin/env python3
"""Would snow pillows point at more surprise mornings than the gauges the 4 am alarm reads? Rules: research/PLAN.md section 107.

  alarm_pillow.py DIR pull                         fills DIR/awdb from AWDB: hourly gauge and pillow, with the values as first sent
  alarm_pillow.py DIR rest                         fills DIR/rest.jsonl from NOAA: HRRR's snow still to come on the nights any way points at; needs pygrib
  alarm_pillow.py DIR counts                       gauge beside pillow: gaps, noise, wind; no report is opened
  alarm_pillow.py DIR score --reviewed [REPORTS]   the reading; refuses without the flag. REPORTS: the private daily file, for the two last tables (averages only, no day is printed)
DIR also holds what surprise_alarm.py needs: hrrr/, blend/asnow1h/, stakes/ and pulled.jsonl from the research-data branch; counts takes wind from DIR/stations.csv.gz (project files, go-day-wind/).
Water in inches. The lines are the live alarm's (pipeline/surprise_check.py); none is fitted.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import time
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import surprise_alarm as sa  # noqa: E402
import surprise_check as sc  # noqa: E402

H, PST = sa.H, dt.timezone(dt.timedelta(hours=-8))
GAUGES = {s: sc.GAUGES[{v: k for k, v in sc.SITES.items()}[n]] for s, n in zip(sa.SITES, ("Winter Park", "Copper", "A-Basin", "Steamboat", "Snowmass"))}
THREE = ("Winter Park", "Copper Mountain", "Arapahoe Basin")
PAGE = {"Winter Park": (335,), "Copper Mountain": (415,), "Arapahoe Basin": (505, 602)}      # the 4 am page's own gauges, pipeline/obs.json
SEASONS = ("2020-21", "2021-22", *sa.WINTERS)
WAYS = ("gauge", "pillow", "average", "higher")
URL = ("https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={}:CO:SNTL&elements=PREC,WTEQ&duration=HOURLY&periodRef=END&returnFlags=true"
       "&returnOriginalValues=true&beginDate={}-11-10&endDate={}-04-17")
SHARE, LINE = sc.SHARE, sc.GAUGE
MORE, HIT, FEWER = 3, 1 / 3, 7                       # section 107, reading 1
CLOSER, WET, DRAWS = 0.02, 0.1, 2000                 # reading 2


def pull(root):
    (root / "awdb").mkdir(exist_ok=True)

    def one(a):
        g, y = a
        p = root / "awdb" / f"{g}-{y}.json"
        for n in range(4):
            if p.exists():
                return
            try:
                with urllib.request.urlopen(URL.format(g, y, y + 1), timeout=120) as r:
                    p.write_bytes(r.read())
            except OSError:
                time.sleep(2 ** n)
        raise OSError(p.name)
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(one, [(g, int(w[:4])) for x in GAUGES.values() for g in x for w in SEASONS]))


def readings(root):
    """{(station, element): {UTC hour: the value as first sent}}"""
    out = collections.defaultdict(dict)
    for ids in GAUGES.values():
        for g in ids:
            for w in SEASONS:
                j = json.loads((root / "awdb" / f"{g}-{w[:4]}.json").read_text())
                for d in j[0]["data"] if j else []:
                    el = d["stationElement"]["elementCode"]
                    if el in ("PREC", "WTEQ"):
                        out[g, el].update({dt.datetime.fromisoformat(v["date"]).replace(tzinfo=PST).astimezone(sa.UTC): v["origValue"] for v in d["values"] if v.get("origValue") is not None})
    return out


def rise(v, a, b):
    """The live alarm's own reading of a station (surprise_check.gauge_water), before it drops what is under zero: the middle of the last three hours by b, less that of the three to a."""
    start, late = ([v[t] for i in range(n, -1, -1) if (t := x - i * H) in v] for x, n in ((a, 2), (b, 3)))
    return float(np.median(late[-3:]) - np.median(start)) if start and late else None


def station(p, q):
    """{way: inches} from the gauge's and the pillow's rise; a missing one leaves the average and the higher to the other."""
    p, q = (None if x is None else max(x, 0) for x in (p, q))
    both = [x for x in (p, q) if x is not None]
    return {"gauge": p, "pillow": q, "average": sum(both) / len(both) if both else None, "higher": max(both, default=None)}


def mountain(V, ids, a, b):
    """{way: the average of these stations, rounded as the live alarm does}"""
    x = [station(rise(V[g, "PREC"], a, b), rise(V[g, "WTEQ"], a, b)) for g in ids]
    return {w: round(float(np.mean(got)), 2) if (got := [s[w] for s in x if s[w] is not None]) else None for w in WAYS}


def mornings():
    for w in SEASONS:
        y = int(w[:4])
        d = dt.date(y, 11, 20)
        while d <= dt.date(y + 1, 4, 15):
            yield w, d, dt.datetime.combine(d, dt.time(5), sa.MT).astimezone(sa.UTC)
            d += dt.timedelta(days=1)


def hinted(row, way="gauge", line=LINE):
    return [s for s, x in row.items() if x["runs"] is not None and x["runs"] >= SHARE * sa.BAR[s] - 1e-9 or x[way] is not None and x[way] >= line * sa.BAR[s] / 6 - 1e-9]


def alone(row, way, share, line):
    """Rules 4 and 6 of section 81, with this water."""
    return [s for s, x in row.items() if x[way] is not None and x[way] >= line * sa.BAR[s] / 6 - 1e-9 and (share is None or x["runs"] is not None and x["runs"] >= share * sa.BAR[s] - 1e-9)]


def word(live, new, control, big):
    """live, new: the nights each points at; control: the surprises a lower line on the gauge finds at as many nights; big: the surprises. Winters are the first part of a night's key."""
    gain, added = len(new & big) - len(live & big), new - live
    lost = sum(len({k for k in new & big if k[0] == w}) < len({k for k in live & big if k[0] == w}) for w in {k[0] for k in big})
    if gain >= MORE and len(added & big) >= HIT * len(added) and len(new & big) > control + 1e-9 and lost <= 1:
        return "Better"
    if gain <= -MORE or gain <= 0 and len(new) >= len(live) + FEWER:
        return "Worse"
    if gain >= 0 and len(new) <= len(live) - FEWER:
        return "Quieter"
    return "No real difference"


def lowered(rows, target, big):
    """Surprises the gauge finds with its line lowered until it points at `target` nights. Readings come in steps, so the count jumps: between the line just over
    and the one just under, in proportion. Also the two lines, for print."""
    under = None
    for z in sorted({round(x["gauge"] * 6 / sa.BAR[s], 4) for r in rows.values() for s, x in r.items() if x["gauge"]}, reverse=True):
        n = {k for k, r in rows.items() if hinted(r, "gauge", z)}
        now = z, len(n), len(n & big)
        if len(n) >= target:
            if under is None or len(n) == target:
                return now[2], now, now
            return under[2] + (now[2] - under[2]) * (target - under[1]) / (now[1] - under[1]), under, now
        under = now
    return under[2], under, under


def beats(x, y):
    """How often a morning at the bar has more water than one that isn't; a tie is half. x: water, y: at the bar."""
    order = np.argsort(x, kind="stable")
    s = x[order]
    lo, hi = np.searchsorted(s, x, "left"), np.searchsorted(s, x, "right")
    n = y.sum()
    return ((lo + hi + 1)[y].sum() / 2 - n * (n + 1) / 2) / (n * (~y).sum()) if 0 < n < len(y) else np.nan


def tracks(T, rng):
    """T: {mountain: (week, water by way as columns, at the bar)}. {way: (its share, less the gauge's, low, high, mountains where higher)}"""
    now = {s: [beats(x[:, i], y) for i in range(len(WAYS))] for s, (_, x, y) in T.items()}
    weeks, draws = np.unique(np.concatenate([t[0] for t in T.values()])), []
    at = {s: {w: np.flatnonzero(t[0] == w) for w in weeks} for s, t in T.items()}
    for _ in range(DRAWS):
        pick = rng.choice(weeks, len(weeks))
        one = []
        for s, (_, x, y) in T.items():
            i = np.concatenate([at[s][w] for w in pick])
            one.append([beats(x[i, k], y[i]) for k in range(len(WAYS))])
        draws.append(np.mean(one, axis=0))
    m, draws = np.mean(list(now.values()), axis=0), np.array(draws)
    out = {}
    for i, w in enumerate(WAYS):
        lo, hi = np.nanpercentile(draws[:, i] - draws[:, 0], [2.5, 97.5])
        out[w] = m[i], m[i] - m[0], lo, hi, sum(v[i] > v[0] for v in now.values())
    return out, now


def closer(diff, lo, hi, up):
    if diff >= CLOSER and lo > 0 and up >= 2:
        return "Closer"
    if diff <= -CLOSER and hi < 0 and up <= 1:
        return "Further off"
    return "The same" if -CLOSER < lo and hi < CLOSER else "Not shown"


WINDOWS = {"the alarm's gauges, 5 am the day before to 2 am": (24, GAUGES), "the page's gauges, 4 pm (3 to 5 pm) to 2 am": (12, PAGE)}      # hours before 5 am at which the first three readings end


def table(V, hours, ids, sites=THREE):
    """{mountain: [(winter, morning, week, [water by way])]}: mornings where both were read"""
    out = {s: [] for s in sites}
    for w, d, end in mornings():
        for s in sites:
            m = mountain(V, ids[s], end - hours * H, end - 3 * H)
            if None not in m.values():
                out[s].append((w, d, d.toordinal() // 7, [m[k] for k in WAYS]))
    return out


def rowset(root, V):
    """surprise_alarm's uncalled mornings, each mountain with the water by every way in place of the cleaned gauges"""
    ends = {(w, d): e for w, d, e in sa.mornings()}
    return {k: {s: {**x, "cleaned": x["gauge"], **mountain(V, GAUGES[s], ends[k] - 24 * H, ends[k] - 3 * H)} for s, x in row.items()} for k, row in sa.load(root).items() if sa.uncalled(row)}


def still(root, V):
    """HRRR's 1 am run to 4 am and to noon, on the nights any way points at."""
    p, ends = root / "rest.jsonl", {(w, d): e for w, d, e in sa.mornings()}
    want = [("hrrr", ends[k] - 4 * H, f) for k, r in rowset(root, V).items() if any(hinted(r, w) for w in WAYS) for f in (3, 11)]
    with cf.ProcessPoolExecutor(6) as ex:
        got = list(ex.map(sa.job, want))
    p.write_text("".join(json.dumps([f"{t:%Y%m%d%H}", f, x]) + "\n" for (_, t, f), x in got))


def rest(root):
    """{(winter, morning): {mountain: inches from 4 am to noon}} as the live alarm counts it: the average of HRRR's 1 am run and NBM's 00z"""
    hr = {(t, f): x for t, f, x in map(json.loads, (root / "rest.jsonl").read_text().splitlines())}
    code, nb, out = {v: k for k, v in sa.SITES.items()}, {}, {}
    for w in sa.WINTERS:
        for r in csv.DictReader((root / "blend/asnow1h/00z" / f"{w}.csv").open()):
            if r["site"] in code and r["period_h"] == "1" and r["asnow"]:
                nb[r["run_date"], int(r["lead_end_h"]), code[r["site"]]] = float(r["asnow"]) / 0.0254
    for w, d, end in sa.mornings():
        n, t = int((end - end.replace(hour=0)) / H), f"{end - 4 * H:%Y%m%d%H}"
        for s in sa.SITES:
            a, b = ((hr.get((t, f)) or {}).get(s) for f in (3, 11))
            x = [nb.get((f"{d}", h, s)) for h in range(n, n + 8)]
            out.setdefault((w, d), {})[s] = None if None in (a, b, *x) else (max(b - a, 0) + sum(x)) / 2
    return out


def counts(root, V):
    print("mornings with both read, of", len(list(mornings())), {s: len(t) for s, t in table(V, 24, GAUGES, GAUGES).items()})
    wind = collections.defaultdict(list)
    for r in csv.DictReader(gzip.open(root / "stations.csv.gz", "rt")):
        if r["station"] in ("0CO", "CCU") and r["mph"]:
            wind[r["station"], r["time_utc"][:13]].append(float(r["mph"]))
    print("\nwind (average of the 21 hours) | station | mornings with 0.2\"+ on gauge and pillow together | pillow over gauge, 21 hours | the same 21 hours and the 51 before | falls of 0.2\"+ on the pillow, dry mornings")
    for s, top in (("Winter Park", "0CO"), ("Copper Mountain", "CCU"), ("Arapahoe Basin", "CCU")):
        rows = []
        for _, _, end in mornings():
            h = [np.mean(x) for i in range(3, 24) if (x := wind.get((top, f"{end - i * H:%Y-%m-%dT%H}")))]
            for g in GAUGES[s] if len(h) >= 12 else ():
                x = [rise(V[g, el], end - n * H, end - 3 * H) for n in (24, 75) for el in ("PREC", "WTEQ")]
                if None not in x:
                    rows.append([np.mean(h), *x])
        rows = np.array(rows)
        a, b = np.percentile(rows[:, 0], [100 / 3, 200 / 3])
        for name, m in ((f"under {a:.0f}", rows[:, 0] < a), ("middle", (rows[:, 0] >= a) & (rows[:, 0] < b)), (f"{b:.0f}+ mph", rows[:, 0] >= b)):
            r = rows[m]
            wet, dry = r[r[:, 1] + r[:, 2] >= 0.2], r[np.abs(r[:, 1]) < 0.05]
            print(f"{name} | {s} | {len(wet)} | {wet[:, 2].sum() / wet[:, 1].sum():.2f} | {wet[:, 4].sum() / wet[:, 3].sum():.2f} | {(dry[:, 2] <= -0.195).sum()} of {len(dry)}")
    print("\ngauge against pillow, 21 hours to 2 am and 12 hours to 2 am, a fall counted as nothing | as they are")
    for s in THREE:
        for g in GAUGES[s]:
            line = []
            for n in (24, 15):
                x = np.array([y for _, _, e in mornings() if None not in (y := (rise(V[g, "PREC"], e - n * H, e - 3 * H), rise(V[g, "WTEQ"], e - n * H, e - 3 * H)))])
                line.append(f"{np.corrcoef(np.maximum(x, 0).T)[0, 1]:.2f} | {np.corrcoef(x.T)[0, 1]:.2f}" + (f" | pillow over gauge {np.maximum(x[:, 1], 0).sum() / np.maximum(x[:, 0], 0).sum():.2f}" if n == 24 else ""))
            print(f"{s} {g}: " + " || ".join(line))
    print("\nall five mountains, 21 hours, a station at a time: gauge flat and the pillow up by the line, and the reverse")
    x = [(rise(V[g, "PREC"], e - 24 * H, e - 3 * H), rise(V[g, "WTEQ"], e - 24 * H, e - 3 * H)) for _, _, e in mornings() for ids in GAUGES.values() for g in ids]
    x = np.array([y for y in x if None not in y])
    print(f"pillow {LINE}\"+ with the gauge under 0.05: {((x[:, 1] >= LINE - 1e-9) & (x[:, 0] < 0.05)).sum()}; gauge {LINE}\"+ with the pillow under 0.05: {((x[:, 0] >= LINE - 1e-9) & (x[:, 1] < 0.05)).sum()}; of {len(x)}")
    rows = rowset(root, V)
    print("\nnights pointed at, of", len(rows), "uncalled:", {w: sum(bool(hinted(r, w)) for r in rows.values()) for w in ("cleaned", *WAYS)})


def score(root, V, private=None):
    truth = {(r["resort"], dt.date.fromisoformat(r["date"])): float(r["reported_snow_in"]) for r in csv.DictReader((root / "stakes/resort_days_6in.csv").open())}
    rows = rowset(root, V)

    def at_bar(k):
        return {s for s in sa.SITES if truth.get((s, k[1]), 0) >= sa.BAR[s]}
    big = {k for k in rows if at_bar(k)}
    nights = {w: {k for k, r in rows.items() if hinted(r, w)} for w in ("cleaned", *WAYS)}
    print(f"READING 1. {len(rows)} uncalled mornings, {len(big)} surprises")
    for w in ("cleaned", *WAYS):
        n = nights[w]
        same = sum(bool(at_bar(k) & set(hinted(rows[k], w))) for k in n & big)
        print(f"{w}: {len(n)} nights, {len(n & big)} surprises ({same} at the right mountain), {len(n - big)} for nothing; by winter "
              + ", ".join(f"{y[2:]} {len([k for k in n if k[0] == y])}/{len([k for k in n & big if k[0] == y])}" for y in sa.WINTERS))
    for w in WAYS[1:]:
        control, under, over = lowered(rows, len(nights[w]), big)
        new, gone = nights[w] - nights["gauge"], nights["gauge"] - nights[w]
        print(f"\n{w}: {word(nights['gauge'], nights[w], control, big).upper()} | {len(new)} nights added, {len(new & big)} surprises; {len(gone)} dropped, {len(gone & big)} surprises | the gauge's line lowered to as many nights: {control:.1f} surprises (at {under[0]}: {under[1]} nights, {under[2]}; at {over[0]}: {over[1]}, {over[2]})")
        for k in sorted(new | gone):
            sites = sorted(set(hinted(rows[k], w)) ^ set(hinted(rows[k])))
            print(f"   {'+' if k in new else '-'} {k[1]} " + ", ".join(f"{s} runs {rows[k][s]['runs'] or 0:.1f} gauge {rows[k][s]['gauge']} pillow {rows[k][s]['pillow']}" for s in sites) + " | at the bar: " + (", ".join(sorted(at_bar(k))) or "none"))
    print("\nwaking him with no stake (section 81's rules 4 and 6): rings, right, for nothing")
    for w in WAYS:
        for name, share, line in (("runs at two thirds and water 0.35", 2 / 3, 0.35), ("water alone 0.45", None, 0.45)):
            n = {k for k, r in rows.items() if alone(r, w, share, line)}
            print(f"   {w}, {name}: {len(n)}, {len(n & big)}, {len(n - big)}")
    ends, early = {(w, d): e for w, d, e in sa.mornings()}, collections.Counter()
    for k in big:
        for s in at_bar(k):
            first = {el: next((h for h in range(23, 2, -1) if (m := mountain(V, GAUGES[s], ends[k] - 24 * H, ends[k] - h * H)[el]) is not None and m >= LINE * sa.BAR[s] / 6 - 1e-9), None) for el in ("gauge", "pillow")}
            g, p = first["gauge"], first["pillow"]
            early["neither" if g is None and p is None else "gauge only" if p is None else "pillow only" if g is None else "pillow first" if p > g else "gauge first" if g > p else "the same hour"] += 1
    print("which reaches the line first by 2 am, a surprise and mountain at a time:", dict(early))

    print("\nREADING 2. how often a 6\"+ morning has more water than another wet one")
    rng = np.random.default_rng(107)
    for name, (hours, ids) in WINDOWS.items():
        T = {s: [r for r in t if r[3][0] + r[3][1] >= WET - 1e-9] for s, t in table(V, hours, ids).items()}
        T = {s: (np.array([r[2] for r in t]), np.array([r[3] for r in t]), np.array([truth.get((s, r[1]), 0) >= 6 for r in t])) for s, t in T.items()}
        got, by = tracks(T, rng)
        print(f"{name}:", {s: f"{t[2].sum()} of {len(t[2])}" for s, t in T.items()})
        for i, w in enumerate(WAYS):
            m, diff, lo, hi, up = got[w]
            print(f"   {w}: {m:.3f}" + (f", {diff:+.3f} ({lo:+.3f} to {hi:+.3f}): {closer(diff, lo, hi, up).upper()}" if i else "") + " | " + ", ".join(f"{s} {v[i]:.3f}" for s, v in by.items()))
    if private:
        beside(V, rows, big, nights, rest(root), private)


def beside(V, rows, big, nights, more, private):
    rep = {(r["resort"], dt.date.fromisoformat(r["date"])): float(r["snow_in"]) for r in csv.DictReader(open(private, newline="")) if r["snow_in"] and r["estimated"].strip().lower() not in ("1", "true", "yes")}
    print("\nBESIDE IT, the daily reports (no word). How closely water moves with every report, 0\" included")
    for name, (hours, ids) in WINDOWS.items():
        for s, t in table(V, hours, ids, ids).items():
            x = np.array([(rep[s, r[1]], *r[3]) for r in t if (s, r[1]) in rep])
            print(f"   {name} | {s}, {len(x)} mornings: " + ", ".join(f"{w} {np.corrcoef(x[:, 0], x[:, 1 + i])[0, 1]:.2f}" for i, w in enumerate(WAYS)))
    print("wake-ups as the live alarm rings, with the report standing for the stake (its line falls when more is still to come):")
    code = {s: c for c, g in sc.GAUGES.items() for s in GAUGES if GAUGES[s] == g}
    for w in WAYS:
        woke, dark = set(), 0
        for k in nights[w]:
            at = hinted(rows[k], w)
            woke |= {k} if any((s, k[1]) in rep and rep[s, k[1]] >= sc.line_at(code[s], more[k][s]) - 1e-9 for s in at) else set()
            dark += all((s, k[1]) not in rep for s in at)
        print(f"   {w}: {len(nights[w])} stakes read ({dark} with no report to stand in), {len(woke)} wake-ups, {len(woke & big)} on a surprise, {len(woke - big)} for nothing, {len(big - woke)} of {len(big)} surprises slept through; "
              "for nothing by winter " + ", ".join(str(len([k for k in woke - big if k[0] == y])) for y in sa.WINTERS))


def main():
    root, what = pathlib.Path(sys.argv[1]), sys.argv[2]
    if what == "pull":
        return pull(root)
    if what == "rest":
        return still(root, readings(root))
    if what == "counts":
        return counts(root, readings(root))
    if what != "score" or "--reviewed" not in sys.argv:
        sys.exit("score needs --reviewed")
    score(root, readings(root), next((x for x in sys.argv[3:] if x != "--reviewed"), None))


if __name__ == "__main__":
    main()
