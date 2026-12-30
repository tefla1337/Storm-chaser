#!/usr/bin/env python3
"""Would the 4 am alarm have pointed at more surprises with HRRR's dry first hours filled in? Rules: research/PLAN.md section 96. One-off; changes nothing live.

  alarm_filled.py DIR pull                 the HRRR snow totals section 81's pull lacks -> DIR/filled.jsonl; needs pygrib. No report is opened
  alarm_filled.py DIR counts               the shares by winter, and gaps; no report is opened
  alarm_filled.py DIR score --reviewed     the reading; refuses without the flag
DIR as for surprise_alarm.py (its pulled.jsonl too), with hrrr/ for 2020-21 and 2021-22 as well.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import surprise_alarm as sa  # noqa: E402

H, SEASONS = sa.H, ("2020-21", "2021-22", *sa.WINTERS)
V4 = dt.datetime(2020, 12, 3, tzinfo=sa.UTC)              # HRRR version 4 from 12z Dec 2 2020
MORE, SHARE_RIGHT = 3, 1 / 3
LIVE = 2 / 3, 0.35                                        # pipeline/surprise_check.py's hint: runs, or gauge water


def mornings():
    """(winter, morning, end of its report) as surprise_alarm's, two winters more."""
    keep, sa.WINTERS = sa.WINTERS, SEASONS
    try:
        return [x for x in sa.mornings() if x[2] - 24 * H >= V4]
    finally:
        sa.WINTERS = keep


def needs(end):
    """{piece: (run, hours since it began)}; the night starts at 00z and splits at 1 am, when the newest run begins."""
    one, mid = end - 4 * H, end.replace(hour=0)
    k, eve = one.hour, mid - 6 * H
    return {"down": (mid, k), "night": (mid, k + 4), "left": (one, 4), "older to 00z": (eve, 6), "older to 1 am": (eve, 6 + k)}


def pull(root):
    have, p = known(root), root / "filled.jsonl"
    want = sorted({x for _, _, end in mornings() for x in needs(end).values()} - set(have))
    print(len(want), "to read", flush=True)
    with cf.ProcessPoolExecutor(6) as ex, p.open("a") as out:
        for (_, t, f), got in ex.map(sa.job, [("hrrr", *x) for x in want], chunksize=2):
            out.write(json.dumps([["hrrr", f"{t:%Y%m%d%H}", f], got]) + "\n")
            out.flush()


def known(root):
    """{(run, hours): {site: inches of HRRR snow since the run began}}; a file NOAA lacks is None."""
    out, at = {}, lambda s: dt.datetime.strptime(s, "%Y%m%d%H").replace(tzinfo=sa.UTC)
    code = {v: k for k, v in sa.SITES.items()}
    for w in SEASONS:
        for f in (f"{w}.csv", f"{w}-18z.csv"):
            for r in csv.DictReader((root / "hrrr" / f).open()):
                if r["point"] in code and r["asnow_mm"]:
                    out.setdefault((at(r["run_utc"]), int(r["lead_h"])), {})[code[r["point"]]] = float(r["asnow_mm"]) * sa.IN
    for name in ("pulled.jsonl", "filled.jsonl"):
        if (root / name).exists():
            for (kind, t, f), v in map(json.loads, (root / name).read_text().splitlines()):
                if kind == "hrrr":
                    out.setdefault((at(t), f), v)
    return out


def pieces(have):
    """{(winter, morning): {site: {piece: inches}}}, only where all five pieces are there."""
    out = {}
    for w, d, end in mornings():
        x = {k: have.get(v) or {} for k, v in needs(end).items()}
        out[w, d] = {s: {k: v[s] for k, v in x.items()} for s in sa.SITES if all(v.get(s) is not None for v in x.values())}
    return out


def shares(P, winters):
    """What the dry hours hold of the older run's snow for the same hours: (the 00z run to 1 am, the 1 am run's four hours), all mornings and mountains added up."""
    x = [s for (w, _), row in P.items() if w in winters for s in row.values()]
    s = {k: sum(v[k] for v in x) for k in x[0]}
    return s["down"] / (s["older to 1 am"] - s["older to 00z"]), s["left"] / (s["night"] - s["down"])


def fill(data, have, by_winter):
    """surprise_alarm's rows with the runs' number filled: HRRR counts half, so half of what the shares add."""
    ends, out = {(w, d): end for w, d, end in mornings()}, {}
    for (w, d), row in data.items():
        a, b = by_winter[w]
        n = needs(ends[w, d])
        out[w, d] = {}
        for s, x in row.items():
            y = dict(x)
            if x["runs"] is not None:
                y["runs"] += (have[n["down"]][s] * (1 / a - 1) + have[n["left"]][s] * (1 / b - 1)) / 2
            out[w, d][s] = y
    return out


def hinted(row, share=LIVE[0]):
    return [s for s, x in row.items() if x["runs"] is not None and x["runs"] >= share * sa.BAR[s] or x["gauge"] is not None and x["gauge"] >= LIVE[1] * sa.BAR[s] / 6]


def big(truth, d):
    return {s for s in sa.SITES if truth.get((s, d), 0) >= sa.BAR[s]}


def verdict(added, right, control):
    """added nights, surprises among them, surprises a lower line on the unfilled runs adds with at least as many nights"""
    word = "No help" if not right or right < SHARE_RIGHT * added else "Points at more" if right >= MORE else "A little"
    return word if word == "No help" or right > control else word + ", but no better than a lower line"


def main():
    root, what = pathlib.Path(sys.argv[1]), sys.argv[2]
    if what == "pull":
        return pull(root)
    have = known(root)
    P = pieces(have)
    by = {w: shares(P, SEASONS[:SEASONS.index(w)]) for w in sa.WINTERS}
    if what == "counts":
        for w in SEASONS:
            rows = [r for (x, _), r in P.items() if x == w]
            print(w, "mornings", len(rows), "mountain-mornings whole", sum(map(len, rows)), "of", 5 * len(rows), "| its own shares %.2f %.2f" % shares(P, (w,)), "| used %.2f %.2f" % by[w] if w in by else "")
        for s in sa.SITES:
            print(s, "%.2f %.2f" % shares({k: {s: r[s]} if s in r else {} for k, r in P.items()}, SEASONS))
        return
    if what != "score" or "--reviewed" not in sys.argv:
        sys.exit("score needs --reviewed")
    truth = {(r["resort"], dt.date.fromisoformat(r["date"])): float(r["reported_snow_in"]) for r in csv.DictReader((root / "stakes/resort_days_6in.csv").open())}
    was = {k: r for k, r in sa.load(root).items() if sa.uncalled(r)}
    now = fill(was, have, by)
    all_big = {k for k in was if big(truth, k[1])}

    def said(name, nights):
        print(f"{name}: {len(nights)} nights, {len(nights & all_big)} of {len(all_big)} surprises")
    A, B = {k for k, r in was.items() if hinted(r)}, {k for k, r in now.items() if hinted(r)}
    said("the live hint as it is", A)
    said("filled", B)
    more = B - A
    print("added:", len(more), "nights,", len(more & all_big), "surprises")
    for w in sa.WINTERS:
        m = {k for k in more if k[0] == w}
        print(f"   {w}: {len(m)} added, {len(m & all_big)} surprises")
    for k in sorted(more):
        new = [s for s in hinted(now[k]) if s not in hinted(was[k])]
        print(f"   {k[1]} {', '.join(f'{s} {was[k][s]['runs']:.1f} to {now[k][s]['runs']:.1f}' for s in new)} | at the bar: {', '.join(sorted(big(truth, k[1]))) or 'none'}")
    lines = sorted({x["runs"] / sa.BAR[s] for r in was.values() for s, x in r.items() if x["runs"] is not None and x["runs"] < LIVE[0] * sa.BAR[s]}, reverse=True)
    C = A
    for c in lines:                                       # the same number of nights by a lower line on the runs as they are
        C = {k for k, r in was.items() if hinted(r, c - 1e-9)}
        if len(C) >= len(B):
            said(f"control, no fill, the runs' line at {c:.2f} of the bar", C)
            break
    print("READING:", verdict(len(more), len(more & all_big), len((C - A) & all_big)))
    for name, data in (("as it is", was), ("filled", now)):
        for rule in ("1 runs alone", "4 lower runs, gauges strong"):
            t = sa.tally(data, truth, rule)
            print(f"rule {rule}, {name}: {t['wakes']} rings, {t['right']} right of {t['surprises']}")
        held = collections.Counter()
        for w in sa.WINTERS:
            r = sa.best(data, truth, tuple(x for x in sa.WINTERS if x != w))
            t = sa.tally(data, truth, r, (w,)) if r else {}
            held["rings"] += t["wakes"] if r else 0
            held["right"] += t["right"] if r else 0
        print(f"section 81's fair figure, {name}: {dict(held)} of {len(all_big)}: {'a third or more' if held['right'] >= len(all_big) / 3 else 'under a third'} caught")
    up = [now[k][s]["runs"] - was[k][s]["runs"] for k in was for s in was[k] if was[k][s]["runs"] is not None and was[k][s]["runs"] >= 2]
    print(f"where the runs said 2 inches or more the fill added {np.median(up):.1f} (middle), {max(up):.1f} at most")


if __name__ == "__main__":
    main()
